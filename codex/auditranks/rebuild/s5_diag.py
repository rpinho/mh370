import os
"""Transition diagnostics at nominal radius: cell membership, adjacency, percentile, denominator/tail, 2nd digitization."""
import sys, json; sys.path.insert(0, ".")
from lib import *
S = surv_C(arm(5.5))
NORTHF = lat2d.ravel() > -36.6
baseL = np.load(A + "/cache/baseC_labels.npy").reshape(10, -1)
out = {}

def my_extract(post, q=0.96, conn=8, denom="positive", popmask=None):
    dens = np.where(c40, post / area, 0.0)
    if denom == "positive": pv = dens[dens > 0]
    elif denom == "all_corridor": pv = dens[c40]
    elif denom == "pop": pv = dens[(dens > 0) & popmask]
    th = float(np.quantile(pv, q)); hot = (dens >= th) & c40
    lab, n = label(hot, structure=S8 if conn == 8 else S4)
    f = lab.ravel(); idx = np.flatnonzero(f); o = np.argsort(f[idx], kind="stable"); idx = idx[o]
    groups = np.split(idx, np.flatnonzero(np.diff(f[idx])) + 1)
    pf = post.ravel(); af = area.ravel(); res = []
    for g in groups:
        a = float(af[g].sum())
        if a >= 15.0: res.append({"cells": g, "area": a, "mass_raw": float(pf[g].sum()), "mass": round(float(pf[g].sum()), 5)})
    res.sort(key=lambda d: d["mass"], reverse=True)
    return res, hot, th, int(pv.size)

def fam(pk): return "N" if NORTHF[pk[0]["cells"]].mean() > 0.5 else "S"

def sweep(prior, **kw):
    eps = [round(0.005 * i, 3) for i in range(201)]
    st = []
    for e in eps:
        pk, hot, th, npos = my_extract(post_C(prior, e, S), **kw)
        st.append((e, fam(pk), pk[0]["mass_raw"], pk[0]["area"], npos, int(hot.sum())))
    tr = []
    for a, b in zip(st[:-1], st[1:]):
        if a[1] != b[1]:
            lo, hi = a[0], b[0]
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if fam(my_extract(post_C(prior, mid, S), **kw)[0]) == a[1]: lo = mid
                else: hi = mid
            pl = my_extract(post_C(prior, lo, S), **kw)[0]; ph = my_extract(post_C(prior, hi, S), **kw)[0]
            def best(pk, north):
                c = [p for p in pk if (NORTHF[p["cells"]].mean() > 0.5) == north]
                return max(c, key=lambda p: p["mass_raw"]) if c else {"mass_raw": 0.0, "area": 0.0}
            tr.append({"from": a[1], "to": b[1], "eps": round(hi, 6),
                       "N_mass_before_after": [round(best(pl, True)["mass_raw"], 5), round(best(ph, True)["mass_raw"], 5)],
                       "S_mass_before_after": [round(best(pl, False)["mass_raw"], 5), round(best(ph, False)["mass_raw"], 5)],
                       "S_area_before_after": [round(best(pl, False)["area"], 1), round(best(ph, False)["area"], 1)],
                       "N_area_before_after": [round(best(pl, True)["area"], 1), round(best(ph, True)["area"], 1)]})
    pk0 = my_extract(post_C(prior, 0.05, S), **kw)
    lead = pk0[0][0]
    return {"n_pos_denominator": st[10][4], "n_hot": st[10][5], "baseline_eps0.05_leader": {"family": fam(pk0[0]), "mass": lead["mass"], "area": round(lead["area"], 1),
            "jaccard_with_published_1": round(float(np.isin(lead["cells"], np.flatnonzero(baseL[0])).sum() / (lead["cells"].size + baseL[0].sum() - np.isin(lead["cells"], np.flatnonzero(baseL[0])).sum())), 3)},
            "baseline_top10_mass": [p["mass"] for p in pk0[0][:10]], "baseline_top10_area": [round(p["area"], 1) for p in pk0[0][:10]],
            "leader_at_eps_0_0.25_0.5_1": [st[0][1], st[50][1], st[100][1], st[200][1]], "transitions": tr}

