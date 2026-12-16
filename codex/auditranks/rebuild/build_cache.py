import os
"""Build cached inputs with the ORIGINAL model code (release src, rev 094363d). Read-only on originals."""
import sys, time, json
import numpy as np
A = "."
sys.path.insert(0,os.environ["MODEL"])           # copy of release src/
DATA=os.environ["DATA"]
from src.grid import build_grid, get_transformers
from src.loaders import (_rasterize_geom, build_dstg_7th_arc_prior, load_armada_tracks,
    load_atsb_phase2_masks, load_ausseabed_terrain, load_search_areas_kml, rasterize_armada_footprint)
t0 = time.time()
sa = load_search_areas_kml(DATA)
grid = build_grid(sa["arc7_coords"])
terrain = load_ausseabed_terrain(DATA, grid)
atsb = load_atsb_phase2_masks(DATA, grid)
oi2018 = _rasterize_geom(sa["oi2018_geom"], grid)
atsb_outer = _rasterize_geom(sa["atsb_outer_geom"], grid)
fixes = load_armada_tracks(DATA, grid)
print("fixes", len(fixes), sum(f.on_station for f in fixes), time.time() - t0)
radii = [3.0, 3.75, 4.0, 4.5, 5.0, 5.5, 6.25, 7.0, 7.75, 8.0, 8.5]
arm = {}
for r in radii:
    arm[r] = rasterize_armada_footprint(fixes, grid, auv_radius_km=r)["oi2526_any"]
    print("r", r, int(arm[r].sum()), time.time() - t0)
prior = build_dstg_7th_arc_prior(DATA, grid)
to_m, _ = get_transformers()
gx, gy = to_m.transform(grid.lon2d, grid.lat2d)
np.savez_compressed(A + "/cache/base.npz",
    lats=grid.lats, lons=grid.lons, cell_area=grid.cell_area_km2, arc_dist=grid.arc_dist_km, arc_lat=grid.arc_lat,
    slope_p90=terrain.slope_p90, tri_mean=terrain.tri_mean, depth_mean=terrain.depth_mean, valid=terrain.valid_mask,
    atsb_any=atsb["atsb_phase2_any"], sss=atsb["sss_deeptow"], sas=atsb["atsb_sas_any"],
    oi2018=oi2018, atsb_outer=atsb_outer, prior=prior, gx=gx, gy=gy,
    **{f"arm_{r}": arm[r] for r in radii})
print("done", time.time() - t0)
