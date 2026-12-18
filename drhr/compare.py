"""Paired comparison of two prediction files on the same images (patient-clustered bootstrap).

Example: does 768 px beat 256 px for mild DR on Messidor-2?
python -m drhr.compare --a runs/nano_768/eval/pred_messidor2_768.csv --b runs/nano_256/eval/pred_messidor2_256.csv
"""

from __future__ import annotations

import argparse

import pandas as pd

from .metrics import paired_bootstrap

DEFAULT_METRICS = ["mild_vs_none_auc", "mild_vs_none_sens90", "any_dr_auc", "referable_auc", "referable_sens90",
                   "qwk", "recall_g1"]


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--a", required=True, help="prediction CSV of model A")
    p.add_argument("--b", required=True, help="prediction CSV of model B")
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--metrics", nargs="+", default=DEFAULT_METRICS, help="metrics to show ('all' for every metric)")
    p.add_argument("--out", default=None, help="optional CSV for the comparison table")
    args = p.parse_args(argv)

    a = pd.read_csv(args.a, dtype={"image_id": str, "patient_id": str})
    b = pd.read_csv(args.b, dtype={"image_id": str, "patient_id": str})
    table = paired_bootstrap(a, b, n_boot=args.n_boot)
    n_images = table.attrs.get("n_images")
    if args.metrics != ["all"]:
        table = table[table["metric"].isin(args.metrics)]
    if args.out:
        table.to_csv(args.out, index=False)
    print(f"A = {args.a}\nB = {args.b}\nshared images: {n_images}")
    with pd.option_context("display.float_format", "{:.4f}".format, "display.width", 200):
        print(table.to_string(index=False))


if __name__ == "__main__":
    main()