# ---- (a) cell membership at the bisected nominal transition
J = json.load(open(A + "/out/s4_sweep.json"))["transitions"][0]
lo, hi = J["eps_lo"], J["eps_hi"]
plo, phi = post_C(prior1, lo, S), post_C(prior1, hi, S)
klo, hlo, tlo, _ = my_extract(plo); khi, hhi, thi, _ = my_extract(phi)
ent = np.flatnonzero((hhi & ~hlo).ravel()); lev = np.flatnonzero((hlo & ~hhi).ravel())
def cellinfo(i, post, th):
    r, c = divmod(int(i), nx)
    return {"row": r, "col": c, "lat": round(float(lats[r]), 3), "lon": round(float(lons[c]), 3),
            "density_over_thresh_minus1": float(post.ravel()[i] / area.ravel()[i] / th - 1.0),
            "cell_mass": float(post.ravel()[i]), "area_km2": round(float(area.ravel()[i]), 3)}
out["a_transition"] = {"eps_lo": lo, "eps_hi": hi, "TV_posterior_lo_hi": float(0.5 * np.abs(plo - phi).sum()),
    "TV_posterior_0.2170_vs_0.2175": float(0.5 * np.abs(post_C(prior1, 0.217, S) - post_C(prior1, 0.2175, S)).sum()),
    "n_hot_lo_hi": [int(hlo.sum()), int(hhi.sum())],
    "cells_entering": [cellinfo(i, phi, thi) for i in ent], "cells_leaving": [cellinfo(i, plo, tlo) for i in lev],
    "leader_before": {"family": fam(klo), "mass": klo[0]["mass_raw"], "area": klo[0]["area"]},
    "second_before": {"mass": klo[1]["mass_raw"], "area": klo[1]["area"]}, "third_before": {"mass": klo[2]["mass_raw"], "area": klo[2]["area"]},
    "leader_after": {"family": fam(khi), "mass": khi[0]["mass_raw"], "area": khi[0]["area"]},
    "second_after": {"mass": khi[1]["mass_raw"], "area": khi[1]["area"]}}
# which pre-transition components does the new leader contain?
newc = set(khi[0]["cells"].tolist())
out["a_transition"]["new_leader_composed_of_pre_components"] = [
    {"pre_rank": i + 1, "mass": p["mass_raw"], "area": round(p["area"], 1), "n_cells": int(p["cells"].size)}
    for i, p in enumerate(klo) if set(p["cells"].tolist()) <= newc]
allpre, _, _, _ = my_extract(plo)
# bridging cell test: remove each entering cell from the hot set at eps_hi and see whether the merge is undone
bridge = []
for i in ent:
    h2 = hhi.copy(); h2.ravel()[i] = False
    lab2, _ = label(h2, structure=S8)
    lab_hi, _ = label(hhi, structure=S8)
    l = lab_hi.ravel()[khi[0]["cells"][0]]
    comp = np.flatnonzero((lab_hi == l).ravel()); comp = comp[comp != i]
    nparts = len(np.unique(lab2.ravel()[comp]))
    r, c = divmod(int(i), nx)
    nb8 = hhi[max(r-1,0):r+2, max(c-1,0):c+2].copy();
    n4 = int(hhi[r-1, c]) + int(hhi[r+1, c]) + int(hhi[r, c-1]) + int(hhi[r, c+1])
    bridge.append({"cell": cellinfo(i, phi, thi), "removing_it_splits_new_leader_into_parts": nparts,
                   "hot_8neigh_count": int(nb8.sum()) - 1, "hot_4neigh_count": n4, "neigh_3x3": nb8.astype(int).tolist()})
out["a_transition"]["bridge_tests"] = bridge
# fixed-area masses across the transition
AREAS = [100, 250, 500, 1000, 1500, 2000, 2500, 3000]
dC = [disk(-35.707, 92.632, a) for a in AREAS]; dB = [disk(-37.740, 88.530, a) for a in AREAS]
out["a_transition"]["disk_mass_C_B_at_transition"] = {str(a): [float(phi.ravel()[x].sum()), float(phi.ravel()[y].sum())] for a, x, y in zip(AREAS, dC, dB)}
out["a_transition"]["max_abs_disk_mass_change_lo_to_hi"] = float(max(abs(phi.ravel()[x].sum() - plo.ravel()[x].sum()) for x in dC + dB))
out["a_transition"]["fixed_polygon_mass_1_2_at_transition"] = [float(phi.ravel()[baseL[0]].sum()), float(phi.ravel()[baseL[1]].sum())]
# the 4-neighbour labelling of the SAME hot set at eps_hi
k4 = my_extract(phi, conn=4)[0]
out["a_transition"]["same_eps_hi_but_4neighbour"] = {"leader_family": fam(k4), "leader_mass": k4[0]["mass_raw"], "leader_area": k4[0]["area"], "second_mass": k4[1]["mass_raw"]}

