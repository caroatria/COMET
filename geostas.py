from rpy2 import robjects
from rpy2.robjects.packages import importr
from rpy2.robjects.vectors import ListVector
from rpy2.robjects import pandas2ri

base = importr("base")
bio3d = importr("bio3d")

def shorten_pdb_models(pdbfile, end_frame):
    """
    Shorten a multi-model PDB (xyz: NFRAME x 3*NATOM) to the first end_frame models.
    """
    xyz = pdbfile.rx2("xyz")
    n_frames = xyz.nrow  # frames are in rows

    if end_frame > n_frames:
        raise ValueError(f"Requested {end_frame} frames, but only {n_frames} available.")
    
    # Keep only the first end_frame rows
    xyz_short = xyz.rx(base.seq(1, end_frame), True)
    
    # Rebuild PDB list
    pdbfile_short = ListVector({
        "atom": pdbfile.rx2("atom"),
        "xyz": xyz_short,
        "calpha": pdbfile.rx2("calpha"),
        "call": pdbfile.rx2("call")
    })
    
    return pdbfile_short

def compute_geostas_clusters_multipdb(filename, install=False, only_CA=True, ncore=1, fit=True, k=3,
        end_frame=None):
    if install == True:
        utils = importr('utils')
        utils.install_packages('bio3d', repos="https://cloud.r-project.org")

    bio3d = importr('bio3d')
    bio3d.read_pdb = bio3d.read_pdb
    geostas = bio3d.geostas

    base = importr('base')

    pdbfile = bio3d.read_pdb(filename, multi=True)
    
    if end_frame is not None:
        pdbfile = shorten_pdb_models(pdbfile, end_frame)
    
    if only_CA:
        pdbfile = bio3d.trim(pdbfile, atom='CA')


    geostas_result = geostas(pdbfile, k=k, fit=fit, ncore=ncore)

    l = geostas_result
    d = dict(l.items())

    clustering = pandas2ri.PandasDataFrame(d["grps"]).to_numpy().flatten()

    return clustering



def compute_geostas_clusters_dcd(filename, pdb_file=None, install=False, only_CA=True, ncore=1, fit=True, k=3,
        end_frame=None):
    if install == True:
        utils = importr('utils')
        utils.install_packages('bio3d', repos="https://cloud.r-project.org")

    bio3d = importr('bio3d')
    bio3d.read_dcd = bio3d.read_dcd
    geostas = bio3d.geostas

    base = importr('base')

    print("running geostas on dcd-file")

    trajectory_file = bio3d.read_dcd(filename)
    
    if end_frame is not None:
        trajectory_file = trajectory_file.rx(base.seq(1, end_frame), True)


    if only_CA:
        if pdb_file:
            # Read PDB file to get atom information
            pdb = bio3d.read_pdb(pdb_file)

            # Select only CA atoms
            ca_selection = bio3d.atom_select(pdb, "calpha")

            # Apply CA selection to DCD trajectory
            trajectory_file = bio3d.trim(trajectory_file, ca_selection)
            
            trajectory_file = bio3d.trim(trajectory_file, atom='CA')

    print(trajectory_file)
    geostas_result = geostas(trajectory_file, k=k, fit=fit, ncore=ncore)

    l = geostas_result
    d = dict(l.items())

    clustering = pandas2ri.PandasDataFrame(d["grps"]).to_numpy().flatten()

    return clustering




   

