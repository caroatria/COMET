
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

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
# import visualizations
import comodo



def compute_dist_matrices_without_ship(traj_array, use_parallel=False):
    # create matrices for plotting
    dist_matrices = redpandda_without_ship.get_distance_matrices(traj_array, use_parallel=use_parallel)
    delta_matrices = redpandda_without_ship.get_delta_matrices(dist_matrices)
    delta_matrices_wo_absolute = redpandda_without_ship.get_delta_matrices_wo_absolute(dist_matrices)


    average_delta_matrix = redpandda_without_ship.calculate_average_delta_matrix(delta_matrices)
    average_delta_matrix_wo_absolute = redpandda_without_ship.calculate_average_delta_matrix(delta_matrices_wo_absolute)

    average_distance_matrix = redpandda_without_ship.calculate_average_delta_matrix(dist_matrices)

    std_distance_matrix = redpandda_without_ship.get_std_matrices(dist_matrices)
    std_delta_matrix = redpandda_without_ship.get_std_matrices(delta_matrices)

    stddv_matrices = redpandda_without_ship.get_stddv(dist_matrices)


    summed_delta_matrix_1std = average_delta_matrix + std_delta_matrix 
    summed_delta_matrix_2std = average_delta_matrix + std_delta_matrix * 2
    return(dist_matrices)


def full_competitor_workflow(trajdata_folder = "trajdata_new",
                             folder = "McGibbon",
                            peptide_file = "fs-peptide.pdb", 
                            file_format=".dcd",
                            results_folder_base="results_dcd",
                            do_apply_comodo=True,
                            do_apply_resicon=True,
                            do_apply_geostas=True):
    full_folder = os.path.join(trajdata_folder, folder)
    trajectory_files = [
        f for f in os.listdir(full_folder)
        if f.endswith(file_format)
    ]

    #peptide_file = None

    run = 0
    while True:
        results_folder = os.path.join(results_folder_base, folder, "competitors", str(run))
        if not os.path.exists(results_folder):
            break
        run += 1
        
    all_dicts = []
    for it, trajectory_file in enumerate(trajectory_files[0:2]):
        print(results_folder)
        os.makedirs(results_folder, exist_ok=True)

        #filename = "1hhp_f"
        base, ext = os.path.splitext(trajectory_file)
        output_csv = base + ".csv"
        output_npz = base + ".npz"
        output_ship = base + "_ship" + ".csv"
        
        
        filename_traj = trajectory_file
        filename_path = os.path.join(full_folder, filename_traj)
        
        md_trajectory_info = [trajectory_file,peptide_file,full_folder,None,None]
        
        try:
            peptide_file_full = os.path.join(full_folder, peptide_file)
        except:
            peptide_file_full = None
        
        traj_array, k_cluster = preprocess_protein_trajectory_no_prefix(md_trajectory_info)
        
        
        if do_apply_resicon:
            all_dicts.append(apply_resicon(trajectory_file,peptide_file,full_folder,k_cluster, traj_array))
        
        
        if do_apply_comodo:
            if "pdb" in ext:
                all_dicts.append(apply_comodo(filename_path,elastic_network=True, traj_array=traj_array))
            all_dicts.append(apply_comodo(md_trajectory_info,elastic_network=False, traj_array=traj_array))
            all_dicts.append(apply_comodo(md_trajectory_info,elastic_network=False, k_cluster=k_cluster, traj_array=traj_array))

        if do_apply_geostas:
            all_dicts.append(apply_geostas(filename=filename_path,pdb_file=peptide_file_full,k_cluster=k_cluster, traj_array=traj_array))
        
    results_df = pd.DataFrame(all_dicts)
    results_df.to_csv(os.path.join(results_folder,"competitors_results.csv"), index=False)







def full_competitor_workflow_single_file(trajectory_file,
                                         folder,
                                         trajdata_folder="trajdata_new",
                            peptide_file = None, 
                            results_folder_base="results_one_traj",
                            do_apply_comodo=True,
                            do_apply_resicon=True,
                            do_apply_geostas=True):
    
    full_folder = os.path.join(trajdata_folder, folder)

    #peptide_file = None

    run = 0
    while True:
        results_folder = os.path.join(results_folder_base, folder, "competitors", str(run))
        if not os.path.exists(results_folder):
            break
        run += 1
        
    all_dicts = []

    os.makedirs(results_folder, exist_ok=True)


    base, ext = os.path.splitext(trajectory_file)
    output_csv = base + ".csv"
    output_npz = base + ".npz"
    output_ship = base + "_ship" + ".csv"
    
    
    filename_traj = trajectory_file
    filename_path = os.path.join(full_folder, filename_traj)
    
    md_trajectory_info = [trajectory_file,peptide_file,full_folder,None,None]
    
    try:
        peptide_file_full = os.path.join(full_folder, peptide_file)
    except:
        peptide_file_full = None
    
    traj_array, k_cluster = preprocess_protein_trajectory_no_prefix(md_trajectory_info)
    
    
    if do_apply_resicon:
        all_dicts.append(apply_resicon(trajectory_file,peptide_file,full_folder,k_cluster, traj_array))
    
    
    if do_apply_comodo:
        if "pdb" in ext:
            all_dicts.append(apply_comodo(filename_path,elastic_network=True, traj_array=traj_array))
        all_dicts.append(apply_comodo(md_trajectory_info,elastic_network=False, traj_array=traj_array))
        all_dicts.append(apply_comodo(md_trajectory_info,elastic_network=False, k_cluster=k_cluster, traj_array=traj_array))

    if do_apply_geostas:
        all_dicts.append(apply_geostas(filename=filename_path,pdb_file=peptide_file_full,k_cluster=k_cluster, traj_array=traj_array))
        
    results_df = pd.DataFrame(all_dicts)
    results_df.to_csv(os.path.join(results_folder, base + "competitors_results.csv"), index=False)






