#!/usr/bin/env python3
"""Decision-curve analysis and net reclassification for the FAI against the crisp PTA-4 rule.

Run once per grading schema:

    python scripts/dca_nri.py --cohort clark     # six-category, the primary analysis
    python scripts/dca_nri.py --cohort who2021   # WHO 2021, the validation analysis

Two questions, both answered on the held-out participant split only:

1. **Decision curve** — across the threshold probabilities a clinic might use, does
   acting on the FAI produce more net benefit than acting on the PTA-4 step
   boundary, and than referring everyone or no one?
2. **Net reclassification** — where FAI and PTA-4 disagree about an ear, does the
   FAI disagree in the right direction, counted separately for events and
   non-events (Pencina continuous and categorical NRI).

WHAT THIS DOES NOT SHOW. Both indices are computed from the same audiogram, so the
outcome is the reference grade derived from PTA-4, not an independent gold
standard. The analysis compares *decision rules within one grading scheme*; it does
not establish diagnostic accuracy against a clinical truth the two indices share.
The manuscript says so in the limitations.

Risk probabilities come from a logistic calibration of each index fitted on the
training split only, so no test-split information enters the mapping.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
warnings.filterwarnings("ignore")

COHORTS = {
    "clark": dict(out=ROOT / "data" / "output_participant",
                  test="predictions_participant.pkl", train="train_predictions.pkl",
                  fai_key="fai", grade_key="y_true",
                  outcomes={"any_hearing_loss_pta4_gt25": (1, 25.0),
                            "referral_moderate_or_worse_pta4_gt40": (2, 40.0)}),
    "who2021": dict(out=ROOT / "data" / "output_who2021_ruspini",
                    test="predictions_who2021.pkl", train="train_predictions.pkl",
                    fai_key="fai_who", grade_key="y_who",
                    outcomes={"any_hearing_loss_pta4_gt20": (1, 20.0),
                              "referral_moderate_or_worse_pta4_gt35": (2, 35.0)}),
}
FIG = ROOT / "figures"
N_BOOT = 2000
SEED = 20261206


def train_predictions(cfg, out_dir: Path) -> dict:
    cache = out_dir / cfg["train"]
    if cache.exists():
        d = pickle.load(open(cache, "rb"))
        fai = np.asarray(d.get("fai"), float)
        pta = np.asarray(d.get("pta"), float)
        y = np.asarray(d.get("y", d.get("y_true")), int)
        ok = ~(np.isnan(fai) | np.isnan(pta))
        print(f"  cached training scores: {ok.sum():,} ears")
        return {"fai": fai[ok], "pta": pta[ok], "y": y[ok]}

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
    print(f"  scoring {len(train_rows):,} training ears (single pass, several minutes)...")

    from pipeline_who2021_ruspini import build_fis_who2021, classify_ears_batched, who_grade
    params = json.loads((out_dir / "params_who2021.json").read_text())
    system = build_fis_who2021(params, single_ear=True)
    if isinstance(system, tuple):
        system = system[0]
    res = classify_ears_batched(system, train_rows, lambda s: "")
    fai = np.array([r["fai_score"] for r in res], float)
    pta = np.array([r["pta"] for r in res], float)
    y = np.array([who_grade(p) for p in pta], int)
    ok = ~(np.isnan(fai) | np.isnan(pta))
    d = {"fai": fai[ok], "pta": pta[ok], "y": y[ok]}
    pickle.dump(d, open(cache, "wb"))
    print(f"  scored {ok.sum():,} training ears")
    return d


def fit_logistic(x, y):
    X = np.column_stack([np.ones_like(x), x])
    beta = np.zeros(2)
    for _ in range(100):
        p = 1 / (1 + np.exp(-(X @ beta)))
        W = p * (1 - p)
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
    order = np.argsort(s)
    ranks = np.empty(len(s), float); ranks[order] = np.arange(1, len(s) + 1)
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


def boot_ci(fn, y, *args, n=N_BOOT, seed=SEED):
    rng = np.random.RandomState(seed)
    idx_all = np.arange(len(y)); vals = []
    for _ in range(n):
        idx = rng.choice(idx_all, len(idx_all), replace=True)
        try:
            v = fn(y[idx], *[a[idx] for a in args])
        except Exception:
            continue
        if np.isfinite(v):
            vals.append(v)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))) if vals else (float("nan"),) * 2


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cohort", choices=sorted(COHORTS), default="clark")
    args = ap.parse_args()
    cfg = COHORTS[args.cohort]
    out_dir = cfg["out"]

    test = pickle.load(open(out_dir / cfg["test"], "rb"))
    fai_te = np.asarray(test[cfg["fai_key"]], float)
    pta_te = np.asarray(test["pta"], float)
    y_te = np.asarray(test[cfg["grade_key"]], int)

    tr = train_predictions(cfg, out_dir)
    fai_tr, pta_tr, y_tr = tr["fai"], tr["pta"], tr["y"]

    results = {"cohort": args.cohort, "n_train": int(len(y_tr)), "n_test": int(len(y_te)),
               "outcomes": {}}
    thresholds = np.round(np.arange(0.01, 0.61, 0.005), 4)
    fig_data = {}

    for label, (min_grade, pta_cut) in cfg["outcomes"].items():
        yt_tr = (y_tr >= min_grade).astype(int)
        yt_te = (y_te >= min_grade).astype(int)
        prev = float(yt_te.mean())
        b_fai, b_pta = fit_logistic(fai_tr, yt_tr), fit_logistic(pta_tr, yt_tr)
        p_fai, p_pta = predict(b_fai, fai_te), predict(b_pta, pta_te)

        nb_fai = [net_benefit(yt_te, (p_fai >= pt).astype(int), pt) for pt in thresholds]
        nb_pta = [net_benefit(yt_te, (pta_te > pta_cut).astype(int), pt) for pt in thresholds]
        curves = {"FAI (calibrated)": nb_fai, f"PTA-4 > {pta_cut:g} dB": nb_pta,
                  "refer all": [prev - (1 - prev) * (pt / (1 - pt)) for pt in thresholds],
                  "refer none": [0.0] * len(thresholds)}

        cats = [0.10, 0.35]
        nri_c, nri_e, nri_n = nri_categorical(yt_te, p_fai, p_pta, cats)
        adv = []
        for pt in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30):
            i = int(np.argmin(np.abs(thresholds - pt)))
            adv.append({"pt": float(pt), "fai": round(float(nb_fai[i]), 5),
                        "pta4": round(float(nb_pta[i]), 5),
                        "advantage": round(float(nb_fai[i] - nb_pta[i]), 5)})

        results["outcomes"][label] = {
            "prevalence": prev, "n_events": int(yt_te.sum()),
            "pta4_cut": pta_cut, "calibration": {"fai": b_fai, "pta4": b_pta},
            "auc": {"fai": auc(yt_te, p_fai), "pta4": auc(yt_te, p_pta),
                    "fai_ci": boot_ci(lambda y, s: auc(y, s), yt_te, p_fai),
                    "pta4_ci": boot_ci(lambda y, s: auc(y, s), yt_te, p_pta)},
            "nri_continuous": nri_continuous(yt_te, p_fai, p_pta),
            "nri_continuous_ci": boot_ci(lambda y, a, b: nri_continuous(y, a, b), yt_te, p_fai, p_pta),
            "nri_categorical": nri_c,
            "nri_categorical_ci": boot_ci(lambda y, a, b: nri_categorical(y, a, b, cats)[0],
                                          yt_te, p_fai, p_pta),
            "nri_events": nri_e, "nri_nonevents": nri_n, "nri_risk_cuts": cats,
            "net_benefit": {"pt": thresholds.tolist(),
                            **{k: [round(float(v), 6) for v in vals] for k, vals in curves.items()}},
            "net_benefit_advantage": adv,
        }
        fig_data[label] = (thresholds, curves, pta_cut)

        e = results["outcomes"][label]
        print(f"\n[{args.cohort}] {label}: prevalence {prev:.3f}, {int(yt_te.sum())} events of {len(yt_te)}")
        print(f"  AUC FAI {e['auc']['fai']:.4f} [{e['auc']['fai_ci'][0]:.3f}, {e['auc']['fai_ci'][1]:.3f}]"
              f" | PTA-4 {e['auc']['pta4']:.4f} [{e['auc']['pta4_ci'][0]:.3f}, {e['auc']['pta4_ci'][1]:.3f}]")
        print(f"  NRI continuous {e['nri_continuous']:+.4f} "
              f"[{e['nri_continuous_ci'][0]:+.3f}, {e['nri_continuous_ci'][1]:+.3f}]")
        print(f"  NRI categorical {nri_c:+.4f} [{e['nri_categorical_ci'][0]:+.3f}, "
              f"{e['nri_categorical_ci'][1]:+.3f}] (events {nri_e:+.3f}, non-events {nri_n:+.3f})")
        for a in adv:
            print(f"    pt {a['pt']:.2f}: NB FAI {a['fai']:+.4f}  PTA-4 {a['pta4']:+.4f} "
                  f" advantage {a['advantage']:+.4f}")

    (out_dir / "dca_nri.json").write_text(json.dumps(results, indent=2))
    print(f"\nwrote {out_dir / 'dca_nri.json'}")
    _figure(fig_data, args.cohort)
    return 0


def _figure(fig_data, cohort):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pretty = {"any_hearing_loss_pta4_gt20": "A  Any hearing loss (PTA-4 > 20 dB)",
              "any_hearing_loss_pta4_gt25": "A  Any hearing loss (PTA-4 > 25 dB)",
              "referral_moderate_or_worse_pta4_gt35": "B  Referral, moderate or worse (> 35 dB)",
              "referral_moderate_or_worse_pta4_gt40": "B  Referral, moderate or worse (> 40 dB)"}
    fig, axes = plt.subplots(1, len(fig_data), figsize=(11, 4.0))
    for ax, (label, (th, curves, cut)) in zip(np.atleast_1d(axes), fig_data.items()):
        ax.plot(th, curves["FAI (calibrated)"], lw=2.2, label="FAI (graded score)")
        ax.plot(th, curves[f"PTA-4 > {cut:g} dB"], lw=1.8, ls="--",
                label=f"PTA-4 > {cut:g} dB step")
        ax.plot(th, curves["refer all"], lw=1, color="0.6", label="Refer all")
        ax.axhline(0, lw=1, color="0.3", label="Refer none")
        ax.set_xlabel("Threshold probability"); ax.set_ylabel("Net benefit")
        ax.set_title(pretty.get(label, label), fontsize=10, loc="left")
        ax.set_xlim(0, 0.6); ax.grid(alpha=.25)
        ax.legend(fontsize=7.5, frameon=False)
    fig.tight_layout()
    FIG.mkdir(exist_ok=True)
    name = "fig_dca_nri" if cohort == "clark" else f"fig_dca_nri_{cohort}"
    for ext in ("pdf", "png"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=300, bbox_inches="tight")
    print(f"wrote {FIG / (name + '.pdf')}")


if __name__ == "__main__":
    raise SystemExit(main())
