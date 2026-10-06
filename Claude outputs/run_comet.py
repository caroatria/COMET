"""Run COMET on the animal-movement benchmark (Section 4.1, Fig. 2, Table 3).

The data sets are the simulated collective-movement data of Cakmak et al. (2021),
https://doi.org/10.5281/zenodo.5495226 (files such as ``calovi_1800_3.csv``).
The 90 data sets used in the paper are listed in
``results/animal_movement/dataset_selection.txt``.

Usage (from the repository root):
    python experiments/animal_movement/run_comet.py --data-dir data/animal_movement

Results are appended to ``results/animal_movement/comet.csv``; data sets that are
already in that file are skipped, so an interrupted run can be resumed.
"""

import argparse
import os
import signal
import sys

import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from comet import COMET, load_trajectory_csv  # noqa: E402

COLUMNS = ["Dataset", "Timepoints", "Animals", "Algorithm", "Matrix", "Runtime", "ARI", "NMI"]


class Timeout(Exception):
    pass


def _raise_timeout(signum, frame):
    raise Timeout()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True, help="folder with the benchmark CSV files")
    ap.add_argument("--selection", default="results/animal_movement/dataset_selection.txt")
    ap.add_argument("--out", default="results/animal_movement/comet.csv")
    ap.add_argument("--matrices", nargs="+", default=["delta", "delta+1std"],
                    help="dissimilarity variants to run (default: both used in the result file)")
    ap.add_argument("--partitioning", default="ThresholdElbow")
    ap.add_argument("--max-runtime", type=int, default=200, help="timeout in seconds per run")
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
        X, _, y = load_trajectory_csv(os.path.join(args.data_dir, filename))
        T, n, _ = X.shape
        for matrix in args.matrices:
            model = COMET(dissimilarity=matrix, partitioning=args.partitioning)
            signal.alarm(args.max_runtime)
            try:
                labels = model.fit_predict(X)
                signal.alarm(0)
                row = [filename, T, n, "COMET", matrix, round(model.runtime_, 4),
                       round(adjusted_rand_score(y, labels), 4),
                       round(normalized_mutual_info_score(y, labels), 4)]
            except Timeout:
                row = [filename, T, n, "COMET", matrix, args.max_runtime, float("nan"), float("nan")]
            print(dict(zip(COLUMNS, row)))
            results.append(row)
        pd.DataFrame(results, columns=COLUMNS).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