def apply_resicon(trajectory_file,peptide_file,folder,k_cluster, traj_array=None, thinning_factor=1000):
    resi_dict = dict()

    start_time = time.time()

    #md_trajectory_info = [trajectory_file,peptide_file,folder,None,None]
    print("apply_resicon: start resicion clustering")
    resi_clustering = resicon(trajectory_file,peptide_file,folder,k_cluster, only_CA=True, thinning_factor=thinning_factor)
    print("apply_resicon: finalized resicion clustering")

    curr_time = time.time() - start_time 
    resi_dict["runtime"] = curr_time
    resi_dict["dataset"] = trajectory_file
    resi_dict["k"] = k_cluster
    resi_dict["name"] = "Resicon"
    resi_dict["clustering"] = np.array(resi_clustering)
    
    if traj_array is not None:
        dist_matrices = compute_dist_matrices_without_ship(traj_array)

        Q, _ = cc.get_Q_for_clustering(dist_matrices, resi_dict["clustering"], k=len(np.unique(resi_clustering)))
        resi_dict["Q"] = Q
    print("apply_resicon: finished")

    return resi_dict



def apply_comodo(file, elastic_network=True, traj_array=None, k_cluster=None, end_frame=None):
    comodo_dict = dict()

    start_time = time.time()
    print("apply_comodo: start comodo clustering")

    com_pd_eln = comodo.full_comodo_clustering(file, elastic_network=elastic_network, k_cluster=k_cluster, end_frame=end_frame)
    print("apply_comodo: finalized comodo clustering")

    curr_time = time.time() - start_time 
    comodo_dict["runtime"] = curr_time
    comodo_dict["k"] = k_cluster

    comodo_dict["name"] = "Comodo"
    comodo_dict["method"] = "Comodo"
    comodo_dict["params"] = {"elastic_network": elastic_network}
    comodo_dict["clustering"] = np.array(com_pd_eln)
    comodo_dict["dataset"] = file

    
    if traj_array is not None:
        dist_matrices = compute_dist_matrices_without_ship(traj_array)
    
        Q, _ = cc.get_Q_for_clustering(dist_matrices, comodo_dict["clustering"], k=len(np.unique(com_pd_eln)))
        comodo_dict["Q"] = Q
        
    print("apply_comodo: finished")
    return comodo_dict


def apply_geostas(filename, k_cluster, pdb_file=None, traj_array=None, end_frame=None, ncore=1, fit=True):
    from geostas import compute_geostas_clusters_multipdb, compute_geostas_clusters_dcd
    base, ext = os.path.splitext(filename)
    geostas_dict = dict()
    start_time = time.time()
    
    print(filename)
    print(pdb_file)
    
    print("apply_geostas: start geostas clustering")

    if "pdb" in ext:
        geostas_clusters = compute_geostas_clusters_multipdb(
        filename=filename,
        #do not apply here
        only_CA=False,
        k=k_cluster,
        end_frame=end_frame,
        ncore=ncore,
        fit=fit
        )
    elif "dcd" in ext:
        geostas_clusters = compute_geostas_clusters_dcd(
        filename=filename,
        pdb_file=pdb_file,
        #do not apply here
        only_CA=False,
        k=k_cluster,
        end_frame=end_frame,
        ncore=ncore,
        fit=fit
        )
    print("apply_geostas: finalized geostas clustering")

        

    curr_time = time.time() - start_time 
    geostas_dict["runtime"] = curr_time
    geostas_dict["k"] = k_cluster

    geostas_dict["dataset"] = filename

    geostas_dict["name"] = "Geostas"
    geostas_dict["method"] = "Geostas"
    geostas_dict["params"] = ""
    geostas_dict["clustering"] = np.array(geostas_clusters)
    
    print("geostas clustering")
    print(geostas_dict["clustering"])
    
    if traj_array is not None:
        dist_matrices = compute_dist_matrices_without_ship(traj_array)
        Q, _ = cc.get_Q_for_clustering(dist_matrices, geostas_dict["clustering"], k=len(np.unique(geostas_clusters)))
        geostas_dict["Q"] = Q
        
    print("apply_geostas: finished")

    return geostas_dict