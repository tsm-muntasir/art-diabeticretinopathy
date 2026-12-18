"""Image loading, augmentation, normalisation statistics and class-balanced sampling."""

from __future__ import annotations

import random
from typing import List, Sequence, Tuple

import cv2
import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset, WeightedRandomSampler

cv2.setNumThreads(0)


def load_rgb(path: str, size: int) -> np.ndarray:
    bgr = cv2.imread(path, cv2.IMREAD_COLOR)
    if bgr is None:
        raise FileNotFoundError(f"cannot read image: {path}")
    if bgr.shape[0] != size or bgr.shape[1] != size:
        interp = cv2.INTER_AREA if max(bgr.shape[:2]) > size else cv2.INTER_LINEAR
        bgr = cv2.resize(bgr, (size, size), interpolation=interp)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def augment(img: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Random rotation/scale/shift, horizontal flip and mild colour jitter inside the field of view.

    No blur or noise: microaneurysms are only a few pixels wide.
    """
    h, w = img.shape[:2]
    angle = float(rng.uniform(0.0, 360.0))
    scale = float(rng.uniform(0.92, 1.08))
    matrix = cv2.getRotationMatrix2D((w / 2.0, h / 2.0), angle, scale)
    matrix[:, 2] += rng.uniform(-0.04, 0.04, size=2) * np.array([w, h], dtype=np.float64)
    img = cv2.warpAffine(img, matrix, (w, h), flags=cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    if rng.random() < 0.5:
        img = img[:, ::-1]
    fov = img.max(axis=2) > 8
    f = img.astype(np.float32)
    f *= np.float32(rng.uniform(0.8, 1.2))
    mean = np.float32(f[fov].mean()) if fov.any() else np.float32(f.mean())
    f = (f - mean) * np.float32(rng.uniform(0.8, 1.2)) + mean
    gray = f.mean(axis=2, keepdims=True)
    f = (f - gray) * np.float32(rng.uniform(0.8, 1.2)) + gray
    np.clip(f, 0.0, 255.0, out=f)
    f = np.float32(255.0) * np.power(f / np.float32(255.0), np.float32(rng.uniform(0.85, 1.15)))
    f[~fov] = 0.0
    return f.astype(np.float32, copy=False)


class FundusDataset(Dataset):
    """Returns (normalised CHW float tensor, grade, row index)."""

    def __init__(self, df: pd.DataFrame, img_size: int, mean: Sequence[float], std: Sequence[float],
                 train: bool = False, seed: int = 0):
        self.paths: List[str] = df["path"].astype(str).tolist()
        self.grades = df["grade"].to_numpy(dtype=np.int64)
        self.img_size = int(img_size)
        self.train = train
        self.mean = torch.tensor(list(mean), dtype=torch.float32).view(3, 1, 1)
        self.std = torch.tensor(list(std), dtype=torch.float32).view(3, 1, 1)
        self.rng = np.random.default_rng(seed)  # replaced per worker in worker_init_fn

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, i: int):
        img = load_rgb(self.paths[i], self.img_size)
        f = augment(img, self.rng) if self.train else img.astype(np.float32)
        x = torch.from_numpy(np.ascontiguousarray(f.transpose(2, 0, 1))).float().div_(255.0)
        x = (x - self.mean) / self.std
        return x, int(self.grades[i]), i


def worker_init_fn(worker_id: int) -> None:
    info = torch.utils.data.get_worker_info()
    seed = int(info.seed % (2 ** 32)) if info is not None else worker_id
    np.random.seed(seed)
    random.seed(seed)
    if info is not None and hasattr(info.dataset, "rng"):
        info.dataset.rng = np.random.default_rng(seed)


def compute_norm_stats(paths: Sequence[str], size: int, n: int = 256, seed: int = 0) -> Tuple[List[float], List[float]]:
    """Per-channel mean/std over a random sample of training images (values in [0, 1])."""
    rng = np.random.default_rng(seed)
    pick = rng.choice(len(paths), size=min(n, len(paths)), replace=False)
    size = min(int(size), 512)
    total = np.zeros(3)
    total_sq = np.zeros(3)
    count = 0
    for i in pick:
        img = load_rgb(paths[int(i)], size).astype(np.float64) / 255.0
        total += img.sum(axis=(0, 1))
        total_sq += (img ** 2).sum(axis=(0, 1))
        count += img.shape[0] * img.shape[1]
    mean = total / count
    std = np.sqrt(np.maximum(total_sq / count - mean ** 2, 1e-8))
    return mean.tolist(), std.tolist()


def make_balanced_sampler(grades: Sequence[int], power: float = 0.5, seed: int = 0) -> WeightedRandomSampler:
    """Sample with class weights (max_count / count) ** power. power=0 is natural, 1 is fully balanced."""
    grades = np.asarray(grades, dtype=np.int64)
    counts = np.bincount(grades, minlength=5).astype(np.float64)
    class_w = np.where(counts > 0, (counts.max() / np.maximum(counts, 1.0)) ** power, 0.0)
    weights = torch.as_tensor(class_w[grades], dtype=torch.double)
    gen = torch.Generator()
    gen.manual_seed(int(seed))
    return WeightedRandomSampler(weights, num_samples=len(grades), replacement=True, generator=gen)
