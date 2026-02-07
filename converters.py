import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

import redpandda
from redpandda import *

import resicon
from resicon import *

import geostas
import mdtraj

import MDAnalysis as mda 


import MDAnalysis as mda
import os

import MDAnalysis as mda
import os

def mda_preprocess_trajectory(
    input_traj,
    input_pdb=None,
    output_dir=None,
    only_CA=True,
    start_frame=0,
    end_frame=None,
    frame_stride=None,
    output_format="dcd",
    write_pdb_for_reduced_dcd=True
):
    """
    Preprocess a trajectory with MDAnalysis: select atoms, trim frames, apply stride, and write to DCD or multi-PDB.

    Supports input trajectories in XTC, DCD, or multi-PDB formats.

    Parameters
    ----------
    input_traj : str
        Path to the trajectory file (XTC, DCD, multi-PDB).
    input_pdb : str
        Path to the reference structure file (PDB).
    output_dir : str, optional
        Directory to save the processed trajectory. Defaults to the same folder as input_traj.
    only_CA : bool
        If True, select only alpha carbons.
    start_frame : int
        First frame to include (0-indexed).
    end_frame : int, optional
        Last frame to include (exclusive). Defaults to the end of the trajectory.
    frame_stride : int
        Step size between frames (e.g., 2 means every 2nd frame).
    output_format : str
        Either 'dcd' (default) or 'pdb' for multi-frame PDB output.

    Returns
    -------
    output_file : str
        Path to the preprocessed trajectory file.
    """

    if output_dir is None:
        output_dir = os.path.dirname(input_traj)

    # Load Universe
    u = mda.Universe(input_pdb, input_traj)
    print(f"Loaded Universe: {u}")
    
    output_suffix = ""
    # Select atoms
    if only_CA:
        atoms = u.select_atoms("name CA")
        output_suffix = output_suffix + "_onlyca_"
        print(f"Selected only CA atoms: {atoms.n_atoms} atoms")
    else:
        atoms = u.select_atoms("all")
        output_suffix = output_suffix + "_all_"
        print(f"Selected all atoms: {atoms.n_atoms} atoms")
        
    
    if start_frame:
        if start_frame != 0:
            output_suffix = output_suffix + "_start_" + str(start_frame)
            
    if end_frame:
        output_suffix = output_suffix + "_end_" + str(end_frame)
        
    if frame_stride:
        #if frame_stride !=1:
        output_suffix = output_suffix + "_stride_" + str(frame_stride)
    else:
        frame_stride = 1
        
    

    # Determine output file name
    base_name = os.path.splitext(os.path.basename(input_traj))[0]
    if output_format.lower() == "pdb":
        output_file = os.path.join(output_dir, base_name + "_preprocessed" + output_suffix + ".pdb")
        multiframe = True
    else:
        output_file = os.path.join(output_dir, base_name + "_preprocessed" + output_suffix + ".dcd")
        multiframe = False
        
        
    if only_CA and output_format.lower() == "dcd" and write_pdb_for_reduced_dcd:
        ca_pdb = os.path.join(
            output_dir,
            base_name + "_onlyca_topology.pdb"
        )
        u.trajectory[0]         
        atoms.write(ca_pdb)
        print(f"CA-only topology written to: {ca_pdb}")



    # Write trajectory
    with mda.Writer(output_file, n_atoms=atoms.n_atoms, multiframe=multiframe) as W:
        n_frames_total = len(u.trajectory)
        start = start_frame
        stop = end_frame if end_frame is not None else n_frames_total
        frames_written = 0

        for ts in u.trajectory[start:stop:frame_stride]:
            W.write(atoms)
            frames_written += 1

    print(f"Preprocessed trajectory saved to: {output_file}")
    print(f"Frames written: {frames_written}, Atoms: {atoms.n_atoms}")
    print(f"Frames included: start={start}, end={stop}, stride={frame_stride}")

    return output_file


def mda_convert(input_xtc, input_pdb):
    print("the files")
    print(input_xtc)
    print(input_pdb)

    u = mda.Universe(input_pdb, input_xtc) # or use PDB or GRO instead of TPR
    print(u)
    print(u.trajectory)
    protein = u.select_atoms("all")
    print(protein.n_atoms)
    print(protein)
    dcd_file = input_xtc.split(".")[0] + ".dcd"
    #with mda.DCDTrajectoryFile('mytrajectory.dcd') as f:
    #    f.write(u)
    with mda.Writer(dcd_file, n_atoms=protein.atoms.n_atoms) as W:
        for ts in u.trajectory:
            print(ts)
            W.write(protein) 


def mda_convert_pdb(input_xtc, input_pdb):
    print("the files")
    print(input_xtc)
    print(input_pdb)

    u = mda.Universe(input_pdb, input_xtc) # or use PDB or GRO instead of TPR
    print(u)
    print(u.trajectory)
    protein = u.select_atoms("all")
    print(protein.n_atoms)
    print(protein)
    dcd_file = input_xtc.split(".")[0] + ".pdb"
    #with mda.DCDTrajectoryFile('mytrajectory.dcd') as f:
    #    f.write(u)
    with mda.Writer(dcd_file, n_atoms=protein.atoms.n_atoms, multiframe=True) as W:
        for ts in u.trajectory:
            print(ts)
            W.write(protein) 


def convert_folder(folder, input_pdb):
    import os 
    all_traj = []
    for file in os.listdir(folder):
    # check only text files
        if file.endswith('.xtc'):
            all_traj.append(folder + "/" + file)

    for input_xtc in all_traj:
        mda_convert(input_xtc, input_pdb)



def convert_folder_pdb(folder, input_pdb):
    import os 
    all_traj = []
    for file in os.listdir(folder):
    # check only text files
        if file.endswith('.xtc'):
            all_traj.append(folder + "/" + file)

    for input_xtc in all_traj:
        mda_convert_pdb(input_xtc, input_pdb)

