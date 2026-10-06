"""Box plots of runtime and Q score per method (Fig. 4) from the MD result file.

Usage (from the repository root):
    python experiments/molecular_dynamics/plot_md.py --results results/molecular_dynamics/md_results.csv \\
        --dataset-prefix fs-peptide --out figures/molecular_dynamics/fs-peptide
"""

import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

ORDER = ["COMET", "GeoStaS", "ResiCon", "Comodo"]
PALETTE = {"COMET": "firebrick", "GeoStaS": "tan", "ResiCon": "seagreen", "Comodo": "cornflowerblue"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results", default="results/molecular_dynamics/md_results.csv")
    ap.add_argument("--dataset-prefix", default="", help="only use data sets whose name starts with this")
    ap.add_argument("--out", default="figures/molecular_dynamics/md", help="output path prefix")
    args = ap.parse_args()

    df = pd.read_csv(args.results)
    df = df[df["dataset"].str.startswith(args.dataset_prefix)]
    order = [m for m in ORDER if m in set(df["name"])]
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    for metric, label in [("runtime", "Runtime [s]"), ("Q", "Q")]:
        fig, ax = plt.subplots(figsize=(5, 5))
        sns.boxplot(data=df, x="name", y=metric, order=order, hue="name", palette=PALETTE, legend=False, ax=ax)
        ax.set_xlabel("")
        ax.set_ylabel(label)
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.3)
        path = f"{args.out}_{metric}.png"
        fig.savefig(path, dpi=300, bbox_inches="tight")
        plt.close(fig)
        print("wrote", path)
    print(df.groupby("name")[["runtime", "Q", "n_noise"]].agg(["mean", "std"]).round(3))


if __name__ == "__main__":
    main()
