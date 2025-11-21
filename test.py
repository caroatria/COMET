import pandas as pd
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

import resicon
from resicon import *

import geostas
import mdtraj as md
import MDAnalysis as mda 
from redpandda import *
import time

import redpandda_without_ship
import visualizations
import visualizations
import comodo



folder = "McGibbon/"
trajectory_file = 'trajectory-1.xtc'
peptide_file = "fs-peptide.pdb"
filename = "fs-peptide_trajectory-1"
output_filename = "data/fspeptide_traj1.csv"
full_folder = "trajdata/"+ folder
multifile_name = full_folder + "trajectory-" + "_multipdb.pdb"
# traj = md.load(full_folder+trajectory_file, top=full_folder+peptide_file)
# traj.save_pdb(multifile_name)
ship_file = "data/ship_results_fspeptide_1.csv"

combined_df = pd.read_csv("data/all_md.csv")


comet_row = combined_df[
    (combined_df['name'] == "COMET") & 
    (combined_df['dataset'] == "fs-peptide_trajectory-1")
]

clustering_str = comet_row["clustering"].iloc[0]
clustering_array = np.array([int(x) for x in clustering_str.strip('[]').split()])

import numpy as np
# from visualizations_protein import create_protein_visualization
import visualizations_protein as vp

# Protein structure file
protein_pdb = "trajdata/McGibbon/fs-peptide.pdb"

# # Create visualization
# w = vp.create_protein_visualization(
#     clustering=clustering_array,
#     protein_structure=protein_pdb,
#     representation_type="cartoon",
#     atom_selection="backbone"
# )


# import MDAnalysis as mda
# import matplotlib.pyplot as plt

# def quick_cluster_plot(clustering, protein_structure, output_file="data/protein_clusters.png"):
#     u = mda.Universe(protein_structure)
#     ca = u.select_atoms("name CA")

#     coords = ca.positions
#     fig = plt.figure(figsize=(6,6))
#     ax = fig.add_subplot(111, projection='3d')
#     p = ax.scatter(coords[:,0], coords[:,1], coords[:,2], c=clustering, cmap="tab10", s=40)
#     ax.set_xlabel("X")
#     ax.set_ylabel("Y")
#     ax.set_zlabel("Z")
#     plt.colorbar(p, label="Cluster ID")
#     plt.tight_layout()
#     plt.savefig(output_file, dpi=300)
#     plt.close()
#     print(f"✅ Saved 3D cluster plot to {output_file}")

# import MDAnalysis as mda
# import numpy as np
# from pymol import cmd
# import os

# def save_cluster_colored_structure(
#     clustering,
#     protein_structure,
#     output_png="protein_clustered.png",
#     representation="cartoon",
#     color_scheme="rainbow"
# ):
#     """
#     Render a protein colored by clustering values using PyMOL (non-interactive).

#     Parameters
#     ----------
#     clustering : array-like
#         Cluster assignments per Cα atom (or residue).
#     protein_structure : str
#         Path to input PDB file.
#     output_png : str
#         Path to save rendered PNG.
#     representation : str
#         PyMOL representation (e.g., "cartoon", "sticks", "surface").
#     color_scheme : str
#         PyMOL color scheme for b-factor (e.g., "rainbow", "spectral", "tab10").
#     """

#     # Load protein structure with MDAnalysis
#     u = mda.Universe(protein_structure)
#     ca = u.select_atoms("name CA")

#     if len(clustering) != len(ca):
#         raise ValueError(f"Clustering length ({len(clustering)}) "
#                          f"does not match number of Cα atoms ({len(ca)})")

#     # Assign clustering values as B-factors
#     ca.tempfactors = clustering

#     # Save temporary PDB
#     tmp_pdb = "temp_clustered.pdb"
#     u.atoms.write(tmp_pdb)

#     # --- PyMOL rendering ---
#     cmd.reinitialize()
#     cmd.load(tmp_pdb, "protein")
#     cmd.hide("everything")
#     cmd.show(representation, "protein")

#     # Color by B-factor (the cluster values)
#     cmd.spectrum("b", color_scheme, "protein")

#     # Optional: adjust lighting and background
#     cmd.bg_color("white")
#     cmd.set("ray_opaque_background", 0)
#     cmd.set("cartoon_transparency", 0.1)

#     # Render high-res PNG
#     cmd.ray(2000, 1500)
#     cmd.png(output_png, dpi=300)
#     cmd.quit()

#     # Clean up
#     os.remove(tmp_pdb)
#     print(f"✅ Saved molecular structure colored by clustering → {output_png}")


from pymol import cmd
import numpy as np
import MDAnalysis as mda

def save_protein_pymol(clustering, protein_structure, output_file="figs/protein_colored.png"):
    u = mda.Universe(protein_structure)
    ca = u.select_atoms("name CA")
    ca.tempfactors = clustering

    tmp_pdb = "temp_colored.pdb"
    u.atoms.write(tmp_pdb)

    # Launch PyMOL quietly
    cmd.reinitialize()
    cmd.load(tmp_pdb, "protein")

    # Color by b-factor (tempfactor)
    cmd.spectrum("b", "rainbow", "protein")

    cmd.hide("everything")
    cmd.show("cartoon", "protein")

    cmd.bg_color("white")
    cmd.png(output_file, dpi=300, ray=1)
    cmd.quit()

    print(f"✅ Saved static protein figure to {output_file}")

save_protein_pymol(clustering_array, protein_pdb, "figs/fs-peptide-colored.png")
