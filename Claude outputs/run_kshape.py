"""Run the KShape competitor (tslearn) on the animal-movement benchmark.

KShape gets the ground-truth number of clusters and ``random_state=42``;
runs longer than 200 s are counted as timeouts (not written to the result file).

Usage (from the repository root):
    python experiments/animal_movement/run_kshape.py --data-dir data/animal_movement
"""

import argparse
import os
import signal
import time

import numpy as np
import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score
from tslearn.clustering import KShape

COLUMNS = ["Dataset", "Timepoints", "Animals", "Algorithm", "Runtime", "ARI", "NMI"]


class Timeout(Exception):
    pass


def _raise_timeout(signum, frame):
    raise Timeout()


def load_series(path):
    """Return (n_animals, T, 2) array and the ground-truth label of each animal."""
    df = pd.read_csv(path).groupby(["frame", "id"], as_index=False).mean()
    df = df.sort_values(["id", "frame"])
    series = np.stack([g[["x", "y"]].values for _, g in df.groupby("id", sort=True)], axis=0)
    labels = df.groupby("id")["cid"].first().to_numpy()
    return series, labels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--selection", default="results/animal_movement/dataset_selection.txt")
    ap.add_argument("--out", default="results/animal_movement/kshape.csv")
    ap.add_argument("--max-runtime", type=int, default=200)
    args = ap.parse_args()

    with open(args.selection) as f:
        files = [line.strip() for line in f if line.strip()]
    results, done = [], set()
    if os.path.exists(args.out):
        prev = pd.read_csv(args.out)
        results, done = prev.values.tolist(), set(prev["Dataset"])
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    signal.signal(signal.SIGALRM, _raise_timeout)

    for filename in files:
        if filename in done:
            continue
        data_ts, y = load_series(os.path.join(args.data_dir, filename))
        n, T, _ = data_ts.shape
        model = KShape(n_clusters=len(np.unique(y)), random_state=42)
        signal.alarm(args.max_runtime)
        try:
            start = time.perf_counter()
            model.fit(data_ts)
            runtime = time.perf_counter() - start
            signal.alarm(0)
        except Timeout:
            print(f"KShape timed out on {filename}")
            continue
        row = [filename, T, n, "KShape", round(runtime, 4),
               round(adjusted_rand_score(y, model.labels_), 4),
               round(normalized_mutual_info_score(y, model.labels_), 4)]
        print(dict(zip(COLUMNS, row)))
        results.append(row)
        pd.DataFrame(results, columns=COLUMNS).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
