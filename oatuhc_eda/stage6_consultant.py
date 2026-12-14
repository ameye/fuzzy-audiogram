#!/usr/bin/env python3
"""Stage 6: agreement between the FAI and the CONSULTANT'S OWN recorded grade.

Stage 5 scored the index against a grade derived by thresholding PTA-4 at
25/40/55/70/90. That reference is a deterministic function of the same
thresholds the index consumes, so it cannot test the index against a clinical
judgement. This stage uses the `consultant_grade` column instead, which is the
grade written in the clinical record.

Reads the cached primary run (`derived/fai_runs_fixed.csv`, fresh inference
state per ear) so no classification is repeated. Writes `stage6.json`.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RNG = np.random.default_rng(20261214)
N_BOOT = 2000
LABELS = ["normal", "mild", "moderate", "moderately_severe", "severe", "profound"]
PRETTY = ["Normal", "Mild", "Moderate", "Mod. severe", "Severe", "Profound"]


def kappa(a, b, weights=None):
    a = np.asarray(a, int); b = np.asarray(b, int)
    k = len(LABELS)
    obs = np.zeros((k, k))
    np.add.at(obs, (a, b), 1)
    n = obs.sum()
    po = obs / n
    ra, cb = po.sum(1), po.sum(0)
    exp = np.outer(ra, cb)
    if weights is None:
        w = (np.arange(k)[:, None] != np.arange(k)[None, :]).astype(float)
    else:
        i = np.arange(k)
        d = (i[:, None] - i[None, :]) ** 2 if weights == "quadratic" else np.abs(i[:, None] - i[None, :])
        w = d / d.max()
    num = (w * exp).sum()
    return 1 - (w * po).sum() / num if num else float("nan")


def report(ref, fai):
    k = len(LABELS)
    n = len(ref)
    exact = float((ref == fai).mean())
    within = float((np.abs(ref - fai) <= 1).mean())
    mae = float(np.abs(ref - fai).mean())
    out = {
        "n": n,
        "kappa_quadratic": round(float(kappa(ref, fai, "quadratic")), 3),
        "kappa_linear": round(float(kappa(ref, fai, "linear")), 3),
        "kappa_unweighted": round(float(kappa(ref, fai)), 3),
        "exact": round(exact, 3),
        "exact_n": int((ref == fai).sum()),
        "within_one": round(within, 3),
        "mae_grade": round(mae, 3),
        "n_fai_higher": int((fai > ref).sum()),
        "n_fai_lower": int((fai < ref).sum()),
        "distribution_reference": {PRETTY[i]: int((ref == i).sum()) for i in range(k)},
        "distribution_fai": {PRETTY[i]: int((fai == i).sum()) for i in range(k)},
    }
    return out


def cluster_bootstrap(df, n_boot=N_BOOT):
    """Resample patients, not ears, and keep every ear of a resampled patient."""
    ids = df.patient_id.dropna().unique() if "patient_id" in df else df.study_id.unique()
    by = {pid: g for pid, g in df.groupby(df.patient_id if "patient_id" in df else df.study_id)}
    vals = []
    for _ in range(n_boot):
        pick = RNG.choice(ids, size=len(ids), replace=True)
        sub = pd.concat([by[p] for p in pick])
        vals.append(kappa(sub.ref_idx.to_numpy(int), sub.fai_idx.to_numpy(int), "quadratic"))
    v = np.asarray(vals, float)
    v = v[~np.isnan(v)]
    return [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]


def main() -> None:
    clean = pd.read_csv(HERE / "derived" / "analysis_clean.csv")
    runs = pd.read_csv(HERE / "derived" / "fai_runs_fixed.csv")
    df = clean.merge(runs[["study_id", "fai_label", "fai_label_index", "label_source"]],
                     on="study_id", how="left")
    df["ref_idx"] = df.consultant_grade.map({l: i for i, l in enumerate(LABELS)})
    df["fai_idx"] = df.fai_label_index.map({l: i for i, l in enumerate(LABELS)})
    scored = df[df.ref_idx.notna() & df.fai_idx.notna()].copy()

    res = {
        "generated": pd.Timestamp.utcnow().isoformat(),
        "reference": "consultant_grade, as recorded in the clinical file",
        "n_total_ears": int(len(df)),
        "n_scored": int(len(scored)),
        "n_unmapped_fai": int(df.fai_idx.isna().sum()),
        "unmapped_ids": sorted(df.loc[df.fai_idx.isna(), "study_id"].astype(int).tolist()),
        "vs_consultant": report(scored.ref_idx.to_numpy(int), scored.fai_idx.to_numpy(int)),
        "kappa_quadratic_ci_cluster": cluster_bootstrap(scored),
    }
    # the derived-PTA reference, for comparison in the same run
    if "who_protocol" in df:
        sub = df[df.who_protocol.notna() & df.fai_idx.notna()]
        d = {l: i for i, l in enumerate(LABELS)}
        res["vs_derived_pta4"] = report(sub.who_protocol.map(d).to_numpy(int),
                                        sub.fai_idx.to_numpy(int))
    (HERE / "stage6.json").write_text(json.dumps(res, indent=2))
    print(json.dumps({k: v for k, v in res.items() if k != "unmapped_ids"}, indent=2)[:2500])


if __name__ == "__main__":
    main()
