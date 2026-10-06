"""Run COMET and the MD-specific competitors on one MD trajectory (Section 4.2, Fig. 4).

Every method clusters the C-alpha atoms of the protein; the quality is measured
with the Q score (``comet.q_score``, lower is better) using k = floor(sqrt(n)) clusters,
where n is the number of C-alpha atoms. One row per method is appended to the
result file.

Competitors (optional, ``--methods``):
  * ResiCon  - Python re-implementation (competitors/resicon.py), needs mdtraj
  * GeoStaS  - R package bio3d via rpy2
  * Comodo   - bio3d elastic network + CoMoDo binary (build: make -C competitors/CoMoDo/src DomainClusterer)

Usage (from the repository root), e.g. for FS-peptide trajectory 1:
    python experiments/molecular_dynamics/run_md.py \\
        --trajectory data/md/fs-peptide/trajectory-1.xtc \\
        --topology data/md/fs-peptide/fs-peptide.pdb \\
        --name fs-peptide_trajectory-1 --methods COMET ResiCon GeoStaS Comodo
"""

import argparse
import math
import os
import sys
import time

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "competitors"))
from comet import COMET, distance_matrices, load_md_trajectory, q_score  # noqa: E402


def run_comet(X, args):
    model = COMET(dissimilarity=args.matrix, partitioning=args.partitioning)
    labels = model.fit_predict(X)
    return labels, model.runtime_


def run_resicon(X, args, k):
    from resicon import resicon
    start = time.time()
    labels = resicon(args.trajectory, args.topology, k, only_CA=True)
    return np.array(labels), time.time() - start


def run_geostas(X, args, k):
    import mdtraj as md
    from geostas import compute_geostas_clusters_multipdb
    multi_pdb = os.path.join(args.workdir, f"{args.name}_multimodel.pdb")
    if not os.path.exists(multi_pdb):
        md.load(args.trajectory, top=args.topology).save_pdb(multi_pdb)
    start = time.time()
    labels = compute_geostas_clusters_multipdb(filename=multi_pdb, only_CA=True, k=k)
    return np.array(labels), time.time() - start


def run_comodo(X, args, k):
    from comodo import full_comodo_clustering
    start = time.time()
    labels = full_comodo_clustering(args.topology, cov_file=os.path.join(args.workdir, f"{args.name}.cov"))
    return np.array(labels), time.time() - start


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trajectory", required=True, help="trajectory file (.xtc, .dcd, ...)")
    ap.add_argument("--topology", required=True, help="topology file (.pdb)")
    ap.add_argument("--name", required=True, help="data set name written to the result file")
    ap.add_argument("--methods", nargs="+", default=["COMET"],
                    choices=["COMET", "ResiCon", "GeoStaS", "Comodo"])
    ap.add_argument("--matrix", default="delta+1std", help="COMET dissimilarity variant")
    ap.add_argument("--partitioning", default="Stability", help="COMET/SHiP partitioning method")
    ap.add_argument("--out", default="results/molecular_dynamics/md_results.csv")
    ap.add_argument("--workdir", default="data/md/tmp", help="folder for intermediate files")
    args = ap.parse_args()
    os.makedirs(args.workdir, exist_ok=True)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    X = load_md_trajectory(args.trajectory, args.topology)
    n = X.shape[1]
    k = int(math.sqrt(n))
    D = distance_matrices(X)
    print(f"{args.name}: T={X.shape[0]}, n={n} C-alpha atoms, k={k}")

    rows = []
    for method in args.methods:
        if method == "COMET":
            labels, runtime = run_comet(X, args)
        else:
            labels, runtime = {"ResiCon": run_resicon, "GeoStaS": run_geostas,
                               "Comodo": run_comodo}[method](X, args, k)
        # As in the reported experiments: COMET is evaluated on clusters 0..k-1,
        # the competitors on clusters 0..(number of distinct labels - 1).
        q, _ = q_score(D, labels, k=k if method == "COMET" else len(np.unique(labels)))
        rows.append({"dataset": args.name, "name": method, "runtime": runtime, "Q": q,
                     "n_noise": int(np.sum(labels == -1)),
                     "clustering": " ".join(map(str, labels))})
        print(rows[-1]["name"], f"runtime={runtime:.2f}s", f"Q={q:.4f}")

    df = pd.DataFrame(rows)
    if os.path.exists(args.out):
        df = pd.concat([pd.read_csv(args.out), df], ignore_index=True)
    df.to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
