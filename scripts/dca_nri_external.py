#!/usr/bin/env python3
"""Decision curve and net reclassification against a patient-reported outcome.

WHY THIS EXISTS. The schema-internal version of this analysis (scripts/dca_nri.py)
is circular: the reference grade is a deterministic thresholding of PTA-4, so PTA-4
scores an AUROC of 1.000 by construction and any comparison is decided before it is
run. Net benefit against such a criterion says nothing about whether the FAI helps a
clinician.

So the comparison is repeated here against an outcome that neither index defines:
the NHANES self-rated hearing question ("General condition of hearing", AUQ054 in
2011–2016 and AUQ130 in 1999–2000), dichotomised at "a little trouble" or worse.
That is a patient-reported criterion, so a higher score on it is evidence about
decisions rather than about arithmetic.

Design choices, stated because they change the numbers:
  * Person level, not ear level. The outcome is answered once per person, so the
    worse ear represents the person; analysing 3,913 ears as independent would
    understate the intervals by roughly a factor of two.
  * Refused/don't-know codes (7, 77, 9, 99) are dropped, not imputed.
  * Calibration is fitted on the training split only.
  * Confidence intervals are bootstrapped by resampling people, not ears.
"""
from __future__ import annotations

import hashlib
import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

DATA = ROOT / "data" / "nhanes"
OUT = ROOT / "data" / "output_participant"
N_BOOT = 2000
SEED = 20261206

AUQ_FILES = {1999: ("AUQ.xpt", "AUQ130"), 2011: ("AUQ_G.xpt", "AUQ054"),
             2015: ("AUQ_I.xpt", "AUQ054")}
MISSING_CODES = {7, 77, 9, 99, 999}


def self_rated_hearing() -> dict[int, float]:
    """SEQN -> self-rated hearing (1 excellent … 6 deaf), cleaned."""
    out = {}
    for cycle, (fname, col) in AUQ_FILES.items():
        p = DATA / fname
        if not p.exists():
            raise SystemExit(f"missing {p}; download it from the NHANES public files")
        d = pd.read_sas(p)
        for seqn, val in zip(d["SEQN"].astype(int), d[col]):
            if pd.isna(val) or int(val) in MISSING_CODES:
                continue
            out[int(seqn)] = float(val)
    return out


def rebuild_split():
    """Rebuild the exact trainer/test ear rows and prove the order matches the caches."""
    from fuzzy_audiogram.combined_data import (
        load_combined_nhanes, extract_combined_audiometry, clean_ears)

    def _in_test(p, seed=42, holdout=0.20):
        h = hashlib.md5(f"{int(p)}:{seed}".encode()).hexdigest()
        return (int(h[:8], 16) % 10_000) < int(holdout * 10_000)

    raw = load_combined_nhanes()
    ear_rows = clean_ears(extract_combined_audiometry(raw))
    participants = sorted(set(s for s, _, _, _ in ear_rows))
    test_ppl = set(p for p in participants if _in_test(p))
    train_rows = [r for r in ear_rows if r[0] not in test_ppl]
    test_rows = [r for r in ear_rows if r[0] in test_ppl]
    return train_rows, test_rows


def person_level(rows, fai, pta, seqn_grade=None):
    """Worse ear (highest PTA) represents each person."""
    df = pd.DataFrame({"seqn": [r[0] for r in rows], "cycle": [r[1] for r in rows],
                       "fai": fai, "pta": pta})
    df = df.dropna(subset=["fai", "pta"])
    idx = df.groupby("seqn")["pta"].idxmax()
    return df.loc[idx].reset_index(drop=True)


def fit_logistic(x, y):
    X = np.column_stack([np.ones_like(x), x]); beta = np.zeros(2)
    for _ in range(100):
        p = 1 / (1 + np.exp(-(X @ beta))); W = p * (1 - p)
        try:
            step = np.linalg.solve(X.T @ (X * W[:, None]) + 1e-9 * np.eye(2), X.T @ (y - p))
        except np.linalg.LinAlgError:
            break
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return float(beta[0]), float(beta[1])


def predict(beta, x):
    return 1 / (1 + np.exp(-(beta[0] + beta[1] * x)))


