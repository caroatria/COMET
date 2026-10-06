"""COMET: proximity-agnostic discovery of dynamically coordinated groups."""

from .clustering import assign_noise_points, ship_clustering
from .core import COMET
from .data import load_md_trajectory, load_trajectory_csv
from .matrices import DISSIMILARITIES, distance_matrices, motion_dissimilarity
from .metrics import q_score

__all__ = [
    "COMET",
    "DISSIMILARITIES",
    "assign_noise_points",
    "distance_matrices",
    "load_md_trajectory",
    "load_trajectory_csv",
    "motion_dissimilarity",
    "q_score",
    "ship_clustering",
]
