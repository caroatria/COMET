"""Plot Fig. 5: NMI of the dissimilarity variants over the trajectory length.

Usage (from the repository root):
    python experiments/ablation/plot_ablation.py
"""

import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

NAMES = {"delta+1std": "Delta+std", "delta": "Delta", "stddv": "Stand. dev"}
COLORS = {"Delta+std": "firebrick", "Delta": "darkorange", "Stand. dev": "cornflowerblue"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default="results/ablation/ablation.csv")
    ap.add_argument("--out", default="figures/ablation/matrix_comparison_NMI.png")
    ap.add_argument("--x", default="Timepoints", choices=["Timepoints", "Objects"])
    ap.add_argument("--feature", default="NMI", choices=["NMI", "ARI", "Runtime"])
    args = ap.parse_args()

    df = pd.read_csv(args.results).drop_duplicates(["Dataset", "Matrix"])
    df["Matrix"] = df["Matrix"].replace(NAMES)
    font_size = 30
    fig, ax = plt.subplots(figsize=(10, 6))
    for matrix in df["Matrix"].unique():
        g = df[df["Matrix"] == matrix].groupby(args.x)[args.feature].mean().sort_index()
        ax.plot(g.index, g.values, label=matrix, color=COLORS.get(matrix, "gray"), linewidth=4, alpha=0.8)
    ax.set_ylim(*((-0.1, 4) if args.feature == "Runtime" else (0, 1.1)))
    ax.set_title("Matrix calculation", fontsize=font_size + 5)
    ax.set_xlabel("Trajectory length" if args.x == "Timepoints" else "Number of objects", fontsize=font_size + 1)
    ax.set_ylabel("Runtime (s)" if args.feature == "Runtime" else args.feature, fontsize=font_size + 1)
    ax.tick_params(axis="both", labelsize=font_size - 3, length=8, width=2)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=font_size - 5, loc="upper right" if args.feature == "Runtime" else "lower right")
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    fig.savefig(args.out, dpi=300, bbox_inches="tight")
    print("wrote", args.out)


if __name__ == "__main__":
    main()
