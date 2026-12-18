"""Unit tests for the pieces that are easy to get subtly wrong. Run with `pytest -q`."""

import numpy as np
import pandas as pd
import pytest

from drhr.metrics import (cumulative_probs, decode_grades, iter_cluster_bootstrap, metrics_from_arrays,
                          paired_bootstrap, predictions_frame, sens_at_spec)
from drhr.split import patient_split


def test_cumulative_probs_are_monotone_and_decode():
    logits = np.array([[5.0, 6.0, -5.0, -6.0], [-5.0, -4.0, -3.0, -2.0], [5.0, 5.0, 5.0, 5.0]])
    p = cumulative_probs(logits)
    assert np.all(np.diff(p, axis=1) <= 1e-12)
    assert decode_grades(p).tolist() == [2, 0, 4]


def test_perfect_predictions_give_perfect_metrics():
    y = np.array([0, 0, 1, 1, 2, 2, 3, 4])
    probs = np.stack([(y > k).astype(float) * 0.98 + 0.01 for k in range(4)], axis=1)
    m = metrics_from_arrays(y, probs, decode_grades(probs))
    assert m["qwk"] == pytest.approx(1.0)
    for task in ("any_dr", "referable", "severe_plus", "mild_vs_none"):
        assert m[f"{task}_auc"] == pytest.approx(1.0)
        assert m[f"{task}_sens90"] == pytest.approx(1.0)


def test_sens_at_spec_simple_case():
    y = np.array([0] * 10 + [1] * 10)
    s = np.concatenate([np.linspace(0, 0.5, 10), np.linspace(0.45, 1.0, 10)])
    assert 0.8 <= sens_at_spec(y, s, 0.9) <= 1.0


def test_cluster_bootstrap_keeps_clusters_whole():
    clusters = np.array(["a", "a", "b", "c", "c", "c"])
    for rows in iter_cluster_bootstrap(clusters, 50, seed=1):
        picked = clusters[rows]
        for c in set(picked):
            assert (picked == c).sum() % (clusters == c).sum() == 0


def test_patient_split_has_no_overlap():
    df = pd.DataFrame({"patient_id": [str(i // 2) for i in range(200)],
                       "grade": np.random.default_rng(0).integers(0, 5, 200)})
    split = patient_split(df, 0.1, 0.1, seed=0)
    assert set(split.unique()) == {"train", "val", "test"}
    assert (df.assign(split=split).groupby("patient_id")["split"].nunique() == 1).all()


def test_paired_bootstrap_identical_models_have_zero_difference():
    df = pd.DataFrame({"image_id": [f"im{i}" for i in range(40)], "dataset": "x",
                       "patient_id": [f"p{i // 2}" for i in range(40)], "grade": [i % 5 for i in range(40)]})
    logits = np.random.default_rng(0).normal(size=(40, 4))
    pred = predictions_frame(df, logits)
    table = paired_bootstrap(pred, pred.copy(), n_boot=50)
    assert np.allclose(table["diff_a_minus_b"].fillna(0.0), 0.0)
