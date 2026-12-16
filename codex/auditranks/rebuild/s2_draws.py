import os
"""Replay the original RNG stream (seed 20261213) to recover the 2,000 joint suite-3 draws in original order,
then rank regions per draw: fixed baseline polygons / re-extracted components / equal-area disks.
Interpolated (5-anchor) survival and exact-radius masks are both run for ALL 2,000 draws."""
import sys, json, time; sys.path.insert(0, ".")
from lib import *
from src.loaders import load_armada_tracks, rasterize_armada_footprint, load_search_areas_kml
from rasterio.transform import from_origin
DATA=os.environ["DATA"]
class G: pass
g = G(); g.shape = (ny, nx); g.arc_dist_km = arc_dist; g.transform = from_origin(85.5, -32.0, 0.01, 0.01)
fixes = load_armada_tracks(DATA, g)
assert np.array_equal(rasterize_armada_footprint(fixes, g, 5.5)["oi2526_any"], arm(5.5))

# ---------- RNG replay (my own reconstruction of the call sequence) ----------
rng = np.random.default_rng(20261213)
S_C0 = surv_C(arm(5.5)); valid = Z["valid"]
corr = c40 & valid
flat_idx = np.flatnonzero(corr & (slope < 5.0)); steep_idx = np.flatnonzero(corr & (slope > 15.0))
chk = {"n_flat": int(flat_idx.size), "n_steep": int(steep_idx.size)}
covered = (atsb_any | oi2018 | arm(5.5)).ravel()
for nm, ci in [("flat", flat_idx), ("steep", steep_idx)]:
    w = prior1.ravel()[ci] * S_C0.ravel()[ci]; w = w / w.sum()
    drawn = rng.choice(ci, size=1000, replace=True, p=w)
    chk[f"suite1_{nm}_frac_in_searched"] = round(float(covered[drawn].mean()), 4)
dx_ds = np.concatenate([np.arange(-45, -10), np.arange(11, 46)]); dy_ds = np.arange(-50, 51)
for k in range(1000):
    rng.choice(dx_ds); rng.choice(dy_ds)