# ---- (b) denominators
dens0 = np.where(c40, post_C(prior1, 0.05, S) / area, 0.0)
taper_n = c40 & (arc_lat > -33.25) & (prior1 > 0); taper_s = c40 & (arc_lat < -40.25) & (prior1 > 0)
out["b_denominators"] = {"cells_in_c40": int(c40.sum()), "cells_positive_density": int((dens0 > 0).sum()),
    "cells_zero_prior_in_c40": int((c40 & (prior1 == 0)).sum()),
    "cells_in_north_taper_arclat>-33.25": int(taper_n.sum()), "cells_in_south_taper_arclat<-40.25": int(taper_s.sum()),
    "posterior_mass_in_north_taper": float(post_C(prior1, 0.05, S)[taper_n].sum()),
    "hot_cells_q96_positive": int(np.floor(0)) }
core = ~(taper_n | taper_s)
# ---- (c) variants
V = {}
V["baseline_q96_8n_positive"] = sweep(prior1)
V["conn4"] = sweep(prior1, conn=4)
V["q95"] = sweep(prior1, q=0.95)
V["q97"] = sweep(prior1, q=0.97)
V["denominator_all_corridor_cells(incl zeros)"] = sweep(prior1, denom="all_corridor")
V["denominator_excluding_prior_taper"] = sweep(prior1, denom="pop", popmask=core)
d2 = json.load(open(A + "/inputs/dstg_fig10_3_digitised.json"))["with_bfo"]["pdf_table"]
lat2 = np.array([x[0] for x in d2]); p2 = np.array([x[1] for x in d2])
prior2 = prior_from_table(lat2, p2)
p2z = np.where(p2 <= 0.00019, 0.0, p2); prior2z = prior_from_table(lat2, p2z)
out["second_digitization"] = {"n_table": len(d2), "tail_value": 0.00019, "tail_lat_range": [-33.001, -18.457],
    "TV_prior2_vs_prior1": float(0.5 * np.abs(prior2 - prior1).sum()), "TV_prior2_tailzeroed_vs_prior1": float(0.5 * np.abs(prior2z - prior1).sum()),
    "prior2_mass_where_prior1_is_zero": float(prior2[prior1 == 0].sum()),
    "positive_cells_in_c40_prior1_prior2_prior2z": [int((c40 & (prior1 > 0)).sum()), int((c40 & (prior2 > 0)).sum()), int((c40 & (prior2z > 0)).sum())]}
V["digit2_as_is"] = sweep(prior2)
V["digit2_tail_zeroed"] = sweep(prior2z)
V["digit2_as_is_denominator_matched_to_digit1_support"] = sweep(prior2, denom="pop", popmask=(prior1 > 0))
V["digit2_conn4"] = sweep(prior2, conn=4)
out["variants"] = V
# second digitization: baseline top-10 detail and match to published
def top10(prior, **kw):
    post = post_C(prior, 0.05, S); pk = my_extract(post, **kw)[0][:10]; rows = []
    for p in pk:
        d = describe(p, post); cnt = [int(np.isin(p["cells"], np.flatnonzero(baseL[j])).sum()) for j in range(10)]
        d["overlap_cells_with_published_regions"] = {j + 1: c for j, c in enumerate(cnt) if c}
        d["best_jaccard"] = round(max(c / (p["cells"].size + baseL[j].sum() - c) for j, c in enumerate(cnt)), 3); rows.append(d)
    fixed = [round(float(post.ravel()[baseL[j]].sum()), 5) for j in range(10)]
    return {"top10": rows, "published_polygons_mass_under_this_prior": fixed,
            "published_polygon_rank_order": (np.argsort(-np.array(fixed), kind="stable") + 1).tolist()}
out["second_digitization"]["as_is"] = top10(prior2)
out["second_digitization"]["tail_zeroed"] = top10(prior2z)
# baseline (digit 1, eps .05) sensitivity of top-10 to q / connectivity
out["baseline_rule_sensitivity"] = {k: top10(prior1, **kw) for k, kw in [("conn4", {"conn": 4}), ("q95", {"q": 0.95}), ("q97", {"q": 0.97})]}
json.dump(out, open(A + "/out/s5_diag.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ("second_digitization", "baseline_rule_sensitivity")}, indent=1))
