"""Density-connectivity hierarchy and flat clustering on a dissimilarity matrix.

COMET uses the SHiP framework (Similarity - Hierarchy - Partitioning) with a
DC-tree (mutual reachability + minimax paths) built directly from the
precomputed motion-dissimilarity matrix. Building the tree from a
precomputed matrix requires the version of SHiP that is bundled in
``vendor/SHiP_dmat`` (see the README for installation).
"""

import numpy as np
from sklearn.neighbors import NearestNeighbors


def _import_ship():
    try:
        from SHiP import SHiP
        from SHiP.ultrametric_tree import UltrametricTreeType
        from SHiP.partitioning import PartitioningMethod
    except ImportError as e:  # pragma: no cover
        raise ImportError(
            "COMET needs the SHiP framework with distance-matrix support. "
            "Install it from vendor/SHiP_dmat (see README.md)."
        ) from e
    return SHiP, UltrametricTreeType, PartitioningMethod


def ship_clustering(
    A,
    partitioning="ThresholdElbow",
    hierarchy=2,
    tree_type="DCTree",
    min_points=2,
    min_cluster_size=2,
    k=None,
    tiebreaker_method="euclidean_distance",
):
    """Cluster objects given a precomputed (n, n) dissimilarity matrix.

    Parameters
    ----------
    A : array of shape (n, n)
        Symmetric dissimilarity matrix.
    partitioning : str
        SHiP partitioning method used to pick a flat clustering from the
        hierarchy, e.g. ``"ThresholdElbow"`` (animal movement, ablation),
        ``"Elbow"``, ``"Stability"`` or ``"K"`` (fixed number of clusters, set ``k``).
    hierarchy : int
        Power z of the (k, z)-hierarchy; ``2`` corresponds to k-means-style costs
        on the ultrametric.
    tree_type : str
        Ultrametric tree; ``"DCTree"`` = density-connectivity (dc-) distance.
    min_points : int
        Neighbourhood size used for the core distances of the mutual
        reachability graph.
    min_cluster_size : int
        Smallest cluster size; smaller groups are treated as noise.
    k : int or None
        Number of clusters for ``partitioning="K"``.
    tiebreaker_method : str
        How SHiP breaks ties between equal merge costs.

    Returns
    -------
    labels : int array of shape (n,). Noise points are labelled ``-1``.
    """
    SHiP, UTreeType, PMethod = _import_ship()
    A = np.asarray(A)
    if isinstance(tree_type, str):
        tree_type = getattr(UTreeType, tree_type)
    if isinstance(partitioning, str):
        partitioning = getattr(PMethod, partitioning)

    config = {
        "k": k,
        "tiebreaker_method": tiebreaker_method,
        "automatically_increase_too_small_costs": True,
        "min_points": min_points,
        "min_cluster_size": min_cluster_size,
    }
    ship = SHiP(data=A, treeType=tree_type, config=config, is_distance_matrix=True)
    labels = ship.fit_predict(hierarchy, partitioning)
    return np.array(labels)


def assign_noise_points(A, labels, noise_label=-1):
    """Assign every noise point to the cluster of its nearest non-noise neighbour in A.

    ``labels`` is modified in place and also returned.
    """
    noise_idx = np.where(labels == noise_label)[0]
    clustered_idx = np.where(labels != noise_label)[0]
    if len(clustered_idx) > 0 and len(noise_idx) > 0:
        nn = NearestNeighbors(n_neighbors=1, metric="precomputed")
        nn.fit(A[np.ix_(clustered_idx, clustered_idx)])
        _, nearest = nn.kneighbors(A[np.ix_(noise_idx, clustered_idx)])
        labels[noise_idx] = labels[clustered_idx][nearest.flatten()]
    return labels
