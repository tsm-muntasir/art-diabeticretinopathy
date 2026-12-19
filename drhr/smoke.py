"""End-to-end smoke test on synthetic fundus images. Run this first on Kaggle/Colab:

    python -m drhr.smoke --workdir /tmp/drhr_smoke

It exercises manifest building, patient split, caching, training (both model types), resuming,
evaluation and paired comparison. It takes a few minutes on a GPU and prints SMOKE TEST PASSED.
The numbers it produces are meaningless; it only checks that the code runs.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

LESIONS_PER_GRADE = {0: 0, 1: 4, 2: 12, 3: 24, 4: 40}


def synth_image(grade: int, rng: np.random.Generator, h: int = 300, w: int = 340) -> np.ndarray:
    img = np.zeros((h, w, 3), dtype=np.uint8)
    center = (w // 2 + int(rng.integers(-8, 9)), h // 2 + int(rng.integers(-8, 9)))
    radius = int(min(h, w) * 0.45)
    cv2.circle(img, center, radius, (40, 90, 200), thickness=-1)  # orange-ish retina (BGR)
    cv2.circle(img, (center[0] + radius // 3, center[1]), radius // 7, (150, 200, 240), thickness=-1)  # disc
    noise = rng.normal(0, 6, img.shape)
    img = np.clip(img.astype(np.float64) + noise * (img > 0), 0, 255).astype(np.uint8)
    for _ in range(LESIONS_PER_GRADE[grade]):
        ang, dist = rng.uniform(0, 2 * np.pi), rng.uniform(0, radius * 0.85)
        pt = (int(center[0] + dist * np.cos(ang)), int(center[1] + dist * np.sin(ang)))
        cv2.circle(img, pt, int(rng.integers(1, 4)), (20, 20, 110), thickness=-1)  # dark red dot
    if grade >= 2:
        for _ in range(grade * 3):
            ang, dist = rng.uniform(0, 2 * np.pi), rng.uniform(0, radius * 0.8)
            pt = (int(center[0] + dist * np.cos(ang)), int(center[1] + dist * np.sin(ang)))
            cv2.circle(img, pt, int(rng.integers(2, 5)), (80, 210, 230), thickness=-1)  # yellow exudate
    return img


def run(*cmd: str) -> None:
    print("\n$ python -m " + " ".join(cmd), flush=True)
    subprocess.run([sys.executable, "-m", *cmd], check=True)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--workdir", default="/tmp/drhr_smoke")
    p.add_argument("--n-patients", type=int, default=60)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args(argv)

    root = Path(args.workdir)
    if root.exists():
        shutil.rmtree(root)
    images, man, cache, runs = root / "images", root / "manifests", root / "cache", root / "runs"
    images.mkdir(parents=True)
    man.mkdir()
    rng = np.random.default_rng(0)
    rows = []
    for pid in range(args.n_patients):
        for eye in ("left", "right"):
            grade = int(rng.choice(5, p=[0.4, 0.2, 0.2, 0.1, 0.1]))
            name = f"{pid}_{eye}.jpeg"
            cv2.imwrite(str(images / name), synth_image(grade, rng))
            rows.append({"image": name, "level": grade})
    pd.DataFrame(rows).to_csv(root / "labels.csv", index=False)
    w = str(args.workers)

    run("drhr.manifest", "eyepacs", "--labels", str(root / "labels.csv"), "--images", str(images),
        "--out", str(man / "synth.csv"), "--dataset", "synth")
    run("drhr.split", "--manifest", str(man / "synth.csv"), "--out", str(man / "synth_split.csv"),
        "--val-frac", "0.2", "--test-frac", "0.2", "--seed", "0")
    run("drhr.preprocess", "--manifest", str(man / "synth_split.csv"), "--cache-root", str(cache),
        "--sizes", "128", "256", "--workers", w)

    common = ["--batch-size", "8", "--num-workers", w, "--norm-samples", "16", "--warmup-epochs", "0.5",
              "--log-every", "5", "--time-limit-hours", "0"]
    timm_run = runs / "timm_128"
    run("drhr.train", "--manifest", str(man / "synth_split_128.csv"), "--img-size", "128", "--model", "timm",
        "--arch", "convnextv2_atto", "--epochs", "2", "--out-dir", str(timm_run), *common)
    run("drhr.train", "--manifest", str(man / "synth_split_128.csv"), "--img-size", "128", "--model", "timm",
        "--arch", "convnextv2_atto", "--epochs", "3", "--out-dir", str(timm_run), *common)  # resumes at epoch 3
    history = pd.read_csv(timm_run / "history.csv")
    assert list(history["epoch"]) == [1, 2, 3], f"resume failed, epochs logged: {list(history['epoch'])}"

    lgz_run = runs / "lgzoom_256"
    run("drhr.train", "--manifest", str(man / "synth_split_256.csv"), "--img-size", "256", "--model", "lgzoom",
        "--global-arch", "convnextv2_atto", "--local-arch", "convnextv2_atto", "--global-size", "128",
        "--tile-size", "64", "--num-tiles", "4", "--epochs", "2", "--grad-ckpt", "--out-dir", str(lgz_run), *common)
    run("drhr.train", "--manifest", str(man / "synth_split_256.csv"), "--img-size", "256", "--model", "lgzoom",
        "--global-arch", "convnextv2_atto", "--local-arch", "convnextv2_atto", "--global-size", "128",
        "--tile-size", "64", "--num-tiles", "4", "--select", "random", "--epochs", "1",
        "--out-dir", str(runs / "lgzoom_random"), *common)

    for run_dir, manifest in ((timm_run, "synth_split_128.csv"), (lgz_run, "synth_split_256.csv")):
        run("drhr.evaluate", "--checkpoint", str(run_dir / "best.pt"), "--manifests", str(man / manifest),
            "--splits", "test", "--out-dir", str(run_dir / "eval"), "--n-boot", "50", "--num-workers", w,
            "--tta", "hflip")
    pred_a = timm_run / "eval" / "pred_synth_split_128_test.csv"
    pred_b = lgz_run / "eval" / "pred_synth_split_256_test.csv"
    run("drhr.compare", "--a", str(pred_a), "--b", str(pred_b), "--n-boot", "50", "--out", str(root / "cmp.csv"))

    metrics = json.loads((timm_run / "eval" / "metrics_synth_split_128_test.json").read_text())
    for key in ("qwk", "any_dr_auc", "referable_auc", "mild_vs_none_auc"):
        assert key in metrics["metrics"], f"missing metric {key}"
    assert os.path.exists(root / "cmp.csv")
    print("\nSMOKE TEST PASSED")


if __name__ == "__main__":
    main()
