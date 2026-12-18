"""Shared helpers: seeding, manifest I/O, JSON logging and checkpoint I/O."""

from __future__ import annotations

import json
import math
import os
import random
from pathlib import Path
from typing import Iterable, Optional

import numpy as np
import pandas as pd

NUM_GRADES = 5
MANIFEST_COLUMNS = ("image_id", "path", "grade", "patient_id", "dataset")


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
    except ImportError:
        return
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def read_manifest(
    path,
    splits: Optional[Iterable[str]] = None,
    require_split: bool = False,
) -> pd.DataFrame:
    """Read a manifest CSV and keep rows with a valid ICDR grade (0-4).

    If ``splits`` is given and the file has a ``split`` column, only those splits are kept.
    """
    df = pd.read_csv(path, dtype={"image_id": str, "patient_id": str})
    missing = [c for c in MANIFEST_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"{path}: missing columns {missing}")
    if splits:
        if "split" in df.columns:
            df = df[df["split"].isin(list(splits))]
        elif require_split:
            raise ValueError(f"{path} has no 'split' column. Run `python -m drhr.split` first.")
    grades = pd.to_numeric(df["grade"], errors="coerce")
    keep = grades.between(0, NUM_GRADES - 1)
    df = df[keep].copy()
    df["grade"] = grades[keep].astype(int)
    df["patient_id"] = df["patient_id"].fillna(df["image_id"])
    if df.empty:
        raise ValueError(f"{path}: no labelled rows left after filtering (splits={splits})")
    return df.reset_index(drop=True)


def to_jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): to_jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [to_jsonable(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return to_jsonable(obj.tolist())
    if isinstance(obj, (bool, np.bool_)):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, (float, np.floating)):
        value = float(obj)
        return None if (math.isnan(value) or math.isinf(value)) else value
    if isinstance(obj, Path):
        return str(obj)
    return obj


def write_json(obj, path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(to_jsonable(obj), f, indent=2)


def append_jsonl(obj, path) -> None:
    with open(path, "a") as f:
        f.write(json.dumps(to_jsonable(obj)) + "\n")


def torch_load(path):
    """Load a checkpoint written by this project (contains plain Python objects)."""
    import torch

    try:
        return torch.load(path, map_location="cpu", weights_only=False)
    except TypeError:  # torch versions without the weights_only argument
        return torch.load(path, map_location="cpu")


def atomic_torch_save(obj, path) -> None:
    """Save via a temporary file so a killed session never leaves a half-written checkpoint."""
    import torch

    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def default_workers() -> int:
    return max(0, min(4, os.cpu_count() or 1))
