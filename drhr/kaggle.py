"""Helpers used by the Kaggle/Colab notebooks (they also work from a normal shell).

* ``guess_inputs`` / ``describe_inputs``: locate label files and image folders under /kaggle/input.
* ``prepare_data``: manifests, patient-level split and the multi-size image cache.
* ``find_prepared`` / ``localize_manifests``: use a cache made by another notebook (rewrites paths).
* ``restore_runs``: copy runs saved by a previous notebook version so training resumes.
* ``stage_experiments`` / ``run_experiments``: queue experiments over all GPUs, one process per GPU.
* ``evaluate_runs`` / ``summarize``: evaluate finished runs on all test sets and tabulate the results.
"""

from __future__ import annotations

import glob
import json
import os
import shlex
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import pandas as pd

IMG_EXTS = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp")
EXTERNAL = ("messidor2", "aptos", "idrid", "ddr")
# Small tile encoder used by LG-Zoom for each global backbone.
LOCAL_ARCH = {
    "convnextv2_nano": "convnextv2_pico",
    "convnextv2_tiny": "convnextv2_nano",
    "fastvit_t12": "fastvit_t8",
    "fastvit_sa12": "fastvit_t8",
    "mobilenetv4_conv_medium": "mobilenetv4_conv_small",
    "mobilenetv4_hybrid_medium": "mobilenetv4_conv_small",
}
SUMMARY_COLUMNS = ["qwk", "any_dr_auc", "mild_vs_none_auc", "mild_vs_none_sens90", "referable_auc",
                   "referable_sens90", "referable_ece", "recall_g1"]


