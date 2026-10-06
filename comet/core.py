"""The COMET estimator."""

import time

import numpy as np

from .clustering import assign_noise_points, ship_clustering
from .matrices import motion_dissimilarity


class COMET:
    """COMET: Coordinated Motion of Entities over Time.

    Groups objects whose pairwise distances change in a similar, stable way
    over time, regardless of how close the objects are to each other.

    Parameters
    ----------
    dissimilarity : {"delta+1std", "delta", "stddv"}
        Motion-dissimilarity matrix to cluster (see ``comet.matrices``).
    partitioning : str
        SHiP partitioning method that selects the flat clustering from the
        hierarchy. ``"ThresholdElbow"`` was used for the animal-movement and
        synthetic experiments.
    hierarchy : int
        Power z of the SHiP (k, z)-hierarchy.
    min_points : int
        Neighbourhood size for the core distances (mutual reachability).
    min_cluster_size : int
        Smallest allowed cluster size; smaller groups become noise first.
    k : int or None
        Number of clusters, only used with ``partitioning="K"``.
    assign_noise : bool
        If True, noise points (label -1) are assigned to the cluster of their
        nearest non-noise neighbour, so every object gets a cluster.

    Attributes
    ----------
    labels_ : int array of shape (n,)
    dissimilarity_matrix_ : array of shape (n, n)
    runtime_ : float, seconds for the whole fit (matrices + clustering)
    """

    def __init__(
        self,
        dissimilarity="delta+1std",
        partitioning="ThresholdElbow",
        hierarchy=2,
        min_points=2,
        min_cluster_size=2,
        k=None,
        assign_noise=True,
        tiebreaker_method="euclidean_distance",
    ):
        self.dissimilarity = dissimilarity
        self.partitioning = partitioning
        self.hierarchy = hierarchy
        self.min_points = min_points
        self.min_cluster_size = min_cluster_size
        self.k = k
        self.assign_noise = assign_noise
        self.tiebreaker_method = tiebreaker_method

    def fit(self, X, y=None):
        """Cluster the objects of a trajectory tensor X of shape (T, n, d)."""
        start = time.perf_counter()
        A = motion_dissimilarity(X, variant=self.dissimilarity)
        labels = ship_clustering(
            A,
            partitioning=self.partitioning,
            hierarchy=self.hierarchy,
            min_points=self.min_points,
            min_cluster_size=self.min_cluster_size,
            k=self.k,
            tiebreaker_method=self.tiebreaker_method,
        )
        if self.assign_noise and np.any(labels == -1):
            assign_noise_points(A, labels, noise_label=-1)
        self.runtime_ = time.perf_counter() - start
        self.dissimilarity_matrix_ = A
        self.labels_ = labels
        return self

    def fit_predict(self, X, y=None):
        """Fit and return the cluster label of every object."""
        return self.fit(X).labels_
