"""Metrics for ordinal DR grading with patient-clustered bootstrap confidence intervals.

Binary tasks derived from the cumulative probabilities P(grade > k):
  any_dr        grade >= 1 vs 0           score P(grade > 0)
  referable     grade >= 2 vs 0-1         score P(grade > 1)
  severe_plus   grade >= 3 vs 0-2         score P(grade > 2)
  mild_vs_none  grade 1 vs 0 (only 0/1)   score P(grade > 0)
For each: AUC, sensitivity at 90% specificity (``sens90``) and, except mild_vs_none, ECE.
"""

from __future__ import annotations

import warnings
from typing import Dict, Iterator, List, Optional

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.metrics import cohen_kappa_score, confusion_matrix, roc_auc_score, roc_curve

PROB_COLS = ["p_gt0", "p_gt1", "p_gt2", "p_gt3"]
NAN = float("nan")

BINARY_TASKS = {
    "any_dr": (1, 0, False),        # (positive if grade >= value, probability column, restrict to grades 0-1)
    "referable": (2, 1, False),
    "severe_plus": (3, 2, False),
    "mild_vs_none": (1, 0, True),
}


def cumulative_probs(logits: np.ndarray) -> np.ndarray:
    """Sigmoid of the cumulative logits, forced to be non-increasing over thresholds."""
    p = expit(np.asarray(logits, dtype=np.float64))
    return np.minimum.accumulate(p, axis=1)


def decode_grades(cum_probs: np.ndarray, threshold: float = 0.5) -> np.ndarray:
    return (np.asarray(cum_probs) > threshold).sum(axis=1).astype(int)


def predictions_frame(df: pd.DataFrame, logits: np.ndarray) -> pd.DataFrame:
    probs = cumulative_probs(logits)
    out = df[["image_id", "dataset", "patient_id", "grade"]].copy().reset_index(drop=True)
    for k in range(probs.shape[1]):
        out[PROB_COLS[k]] = probs[:, k]
    out["pred"] = decode_grades(probs)
    return out


def sens_at_spec(y: np.ndarray, score: np.ndarray, spec: float = 0.90) -> float:
    fpr, tpr, _ = roc_curve(y, score)
    ok = fpr <= (1.0 - spec) + 1e-12
    return float(tpr[ok].max()) if ok.any() else 0.0


def ece_binary(y: np.ndarray, p: np.ndarray, n_bins: int = 15) -> float:
    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, n_bins - 1)
    total = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(total)


def metrics_from_arrays(y: np.ndarray, probs: np.ndarray, pred: np.ndarray) -> Dict[str, float]:
    y = np.asarray(y, dtype=int)
    pred = np.asarray(pred, dtype=int)
    m: Dict[str, float] = {"n": float(len(y))}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            m["qwk"] = float(cohen_kappa_score(y, pred, weights="quadratic", labels=list(range(5))))
        except (ValueError, ZeroDivisionError):
            m["qwk"] = NAN
    m["accuracy"] = float((y == pred).mean()) if len(y) else NAN
    for g in range(5):
        sel = y == g
        m[f"recall_g{g}"] = float((pred[sel] == g).mean()) if sel.any() else NAN
    for name, (cut, col, restrict) in BINARY_TASKS.items():
        keep = (y <= 1) if restrict else np.ones(len(y), dtype=bool)
        t = (y[keep] >= cut).astype(int)
        s = probs[keep, col]
        if t.size == 0 or t.min() == t.max():
            m[f"{name}_auc"] = NAN
            m[f"{name}_sens90"] = NAN
            if not restrict:
                m[f"{name}_ece"] = NAN
            continue
        m[f"{name}_auc"] = float(roc_auc_score(t, s))
        m[f"{name}_sens90"] = sens_at_spec(t, s, 0.90)
        if not restrict:
            m[f"{name}_ece"] = ece_binary(t, s)
    return m


def _arrays(pred_df: pd.DataFrame):
    cols = [c for c in PROB_COLS if c in pred_df.columns]
    return (pred_df["grade"].to_numpy(dtype=int), pred_df[cols].to_numpy(dtype=np.float64),
            pred_df["pred"].to_numpy(dtype=int))


def compute_metrics(pred_df: pd.DataFrame) -> Dict[str, float]:
    return metrics_from_arrays(*_arrays(pred_df))


def confusion(pred_df: pd.DataFrame) -> List[List[int]]:
    return confusion_matrix(pred_df["grade"], pred_df["pred"], labels=list(range(5))).tolist()


