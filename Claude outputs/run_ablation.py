"""Ablation of the motion-dissimilarity matrix on synthetic data (Section 4.3, Fig. 5).

Runs COMET with each dissimilarity variant ("delta", "delta+1std", "stddv") on
every CSV file in the data folder (create it with ``generate_synthetic.py``).

Usage (from the repository root):
    python experiments/ablation/generate_synthetic.py --out data/synthetic
    python experiments/ablation/run_ablation.py --data-dir data/synthetic
"""

import argparse
import os
import sys

import pandas as pd
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from comet import COMET, load_trajectory_csv  # noqa: E402

COLUMNS = ["Dataset", "Objects", "Timepoints", "Algorithm", "Matrix", "Runtime", "ARI", "NMI"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default="data/synthetic")
    ap.add_argument("--out", default="results/ablation/ablation.csv")
    ap.add_argument("--matrices", nargs="+", default=["delta", "delta+1std", "stddv"])
    args = ap.parse_args()

    results, done = [], set()
    if os.path.exists(args.out):
        prev = pd.read_csv(args.out)
        results, done = prev.values.tolist(), set(prev["Dataset"])
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    files = sorted(f for f in os.listdir(args.data_dir) if f.endswith(".csv") and f != "params.csv")
    for filename in files:
        if filename in done:
            continue
        X, _, y = load_trajectory_csv(os.path.join(args.data_dir, filename))
        T, n, _ = X.shape
        for matrix in args.matrices:
            model = COMET(dissimilarity=matrix, partitioning="ThresholdElbow")
            labels = model.fit_predict(X)
            row = [filename, n, T, "COMET", matrix, round(model.runtime_, 4),
                   round(adjusted_rand_score(y, labels), 4),
                   round(normalized_mutual_info_score(y, labels), 4)]
            print(dict(zip(COLUMNS, row)))
            results.append(row)
        pd.DataFrame(results, columns=COLUMNS).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
