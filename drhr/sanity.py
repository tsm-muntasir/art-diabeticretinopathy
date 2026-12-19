"""Overfit sanity check: both model types must learn a small synthetic training set.

    python -m drhr.sanity --workdir /tmp/drhr_sanity

Synthetic grades are a fixed function of the number of dark-red dots and yellow spots, so a working
training loop reaches high agreement on its own training images within a few hundred steps.
Low scores point to a bug in data loading, labels, the loss or decoding, not to a weak model.
Runs on CPU in a few minutes and is part of CI.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from .smoke import run, synth_image

THRESHOLDS = {"qwk": 0.6, "referable_auc": 0.85}


def easy_image(grade: int, rng: np.random.Generator) -> np.ndarray:
    """Control task: grade = number of large bright blobs / 3. Any working pipeline learns this."""
    img = synth_image(0, rng)
    h, w = img.shape[:2]
    for _ in range(3 * grade):
        pt = (int(w / 2 + rng.uniform(-80, 80)), int(h / 2 + rng.uniform(-80, 80)))
        cv2.circle(img, pt, int(rng.integers(10, 15)), (80, 210, 230), thickness=-1)
    return img


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--workdir", default="/tmp/drhr_sanity")
    p.add_argument("--n-patients", type=int, default=50)
    p.add_argument("--epochs", type=int, default=60)
    p.add_argument("--workers", type=int, default=2)
    p.add_argument("--lr", default="1e-3")
    p.add_argument("--arch", default="convnextv2_atto", help="timm architecture for both models")
    p.add_argument("--signal", choices=["dots", "easy"], default="dots", help="easy = large blobs (control task)")
    p.add_argument("--models", choices=["timm", "lgzoom", "both"], default="both")
    p.add_argument("--extra", nargs=argparse.REMAINDER, default=[], help="extra arguments passed to drhr.train")
    p.add_argument("--no-assert", action="store_true", help="report metrics without failing")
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
              "--log-every", "0", "--time-limit-hours", "0", *args.extra]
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
        results[name] = {k: metrics["metrics"][k]["value"] for k in ("qwk", "any_dr_auc", "referable_auc")}

    print("\nmetrics on the training images (should be high):")
    failed = []
    for name, m in results.items():
        print(f"  {name}: " + ", ".join(f"{k} {v:.3f}" for k, v in m.items()))
        for key, threshold in THRESHOLDS.items():
            if not m[key] >= threshold:
                failed.append(f"{name} {key} {m[key]:.3f} < {threshold}")
    if failed and not args.no_assert:
        raise SystemExit("SANITY CHECK FAILED: " + "; ".join(failed))
    print("\nSANITY CHECK PASSED")


if __name__ == "__main__":
    main()
