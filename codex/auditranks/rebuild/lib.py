import os
"""Referee A library. Written from scratch; reuses only original model code (inputs/src = release rev 094363d)."""
import sys, json, csv
import numpy as np
from scipy.ndimage import label
A = "."
sys.path.insert(0,os.environ["MODEL"])
from src.models import compute_campaign_pod, run_model_c, run_model_b, extract_residual_pockets  # original
from src.grid import NM_TO_KM

Z = np.load(A + "/cache/base.npz")
lats, lons = Z["lats"], Z["lons"]
ny, nx = len(lats), len(lons)
lon2d, lat2d = np.meshgrid(lons, lats)
area = Z["cell_area"]; arc_dist = Z["arc_dist"]; arc_lat = Z["arc_lat"]
slope = Z["slope_p90"]; tri = Z["tri_mean"]
sss, sas, oi2018, atsb_any, atsb_outer = Z["sss"], Z["sas"], Z["oi2018"], Z["atsb_any"], Z["atsb_outer"]
prior1 = Z["prior"]; gx, gy = Z["gx"], Z["gy"]
c40 = np.abs(arc_dist) <= 40 * NM_TO_KM
c60 = np.abs(arc_dist) <= 60 * NM_TO_KM
ANCH = [3.0, 4.5, 5.5, 7.0, 8.5]
def arm(r): return Z[f"arm_{float(r)}"]

def pleiades_mix():
    """Pure CSIRO mixture, peak-normalised (frozen nodes); lik(eps) = (1-eps)*mix + eps."""
    nodes = [(92.8, -35.6, 0.65, 28.0), (92.6, -34.7, 0.20, 30.0), (91.8, -35.3, 0.15, 30.0)]
    from src.grid import get_transformers
    to_m, _ = get_transformers()
    mix = np.zeros((ny, nx))
    for lon0, lat0, w, s in nodes:
        x0, y0 = to_m.transform(lon0, lat0)
        mix += w * np.exp(-0.5 * (np.hypot(gx - x0, gy - y0) / 1000.0 / s) ** 2)
    return mix / mix.max()
MIX = pleiades_mix()

# terrain pieces (frozen constants)
_pods = [(sss, compute_campaign_pod(slope, tri, 0.92, 0.35)),
         (sas, compute_campaign_pod(slope, tri, 0.95, 0.55)),
         (oi2018, compute_campaign_pod(slope, tri, 0.95, 0.60))]
S_PRE = np.ones((ny, nx))
for m, p in _pods:
    S_PRE[m] *= (1.0 - p[m])
POD25_UNIT = compute_campaign_pod(slope, tri, 0.96, 0.65)   # times c_ais
_s = np.where(np.isfinite(slope), slope, 8.0); _t = np.where(np.isfinite(tri), tri, 40.0)
_decay = np.exp(-((np.maximum(0.0, _s - 5.0) / 12.0) ** 2) - (_t / 120.0))
PREV = sss | sas | oi2018

def surv_C(mask, c_ais=0.85, rho=0.5, fmax=0.5):
    f = (rho * fmax) * (1.0 - _decay)
    si = S_PRE.copy(); si[mask] *= (1.0 - c_ais * POD25_UNIT[mask])
    return np.where(PREV | mask, f + (1.0 - f) * si, 1.0)

def surv_B(mask, c_ais=0.85):
    si = S_PRE.copy(); si[mask] *= (1.0 - c_ais * POD25_UNIT[mask])
    return si

def surv_interp(r, c_ais, fn=surv_C, cache={}):
    """Cell-wise linear interpolation of survival between the five radius anchors."""
    r = float(np.clip(r, ANCH[0], ANCH[-1]))
    k = int(np.searchsorted(ANCH, r, side="right") - 1); k = min(k, len(ANCH) - 2)
    w = (r - ANCH[k]) / (ANCH[k + 1] - ANCH[k])
    return (1 - w) * fn(arm(ANCH[k]), c_ais) + w * fn(arm(ANCH[k + 1]), c_ais)

def post_C(prior, eps, S):
    j = prior * ((1.0 - eps) * MIX + eps); j = j / j.sum()
    u = j * S
    return u / u.sum()

def post_B(prior, S):
    u = prior * S
    return u / u.sum()

S8 = np.ones((3, 3), int); S4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])
def extract(post, q=0.96, conn=8, min_area=15.0, corridor=c40, top_k=10, pos_floor=0.0, return_all=False):
    """Independent re-implementation: q-quantile of strictly positive (> pos_floor) densities inside corridor,
    conn-neighbour components, min area, integrated mass, original rounding (5 dp) and stable descending sort."""
    dens = np.where(corridor, post / area, 0.0)
    pv = dens[dens > pos_floor]
    th = float(np.quantile(pv, q))
    hot = (dens >= th) & corridor
    lab, n = label(hot, structure=S8 if conn == 8 else S4)
    flat = lab.ravel()
    idx = np.flatnonzero(flat)
    order = np.argsort(flat[idx], kind="stable")
    idx = idx[order]; labs = flat[idx]
    bounds = np.flatnonzero(np.diff(labs)) + 1
    groups = np.split(idx, bounds)
    pf = post.ravel(); af = area.ravel()
    out = []
    for g in groups:
        a = float(af[g].sum())
        if a < min_area: continue
        out.append({"cells": g, "area": a, "mass_raw": float(pf[g].sum()), "mass": round(float(pf[g].sum()), 5)})
    out.sort(key=lambda d: d["mass"], reverse=True)
    info = {"thresh": th, "n_pos": int(pv.size), "n_hot": int(hot.sum()), "n_comp": int(n), "n_kept": len(out)}
    return (out if return_all else out[:top_k]), info

def describe(p, post):
    g = p["cells"]; r, c = np.unravel_index(g, (ny, nx)); w = post.ravel()[g]
    return {"lat_min": round(float(lats[r].min()), 3), "lat_max": round(float(lats[r].max()), 3),
            "lon_min": round(float(lons[c].min()), 3), "lon_max": round(float(lons[c].max()), 3),
            "centroid_lat": round(float((lats[r] * w).sum() / w.sum()), 3),
            "centroid_lon": round(float((lons[c] * w).sum() / w.sum()), 3),
            "area_km2": round(p["area"], 1), "posterior_mass": p["mass"], "n_cells": int(g.size)}

def disk(lat0, lon0, area_km2):
    from src.grid import get_transformers
    to_m, _ = get_transformers()
    x0, y0 = to_m.transform(lon0, lat0)
    rad = np.sqrt(area_km2 / np.pi) * 1000.0
    return np.flatnonzero((np.hypot(gx - x0, gy - y0) <= rad).ravel())

def published(model):
    rows = [r for r in csv.DictReader(open(A + "/inputs/residual_pockets.csv")) if r["model"].startswith(model)]
    return rows

def prior_from_table(lat_tab, p_tab, sigma_nm=20.0):
    lat_tab = np.asarray(lat_tab, float); p_tab = np.asarray(p_tab, float)
    o = np.argsort(lat_tab, kind="stable")
    al = np.interp(arc_lat, lat_tab[o], p_tab[o], left=0.0, right=0.0)
    raw = al * np.exp(-0.5 * (arc_dist / (sigma_nm * NM_TO_KM)) ** 2) * area
    raw = np.where(c60, raw, 0.0)
    return raw / raw.sum()
