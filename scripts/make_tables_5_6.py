#!/usr/bin/env python3
"""Build Tables 5 and 6 for the AIIM submission.

Table 5 summarises the decision analysis for both criteria. Table 6 is the
reclassification cross-tabulation for the self-reported criterion: how many people
move between risk bands when the graded index replaces the average, and whether the
moves are in the right direction.

Run after scripts/dca_nri.py and scripts/dca_nri_external.py.
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

OUT = ROOT / "data" / "output_participant"
DEST = ROOT / "manuscript" / "aiim"
BANDS = [0.35, 0.60]


def _load():
    import dca_nri_external as ext_mod  # reuse the assembly logic, not a copy

    test_pkl = pickle.load(open(OUT / "predictions_participant.pkl", "rb"))
    aligned = pickle.load(open(OUT / "train_predictions_aligned.pkl", "rb"))
    _, test_rows = ext_mod.rebuild_split()
    sr = ext_mod.self_rated_hearing()

    te = ext_mod.person_level(test_rows, np.asarray(test_pkl["fai"], float),
                              np.asarray(test_pkl["pta"], float))
    te["self"] = te["seqn"].map(sr)
    te = te.dropna(subset=["self"])

    tr = pd.DataFrame({"fai": np.asarray(aligned["fai"], float),
                       "pta": np.asarray(aligned["pta"], float),
                       "seqn": np.asarray(aligned["seqn"], int)}).dropna()
    tr = tr.loc[tr.groupby("seqn")["pta"].idxmax()].reset_index(drop=True)
    tr["self"] = tr["seqn"].map(sr)
    tr = tr.dropna(subset=["self"])
    return tr, te


def main() -> int:
    tr, te = _load()
    y_tr = (tr["self"] >= 3).astype(int).values
    y_te = (te["self"] >= 3).astype(int).values

    import dca_nri_external as m

    b_fai = m.fit_logistic(tr["fai"].values, y_tr)
    b_pta = m.fit_logistic(tr["pta"].values, y_tr)
    p_fai = m.predict(b_fai, te["fai"].values)
    p_pta = m.predict(b_pta, te["pta"].values)

    # ── Table 6: reclassification cross-tab ──────────────────────────────────
    def band(p):
        return np.digitize(p, BANDS)

    labels = ["low (<35%)", "intermediate (35–60%)", "high (≥60%)"]
    rows = []
    for ev in (1, 0):
        mask = y_te == ev
        ct = pd.crosstab(pd.Series([labels[i] for i in band(p_pta[mask])], name="PTA-4 band"),
                         pd.Series([labels[i] for i in band(p_fai[mask])], name="FAI band"))
        ct = ct.reindex(index=labels, columns=labels, fill_value=0)
        for idx in labels:
            rows.append({"group": "reported difficulty" if ev else "no difficulty",
                         "PTA-4 band": idx, **{c: int(ct.loc[idx, c]) for c in labels}})
    t6 = pd.DataFrame(rows)
    t6.to_csv(DEST / "Table_6.csv", index=False)

    # ── Table 5: decision-analysis summary ───────────────────────────────────
    dca_int = json.loads((OUT / "dca_nri.json").read_text())
    dca_ext = json.loads((OUT / "dca_nri_external.json").read_text())
    e = dca_ext["self_reported_difficulty"]

    def row(label, entry, pt):
        nb = next(r for r in entry["net_benefit_advantage"] if abs(r["pt"] - pt) < 1e-9)
        n_units = entry.get("n") or 3913  # reference-grade rows are ear-level (3,913 test ears)
        return {"Criterion": label, "N": n_units,
                "Events": entry["n_events"], "Prevalence": round(entry["prevalence"], 3),
                "AUROC FAI": round(entry["auc"]["fai"], 3),
                "AUROC FAI 95% CI": f"{entry['auc']['fai_ci'][0]:.3f}–{entry['auc']['fai_ci'][1]:.3f}",
                "AUROC PTA-4": round(entry["auc"]["pta4"], 3),
                "NRI categorical": round(entry["nri_categorical"], 3),
                "NRI 95% CI": f"{entry['nri_categorical_ci'][0]:.3f}–{entry['nri_categorical_ci'][1]:.3f}",
                "NB FAI": round(nb["fai"], 4), "NB PTA-4": round(nb["pta4"], 4),
                "Threshold": pt}

    t5 = pd.DataFrame([
        row("Reference grade, ears: any loss (PTA-4 > 25 dB)",
            dca_int["outcomes"]["any_hearing_loss_pta4_gt25"], 0.10),
        row("Reference grade, ears: moderate or worse (PTA-4 > 40 dB)",
            dca_int["outcomes"]["referral_moderate_or_worse_pta4_gt40"], 0.10),
        row("Self-reported difficulty, persons (AUQ054/AUQ130 ≥ 3)", e, 0.30),
    ])
    t5.to_csv(DEST / "Table_5.csv", index=False)

    print(t5.to_string(index=False))
    print()
    print(t6.to_string(index=False))

    for name, frame in (("Table_5", t5), ("Table_6", t6)):
        md = frame.to_markdown(index=False, floatfmt=".3f")
        md_path = DEST / f"{name}.md"
        md_path.write_text(f"# {name.replace('_', ' ')}\n\n{md}\n")
        print("wrote", md_path)
    print("convert with: pypandoc (venv-bspc) if a DOCX is wanted")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
