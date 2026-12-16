import os
import sys, numpy as np, json
W="."
sys.path.insert(0,os.environ["MODEL"])
D=os.environ["DATA"]
from src.grid import build_grid
from src.loaders import *
from src.loaders import _rasterize_geom
from src.models import run_model_a, run_model_b, run_model_c
sa=load_search_areas_kml(D); grid=build_grid(sa["arc7_coords"])
ter=load_ausseabed_terrain(D,grid)
am=load_atsb_phase2_masks(D,grid)
oi18=_rasterize_geom(sa["oi2018_geom"],grid); outer=_rasterize_geom(sa["atsb_outer_geom"],grid)
fx=load_armada_tracks(D,grid); arm=rasterize_armada_footprint(fx,grid,5.5)["oi2526_any"]
prior=build_dstg_7th_arc_prior(D,grid); pl=build_pleiades_drift_likelihood(grid,0.05)
a=run_model_a(prior,grid,ter,am["atsb_phase2_any"],outer,oi18,arm)
b=run_model_b(prior,grid,ter,am["sss_deeptow"],am["atsb_sas_any"],outer,oi18,arm)
c=run_model_c(prior,pl,grid,ter,am["sss_deeptow"],am["atsb_sas_any"],outer,oi18,arm)
np.savez_compressed(W+"/out/base.npz",lats=grid.lats,lons=grid.lons,area=grid.cell_area_km2,arc_dist=grid.arc_dist_km,arc_lat=grid.arc_lat,
 depth=ter.depth_mean,slope_mean=ter.slope_mean,slope_p90=ter.slope_p90,tri=ter.tri_mean,valid=ter.valid_mask,
 sss=am["sss_deeptow"],sas=am["atsb_sas_any"],p2any=am["atsb_phase2_any"],oi18=oi18,outer=outer,arm=arm,prior=prior,pl=pl,
 postA=a.posterior,postB=b.posterior,postC=c.posterior,survA=a.survival,survB=b.survival,survC=c.survival)
print("remB",b.remaining_prior_mass,"remC",c.remaining_prior_mass)
print(json.dumps({"B":b.pockets[:3],"C":c.pockets[:3]},indent=0)[:1500])
