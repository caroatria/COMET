"""Minimal COMET examples. Run from the repository root:

    python examples/quickstart.py
"""

import os
import sys

import numpy as np
from sklearn.metrics import normalized_mutual_info_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))  # not needed after `pip install -e .`
from comet import COMET, load_trajectory_csv  # noqa: E402

# ------------------------------------------------------------------
# 1) Any NumPy array of shape (T, n, d) works as input.
#    Three groups of 12 objects: each group moves as a rigid body (shared
#    random walk + rotation), so the members of a group are far apart but
#    keep their mutual distances. The groups overlap in space.
# ------------------------------------------------------------------
rng = np.random.default_rng(0)
T, n_groups, m = 500, 3, 12
X = np.zeros((T, n_groups * m, 2))
for g in range(n_groups):
    offsets = rng.uniform(-20, 20, size=(m, 2))                # spatially dispersed members
    path = np.cumsum(rng.normal(0, 1, size=(T, 2)), axis=0)    # shared random walk
    angle = np.linspace(0, (g + 1) * np.pi, T)                 # shared rotation
    rot = np.stack([np.stack([np.cos(angle), -np.sin(angle)], -1),
                    np.stack([np.sin(angle), np.cos(angle)], -1)], -2)  # (T, 2, 2)
    X[:, m * g:m * (g + 1)] = path[:, None] + np.einsum("tij,nj->tni", rot, offsets)
X += rng.normal(0, 0.05, size=X.shape)
y = np.repeat(np.arange(n_groups), m)

labels = COMET().fit_predict(X)
print("synthetic groups:", labels, f"NMI={normalized_mutual_info_score(y, labels):.3f}")

# ------------------------------------------------------------------
# 2) A CSV in long format (frame, id, x, y, cid), here one data set of the
#    animal-movement benchmark of Cakmak et al. (2021).
# ------------------------------------------------------------------
X, ids, y = load_trajectory_csv(os.path.join(HERE, "data", "reynolds_100_1.csv"))
model = COMET().fit(X)
print(f"animal movement: T={X.shape[0]}, n={X.shape[1]}, "
      f"{len(np.unique(model.labels_))} clusters, NMI={normalized_mutual_info_score(y, model.labels_):.3f}, "
      f"{model.runtime_:.3f}s")

# ------------------------------------------------------------------
# 3) Molecular dynamics: C-alpha coordinates of FS-peptide trajectory 1
#    (10,000 frames x 21 atoms x 3), extracted with comet.load_md_trajectory.
# ------------------------------------------------------------------
X = np.load(os.path.join(HERE, "data", "fs-peptide_trajectory-1_CA.npy"))
labels = COMET(partitioning="Stability").fit_predict(X)
print("FS-peptide C-alpha clusters:", labels)
