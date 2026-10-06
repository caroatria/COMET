"""Q score for clusterings of molecular-dynamics trajectories (lower is better).

For every cluster C_k, the RMSD between two frames is computed on the
intra-cluster pairwise distance matrices:

    RMSD_k(t1, t2) = sqrt( sum_{i,j in C_k} (D_ij(t1) - D_ij(t2))^2 / |C_k| )

Q_k aggregates RMSD_k over all pairs of (sub-sampled) frames, and Q is the
unweighted mean of Q_k over the clusters 0, ..., k-1.
"""

from itertools import combinations

import numpy as np
from joblib import Parallel, delayed


def _cluster_q(cluster_dists, n_members, use_max):
    if n_members <= 1:
        return 0
    rmse_values = []
    for d1, d2 in combinations(cluster_dists, 2):
        rmse = np.sqrt(np.sum((d1 - d2) ** 2) / n_members)
        if rmse > 0:
            rmse_values.append(rmse)
    if not rmse_values:
        return 0
    return np.max(rmse_values) if use_max else np.mean(rmse_values)


def q_score(D, labels, k=None, num_frames=400, use_max=False, n_jobs=-1):
    """Q score of a clustering.

    Parameters
    ----------
    D : array of shape (T, n, n)
        Pairwise distance matrices over time (``comet.matrices.distance_matrices``).
    labels : int array of shape (n,)
    k : int
        Clusters ``0 .. k-1`` are evaluated. Defaults to the number of distinct labels.
    num_frames : int
        Frames are sub-sampled with step ``T // num_frames`` to keep the number
        of frame pairs manageable.
    use_max : bool
        Aggregate the per-cluster RMSDs with the maximum (True) or the mean
        (False, used for the reported experiments).

    Returns
    -------
    Q : float
    per_cluster : array with Q_k for each non-empty cluster
    """
    labels = np.asarray(labels)
    if not k:
        k = len(np.unique(labels))
    step = max(1, len(D) // num_frames)
    sel = D[::step]
    per_cluster = np.array(
        Parallel(n_jobs=n_jobs)(
            delayed(_cluster_q)(sel[:, idx, :][:, :, idx], len(idx), use_max)
            for i in range(k)
            if (idx := np.where(labels == i)[0]).size > 0
        )
    )
    return np.mean(per_cluster), per_cluster
