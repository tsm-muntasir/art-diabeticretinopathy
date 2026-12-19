"""Add a patient-level, grade-stratified train/val/test ``split`` column to a manifest.

Both eyes of a patient always land in the same split, so there is no fellow-eye leakage.

Example
-------
python -m drhr.split --manifest manifests/eyepacs.csv --val-frac 0.1 --test-frac 0.1 --out manifests/eyepacs_split.csv
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from .common import read_manifest


def patient_split(df: pd.DataFrame, val_frac: float, test_frac: float, seed: int) -> pd.Series:
    """Return a split label per row, stratified by each patient's worst grade."""
    if val_frac < 0 or test_frac < 0 or val_frac + test_frac >= 1:
        raise ValueError("need 0 <= val_frac, test_frac and val_frac + test_frac < 1")
    worst = df.groupby("patient_id")["grade"].max()
    rng = np.random.default_rng(seed)
    assignment = {}
    for _, group in worst.groupby(worst):
        ids = group.index.to_numpy().copy()
        rng.shuffle(ids)
        n_test = int(round(len(ids) * test_frac))
        n_val = int(round(len(ids) * val_frac))
        for i, pid in enumerate(ids):
            assignment[pid] = "test" if i < n_test else ("val" if i < n_test + n_val else "train")
    return df["patient_id"].map(assignment)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--val-frac", type=float, default=0.1)
    parser.add_argument("--test-frac", type=float, default=0.1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    df = read_manifest(args.manifest)
    df["split"] = patient_split(df, args.val_frac, args.test_frac, args.seed)
    per_patient = df.groupby("patient_id")["split"].nunique()
    if (per_patient > 1).any():
        raise RuntimeError("a patient ended up in more than one split")
    df.to_csv(args.out, index=False)
    table = pd.crosstab(df["split"], df["grade"], margins=True)
    print(f"wrote {args.out}\nimages per split and grade:\n{table}")


if __name__ == "__main__":
    main()
