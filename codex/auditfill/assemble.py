import sys
from src import loaders as l
from src.grid import build_grid
import numpy as np
root=sys.argv[1]
s=l.load_search_areas_kml(root)
grid=build_grid(s['arc7_coords'])
src=l.load_atsb_phase2_masks(root,grid)
m=l.rasterize_armada_footprint(l.load_armada_tracks(root,grid),grid,auv_radius_km=5.5)
np.savez_compressed('fixed.npz',arc=s['arc7_coords'],sss=src['sss_deeptow'],sas=src['atsb_sas_any'],any=src['atsb_phase2_any'],outer=l._rasterize_geom(s['atsb_outer_geom'],grid),oi=l._rasterize_geom(s['oi2018_geom'],grid),later=m['oi2526_any'],prior=l.build_dstg_7th_arc_prior(root,grid),pl=l.build_pleiades_drift_likelihood(grid,flotsam_floor=.05))
