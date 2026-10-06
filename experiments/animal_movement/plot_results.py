"""Create Fig. 2 (NMI and runtime per movement model), Table 3 (runtimes) and
the speed-up summary from the result files in ``results/animal_movement``.

Usage (from the repository root):
    python experiments/animal_movement/plot_results.py
"""

import argparse
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

METHODS = ["COMET", "KShape", "ST_HDBSCAN", "ST_BIRCH", "ST_Agglomerative", "ST_DBSCAN"]
LINE_STYLES = {"COMET": "-", "KShape": "--", "ST_HDBSCAN": ":", "ST_BIRCH": "-.",
               "ST_Agglomerative": (0, (3, 1, 1, 1)), "ST_DBSCAN": (0, (5, 2))}
COLORS = {"COMET": "firebrick", "KShape": "darkorange", "ST_HDBSCAN": "seagreen",
          "ST_BIRCH": "cornflowerblue", "ST_Agglomerative": "burlywood", "ST_DBSCAN": "purple"}
RUNTIME_CAP = 200  # seconds; longer runs are shown at the cap


def read_st_log(path):
    """Parse the log written by st_competitors/run_st_competitors.py."""
    pattern = re.compile(r"dataset:\s*(?P<Dataset>[^,]+),\s*method:\s*(?P<Algorithm>[^,]+),\s*"
                         r"nmi:\s*(?P<NMI>-?\d+\.?\d*),\s*ari:\s*(?P<ARI>-?\d+\.?\d*),\s*"
                         r"runtime:\s*(?P<Runtime>-?\d+\.?\d*)")
    with open(path) as f:
        rows = [m.groupdict() for line in f if (m := pattern.search(line))]
    df = pd.DataFrame(rows)
    for c in ["Runtime", "ARI", "NMI"]:
        df[c] = df[c].astype(float)
    df["Algorithm"] = "ST_" + df["Algorithm"]
    df["Timepoints"] = df["Dataset"].str.extract(r"_(\d+)_")[0].astype(float)
    return df


def load_all(results_dir):
    comet = pd.read_csv(os.path.join(results_dir, "comet.csv"))
    comet = comet[comet["Matrix"] == "delta+1std"]
    kshape = pd.read_csv(os.path.join(results_dir, "kshape.csv"))
    kshape = kshape[kshape["Algorithm"] == "KShape"]
    for df in (comet, kshape):
        df["Runtime"] = df["Runtime"].clip(upper=RUNTIME_CAP)
    st = read_st_log(os.path.join(results_dir, "st_competitors.log"))
    big = pd.concat([comet, kshape, st], ignore_index=True)
    big["Time Points"] = big["Timepoints"]
    big["Model"] = big["Dataset"].str.extract(r"^([^_]+)")
    return big


def plot_per_model(big, out_dir, feature="NMI", with_legend=False, rolling_window=3):
    font_size, linewidth = 30, 4
    sort_by = "Time Points"
    df_long = big[big["Algorithm"].isin(METHODS)]
    x_values = sorted(df_long[sort_by].unique())
    for model in sorted(df_long["Model"].unique()):
        for feat in [feature, "Runtime"]:
            fig, ax = plt.subplots(figsize=(10, 6))
            grouped = (df_long.groupby(["Algorithm", "Model", sort_by])[feat]
                       .agg(["mean", "std"]).reset_index())
            for method in METHODS:
                sub = grouped[(grouped["Algorithm"] == method) & (grouped["Model"] == model)].sort_values(sort_by)
                if sub.empty:
                    continue
                smooth = sub["mean"].rolling(window=rolling_window, min_periods=1, center=True).mean()
                ax.plot(sub[sort_by], smooth, color=COLORS[method], label=method, alpha=0.8,
                        linewidth=linewidth + 2 if method == "COMET" else linewidth,
                        linestyle=LINE_STYLES[method])
            ax.set_ylim(*((-0.9, 50) if feat == "Runtime" else (-0.1, 1.1)))
            ax.set_title(f"{model.capitalize()} – {feat}", fontsize=font_size + 5)
            ax.set_xlabel("Number of " + sort_by, fontsize=font_size + 1)
            ax.set_ylabel("Runtime (s)" if feat == "Runtime" else feat, fontsize=font_size + 1)
            ax.tick_params(axis="both", labelsize=font_size - 3, length=8, width=2)
            ax.set_xticks(x_values[::2])
            ax.grid(True, alpha=0.3)
            if with_legend:
                ax.legend(fontsize=font_size - 8, loc="best", ncol=2)
            path = os.path.join(out_dir, f"Timepoints_{model}_{feat}.png")
            fig.savefig(path, dpi=300, bbox_inches="tight")
            plt.close(fig)
            print("wrote", path)


def runtime_table(big):
    """Mean and standard deviation of the runtime per trajectory length (Table 3)."""
    stats = big.groupby(["Timepoints", "Algorithm"])["Runtime"].agg(["mean", "std"]).reset_index()
    wide = stats.pivot(index="Timepoints", columns="Algorithm")
    wide.columns = [f"{algo}_{stat}" for stat, algo in wide.columns]
    return wide.reset_index()


def speedup_summary(big):
    avg = big.groupby("Algorithm")["Runtime"].mean().reset_index()
    comet_time = avg.loc[avg["Algorithm"] == "COMET", "Runtime"].values[0]
    avg["Speedup_vs_COMET"] = avg["Runtime"] / comet_time
    avg["Percent_Faster_vs"] = (avg["Runtime"] - comet_time) / avg["Runtime"] * 100
    return avg.sort_values("Speedup_vs_COMET", ascending=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--results-dir", default="results/animal_movement")
    ap.add_argument("--fig-dir", default="figures/animal_movement")
    ap.add_argument("--legend", action="store_true", help="draw a legend in every panel")
    args = ap.parse_args()

    os.makedirs(args.fig_dir, exist_ok=True)
    big = load_all(args.results_dir)
    plot_per_model(big, args.fig_dir, with_legend=args.legend)
    table = runtime_table(big)
    table.to_csv(os.path.join(args.results_dir, "runtime_table.csv"), index=False)
    print(table.round(3).to_string(index=False))
    print(speedup_summary(big).to_string(index=False))


if __name__ == "__main__":
    main()
