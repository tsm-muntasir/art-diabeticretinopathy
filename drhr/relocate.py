"""Rewrite the image-path prefix in manifest CSVs.

Use this when the cache was built in one place (for example /kaggle/working/cache in a data-preparation
notebook) and is read from another (for example /kaggle/input/<that-notebook>/cache in a training notebook).

Example
-------
python -m drhr.relocate --manifests manifests/*.csv --old /kaggle/working/cache \
    --new /kaggle/input/dr-prepare-data/cache --out-dir manifests_local
"""

from __future__ import annotations

import argparse
import os

import pandas as pd


def relocate(manifest: str, old: str, new: str, out_dir: str, check: bool = True) -> str:
    df = pd.read_csv(manifest, dtype={"image_id": str, "patient_id": str})
    if "path" not in df.columns:
        raise ValueError(f"{manifest} has no path column")
    old = old.rstrip("/")
    new = new.rstrip("/")
    paths = df["path"].astype(str)
    matched = paths.str.startswith(old + "/")
    if not matched.any():
        raise ValueError(f"no paths in {manifest} start with {old}/ (first path: {paths.iloc[0]})")
    df.loc[matched, "path"] = new + paths[matched].str.slice(len(old))
    if check:
        sample = df["path"].sample(n=min(20, len(df)), random_state=0)
        missing = [p for p in sample if not os.path.exists(p)]
        if missing:
            raise FileNotFoundError(f"{len(missing)}/{len(sample)} sampled files do not exist, e.g. {missing[0]}")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, os.path.basename(manifest))
    df.to_csv(dst, index=False)
    print(f"{manifest} -> {dst} ({int(matched.sum())}/{len(df)} paths rewritten)")
    return dst


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifests", nargs="+", required=True)
    p.add_argument("--old", required=True, help="path prefix to replace")
    p.add_argument("--new", required=True, help="replacement prefix")
    p.add_argument("--out-dir", required=True, help="folder for the rewritten manifests")
    p.add_argument("--no-check", action="store_true", help="skip checking that rewritten files exist")
    args = p.parse_args(argv)
    for manifest in args.manifests:
        if os.path.abspath(os.path.dirname(manifest)) == os.path.abspath(args.out_dir):
            raise ValueError("--out-dir must differ from the input folder (inputs are not overwritten)")
        relocate(manifest, args.old, args.new, args.out_dir, check=not args.no_check)


if __name__ == "__main__":
    main()