for k in range(1000):
    rng.permutation(ny // 25)
N = 2000
r_d = rng.uniform(3.0, 8.5, size=N); eps_d = rng.uniform(0.0, 0.50, size=N); c_d = rng.uniform(0.65, 0.98, size=N)
# validate against published suite-3 percentiles
prev_cov = atsb_any | oi2018
nc40 = [float(area[c40 & arm(r) & ~prev_cov].sum()) for r in ANCH]
chk["nc40_p05_50_95"] = [round(float(x), 1) for x in np.percentile(np.interp(r_d, ANCH, nc40), [5, 50, 95])]
base_b = float((prior1 * S_PRE).sum()); dm = [float((prior1 * S_PRE * POD25_UNIT)[arm(r)].sum()) for r in ANCH]
chk["remB_p05_50_95"] = [round(float(x), 4) for x in np.percentile(base_b - c_d * np.interp(r_d, ANCH, dm), [5, 50, 95])]
sm = lat2d <= -34.5
a_s = float((prior1 * MIX * S_C0)[sm].sum()); a_n = float((prior1 * MIX * S_C0)[~sm].sum())
u_s = float((prior1 * S_C0)[sm].sum()); u_n = float((prior1 * S_C0)[~sm].sum())
fs = ((1 - eps_d) * a_s + eps_d * u_s) / ((1 - eps_d) * (a_s + a_n) + eps_d * (u_s + u_n))
chk["fracSouth_p05_50_95"] = [round(float(x), 4) for x in np.percentile(fs, [5, 50, 95])]
pub = json.load(open(A + "/inputs/null_calibration.json"))
chk["published"] = {"flat": pub["suite1_flat_terrain_injection"]["frac_surviving_in_searched_terrain"],
                    "steep": pub["suite1_steep_broken_ridge_injection"]["frac_surviving_in_searched_terrain"],
                    **pub["suite3_ais_radius_and_drift_sensitivity"]}
print(json.dumps(chk, indent=1))

# ---------- regions ----------
baseL = np.load(A + "/cache/baseC_labels.npy")           # (10, ny, nx) baseline Model C component masks
base_cells = [np.flatnonzero(m.ravel()) for m in baseL]
base_lab = np.zeros(ny * nx, int)
for i, cidx in enumerate(base_cells): base_lab[cidx] = i + 1
AREAS = [100, 250, 500, 1000, 1500, 2000, 2500, 3000]
CEN = {"C": (-35.707, 92.632), "B": (-37.740, 88.530)}
disks = {k: [disk(*CEN[k], a) for a in AREAS] for k in CEN}
af = area.ravel()
disk_actual_area = {k: [float(af[d].sum()) for d in disks[k]] for k in CEN}
c40f = c40.ravel()
disks_clip = {k: [d[c40f[d]] for d in disks[k]] for k in CEN}

def analyse(postC, postB):
    pf = postC.ravel()
    fixed = np.array([pf[c].sum() for c in base_cells])
    pk, info = extract(postC, return_all=True)
    top = pk[:10]
    # overlap matrix top10 x baseline10 (cell counts)
    ov = np.zeros((10, 10), int)
    for i, p in enumerate(top):
        bl = base_lab[p["cells"]]; cnt = np.bincount(bl, minlength=11)[1:]; ov[i, :] = cnt
    sizes_new = np.array([p["cells"].size for p in top] + [0] * (10 - len(top)))
    sizes_base = np.array([c.size for c in base_cells])
    jac = ov / np.maximum(sizes_new[:, None] + sizes_base[None, :] - ov, 1)
    dC = np.array([[pf[d].sum() for d in disks[k]] for k in ("C", "B")])
    dCclip = np.array([[pf[d].sum() for d in disks_clip[k]] for k in ("C", "B")])
    bf = postB.ravel()
    dB = np.array([[bf[d].sum() for d in disks[k]] for k in ("C", "B")])
    return dict(fixed=fixed, new_mass=np.array([p["mass"] for p in top] + [np.nan] * (10 - len(top))),
                new_mass_raw=np.array([p["mass_raw"] for p in top] + [np.nan] * (10 - len(top))),
                new_area=np.array([p["area"] for p in top] + [np.nan] * (10 - len(top))),
                jac=jac, ov=ov, n_kept=info["n_kept"], n_comp=info["n_comp"], thresh=info["thresh"], n_pos=info["n_pos"],
                diskC=dC, diskCclip=dCclip, diskB=dB)

res = {"interp": [], "exact": []}
tv = np.empty(N); t0 = time.time()
for i in range(N):
    Si = surv_interp(r_d[i], c_d[i]); Bi = surv_interp(r_d[i], c_d[i], fn=surv_B)
    m = rasterize_armada_footprint(fixes, g, auv_radius_km=float(r_d[i]))["oi2526_any"]
    Se = surv_C(m, c_d[i]); Be = surv_B(m, c_d[i])
    pi = post_C(prior1, eps_d[i], Si); pe = post_C(prior1, eps_d[i], Se)
    tv[i] = 0.5 * np.abs(pi - pe).sum()
    res["interp"].append(analyse(pi, post_B(prior1, Bi)))
    res["exact"].append(analyse(pe, post_B(prior1, Be)))
    if i % 200 == 0: print(i, round(time.time() - t0, 1), flush=True)
save = {"r": r_d, "eps": eps_d, "c_ais": c_d, "tv_interp_vs_exact": tv,
        "disk_actual_area_C": disk_actual_area["C"], "disk_actual_area_B": disk_actual_area["B"]}
for k in res:
    for f in res[k][0]:
        save[f"{k}_{f}"] = np.array([d[f] for d in res[k]])
np.savez_compressed(A + "/out/s2_draws.npz", **save)
json.dump(chk, open(A + "/out/s2_rng_check.json", "w"), indent=1)