def iter_cluster_bootstrap(clusters, n_boot: int, seed: int = 0) -> Iterator[np.ndarray]:
    """Yield row indices of bootstrap samples that resample whole clusters (e.g. patients)."""
    codes, _ = pd.factorize(pd.Series(clusters).astype(str))
    order = np.argsort(codes, kind="stable")
    counts = np.bincount(codes)
    starts = np.cumsum(counts) - counts
    n_clusters = len(counts)
    rng = np.random.default_rng(seed)
    for _ in range(n_boot):
        pick = rng.integers(0, n_clusters, n_clusters)
        lens = counts[pick]
        offsets = np.repeat(starts[pick] - (np.cumsum(lens) - lens), lens) + np.arange(lens.sum())
        yield order[offsets]


def _ci(values: List[float], alpha: float):
    arr = np.asarray(values, dtype=np.float64)
    arr = arr[np.isfinite(arr)]
    if arr.size < 10:
        return NAN, NAN
    lo, hi = np.percentile(arr, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi)


def bootstrap_metrics(pred_df: pd.DataFrame, n_boot: int = 1000, cluster_col: Optional[str] = "patient_id",
                      seed: int = 0, alpha: float = 0.05) -> Dict[str, Dict[str, float]]:
    df = pred_df.reset_index(drop=True)
    y, probs, pred = _arrays(df)
    point = metrics_from_arrays(y, probs, pred)
    use_clusters = bool(cluster_col) and cluster_col in df.columns
    clusters = df[cluster_col] if use_clusters else np.arange(len(df))
    samples: Dict[str, List[float]] = {k: [] for k in point}
    if n_boot > 0:
        for rows in iter_cluster_bootstrap(clusters, n_boot, seed):
            for k, v in metrics_from_arrays(y[rows], probs[rows], pred[rows]).items():
                samples[k].append(v)
    out: Dict[str, Dict[str, float]] = {}
    for k, v in point.items():
        lo, hi = _ci(samples[k], alpha) if n_boot > 0 else (NAN, NAN)
        out[k] = {"value": v, "ci_low": lo, "ci_high": hi}
    return out


def paired_bootstrap(a: pd.DataFrame, b: pd.DataFrame, n_boot: int = 2000, cluster_col: str = "patient_id",
                     seed: int = 0, alpha: float = 0.05) -> pd.DataFrame:
    """Compare two prediction files on the same images: A - B with a paired, clustered bootstrap."""
    m = a.merge(b, on=["dataset", "image_id"], suffixes=("_a", "_b"))
    if m.empty:
        raise ValueError("the two prediction files share no images")
    if (m["grade_a"] != m["grade_b"]).any():
        raise ValueError("grades differ between the two files for the same images")
    y = m["grade_a"].to_numpy(dtype=int)
    cols = [c for c in PROB_COLS if f"{c}_a" in m.columns and f"{c}_b" in m.columns]
    pa = m[[f"{c}_a" for c in cols]].to_numpy(dtype=np.float64)
    pb = m[[f"{c}_b" for c in cols]].to_numpy(dtype=np.float64)
    ga = m["pred_a"].to_numpy(dtype=int)
    gb = m["pred_b"].to_numpy(dtype=int)
    point_a = metrics_from_arrays(y, pa, ga)
    point_b = metrics_from_arrays(y, pb, gb)
    keys = [k for k in point_a if k != "n"]
    diffs: Dict[str, List[float]] = {k: [] for k in keys}
    clusters = m[f"{cluster_col}_a"] if f"{cluster_col}_a" in m.columns else np.arange(len(m))
    for rows in iter_cluster_bootstrap(clusters, n_boot, seed):
        ma = metrics_from_arrays(y[rows], pa[rows], ga[rows])
        mb = metrics_from_arrays(y[rows], pb[rows], gb[rows])
        for k in keys:
            diffs[k].append(ma[k] - mb[k])
    records = []
    for k in keys:
        arr = np.asarray(diffs[k], dtype=np.float64)
        arr = arr[np.isfinite(arr)]
        lo, hi = _ci(list(arr), alpha)
        p = float(min(1.0, 2 * min((arr <= 0).mean(), (arr >= 0).mean()))) if arr.size else NAN
        records.append({"metric": k, "a": point_a[k], "b": point_b[k], "diff_a_minus_b": point_a[k] - point_b[k],
                        "ci_low": lo, "ci_high": hi, "p_boot": p})
    out = pd.DataFrame(records)
    out.attrs["n_images"] = len(m)
    return out
