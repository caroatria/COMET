"""CoMoDo (Wieninger & Ullmann, JCTC 2015) with an elastic-network (GNM) covariance.

The covariance matrix is computed with the R package bio3d (via rpy2) and
clustered with the CoMoDo ``DomainClusterer`` binary, whose source code is in
``CoMoDo/src`` (AGPL-3.0). Build it once with ``make -C CoMoDo/src DomainClusterer``.
"""

import os
import re
import subprocess

import pandas as pd
import rpy2.robjects as ro
from rpy2.robjects.packages import importr

COMODO_BINARY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CoMoDo", "src", "DomainClusterer")


def parse_comodo_domains(text):
    domains = {}
    current_domain = None
    lines = text.split('\n')
    for line in lines:
        if line.startswith('Nodes in Domain'):
            current_domain = int(line.split(':')[0][-1])
        elif current_domain is not None and line.startswith('nodes'):
            nodes_range_str = re.findall(r'\d+-\d+|\d+', line)
            nodes_list = []
            for item in nodes_range_str:
                if '-' in item:
                    start, end = map(int, item.split('-'))
                    nodes_list.extend(range(start, end + 1))
                else:
                    nodes_list.append(int(item))
            domains[current_domain] = nodes_list
    return domains


def compute_gnm_modes(filename, output_file="new_cov.cov", write_file=False, install=False):
    if install == True:
        utils = importr('utils')
        utils.install_packages('bio3d', repos="https://cloud.r-project.org")

    bio3d = importr('bio3d')

    #cov = importr('cov')

    bio3d.read_pdb = bio3d.read_pdb
    gnm = bio3d.gnm
    #covnma = bio3d.cov

    base = importr('base')

    covnma = ro.r('cov.nma')

    pdbfile = bio3d.read_pdb(filename, multi=True)

    modes  = gnm(pdbfile, full=True)

    nma_object = covnma(modes)


    r_code = """
n <- nrow(covariance_matrix)

indices <- c()
cov_values <- c()

# Iterate over the upper triangular part of the covariance matrix
for (i in 1:n) {
  for (j in 1:n) {
    # extract iindex of the first atom, the index of the second atom, and the covariance value
    index1 <- i
    index2 <- j
    cov <- covariance_matrix[i, j]

    indices <- c(indices, index1, index2)
    cov_values <- c(cov_values, cov)
  }
}

# Combine the lists 
cov_df <- data.frame(Atom_Index_1 = indices[seq(1, length(indices), by=2)],
                     Atom_Index_2 = indices[seq(2, length(indices), by=2)],
                     Covariance = cov_values)

# Return the resulting data frame
cov_df
"""

    covariance_matrix = nma_object
    ro.globalenv['covariance_matrix'] = covariance_matrix


    result = ro.r(r_code)

    cov_df = pd.DataFrame(result)#.rx(True)

    os.makedirs(os.path.dirname(output_file) or ".", exist_ok=True)
    if write_file:
        cov_df = cov_df.T
        cov_df[[0,1]] = cov_df[[0,1]].astype(int)

        with open(output_file, 'w') as f:
            df_string = cov_df.to_string(header=False, index=False, justify="left")
            f.write(df_string)


    return cov_df


def run_comodo_clusterer(cov_file):
    result = subprocess.run([COMODO_BINARY, str(cov_file), "-c", "0", "-v"],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return parse_comodo_domains(result.stdout.decode())


def full_comodo_clustering(pdb_file, cov_file=None):
    """Cluster the residues of a (multi-model) PDB file into CoMoDo domains.

    Returns one label per residue; residues that CoMoDo does not assign to any
    domain are labelled -1 (noise).
    """
    cov_file = cov_file or os.path.splitext(pdb_file)[0] + ".cov"
    compute_gnm_modes(pdb_file, output_file=cov_file, write_file=True)
    domains = run_comodo_clusterer(cov_file)
    max_node = max(max(nodes) for nodes in domains.values())
    clustering = [-1] * max_node
    for domain, nodes_list in domains.items():
        for node in nodes_list:
            clustering[node - 1] = domain
    return clustering