def auc(y, s):
    y = np.asarray(y).astype(int); s = np.asarray(s, float)
    n1, n0 = int(y.sum()), int(len(y) - y.sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    order = np.argsort(s); ranks = np.empty(len(s)); ranks[order] = np.arange(1, len(s) + 1)
    _, inv, counts = np.unique(s, return_inverse=True, return_counts=True)
    for i, c in enumerate(counts):
        if c > 1:
            ranks[inv == i] = ranks[inv == i].mean()
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def net_benefit(y, positive, pt):
    n = len(y)
    tp = np.sum((positive == 1) & (y == 1)); fp = np.sum((positive == 1) & (y == 0))
    return float(tp / n - fp / n * (pt / (1 - pt)))


def nri_continuous(y, p_new, p_old):
    d = p_new - p_old; ev, ne = y == 1, y == 0
    if ev.sum() == 0 or ne.sum() == 0:
        return float("nan")
    return float((np.mean(d[ev] > 0) - np.mean(d[ev] < 0)) +
                 (np.mean(d[ne] < 0) - np.mean(d[ne] > 0)))


def nri_categorical(y, p_new, p_old, cuts):
    cn, co = np.digitize(p_new, cuts), np.digitize(p_old, cuts)
    ev, ne = y == 1, y == 0
    if ev.sum() == 0 or ne.sum() == 0:
        return float("nan"), float("nan"), float("nan")
    up_e, down_e = np.mean(cn[ev] > co[ev]), np.mean(cn[ev] < co[ev])
    up_n, down_n = np.mean(cn[ne] > co[ne]), np.mean(cn[ne] < co[ne])
    return float((up_e - down_e) + (down_n - up_n)), float(up_e - down_e), float(down_n - up_n)


def boot(fn, *arrays, n=N_BOOT, seed=SEED):
    rng = np.random.RandomState(seed)
    m = len(arrays[0]); vals = []
    for _ in range(n):
        idx = rng.choice(m, m, replace=True)
        try:
            v = fn(*[a[idx] for a in arrays])
        except Exception:
            continue
        if np.isfinite(v):
            vals.append(v)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (float("nan"),) * 2


def main() -> int:
    test_pkl = pickle.load(open(OUT / "predictions_participant.pkl", "rb"))
    aligned = pickle.load(open(OUT / "train_predictions_aligned.pkl", "rb"))
    _, test_rows = rebuild_split()

    # Order verification: if the rebuilt rows disagreed with the cached predictions,
    # SEQN labels would attach to the wrong scores and every number below is wrong.
    cached_pta = np.asarray(test_pkl["y_te"], float)
    if len(test_rows) != len(cached_pta):
        raise SystemExit(f"test: row count {len(test_rows)} != cached {len(cached_pta)}")
    rebuilt = np.array([np.mean([r[3][i] for i in _PTA_IDX]) for r in test_rows])
    if not np.allclose(rebuilt, cached_pta, atol=0.01):
        bad = int(np.argmax(np.abs(rebuilt - cached_pta) > 0.01))
        raise SystemExit(f"test: rebuild diverges at index {bad} "
                         f"({rebuilt[bad]} vs {cached_pta[bad]}); refusing to label by position")
    print(f"  test: {len(test_rows):,} rows rebuilt and confirmed against the cache")
    print(f"  train: {np.isfinite(aligned['fai']).sum():,} aligned scores from the cache")

    sr = self_rated_hearing()
    print(f"  self-rated hearing available for {len(sr):,} participants")

    tr = pd.DataFrame({"fai": np.asarray(aligned["fai"], float),
                       "pta": np.asarray(aligned["pta"], float),
                       "seqn": np.asarray(aligned["seqn"], int)}).dropna()
    tr = tr.groupby("seqn", as_index=False).agg(lambda col: col.iloc[np.argmax(tr.loc[col.index, "pta"])])
    te = person_level(test_rows, np.asarray(test_pkl["fai"], float),
                      np.asarray(test_pkl["pta"], float))
    tr["self"] = tr["seqn"].map(sr)
    te["self"] = te["seqn"].map(sr)
    tr, te = tr.dropna(subset=["self"]), te.dropna(subset=["self"])
    print(f"  persons with both an audiogram and a self-rating: train {len(tr):,}, test {len(te):,}")

    results = {"outcome": "self-rated hearing, 'a little trouble' or worse "
                          "(NHANES AUQ054 / AUQ130 >= 3)",
               "n_train": int(len(tr)), "n_test": int(len(te)),
               "definition_note": "worse ear represents the person; refused/don't-know dropped"}

    thresholds = np.round(np.arange(0.01, 0.81, 0.005), 4)
    outcomes = {"self_reported_difficulty": 3.0}
    fig_data = {}

    for label, cut in outcomes.items():
        y_tr = (tr["self"] >= cut).astype(int).values
        y_te = (te["self"] >= cut).astype(int).values
        prev = float(y_te.mean())
        b_fai = fit_logistic(tr["fai"].values, y_tr)
        b_pta = fit_logistic(tr["pta"].values, y_tr)
        p_fai, p_pta = predict(b_fai, te["fai"].values), predict(b_pta, te["pta"].values)

        nb_fai = [net_benefit(y_te, (p_fai >= pt).astype(int), pt) for pt in thresholds]
        nb_pta = [net_benefit(y_te, (p_pta >= pt).astype(int), pt) for pt in thresholds]
        curves = {"FAI (calibrated)": nb_fai, "PTA-4 (calibrated)": nb_pta,
                  "refer all": [prev - (1 - prev) * (pt / (1 - pt)) for pt in thresholds],
                  "refer none": [0.0] * len(thresholds)}

        cats = [0.35, 0.60]
        nri_c, nri_e, nri_n = nri_categorical(y_te, p_fai, p_pta, cats)
        adv = []
        for pt in (0.10, 0.20, 0.30, 0.40, 0.50):
            i = int(np.argmin(np.abs(thresholds - pt)))
            adv.append({"pt": float(pt), "fai": round(float(nb_fai[i]), 5),
                        "pta4": round(float(nb_pta[i]), 5),
                        "advantage": round(float(nb_fai[i] - nb_pta[i]), 5)})

        results[label] = {
            "prevalence": prev, "n_events": int(y_te.sum()), "n": int(len(y_te)),
            "calibration": {"fai": b_fai, "pta4": b_pta},
            "auc": {"fai": auc(y_te, p_fai), "pta4": auc(y_te, p_pta),
                    "fai_ci": boot(lambda y, s: auc(y, s), y_te, p_fai),
                    "pta4_ci": boot(lambda y, s: auc(y, s), y_te, p_pta)},
            "nri_continuous": nri_continuous(y_te, p_fai, p_pta),
            "nri_continuous_ci": boot(lambda y, a, b: nri_continuous(y, a, b), y_te, p_fai, p_pta),
            "nri_categorical": nri_c,
            "nri_categorical_ci": boot(lambda y, a, b: nri_categorical(y, a, b, cats)[0],
                                       y_te, p_fai, p_pta),
            "nri_events": nri_e, "nri_nonevents": nri_n, "nri_risk_cuts": cats,
            "net_benefit": {"pt": thresholds.tolist(),
                            **{k: [round(float(v), 6) for v in vals] for k, vals in curves.items()}},
            "net_benefit_advantage": adv,
        }
        fig_data[label] = (thresholds, curves)

        e = results[label]
        print(f"\n[{label}] {int(y_te.sum())} of {len(y_te)} persons report difficulty "
              f"(prevalence {prev:.3f})")
        print(f"  AUROC  FAI {e['auc']['fai']:.4f} [{e['auc']['fai_ci'][0]:.3f}, {e['auc']['fai_ci'][1]:.3f}]"
              f"   PTA-4 {e['auc']['pta4']:.4f} [{e['auc']['pta4_ci'][0]:.3f}, {e['auc']['pta4_ci'][1]:.3f}]")
        print(f"  NRI continuous {e['nri_continuous']:+.4f} "
              f"[{e['nri_continuous_ci'][0]:+.3f}, {e['nri_continuous_ci'][1]:+.3f}]")
        print(f"  NRI categorical {nri_c:+.4f} [{e['nri_categorical_ci'][0]:+.3f}, "
              f"{e['nri_categorical_ci'][1]:+.3f}] (events {nri_e:+.3f}, non-events {nri_n:+.3f})")
        for a in adv:
            print(f"    pt {a['pt']:.2f}: NB FAI {a['fai']:+.4f}  PTA-4 {a['pta4']:+.4f} "
                  f" advantage {a['advantage']:+.4f}")

    (OUT / "dca_nri_external.json").write_text(json.dumps(results, indent=2))
    print(f"\nwrote {OUT / 'dca_nri_external.json'}")
    _figure(fig_data)
    return 0


# PTA-4 indices are the pipeline's own; importing them avoids a silent
# mismatch between the cached PTA and the one rebuilt here.
try:
    from pipeline_participant import PTA_IDX as _PTA_IDX
except Exception:  # pragma: no cover
    _PTA_IDX = [1, 2, 3, 5]


def _figure(fig_data):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    th, curves = next(iter(fig_data.values()))
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.plot(th, curves["FAI (calibrated)"], lw=2.2, label="FAI (graded score)")
    ax.plot(th, curves["PTA-4 (calibrated)"], lw=1.8, ls="--", label="PTA-4 average")
    ax.plot(th, curves["refer all"], lw=1, color="0.6", label="Refer all")
    ax.axhline(0, lw=1, color="0.3", label="Refer none")
    ax.set_xlabel("Threshold probability")
    ax.set_ylabel("Net benefit")
    ax.set_title("Net benefit against self-reported hearing difficulty", fontsize=10, loc="left")
    ax.set_xlim(0, 0.8)
    ax.grid(alpha=.25)
    ax.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    (ROOT / "figures").mkdir(exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(ROOT / "figures" / f"fig_dca_selfreport.{ext}", dpi=300, bbox_inches="tight")
    print(f"wrote {ROOT / 'figures' / 'fig_dca_selfreport.pdf'}")


if __name__ == "__main__":
    raise SystemExit(main())
