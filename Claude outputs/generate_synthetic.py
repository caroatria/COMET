"""Generate the synthetic data sets of the ablation study (Fig. 5).

Each data set contains objects in three motion-based groups (40 % / 30 % / 30 %
of the objects). Initial positions are Gaussian around a uniformly random
centre per group. In every frame:

* group 0 drifts left  (velocity (-v, 0)) plus Gaussian noise,
* group 1 drifts right (velocity (+v, 0)) plus Gaussian noise,
* group 2 oscillates (sin(frame / oscillation_factor) * oscillation_magnitude) plus noise.

Output CSV columns: frame, id, x, y, cid (ground-truth group).

Usage
-----
Re-create the exact data sets used in the paper (seeds and parameters are in
``params.csv``)::

    python experiments/ablation/generate_synthetic.py --params experiments/ablation/params.csv --out data/synthetic

Generate a new parameter sweep with fresh random seeds::

    python experiments/ablation/generate_synthetic.py --out data/synthetic_new --sweep
"""

import argparse
import os
from itertools import product

import numpy as np
import pandas as pd


def simulate(seed, num_points, num_frames, randomness_level, vel_magnitude,
             oscillation_magnitude, oscillation_factor, overlap_factor):
    """Simulate one data set. Returns a DataFrame (frame, id, x, y, cid)."""
    np.random.seed(seed)
    clusters = [0, 1, 2]
    points_per_cluster = [int(num_points * r) for r in (0.4, 0.3, 0.3)]
    positions, labels = [], []
    for cid, n in zip(clusters, points_per_cluster):
        center = np.random.uniform(-10, 10, size=(2,))
        positions.append(center + np.random.randn(n, 2) * overlap_factor)
        labels += [cid] * n
    positions = np.vstack(positions)
    labels = np.array(labels)
    ids = np.arange(num_points)

    velocities = np.zeros_like(positions)
    velocities[labels == 0] = np.array([-vel_magnitude, 0])
    velocities[labels == 1] = np.array([vel_magnitude, 0])

    records = []
    for frame in range(num_frames):
        for cid in [0, 1]:
            idx = np.where(labels == cid)[0]
            noise = np.random.randn(len(idx), 2) * randomness_level
            positions[idx] += velocities[idx] + noise
        idx = np.where(labels == 2)[0]
        oscillation = np.sin(frame / oscillation_factor) * oscillation_magnitude
        noise = np.random.randn(len(idx), 2) * randomness_level
        positions[idx] += oscillation + noise
        for i in range(num_points):
            records.append([frame, ids[i], positions[i, 0], positions[i, 1], labels[i]])
    return pd.DataFrame(records, columns=["frame", "id", "x", "y", "cid"])


PARAM_COLUMNS = ["seed", "num_points", "num_frames", "randomness_level", "vel_magnitude",
                 "oscillation_magnitude", "oscillation_factor", "overlap_factor"]


def sweep_parameters():
    """Parameter grid of the ablation study, with a fresh random seed per data set."""
    rows = []
    grid = product([20, 30, 50, 100],            # number of objects
                   [1000, 1100, 1200, 1500, 2000, 3000],  # number of frames
                   [0.2, 0.8],                   # noise level
                   [0.8], [0.05], [10], [1.5])
    for i, (n, T, noise, v, om, of, ov) in enumerate(grid, start=1):
        rows.append(dict(filename=f"particle_sim_random_{i}.csv", seed=np.random.randint(0, 1_000_000),
                         num_points=n, num_frames=T, randomness_level=noise, vel_magnitude=v,
                         oscillation_magnitude=om, oscillation_factor=of, overlap_factor=ov))
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--params", default=os.path.join(os.path.dirname(__file__), "params.csv"),
                    help="CSV with one row per data set (filename + simulation parameters)")
    ap.add_argument("--sweep", action="store_true", help="ignore --params and draw new seeds")
    ap.add_argument("--out", default="data/synthetic", help="output folder")
    args = ap.parse_args()

    params = sweep_parameters() if args.sweep else pd.read_csv(args.params)
    os.makedirs(args.out, exist_ok=True)
    for _, p in params.iterrows():
        df = simulate(**{c: p[c] for c in PARAM_COLUMNS})
        out = os.path.join(args.out, os.path.basename(p["filename"]))
        df.to_csv(out, index=False)
        print("wrote", out)
    if args.sweep:
        params.to_csv(os.path.join(args.out, "params.csv"), index=False)


if __name__ == "__main__":
    main()
