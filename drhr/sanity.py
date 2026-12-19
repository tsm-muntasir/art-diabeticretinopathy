"""Overfit sanity check: models trained from scratch must learn a small synthetic training set.

    python -m drhr.sanity --workdir /tmp/drhr_sanity

Synthetic grades are a fixed function of the number of dark-red dots and yellow spots, so a working
training loop reaches high agreement on its own training images within a few hundred steps.
Low scores point to a bug in data loading, labels, the loss or decoding, or to a backbone that does
not train from scratch in this setting. Runs on CPU in a few minutes and is part of CI.
Results are also written to <workdir>/results.json (the backbone-check workflow collects them).
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import pandas as pd

from .common import write_json
from .smoke import run, synth_image

THRESHOLDS = {"qwk": 0.6, "referable_auc": 0.85}
METRICS = ("qwk", "any_dr_auc", "referable_auc")


def easy_image(grade: int, rng: np.random.Generator) -> np.ndarray:
    """Control task: grade = number of large bright blobs / 3. Any working pipeline learns this."""
    img = synth_image(0, rng)
    h, w = img.shape[:2]
    for _ in range(3 * grade):
        pt = (int(w / 2 + rng.uniform(-80, 80)), int(h / 2 + rng.uniform(-80, 80)))
        cv2.circle(img, pt, int(rng.integers(10, 15)), (80, 210, 230), thickness=-1)
    return img


def fmt(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{value:.3f}"


def library_versions() -> dict:
    import timm
    import torch

    return {"torch": torch.__version__, "timm": timm.__version__}


def run_summary(out: Path, manifest: Path) -> dict:
    """Facts about one training run: parameters, training-set size, optimiser steps and losses."""
    config = json.loads((out / "config.json").read_text())
    history = pd.read_csv(out / "history.csv")
    train_images = int((pd.read_csv(manifest, usecols=["split"])["split"] == "train").sum())
    batch, accum = int(config["batch_size"]), int(config["accum_steps"])
    steps_per_epoch = max(1, (train_images // batch) // accum)
    at10 = history.loc[history["epoch"] == 10, "train_loss"]
    spec = config["model_spec"]
    return {
        "arch": spec.get("arch") or spec.get("global_arch"),
        "params": config.get("params"),
        "train_images": train_images,
        "batch_size": batch,
        "epochs": int(len(history)),
        "steps": steps_per_epoch * int(len(history)),
        "loss_epoch10": float(at10.iloc[0]) if len(at10) else None,
        "final_loss": float(history["train_loss"].iloc[-1]),
    }


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--workdir", default="/tmp/drhr_sanity")
    p.add_argument("--n-patients", type=int, default=50)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--lr", default="1e-3")
    p.add_argument("--arch", default="fastvit_t8", help="timm architecture for both models")
    p.add_argument("--signal", choices=["dots", "easy"], default="dots", help="easy = large blobs (control task)")
    p.add_argument("--models", choices=["timm", "lgzoom", "both"], default="both")
    p.add_argument("--extra", nargs=argparse.REMAINDER, default=[],
                   help="extra arguments passed to drhr.train; must come last")
    p.add_argument("--no-assert", action="store_true", help="report metrics without failing")
    p.add_argument("--seed", type=int, default=42, help="training seed (the synthetic images stay the same)")
    args = p.parse_args(argv)

    root = Path(args.workdir)
    if root.exists():
        shutil.rmtree(root)
    images, man, cache, runs = root / "images", root / "manifests", root / "cache", root / "runs"
    images.mkdir(parents=True)
    man.mkdir()
    rng = np.random.default_rng(123)
    rows = []
    for pid in range(args.n_patients):
        for eye in ("left", "right"):
            grade = int(rng.choice(5, p=[0.3, 0.2, 0.2, 0.15, 0.15]))
            name = f"{pid}_{eye}.jpeg"
            img = easy_image(grade, rng) if args.signal == "easy" else synth_image(grade, rng)
            cv2.imwrite(str(images / name), img)
            rows.append({"image": name, "level": grade})
    pd.DataFrame(rows).to_csv(root / "labels.csv", index=False)
    w = str(args.workers)

    run("drhr.manifest", "eyepacs", "--labels", str(root / "labels.csv"), "--images", str(images),
        "--out", str(man / "synth.csv"), "--dataset", "synth")
    run("drhr.split", "--manifest", str(man / "synth.csv"), "--out", str(man / "synth_split.csv"),
        "--val-frac", "0.1", "--test-frac", "0.1", "--seed", "0")
    run("drhr.preprocess", "--manifest", str(man / "synth_split.csv"), "--cache-root", str(cache),
        "--sizes", "128", "256", "--workers", w)

    common = ["--epochs", str(args.epochs), "--batch-size", "16", "--lr", args.lr, "--drop-path", "0",
              "--warmup-epochs", "2", "--sampler-power", "0", "--num-workers", w, "--norm-samples", "32",
              "--log-every", "0", "--time-limit-hours", "0", "--seed", str(args.seed), *args.extra]
    experiments = {
        "timm_128": ("synth_split_128.csv", ["--img-size", "128", "--model", "timm", "--arch", args.arch]),
        "lgzoom_256": ("synth_split_256.csv", ["--img-size", "256", "--model", "lgzoom",
                                               "--global-arch", args.arch, "--local-arch", args.arch,
                                               "--global-size", "128", "--tile-size", "64", "--num-tiles", "4"]),
    }
    if args.models != "both":
        experiments = {k: v for k, v in experiments.items() if k.startswith(args.models)}
    results = {}
    for name, (manifest, extra) in experiments.items():
        out = runs / name
        run("drhr.train", "--manifest", str(man / manifest), "--out-dir", str(out), *extra, *common)
        run("drhr.evaluate", "--checkpoint", str(out / "last.pt"), "--manifests", str(man / manifest),
            "--splits", "train", "--out-dir", str(out / "eval_train"), "--n-boot", "0", "--num-workers", w)
        metrics = json.loads((out / "eval_train" / f"metrics_{Path(manifest).stem}_train.json").read_text())
        entry = {k: metrics["metrics"][k]["value"] for k in METRICS}
        entry.update(run_summary(out, man / manifest))
        entry["learned"] = all(entry[k] is not None and entry[k] >= t for k, t in THRESHOLDS.items())
        results[name] = entry

    write_json({"signal": args.signal, "lr": args.lr, "seed": args.seed, "n_patients": args.n_patients,
                "epochs": args.epochs,
                "extra": args.extra, "thresholds": THRESHOLDS, "versions": library_versions(), "models": results},
               root / "results.json")

    print("\nmetrics on the training images (should be high):")
    failed = []
    for name, m in results.items():
        print(f"  {name}: " + ", ".join(f"{k} {fmt(m[k])}" for k in METRICS)
              + f" | {m['params'] / 1e6:.2f} M parameters, {m['train_images']} training images, "
              f"{m['steps']} steps, training loss {fmt(m['loss_epoch10'])} at epoch 10 and "
              f"{fmt(m['final_loss'])} at the end")
        for key, threshold in THRESHOLDS.items():
            if not (m[key] is not None and m[key] >= threshold):
                failed.append(f"{name} {key} {fmt(m[key])} < {threshold}")
    if failed:
        message = "SANITY CHECK FAILED: " + "; ".join(failed)
        if not args.no_assert:
            raise SystemExit(message)
        print(f"\n{message} (not enforced because of --no-assert)")
    else:
        print("\nSANITY CHECK PASSED")


if __name__ == "__main__":
    main()
