"""Motion-dissimilarity matrices used by COMET.

All functions take a trajectory tensor ``X`` of shape ``(T, n, d)``
(T time steps, n objects, d spatial dimensions) or the stack of pairwise
distance matrices ``D`` of shape ``(T, n, n)`` derived from it.
"""

import numpy as np

# Names of the dissimilarity variants. The keys are the identifiers used in the
# result files of the experiments; the values are human-readable descriptions.
DISSIMILARITIES = {
    "delta+1std": "mean_t |dD(t)| + std_t |dD(t)|   (default, used for all COMET results)",
    "delta": "mean_t |dD(t)|                   (ablation: change of distances only)",
    "stddv": "std_t D(t)                       (ablation: variability of distances only)",
}


def distance_matrices(X, metric="euclidean"):
    """Pairwise distance matrix for every time step.

    Parameters
    ----------
    X : array of shape (T, n, d)
    metric : only ``"euclidean"`` is supported.

    Returns
    -------
    D : array of shape (T, n, n) with ``D[t, i, j] = ||x_i(t) - x_j(t)||_2``.
    """
    if metric != "euclidean":
        raise ValueError("Only the euclidean metric is supported.")
    X = np.asarray(X)
    if X.ndim != 3:
        raise ValueError(f"X must have shape (T, n, d), got {X.shape}")
    return np.array([np.linalg.norm(x[:, None, :] - x[None, :, :], axis=-1) for x in X])


def delta_matrices(D):
    """Absolute change of pairwise distances between consecutive time steps.

    Returns an array of shape (T-1, n, n) with ``|D(t+1) - D(t)|``.
    """
    return np.absolute(np.diff(D, axis=0))


def temporal_mean(M):
    """Mean over the time axis (axis 0)."""
    return np.sum(M, axis=0) / len(M)


def temporal_std(M):
    """Population standard deviation over the time axis (axis 0)."""
    return np.std(M, axis=0)


def distance_std(D):
    """Sample standard deviation (ddof=1) of the pairwise distances over time."""
    T = D.shape[0]
    mean_d = np.mean(D, axis=0)
    mean_fluctuations = np.mean((D - mean_d) ** 2, axis=0)
    return np.sqrt((T / (T - 1)) * mean_fluctuations)


def motion_dissimilarity(X, variant="delta+1std", return_distances=False):
    """Compute the motion dissimilarity matrix A of shape (n, n).

    Parameters
    ----------
    X : array of shape (T, n, d)
        Positions of n objects over T time steps (T >= 2).
    variant : str
        ``"delta+1std"`` (default): mean of |dD(t)| plus its standard deviation over time.
        ``"delta"``: mean of |dD(t)| only.
        ``"stddv"``: standard deviation of the distances D(t) over time only.
    return_distances : bool
        If True, also return the (T, n, n) stack of distance matrices.
    """
    if variant not in DISSIMILARITIES:
        raise ValueError(f"Unknown variant '{variant}'. Choose one of {list(DISSIMILARITIES)}.")
    D = distance_matrices(X)
    if D.shape[0] < 2:
        raise ValueError("COMET needs at least two time steps.")

    if variant == "stddv":
        A = distance_std(D)
    else:
        dD = delta_matrices(D)
        A = temporal_mean(dD)
        if variant == "delta+1std":
            A = A + temporal_std(dD)

    return (A, D) if return_distances else A
