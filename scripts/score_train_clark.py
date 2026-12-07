#!/usr/bin/env python3
"""Score the Clark-schema training split with row alignment preserved.

The existing data/output_participant/train_predictions.pkl holds FAI values with
failed ears already dropped, so it cannot be joined back to participants by
position — which the person-level reclassification analysis needs. This writes a
row-aligned version (NaNs kept) so SEQN labels stay attached to the right scores.
"""
from __future__ import annotations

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

OUT = ROOT / "data" / "output_participant"


def main() -> int:
    from fuzzy_audiogram.combined_data import (
        load_combined_nhanes, extract_combined_audiometry, clean_ears)
    from pipeline_participant import build_fis_with_params, classify_ears_batched, who_grade

    def _in_test(p, seed=42, holdout=0.20):
        h = hashlib.md5(f"{int(p)}:{seed}".encode()).hexdigest()
        return (int(h[:8], 16) % 10_000) < int(holdout * 10_000)

    raw = load_combined_nhanes()
    ear_rows = clean_ears(extract_combined_audiometry(raw))
    participants = sorted(set(s for s, _, _, _ in ear_rows))
    test_ppl = set(p for p in participants if _in_test(p))
    train_rows = [r for r in ear_rows if r[0] not in test_ppl]
    print(f"train rows: {len(train_rows):,}")

    params = json.load(open(OUT / "metrics_participant.json"))["mf_params"]
    system, sim, *_ = build_fis_with_params(params)
    res = classify_ears_batched(system, train_rows)

    seqn = np.array([r["seqn"] for r in res], int)
    fai = np.array([r["fai_score"] for r in res], float)
    pta = np.array([r["pta"] for r in res], float)
    y = np.array([who_grade(p) if np.isfinite(p) else -1 for p in pta], int)

    pickle.dump({"seqn": seqn, "fai": fai, "pta": pta, "y": y},
                open(OUT / "train_predictions_aligned.pkl", "wb"))
    print(f"wrote {OUT / 'train_predictions_aligned.pkl'} "
          f"({np.isfinite(fai).sum():,} of {len(fai):,} scored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
