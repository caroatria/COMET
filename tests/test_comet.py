"""Regression tests: COMET must reproduce clusterings reported in the result files.

Run from the repository root with ``python -m pytest tests``.
"""

import os

import numpy as np
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

from comet import COMET, load_trajectory_csv, motion_dissimilarity

DATA = os.path.join(os.path.dirname(__file__), "..", "examples", "data")


def test_dissimilarity_shapes_and_symmetry():
    X = np.random.default_rng(0).normal(size=(50, 8, 3))
    for variant in ["delta", "delta+1std", "stddv"]:
        A = motion_dissimilarity(X, variant)
        assert A.shape == (8, 8)
        assert np.allclose(A, A.T)
        assert np.allclose(np.diag(A), 0)


def test_fs_peptide_trajectory_1():
    # Labels stored for FS-peptide trajectory 1 (delta+1std, Stability partitioning).
    expected = np.array([1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3, 2, 2, 5, 5, 4, 4, 4, 4])
    X = np.load(os.path.join(DATA, "fs-peptide_trajectory-1_CA.npy"))
    labels = COMET(partitioning="Stability").fit_predict(X)
    assert adjusted_rand_score(expected, labels) == 1.0


def test_animal_movement_example_runs():
    X, ids, y = load_trajectory_csv(os.path.join(DATA, "reynolds_100_1.csv"))
    labels = COMET().fit_predict(X)
    assert labels.shape == (X.shape[1],)
    assert (labels >= 0).all()  # noise points are reassigned
    assert normalized_mutual_info_score(y, labels) > 0.5
