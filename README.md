# COMET: Proximity-Agnostic Discovery of Dynamically Coordinated Groups

COMET (**Co**ordinated **M**otion of **E**ntities over **T**ime) clusters objects that
*move together* rather than objects that are *close together*. It looks at how the
pairwise distances between objects change over time, so a cluster can contain objects
that are far apart, for example distant parts of a protein that move as one rigid domain,
or animals that move in a coordinated way without staying close to each other.

This repository contains the COMET implementation, the competitor implementations, the
scripts for all experiments in the paper, and the result files behind the figures.

---

## Method in short

Input: positions `X` of `n` objects in `d` dimensions over `T` time steps, i.e. a tensor of
shape `(T, n, d)`.

1. **Distance matrices**: for every time step, `D(t)[i, j] = ||x_i(t) - x_j(t)||`.
2. **Change of distances**: `ΔD(t) = |D(t+1) - D(t)|` for `t = 1 … T-1`.
3. **Motion dissimilarity**: `A = mean_t ΔD(t) + std_t ΔD(t)`.
   Small values mean two objects keep their distance stable. Other variants are available
   for the ablation (see [Dissimilarity variants](#dissimilarity-variants)).
4. **Density-connectivity hierarchy**: SHiP builds a DC-tree from `A`. It uses mutual
   reachability distances with core distance `min_points`, takes the minimax-path
   distances on their minimum spanning tree (an ultrametric), and computes the
   k-center hierarchy on that ultrametric.
5. **Automatic model selection**: a flat clustering is selected from the hierarchy with an
   elbow criterion (`ThresholdElbow` by default). Points that end up as noise are assigned
   to the cluster of their nearest non-noise neighbour in `A`.

Runtime is `O(d · n² · T)`, linear in the number of time steps. No trajectory alignment,
spatial threshold or number of clusters is needed.

---

## Installation

COMET is a small Python package (`comet/`). It needs Python ≥ 3.9 and a version of the
[SHiP framework](https://pypi.org/project/SHiP-framework/) that accepts a precomputed
distance matrix. That version is bundled as C++ source in `vendor/SHiP_dmat`.

```bash
# 1) environment (conda recommended; includes R/bio3d for the MD competitors)
conda env create -f environment.yml
conda activate comet
#    or, without conda:  pip install -r requirements.txt && pip install -e .

# 2) SHiP with distance-matrix support (C++20 compiler + CMake; the C++ dependencies are fetched by conan)
pip install ./vendor/SHiP_dmat

# 3) check
python -m pytest tests
python examples/quickstart.py
```

`vendor/SHiP_dmat/install.sh` is an alternative build script (conan + CMake).

---

## Quick start

```python
import numpy as np
from comet import COMET

X = np.load("examples/data/fs-peptide_trajectory-1_CA.npy")   # shape (T, n, d) = (10000, 21, 3)

model = COMET()                  # default: dissimilarity="delta+1std", partitioning="ThresholdElbow"
labels = model.fit_predict(X)    # one cluster label per object
print(labels, model.runtime_)
```

Loading a CSV file:

```python
from comet import COMET, load_trajectory_csv

X, ids, y = load_trajectory_csv("examples/data/reynolds_100_1.csv")   # y = ground truth or None
labels = COMET().fit_predict(X)
```

Loading an MD trajectory (requires `mdtraj`; keeps the C-alpha atoms and centres every frame):

```python
from comet import COMET, load_md_trajectory

X = load_md_trajectory("trajectory-1.xtc", "fs-peptide.pdb", atom_name="CA")
labels = COMET(partitioning="Stability").fit_predict(X)
```

### Parameters of `COMET`

| parameter | default | meaning |
|---|---|---|
| `dissimilarity` | `"delta+1std"` | motion-dissimilarity matrix: `"delta+1std"`, `"delta"` or `"stddv"` |
| `partitioning` | `"ThresholdElbow"` | SHiP method that selects the flat clustering: `"ThresholdElbow"`, `"Elbow"`, `"Stability"`, … or `"K"` together with `k` |
| `hierarchy` | `2` | power `z` of the SHiP `(k, z)`-hierarchy |
| `min_points` | `2` | neighbourhood size for the core distances (mutual reachability) |
| `min_cluster_size` | `2` | smallest cluster size |
| `k` | `None` | number of clusters, only for `partitioning="K"` |
| `assign_noise` | `True` | assign noise points to the nearest cluster |

Attributes after fitting: `labels_`, `dissimilarity_matrix_` (the `n × n` matrix `A`) and
`runtime_` (seconds).

### Dissimilarity variants

| name | matrix `A` | used for |
|---|---|---|
| `delta+1std` | `mean_t ΔD(t) + std_t ΔD(t)` (population std) | all COMET results |
| `delta` | `mean_t ΔD(t)` | ablation |
| `stddv` | `std_t D(t)` (sample std) | ablation |

---

## Data format

COMET needs every object to be present at every time step.

**NumPy**: an array of shape `(T, n, d)`, where `X[t, i]` is the position of object `i` at
time step `t`.

**CSV** (long format, one row per object and time step), as read by
`comet.load_trajectory_csv`:

```text
frame,id,x,y,cid
0,0,1093.37,236.39,0
0,1,1072.88,169.60,0
...
```

| column | content |
|---|---|
| `frame` | integer time step |
| `id` | object identifier |
| `x`, `y` (, `z`, …) | coordinates; pass `coord_cols=[...]` for other names or more dimensions |
| `cid` | optional ground-truth group of the object, used for evaluation only |

Duplicate rows for the same `(frame, id)` are averaged. Column names can be changed with
the arguments `time_col`, `id_col`, `coord_cols` and `label_col`.

**MD trajectories**: any format that `mdtraj` reads (`.xtc`, `.dcd`, … plus a `.pdb`
topology), loaded with `comet.load_md_trajectory`.

---

## Reproducing the experiments

All commands are run from the repository root. Results are written to `results/`,
figures to `figures/`. The result files used for the paper are included, so the
plotting scripts can be run without rerunning the experiments.

### Animal movement (Section 4.1, Fig. 2, Table 3)

Data: the simulated collective-animal-movement benchmark of Cakmak et al. (2021)
(models of Calovi, Couzin and Reynolds), available at
<https://doi.org/10.5281/zenodo.5495226>. Put the CSV files (e.g. `calovi_1800_3.csv`)
into `data/animal_movement/`. The 90 data sets used in the paper are listed in
`results/animal_movement/dataset_selection.txt`.

```bash
python experiments/animal_movement/run_comet.py   --data-dir data/animal_movement
python experiments/animal_movement/run_kshape.py  --data-dir data/animal_movement
python experiments/animal_movement/st_competitors/run_st_competitors.py \
       --data-dir data/animal_movement \
       --selection results/animal_movement/dataset_selection.txt \
       --log results/animal_movement/st_competitors.log
python experiments/animal_movement/plot_results.py      # Fig. 2, Table 3, speed-ups
```

| file in `results/animal_movement/` | content |
|---|---|
| `comet.csv` | COMET (`delta` and `delta+1std`): runtime, ARI, NMI per data set |
| `kshape.csv` | KShape (tslearn) |
| `st_competitors.log` | ST_DBSCAN, ST_Agglomerative, ST_BIRCH, ST_HDBSCAN (one log line per run) |
| `dataset_selection.txt`, `dataset_overview.csv` | selected data sets with length and number of animals |

### Molecular dynamics (Section 4.2, Fig. 4)

Data:
* FS-peptide: 28 trajectories, <https://doi.org/10.6084/m9.figshare.1030363.v1>
* λ-repressor: trajectories of Lindorff-Larsen et al. (2011), available from D. E. Shaw Research on request
* HIV-1 protease: example trajectory of ResiCon (Dziubiński et al., 2016)
* TLL: not public (source anonymized for review)

```bash
# build the CoMoDo binary once (only needed for the Comodo competitor)
make -C experiments/molecular_dynamics/competitors/CoMoDo/src DomainClusterer

python experiments/molecular_dynamics/run_md.py \
       --trajectory data/md/fs-peptide/trajectory-1.xtc --topology data/md/fs-peptide/fs-peptide.pdb \
       --name fs-peptide_trajectory-1 --methods COMET ResiCon GeoStaS Comodo
python experiments/molecular_dynamics/plot_md.py --dataset-prefix fs-peptide --out figures/molecular_dynamics/fs-peptide
```

The Q score (`comet.q_score`) is computed on the C-alpha distance matrices of 400 evenly
sub-sampled frames, with `k = floor(sqrt(n))` clusters. GeoStaS and Comodo use the R
package `bio3d` via `rpy2`.

### Ablation on synthetic data (Section 4.3, Fig. 5)

```bash
python experiments/ablation/generate_synthetic.py --out data/synthetic   # re-creates the exact data sets (seeds in params.csv)
python experiments/ablation/run_ablation.py       --data-dir data/synthetic
python experiments/ablation/plot_ablation.py
```

---

## Repository structure

```text
comet/                      COMET implementation
  core.py                     COMET estimator (fit / fit_predict)
  matrices.py                 distance matrices and motion dissimilarities
  clustering.py               SHiP DC-tree clustering, noise assignment
  data.py                     CSV and MD-trajectory loaders
  metrics.py                  Q score for MD clusterings
examples/                   quickstart script and two small example data sets
experiments/
  animal_movement/            COMET, KShape and ST competitors on the animal benchmark, plots
  molecular_dynamics/         COMET, ResiCon, GeoStaS, Comodo on MD trajectories, plots
  ablation/                   synthetic data generator, ablation runs, plot
results/                    result files used for the figures and tables
figures/                    figures of the paper
tests/                      regression tests
vendor/SHiP_dmat/           SHiP framework with distance-matrix input (C++ source)
```

## Third-party code

* `vendor/SHiP_dmat`: SHiP framework, BSD-3-Clause (see its `LICENSE.txt`).
* `experiments/animal_movement/st_competitors`: adapted from the spatio-temporal clustering
  benchmark of Cakmak et al. (2021), GPL-3.0 (see `LICENSE` in that folder).
* `experiments/molecular_dynamics/competitors/CoMoDo`: CoMoDo (Wieninger & Ullmann, 2015),
  AGPL-3.0 (see the source headers).
* `experiments/molecular_dynamics/competitors/resicon.py`: our Python re-implementation of
  ResiCon (Dziubiński et al., 2016), whose code is not publicly available.
* `examples/data/reynolds_100_1.csv`: example file of the benchmark of Cakmak et al. (2021).
* `examples/data/fs-peptide_trajectory-1_CA.npy`: C-alpha coordinates extracted from the
  FS-peptide data set (McGibbon, figshare, 2014).
