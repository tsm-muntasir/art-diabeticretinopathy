"""End-to-end smoke test on synthetic fundus images. Run this first on Kaggle/Colab:

    python -m drhr.smoke --workdir /tmp/drhr_smoke

It exercises manifest building, patient split, caching, training (several backbones and both model
types), resuming, evaluation, paired comparison and the notebook helpers in drhr.kaggle. It takes a
few minutes and prints SMOKE TEST PASSED. The numbers it produces are meaningless; it only checks
that the code runs. `python -m drhr.sanity` checks that the models actually learn.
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


def make_dataset(root: Path, n_patients: int, seed: int = 0) -> Path:
    images = root / "images"
    images.mkdir(parents=True)
    rng = np.random.default_rng(seed)
    rows = []
    for pid in range(n_patients):
        for eye in ("left", "right"):
            grade = int(rng.choice(5, p=[0.4, 0.2, 0.2, 0.1, 0.1]))
            name = f"{pid}_{eye}.jpeg"
            cv2.imwrite(str(images / name), synth_image(grade, rng))
            rows.append({"image": name, "level": grade})
    labels = root / "labels.csv"
    pd.DataFrame(rows).to_csv(labels, index=False)
    return labels


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--workdir", default="/tmp/drhr_smoke")
    p.add_argument("--n-patients", type=int, default=60)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args(argv)

    root = Path(args.workdir)
    if root.exists():
        shutil.rmtree(root)
    data = root / "data"  # same layout as drhr.kaggle.prepare_data: data/manifests and data/cache
    man, cache, runs = data / "manifests", data / "cache", root / "runs"
    man.mkdir(parents=True)
    labels = make_dataset(root, args.n_patients)
    w = str(args.workers)

    run("drhr.manifest", "eyepacs", "--labels", str(labels), "--images", str(root / "images"),
        "--out", str(man / "eyepacs.csv"), "--dataset", "synth")
    run("drhr.split", "--manifest", str(man / "eyepacs.csv"), "--out", str(man / "eyepacs_split.csv"),
        "--val-frac", "0.2", "--test-frac", "0.2", "--seed", "0")
    run("drhr.preprocess", "--manifest", str(man / "eyepacs_split.csv"), "--cache-root", str(cache),
        "--sizes", "128", "256", "--workers", w)
    for size in (128, 256):  # an "external" test set: the test rows without a split column
        sized = pd.read_csv(man / f"eyepacs_split_{size}.csv", dtype={"image_id": str, "patient_id": str})
        assert "native_px" in sized.columns and (sized["native_px"] > 0).all(), "native_px missing"
        ext = sized[sized["split"] == "test"].drop(columns=["split"]).assign(dataset="ext")
        ext.to_csv(man / f"messidor2_{size}.csv", index=False)

    common = ["--batch-size", "8", "--num-workers", w, "--norm-samples", "16", "--warmup-epochs", "0.5",
              "--log-every", "5", "--time-limit-hours", "0"]
    m128, m256 = str(man / "eyepacs_split_128.csv"), str(man / "eyepacs_split_256.csv")
    timm_run = runs / "timm_128"
    for epochs in ("2", "3"):  # the second call resumes at epoch 3
        run("drhr.train", "--manifest", m128, "--img-size", "128", "--model", "timm", "--arch", "convnextv2_atto",
            "--epochs", epochs, "--out-dir", str(timm_run), *common)
    history = pd.read_csv(timm_run / "history.csv")
    assert list(history["epoch"]) == [1, 2, 3], f"resume failed, epochs logged: {list(history['epoch'])}"

    lgz_run = runs / "lgzoom_256"
    run("drhr.train", "--manifest", m256, "--img-size", "256", "--model", "lgzoom",
        "--global-arch", "fastvit_t8", "--local-arch", "fastvit_t8", "--global-size", "128",
        "--tile-size", "64", "--num-tiles", "4", "--epochs", "2", "--grad-ckpt", "--out-dir", str(lgz_run), *common)
    run("drhr.train", "--manifest", m256, "--img-size", "256", "--model", "lgzoom",
        "--global-arch", "mobilenetv4_conv_small", "--local-arch", "mobilenetv4_conv_small", "--global-size", "128",
        "--tile-size", "64", "--num-tiles", "4", "--select", "random", "--epochs", "1",
        "--out-dir", str(runs / "lgzoom_random"), *common)

    for run_dir, manifest in ((timm_run, m128), (lgz_run, m256)):
        run("drhr.evaluate", "--checkpoint", str(run_dir / "best.pt"), "--manifests", manifest,
            "--splits", "test", "--out-dir", str(run_dir / "eval"), "--n-boot", "50", "--num-workers", w,
            "--tta", "hflip")
    pred_a = timm_run / "eval" / "pred_eyepacs_split_128_test.csv"
    pred_b = lgz_run / "eval" / "pred_eyepacs_split_256_test.csv"
    run("drhr.compare", "--a", str(pred_a), "--b", str(pred_b), "--n-boot", "50", "--out", str(root / "cmp.csv"))
    metrics = json.loads((timm_run / "eval" / "metrics_eyepacs_split_128_test.json").read_text())
    for key in ("qwk", "any_dr_auc", "referable_auc", "mild_vs_none_auc"):
        assert key in metrics["metrics"], f"missing metric {key}"
    assert os.path.exists(root / "cmp.csv")

    check_notebook_helpers(root, data, args.workers)
    print("\nSMOKE TEST PASSED")


def check_notebook_helpers(root: Path, data: Path, workers: int) -> None:
    """Exercise drhr.kaggle the way the notebooks use it, with a cache 'attached' from another location."""
    from .kaggle import (Experiment, evaluate_runs, find_prepared, lgzoom_args, localize_manifests,
                         restore_runs, run_experiments, summarize)

    attached = root / "input" / "prep-notebook" / "data"  # plays the role of /kaggle/input/<notebook>/data
    shutil.copytree(data, attached)
    prepared = find_prepared(str(root / "input"))
    assert prepared and Path(prepared) == attached, f"find_prepared returned {prepared}"
    local = root / "local_manifests"
    outs = localize_manifests(prepared, str(local))
    first = pd.read_csv(outs[0])["path"].iloc[0]
    assert first.startswith(str(attached / "cache")), f"paths not relocated: {first}"

    tiny = f"--epochs 1 --batch-size 8 --norm-samples 16 --warmup-epochs 0.5 --log-every 0 --num-workers {workers}"
    experiments = [
        Experiment("k_timm_128", 128, f"--arch fastvit_t8 {tiny}"),
        Experiment("k_lgzoom_256", 256, f"{lgzoom_args('fastvit_t8', global_size=128, tile=64, tiles=4)} {tiny}"),
    ]
    runs = root / "kruns"
    codes = run_experiments(experiments, str(local), str(runs), time_limit_hours=0, poll_seconds=10)
    assert all(code == 0 for code in codes.values()), f"experiments failed: {codes}"
    evaluated = evaluate_runs(str(runs), str(local), n_boot=20, extra_args=["--num-workers", str(workers)])
    assert sorted(evaluated) == ["k_lgzoom_256", "k_timm_128"], evaluated
    table = summarize(str(runs), str(runs / "summary_all.csv"))
    print(table.to_string(index=False))
    assert len(table) == 4, f"expected 2 runs x 2 test sets, got {len(table)} rows"

    previous = root / "input2" / "previous-version" / "runs"  # a previous notebook version's output
    shutil.copytree(runs, previous)
    restored = restore_runs(str(root / "input2"), str(root / "restored_runs"))
    assert sorted(restored) == ["k_lgzoom_256", "k_timm_128"], restored


if __name__ == "__main__":
    main()