def sh(*args) -> None:
    """Run ``python -m <args>`` and stop on failure."""
    cmd = [sys.executable, "-m", *[str(a) for a in args]]
    print("$ " + " ".join(shlex.quote(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True)


# ----------------------------------------------------------------------------------------- inputs

def image_folders(root: str = "/kaggle/input", min_images: int = 50) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for dirpath, dirnames, files in os.walk(root):
        dirnames.sort()
        n = sum(f.lower().endswith(IMG_EXTS) for f in files)
        if n >= min_images:
            counts[dirpath] = n
    return counts


def _find(root: str, pattern: str) -> Optional[str]:
    hits = sorted(glob.glob(os.path.join(root, "**", pattern), recursive=True))
    return hits[0] if hits else None


def _best_folder(folders: Dict[str, int], keywords: Sequence[str], min_images: int,
                 prefer: Sequence[str] = ()) -> Optional[str]:
    cands = [(any(p in d.lower() for p in prefer), n, d) for d, n in folders.items()
             if n >= min_images and all(k in d.lower() for k in keywords)]
    return max(cands)[2] if cands else None


def guess_inputs(root: str = "/kaggle/input") -> Dict[str, Optional[str]]:
    """Best guesses for each dataset's label file and image folder. Check and override as needed."""
    folders = image_folders(root)
    return {
        "eyepacs_labels": _find(root, "trainLabels*.csv"),
        "eyepacs_images": _best_folder(folders, ["train"], 30000, prefer=("cropped",)),
        "messidor2_labels": _find(root, "messidor_data.csv"),
        "messidor2_images": _best_folder(folders, ["messidor"], 1000),
        "aptos_labels": _find(root, "aptos2019-blindness-detection/train.csv"),
        "aptos_images": _best_folder(folders, ["aptos", "train"], 3000),
    }


def describe_inputs(inputs: Dict[str, Optional[str]], root: str = "/kaggle/input") -> None:
    print("image folders with at least 50 images:")
    for d, n in sorted(image_folders(root).items()):
        print(f"  {n:>7}  {d}")
    print("\nselected inputs (override any that are wrong):")
    for key, value in inputs.items():
        status = "MISSING" if not value else ("ok" if os.path.exists(value) else "NOT FOUND")
        print(f"  {key:<18} {status:<9} {value}")


# ----------------------------------------------------------------------------------- preparation

def prepare_data(inputs: Dict[str, Optional[str]], data_dir: str, sizes: Sequence[int] = (256, 512, 768, 1024),
                 workers: Optional[int] = None, val_frac: float = 0.1, test_frac: float = 0.1) -> None:
    """Manifests -> patient-level split of EyePACS -> cached images at every size."""
    man = os.path.join(data_dir, "manifests")
    cache = os.path.join(data_dir, "cache")
    os.makedirs(man, exist_ok=True)
    workers = workers if workers is not None else max(1, os.cpu_count() or 1)
    todo = []
    for name in ("eyepacs",) + EXTERNAL:
        labels, images = inputs.get(f"{name}_labels"), inputs.get(f"{name}_images")
        if not labels or not images:
            if name == "eyepacs":
                raise ValueError("EyePACS labels and images are required for training")
            print(f"skipping {name}: no inputs")
            continue
        sh("drhr.manifest", name, "--labels", labels, "--images", images, "--out", f"{man}/{name}.csv")
        if name == "eyepacs":
            sh("drhr.split", "--manifest", f"{man}/eyepacs.csv", "--out", f"{man}/eyepacs_split.csv",
               "--val-frac", val_frac, "--test-frac", test_frac)
            todo.append(f"{man}/eyepacs_split.csv")
        else:
            todo.append(f"{man}/{name}.csv")
    for manifest in todo:
        sh("drhr.preprocess", "--manifest", manifest, "--cache-root", cache, "--sizes", *sizes, "--workers", workers)


def find_prepared(root: str = "/kaggle/input") -> Optional[str]:
    """Folder (containing manifests/ and cache/) produced by prepare_data, found under ``root``."""
    hits = sorted(glob.glob(os.path.join(root, "**", "manifests", "eyepacs_split_*.csv"), recursive=True))
    return str(Path(hits[0]).parent.parent) if hits else None


def localize_manifests(prepared_dir: str, out_dir: str) -> List[str]:
    """Copy the sized manifests to ``out_dir`` with paths pointing into ``prepared_dir/cache``."""
    from .relocate import relocate

    sized = sorted(glob.glob(os.path.join(prepared_dir, "manifests", "*_[0-9]*.csv")))
    sized = [m for m in sized if not m.endswith("_failed.csv")]
    if not sized:
        raise FileNotFoundError(f"no sized manifests in {prepared_dir}/manifests")
    first = str(pd.read_csv(sized[0], nrows=1)["path"].iloc[0])
    if "/cache/" not in first:
        raise ValueError(f"cannot find '/cache/' in {first}")
    old = first.split("/cache/")[0] + "/cache"
    new = os.path.join(prepared_dir, "cache")
    if os.path.abspath(old) == os.path.abspath(new):
        os.makedirs(out_dir, exist_ok=True)
        outs = []
        for m in sized:
            dst = os.path.join(out_dir, os.path.basename(m))
            if os.path.abspath(m) != os.path.abspath(dst):
                shutil.copy(m, dst)
            outs.append(dst)
        return outs
    return [relocate(m, old, new, out_dir) for m in sized]


def restore_runs(root: str, runs_dir: str) -> List[str]:
    """Copy run folders (those with last.pt) found under ``root`` into ``runs_dir`` if not already there."""
    restored = []
    os.makedirs(runs_dir, exist_ok=True)
    for last in sorted(glob.glob(os.path.join(root, "**", "runs", "*", "last.pt"), recursive=True)):
        src = Path(last).parent
        dst = Path(runs_dir) / src.name
        if os.path.abspath(src) == os.path.abspath(dst) or (dst / "last.pt").exists():
            continue
        shutil.copytree(src, dst, dirs_exist_ok=True)
        restored.append(src.name)
    print(f"restored {len(restored)} runs: {restored}" if restored else "no previous runs to restore")
    return restored


# ----------------------------------------------------------------------------------- experiments

@dataclass
class Experiment:
    name: str
    size: int
    args: str = ""
    train: str = "eyepacs_split"  # manifest stem; the sized file is <train>_<size>.csv


def lgzoom_args(arch: str, global_size: int = 512, tile: int = 224, tiles: int = 8, select: str = "saliency") -> str:
    local = LOCAL_ARCH.get(arch, arch)
    return (f"--model lgzoom --global-arch {arch} --local-arch {local} --global-size {global_size} "
            f"--tile-size {tile} --num-tiles {tiles} --select {select}")


def batch_args(size: int, model: str = "timm") -> str:
    """Effective batch 32 at every size, split into micro-batches that fit a 16 GB T4."""
    if model == "lgzoom":
        return "--batch-size 16 --accum-steps 2"
    if size <= 512:
        return "--batch-size 32"
    if size <= 768:
        return "--batch-size 16 --accum-steps 2 --grad-ckpt"
    return "--batch-size 8 --accum-steps 4 --grad-ckpt"


def stage_experiments(stage: str, arch: str = "fastvit_sa12", lr: str = "5e-4",
                      epochs: int = 40) -> List[Experiment]:
    """Experiment presets for each stage of docs/research_plan.md."""
    if stage == "stage0":  # backbone and learning-rate choice at 256 px (cheap)
        grid = [("fastvit_sa12", "5e-4"), ("fastvit_sa12", "1e-3"), ("mobilenetv4_conv_medium", "5e-4"),
                ("mobilenetv4_conv_medium", "1e-3"), ("convnextv2_nano", "5e-4"), ("convnextv2_nano", "1e-3")]
        return [Experiment(f"s0_{a}_lr{lr_}_256", 256, f"--arch {a} --lr {lr_} --epochs 30 {batch_args(256)}")
                for a, lr_ in grid]
    base = f"--arch {arch} --lr {lr} --epochs {epochs}"
    tag = arch.replace("_", "")
    if stage == "stage1":  # resolution study
        return [Experiment(f"s1_{tag}_{s}", s, f"{base} {batch_args(s)}") for s in (256, 512, 768, 1024)]
    if stage == "stage2":  # LG-Zoom against the single-branch models at 1024 px
        zoom = f"--lr {lr} --epochs {epochs} {batch_args(1024, 'lgzoom')}"
        return [Experiment(f"s2_lgzoom_{tag}_1024", 1024, f"{lgzoom_args(arch)} {zoom}"),
                Experiment(f"s2_lgzoom_random_{tag}_1024", 1024, f"{lgzoom_args(arch, select='random')} {zoom}")]
    if stage == "stage2_ablation":
        zoom = f"--lr {lr} --epochs {epochs} {batch_args(1024, 'lgzoom')}"
        return [Experiment(f"s2_lgzoom_k4_{tag}_1024", 1024, f"{lgzoom_args(arch, tiles=4)} {zoom}"),
                Experiment(f"s2_lgzoom_k16_{tag}_1024", 1024, f"{lgzoom_args(arch, tiles=16)} {zoom}"),
                Experiment(f"s2_lgzoom_noaux_{tag}_1024", 1024,
                           f"{lgzoom_args(arch)} {zoom} --aux-weight 0 --sal-weight 0")]
    raise ValueError(f"unknown stage {stage}")


def _gpu_ids() -> List[Optional[int]]:
    try:
        import torch
        n = torch.cuda.device_count()
    except ImportError:
        n = 0
    return list(range(n)) if n else [None]


def _last_epoch_line(log: Path) -> str:
    if not log.exists():
        return "(not started)"
    keep = ("epoch ", "finished", "stopping", "Traceback")
    lines = [ln for ln in log.read_text(errors="replace").splitlines() if ln.startswith(keep)]
    return lines[-1][:160] if lines else "(starting)"


def run_experiments(experiments: Sequence[Experiment], manifests_dir: str, runs_dir: str,
                    gpus: Optional[Sequence[Optional[int]]] = None, extra_args: str = "",
                    time_limit_hours: float = 10.5, poll_seconds: int = 300) -> Dict[str, int]:
    """Run experiments in parallel, one queue per GPU, and block until all finish.

    Each training resumes automatically from runs_dir/<name>/last.pt. Logs go to runs_dir/<name>.log.
    """
    gpus = list(gpus) if gpus is not None else _gpu_ids()
    os.makedirs(runs_dir, exist_ok=True)
    workers = max(1, (os.cpu_count() or 2) // len(gpus))
    queues: List[List[Experiment]] = [[] for _ in gpus]
    for i, exp in enumerate(experiments):
        queues[i % len(gpus)].append(exp)
    codes: Dict[str, int] = {}
    session_start = time.time()

    def worker(gpu: Optional[int], queue: List[Experiment]) -> None:
        for exp in queue:
            manifest = os.path.join(manifests_dir, f"{exp.train}_{exp.size}.csv")
            remaining = time_limit_hours - (time.time() - session_start) / 3600 if time_limit_hours else 0
            if time_limit_hours and remaining < 0.25:
                codes[exp.name] = -1
                continue
            cmd = [sys.executable, "-m", "drhr.train", "--manifest", manifest, "--img-size", str(exp.size),
                   "--out-dir", os.path.join(runs_dir, exp.name), "--num-workers", str(workers),
                   "--time-limit-hours", f"{max(remaining, 0):.2f}" if time_limit_hours else "0",
                   *shlex.split(exp.args), *shlex.split(extra_args)]
            env = dict(os.environ)
            if gpu is not None:
                env["CUDA_VISIBLE_DEVICES"] = str(gpu)
            with open(os.path.join(runs_dir, f"{exp.name}.log"), "a") as log:
                log.write("$ " + " ".join(shlex.quote(c) for c in cmd) + "\n")
                log.flush()
                codes[exp.name] = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, env=env).returncode

    threads = [threading.Thread(target=worker, args=(g, q), daemon=True)
               for g, q in zip(gpus, queues, strict=True) if q]
    print(f"running {len(experiments)} experiments on {len(threads)} device(s): {[e.name for e in experiments]}")
    for t in threads:
        t.start()
    while any(t.is_alive() for t in threads):
        for t in threads:
            t.join(timeout=poll_seconds / max(1, len(threads)))
        elapsed = (time.time() - session_start) / 60
        print(f"--- {elapsed:.0f} min", flush=True)
        for exp in experiments:
            print(f"  {exp.name}: {_last_epoch_line(Path(runs_dir) / f'{exp.name}.log')}", flush=True)
    for name, code in codes.items():
        status = "ok" if code == 0 else ("skipped (time limit)" if code == -1 else f"FAILED (exit {code}), see log")
        print(f"{name}: {status}")
    return codes


# ------------------------------------------------------------------------------------ evaluation

def evaluate_runs(runs_dir: str, manifests_dir: str, train: str = "eyepacs_split",
                  externals: Sequence[str] = EXTERNAL, n_boot: int = 1000, force: bool = False,
                  extra_args: Sequence[str] = ()) -> List[str]:
    """Evaluate every run with a best.pt on the internal test split and each available external set."""
    done = []
    for best in sorted(glob.glob(os.path.join(runs_dir, "*", "best.pt"))):
        run = Path(best).parent
        summary = run / "eval" / "summary.csv"
        if not force and summary.exists() and summary.stat().st_mtime > Path(best).stat().st_mtime:
            continue
        size = int(json.loads((run / "config.json").read_text())["img_size"])
        manifests = [os.path.join(manifests_dir, f"{train}_{size}.csv")]
        manifests += [m for m in (os.path.join(manifests_dir, f"{e}_{size}.csv") for e in externals)
                      if os.path.exists(m)]
        sh("drhr.evaluate", "--checkpoint", best, "--manifests", *manifests, "--splits", "test",
           "--out-dir", run / "eval", "--n-boot", n_boot, *extra_args)
        done.append(run.name)
    return done


def summarize(runs_dir: str, out_csv: Optional[str] = None) -> pd.DataFrame:
    """One row per (run, test set) with point estimates; CIs stay in each metrics_*.json."""
    rows = []
    for metrics_file in sorted(glob.glob(os.path.join(runs_dir, "*", "eval", "metrics_*.json"))):
        run = Path(metrics_file).parent.parent
        data = json.loads(Path(metrics_file).read_text())
        config = json.loads((run / "config.json").read_text()) if (run / "config.json").exists() else {}
        history = run / "history.csv"
        epochs = len(pd.read_csv(history)) if history.exists() else None
        row = {"run": run.name, "test_set": Path(metrics_file).stem.replace("metrics_", ""),
               "n": data.get("n_images"), "epochs": epochs,
               "params_m": round(config.get("params", 0) / 1e6, 2) if config.get("params") else None,
               "gmacs": round(config["gmacs"], 1) if config.get("gmacs") else None}
        for key in SUMMARY_COLUMNS:
            row[key] = data["metrics"].get(key, {}).get("value")
        rows.append(row)
    table = pd.DataFrame(rows)
    if out_csv and not table.empty:
        table.to_csv(out_csv, index=False)
    return table
