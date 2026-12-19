"""Evaluate a checkpoint on one or more manifests; writes predictions and metrics with 95% CIs.

Example
-------
python -m drhr.evaluate --checkpoint runs/nano_512/best.pt --out-dir runs/nano_512/eval \
    --manifests manifests/eyepacs_split_512.csv manifests/messidor2_512.csv manifests/aptos_512.csv --splits test
`--splits` only filters manifests that have a split column; external datasets are used in full.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import torch

from .common import default_workers, read_manifest, torch_load, write_json
from .data import FundusDataset
from .engine import make_loader, predict_logits
from .metrics import bootstrap_metrics, confusion, predictions_frame
from .models import build_model

SUMMARY_KEYS = ["qwk", "any_dr_auc", "mild_vs_none_auc", "mild_vs_none_sens90", "referable_auc",
                "referable_sens90", "referable_ece"]


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--checkpoint", required=True)
    p.add_argument("--manifests", nargs="+", required=True)
    p.add_argument("--splits", nargs="+", default=None)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--img-size", type=int, default=None, help="default: the training size stored in the checkpoint")
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--num-workers", type=int, default=default_workers())
    p.add_argument("--tta", choices=["none", "hflip"], default="none")
    p.add_argument("--n-boot", type=int, default=1000)
    p.add_argument("--no-amp", action="store_true")
    args = p.parse_args(argv)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp = device.type == "cuda" and not args.no_amp
    channels_last = device.type == "cuda"
    ckpt = torch_load(args.checkpoint)
    model = build_model(ckpt["model_spec"])
    model.load_state_dict(ckpt["model"])
    model = model.to(device)
    if channels_last:
        model = model.to(memory_format=torch.channels_last)
    model.channels_last = channels_last
    img_size = args.img_size or int(ckpt["img_size"])
    norm = ckpt["norm"]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"checkpoint {args.checkpoint} (epoch {ckpt.get('epoch', -1) + 1}) | img_size {img_size}")

    summary = []
    for manifest in args.manifests:
        df = read_manifest(manifest, args.splits, require_split=False)
        name = Path(manifest).stem
        has_split = "split" in pd.read_csv(manifest, nrows=1).columns
        if args.splits and has_split:
            name += "_" + "-".join(args.splits)
        ds = FundusDataset(df, img_size, norm["mean"], norm["std"], train=False)
        loader = make_loader(ds, args.batch_size, args.num_workers, persistent=False)
        logits = predict_logits(model, loader, device, amp, channels_last, tta=args.tta)
        pred = predictions_frame(df, logits)
        pred.to_csv(out_dir / f"pred_{name}.csv", index=False)
        metrics = bootstrap_metrics(pred, n_boot=args.n_boot, cluster_col="patient_id")
        patients = df["patient_id"].nunique()
        write_json({"manifest": manifest, "checkpoint": args.checkpoint, "img_size": img_size, "tta": args.tta,
                    "n_images": len(df), "n_patients": patients, "confusion_matrix": confusion(pred),
                    "metrics": metrics}, out_dir / f"metrics_{name}.json")
        row = {"dataset": name, "n": len(df)}
        for k in SUMMARY_KEYS:
            m = metrics.get(k, {})
            row[k] = f"{m.get('value', float('nan')):.3f} ({m.get('ci_low', float('nan')):.3f}-" \
                     f"{m.get('ci_high', float('nan')):.3f})"
        summary.append(row)
        print(f"{name}: {len(df)} images, {patients} patients evaluated")

    table = pd.DataFrame(summary)
    table.to_csv(out_dir / "summary.csv", index=False)
    with pd.option_context("display.max_columns", None, "display.width", 200):
        print(table.to_string(index=False))


if __name__ == "__main__":
    main()
