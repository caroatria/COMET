"""Loading trajectory data into COMET's input format.

COMET's input is a tensor ``X`` of shape ``(T, n, d)``: the d-dimensional
position of each of the n objects at each of the T time steps. Every object
has to be present at every time step.
"""

import numpy as np
import pandas as pd


def load_trajectory_csv(
    path_or_df,
    time_col="frame",
    id_col="id",
    coord_cols=None,
    label_col="cid",
):
    """Read a long-format CSV (one row per object and time step) into a tensor.

    Expected columns (names configurable):

    =========  ===================================================
    frame      time step (integer)
    id         object identifier
    x, y[, z]  coordinates (any number of dimensions)
    cid        optional ground-truth cluster of the object
    =========  ===================================================

    Duplicate rows for the same (frame, id) are averaged.

    Returns
    -------
    X : array of shape (T, n, d), objects sorted by id, time steps sorted by frame
    ids : array of shape (n,), the object ids in the order used in X
    labels : array of shape (n,) with the ground-truth label of each object
        (its first label in time), or None if ``label_col`` is missing.
    """
    df = path_or_df if isinstance(path_or_df, pd.DataFrame) else pd.read_csv(path_or_df)
    if coord_cols is None:
        coord_cols = [c for c in ("x", "y", "z") if c in df.columns]
    missing = [c for c in [time_col, id_col, *coord_cols] if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns {missing}; found {list(df.columns)}")

    pos = df.groupby([time_col, id_col], as_index=False)[coord_cols].mean()
    ids = np.sort(pos[id_col].unique())
    frames = np.sort(pos[time_col].unique())
    counts = pos.groupby(time_col)[id_col].nunique()
    if not (counts == len(ids)).all():
        bad = counts[counts != len(ids)]
        raise ValueError(
            f"COMET needs every object at every time step; {len(bad)} of "
            f"{len(frames)} time steps have missing objects (e.g. frame {bad.index[0]})."
        )
    pos = pos.sort_values([time_col, id_col])
    X = pos[coord_cols].to_numpy().reshape(len(frames), len(ids), len(coord_cols))

    labels = None
    if label_col is not None and label_col in df.columns:
        labels = df.groupby(id_col)[label_col].first().loc[ids].to_numpy()
    return X, ids, labels


def load_md_trajectory(trajectory_file, topology_file=None, atom_name="CA", frames=None):
    """Load a molecular-dynamics trajectory with mdtraj and keep one atom type.

    The coordinates are centred per frame (``mdtraj.Trajectory.center_coordinates``),
    as in the experiments. Requires ``mdtraj``.

    Returns
    -------
    X : float32 array of shape (T, n_atoms, 3), coordinates in nm
    """
    import mdtraj as md

    traj = md.load(trajectory_file, top=topology_file) if topology_file else md.load(trajectory_file)
    keep = [a.index for a in traj.topology.atoms if a.name == atom_name]
    traj = traj.atom_slice(keep).center_coordinates()
    X = traj.xyz
    return X[:frames] if frames else X
