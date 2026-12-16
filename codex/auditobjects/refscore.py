"""Referee B scoring: within-scene grade-5 vs grades-1-3 pair score on my own endpoints.
Usage: python -I refscore.py <inputs_dir> <out_dir>
"""
import sys, csv, itertools, json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp
from pyproj import Geod

INP = Path(sys.argv[1]); OUT = Path(sys.argv[2])
G = Geod(ellps="WGS84")
obs = list(csv.DictReader(open(INP / "objects.csv")))
lon = np.array([float(r["lon"]) for r in obs]); lat = np.array([float(r["lat"]) for r in obs])
scene = np.array([int(r["scene"]) for r in obs]); point = np.array([int(r["point"]) for r in obs])
grade = np.array([int(r["origin"]) for r in obs])
E = np.load(OUT / "endpoints.npz")
SIG = np.array([28.0, 30.0, 30.0]); H = np.array([0.65, 0.20, 0.15])
ORIG = {"mix_variance": H * SIG ** 2 / (H * SIG ** 2).sum(), "mix_literal": H / H.sum(),
        "primary": np.array([1.0, 0, 0]), "secondary1": np.array([0, 1.0, 0]), "secondary2": np.array([0, 0, 1.0])}
LEE = {"mix": np.ones(3) / 3, "0%": np.array([1.0, 0, 0]), "1.2%": np.array([0, 1.0, 0]), "3%": np.array([0, 0, 1.0])}
WIDTHS = (25, 50, 100)
MAIN = ("HYCOM", "BRAN2020", "BRAN2023")

# distances object->endpoint (km), cached per transport case: shape (lee, center, scramble, i, nobj)
DIST = {}
for k in E.files:
    e = E[k]; sh = e.shape[:-1]
    ee = e.reshape(-1, 2)
    d = G.inv(np.repeat(ee[:, 0], len(obs)), np.repeat(ee[:, 1], len(obs)), np.tile(lon, len(ee)), np.tile(lat, len(ee)))[2]
    DIST[k] = np.asarray(d).reshape(*sh, len(obs)) / 1000.0


def logdens(case, scr, h, ow, lw):
    d = DIST[case][:, :, scr]                                   # lee, center, i, obj
    w = lw[:, None, None] * ow[None, :, None] * np.ones((1, 1, d.shape[2])) / d.shape[2]
    with np.errstate(divide="ignore"):
        lwt = np.log(w)[..., None]
    return logsumexp(lwt - 0.5 * (d / h) ** 2, axis=(0, 1, 2)) - np.log(2 * np.pi * h * h)   # log per km^2


def clusters(idx, link_m):
    """single-linkage connected components among objects idx; returns weight 1/size per object."""
    n = len(idx)
    if link_m is None or n == 1:
        return np.ones(n), n
    lab = np.arange(n)
    for a in range(n):
        for b in range(a + 1, n):
            if G.inv(lon[idx[a]], lat[idx[a]], lon[idx[b]], lat[idx[b]])[2] <= link_m:
                la, lb = lab[a], lab[b]
                lab[lab == lb] = la
    _, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True)
    return 1.0 / cnt[inv], len(cnt)


VARIANTS = {
    "base":        dict(link=250, hi=(5,), drop=(), excl=()),
    "drop_scene4": dict(link=250, hi=(5,), drop=(4,), excl=()),
    "excl_s4_p2-5": dict(link=250, hi=(5,), drop=(), excl=((4, 2), (4, 3), (4, 4), (4, 5))),
    "link_1km":    dict(link=1000, hi=(5,), drop=(), excl=()),
    "raw_rows":    dict(link=None, hi=(5,), drop=(), excl=()),
    "pool_4and5":  dict(link=250, hi=(4, 5), drop=(), excl=()),
}


def design(v):
    """per eligible scene: (idx_hi, w_hi, idx_lo, w_lo, n clusters)"""
    out = {}
    keep = np.array([(s not in v["drop"]) and ((s, p) not in v["excl"]) for s, p in zip(scene, point)])
    for s in (1, 2, 3, 4):
        hi = np.flatnonzero(keep & (scene == s) & np.isin(grade, v["hi"]))
        lo = np.flatnonzero(keep & (scene == s) & np.isin(grade, (1, 2, 3)))
        if len(hi) and len(lo):
            wh, nh = clusters(hi, v["link"]); wl, nl = clusters(lo, v["link"])
            out[s] = (hi, wh, lo, wl, nh, nl)
    return out


DES = {k: design(v) for k, v in VARIANTS.items()}


def pair(ld, hi, wh, lo, wl):
    c = (ld[hi][:, None] > ld[lo][None, :]) + 0.5 * (ld[hi][:, None] == ld[lo][None, :])
    return float((wh[:, None] * wl[None, :] * c).sum() / (wh.sum() * wl.sum()))


def score(ld, des):
    per = {s: pair(ld, *d[:4]) for s, d in des.items()}
    return float(np.mean(list(per.values()))), per


rows = []
for case in E.files:
    cur, wnd = case.split("_")
    for scr, h, (ok, ow), (lk, lw) in itertools.product((0, 1), WIDTHS, ORIG.items(), LEE.items()):
        ld = logdens(case, scr, h, ow, lw)
        for vk, des in DES.items():
            sc, per = score(ld, des)
            r = dict(current=cur, wind=wnd, scramble=scr, width_km=h, origin=ok, leeway=lk, variant=vk, score=sc, n_scenes=len(per))
            for s in (1, 2, 3, 4):
                r[f"scene{s}"] = per.get(s, "")
            # geometric-mean density ratio hi/lo (cluster weighted), scene averaged in log
            lr = [np.average(ld[d[0]], weights=d[1]) - np.average(ld[d[2]], weights=d[3]) for d in des.values()]
            r["mean_log_ratio"] = float(np.mean(lr)); r["max_abs_scene_log_ratio"] = float(np.max(np.abs(lr)))
            rows.append(r)
with open(OUT / "scores_all.csv", "w") as f:
    wr = csv.DictWriter(f, rows[0].keys()); wr.writeheader(); wr.writerows(rows)

# ---------- design denominators ----------
den = []
for vk, des in DES.items():
    for s, d in des.items():
        den.append(dict(variant=vk, scene=s, n_hi_rows=len(d[0]), n_hi_clusters=d[4], n_lo_rows=len(d[2]), n_lo_clusters=d[5], pairs_rows=len(d[0]) * len(d[2]), pairs_clusters=d[4] * d[5]))
with open(OUT / "denominators.csv", "w") as f:
    wr = csv.DictWriter(f, den[0].keys()); wr.writeheader(); wr.writerows(den)

# ---------- summaries ----------
S = {}


def sel(**kw):
    return [r for r in rows if all((r[k] in v) if isinstance(v, (tuple, list)) else r[k] == v for k, v in kw.items())]


def tally(rs):
    x = np.array([r["score"] for r in rs])
    return dict(n=len(x), gt_half=int((x > 0.5).sum()), eq_half=int((x == 0.5).sum()), lt_half=int((x < 0.5).sum()),
                min=float(x.min()), median=float(np.median(x)), max=float(x.max()))


for ok in ORIG:
    S[ok] = {}
    for scope, curs in (("main3", MAIN), ("NOAA", ("NOAA",))):
        S[ok][scope] = {"all_variants": tally(sel(current=curs, origin=ok, leeway="mix"))}
        for vk in VARIANTS:
            S[ok][scope][vk] = tally(sel(current=curs, origin=ok, leeway="mix", variant=vk))
        S[ok][scope]["by_width"] = {h: tally(sel(current=curs, origin=ok, leeway="mix", width_km=h)) for h in WIDTHS}
        S[ok][scope]["by_current"] = {c: tally(sel(current=c, origin=ok, leeway="mix")) for c in curs}
    S[ok]["single_leeway_main3"] = {lk: tally(sel(current=MAIN, origin=ok, leeway=lk)) for lk in ("0%", "1.2%", "3%")}
    # PLAN gate: base, drop_scene4, excl cluster all on the same side for every product/width/scramble/wind
    g = sel(current=MAIN, origin=ok, leeway="mix", variant=("base", "drop_scene4", "excl_s4_p2-5"))
    x = np.array([r["score"] for r in g])
    S[ok]["plan_gate"] = dict(n=len(x), gt_half=int((x > .5).sum()), lt_half=int((x < .5).sum()), eq_half=int((x == .5).sum()),
                              passes=bool((x > .5).all() or (x < .5).all()))
    # per-scene sign, base variant
    b = sel(current=MAIN, origin=ok, leeway="mix", variant="base")
    S[ok]["per_scene_base"] = {s: dict(n=len(b), gt_half=int(sum(r[f"scene{s}"] > .5 for r in b)), lt_half=int(sum(r[f"scene{s}"] < .5 for r in b)),
                                       median=float(np.median([r[f"scene{s}"] for r in b]))) for s in (1, 3, 4)}
    p = sel(current=MAIN, origin=ok, leeway="mix", variant="pool_4and5")
    S[ok]["per_scene_pool45"] = {s: dict(n=len(p), gt_half=int(sum(r[f"scene{s}"] > .5 for r in p)), lt_half=int(sum(r[f"scene{s}"] < .5 for r in p)),
                                         median=float(np.median([r[f"scene{s}"] for r in p]))) for s in (1, 2, 3, 4)}
    lr = np.array([r["max_abs_scene_log_ratio"] for r in sel(current=MAIN, origin=ok, leeway="mix")])
    ml = np.array([r["mean_log_ratio"] for r in sel(current=MAIN, origin=ok, leeway="mix")])
    S[ok]["density_ratio"] = dict(max_abs_scene_log_ratio=float(lr.max()), median_abs=float(np.median(lr)), mean_log_ratio_range=[float(ml.min()), float(ml.max())])

# variance vs literal weighting: max score difference
a = {tuple(r[k] for k in ("current", "wind", "scramble", "width_km", "leeway", "variant")): r["score"] for r in rows if r["origin"] == "mix_variance"}
b = {tuple(r[k] for k in ("current", "wind", "scramble", "width_km", "leeway", "variant")): r["score"] for r in rows if r["origin"] == "mix_literal"}
dif = np.array([abs(a[k] - b[k]) for k in a])
S["variance_vs_literal"] = dict(n=len(dif), max_abs_diff=float(dif.max()), n_differ=int((dif > 0).sum()),
                                n_side_change=int(sum((a[k] - .5) * (b[k] - .5) < 0 for k in a)))
# scramble reproducibility
k5 = ("current", "wind", "width_km", "origin", "leeway", "variant")
s0 = {tuple(r[k] for k in k5): r["score"] for r in rows if r["scramble"] == 0}
s1 = {tuple(r[k] for k in k5): r["score"] for r in rows if r["scramble"] == 1}
ds = np.array([abs(s0[k] - s1[k]) for k in s0])
S["scramble_pair"] = dict(n=len(ds), max_abs_diff=float(ds.max()), n_side_change=int(sum((s0[k] - .5) * (s1[k] - .5) < 0 for k in s0)))

# ---------- correlation of cases: how many distinct within-scene orderings? ----------
des = DES["base"]
orders = {}
for case in [c for c in E.files if c.split("_")[0] in MAIN]:
    for scr, h in itertools.product((0, 1), WIDTHS):
        ld = logdens(case, scr, h, ORIG["mix_variance"], LEE["mix"])
        key = tuple(tuple(np.argsort(np.argsort(ld[np.r_[d[0], d[2]]]))) for d in des.values())
        orders.setdefault(key, []).append((case, scr, h))
S["distinct_orderings_base_mix36"] = len(orders)
vec = []
for case in [c for c in E.files if c.split("_")[0] in MAIN]:
    for scr, h in itertools.product((0, 1), WIDTHS):
        ld = logdens(case, scr, h, ORIG["mix_variance"], LEE["mix"])
        v = []
        for s in (1, 3, 4):
            m = scene == s
            x = ld[m]; v.extend((x - x.mean()) / x.std())
        vec.append(v)
C = np.corrcoef(np.array(vec))
ev = np.linalg.eigvalsh(C)[::-1]
S["case_correlation36"] = dict(median_r=float(np.median(C[np.triu_indices(36, 1)])), min_r=float(C[np.triu_indices(36, 1)].min()),
                               participation_ratio=float(ev.sum() ** 2 / (ev ** 2).sum()), top_eig_share=float(ev[0] / ev.sum()))

# ---------- planarity of the predicted field inside each scene, and gradient azimuth ----------
plan = []
for case in [c for c in E.files if c.split("_")[0] in MAIN]:
    for scr, h in itertools.product((0, 1), WIDTHS):
        ld = logdens(case, scr, h, ORIG["mix_variance"], LEE["mix"])
        for s in (1, 2, 3, 4):
            m = scene == s
            x = (lon[m] - lon[m].mean()) * 111.32 * np.cos(np.radians(lat[m].mean())); y = (lat[m] - lat[m].mean()) * 110.9
            A = np.column_stack((x, y, np.ones(m.sum())))
            co, *_ = np.linalg.lstsq(A, ld[m], rcond=None)
            r2 = 1 - ((ld[m] - A @ co) ** 2).sum() / ((ld[m] - ld[m].mean()) ** 2).sum()
            plan.append(dict(case=case, scramble=scr, width_km=h, scene=s, r2=float(r2), up_gradient_azimuth_deg=float(np.degrees(np.arctan2(co[0], co[1])) % 360),
                             efold_km=float(1 / np.hypot(co[0], co[1])), range_log=float(np.ptp(ld[m]))))
with open(OUT / "planarity.csv", "w") as f:
    wr = csv.DictWriter(f, plan[0].keys()); wr.writeheader(); wr.writerows(plan)
S["planarity"] = {h: dict(min_r2=float(min(p["r2"] for p in plan if p["width_km"] == h)), median_r2=float(np.median([p["r2"] for p in plan if p["width_km"] == h])),
                          median_log_range=float(np.median([p["range_log"] for p in plan if p["width_km"] == h])),
                          max_log_range=float(max(p["range_log"] for p in plan if p["width_km"] == h))) for h in WIDTHS}
S["gradient_azimuth_by_scene"] = {s: dict(circ_mean=float(np.degrees(np.arctan2(np.mean([np.sin(np.radians(p["up_gradient_azimuth_deg"])) for p in plan if p["scene"] == s]),
                                                                         np.mean([np.cos(np.radians(p["up_gradient_azimuth_deg"])) for p in plan if p["scene"] == s]))) % 360),
                                          min=float(min(p["up_gradient_azimuth_deg"] for p in plan if p["scene"] == s)), max=float(max(p["up_gradient_azimuth_deg"] for p in plan if p["scene"] == s)))
                                  for s in (1, 2, 3, 4)}

# ---------- exact label-permutation reference (cluster units) for the base design, illustrative ----------
def perm_dist(ld, des):
    """exact distribution of the scene-mean score when the hi/lo labels are permuted among clusters within scene."""
    dists = []
    for s, d in des.items():
        hi, wh, lo, wl, nh, nl = d
        # cluster-level units: use cluster mean log density is not order-preserving; enumerate label swaps at row-cluster level
        idx = np.r_[hi, lo]
        # rebuild cluster ids over the union, respecting original within-class clusters
        cid = []; c = 0
        for arr, w in ((hi, wh), (lo, wl)):
            seen = {}
            for i, wi in zip(arr, w):
                size = int(round(1 / wi))
                # objects of same size cluster adjacent? recompute by linkage
                cid.append(None)
        # recompute clusters directly
        def cl(arr):
            lab = np.arange(len(arr))
            for a in range(len(arr)):
                for b in range(a + 1, len(arr)):
                    if G.inv(lon[arr[a]], lat[arr[a]], lon[arr[b]], lat[arr[b]])[2] <= 250:
                        lab[lab == lab[b]] = lab[a]
            return [arr[lab == u] for u in np.unique(lab)]
        units = cl(hi) + cl(lo); k = len(cl(hi))
        vals = []
        for comb in itertools.combinations(range(len(units)), k):
            H_ = [units[i] for i in comb]; L_ = [units[i] for i in range(len(units)) if i not in comb]
            hi2 = np.concatenate(H_); wh2 = np.concatenate([np.full(len(u), 1 / len(u)) for u in H_])
            lo2 = np.concatenate(L_); wl2 = np.concatenate([np.full(len(u), 1 / len(u)) for u in L_])
            vals.append(pair(ld, hi2, wh2, lo2, wl2))
        dists.append(np.array(vals))
    return dists


perm = {}
for case in ("HYCOM_R1", "BRAN2020_R1", "BRAN2023_R1"):
    ld = logdens(case, 0, 50, ORIG["mix_variance"], LEE["mix"])
    obs_sc, per = score(ld, DES["base"])
    dd = perm_dist(ld, DES["base"])
    tot = (dd[0][:, None, None] + dd[1][None, :, None] + dd[2][None, None, :]).ravel() / 3
    perm[case] = dict(observed=obs_sc, per_scene=per, n_labelings=[len(x) for x in dd], n_total=int(tot.size),
                      frac_ge_obs=float((tot >= obs_sc - 1e-12).mean()), frac_le_obs=float((tot <= obs_sc + 1e-12).mean()),
                      null_sd=float(tot.std()))
S["permutation_reference_base_w50_scr0"] = perm

# ---------- plume position relative to the scene windows ----------
fp = list(csv.DictReader(open(INP / "footprints.csv")))
from matplotlib.path import Path as MP  # noqa
plume = []
for case in E.files:
    e = E[case]                                              # lee, center, scr, i, 2
    w = (ORIG["mix_variance"][None, :, None, None] * np.ones(e.shape[:-1]) / (3 * 2 * e.shape[3])).ravel()
    ee = e.reshape(-1, 2)
    r = dict(case=case, mean_lon=float((w * ee[:, 0]).sum()), mean_lat=float((w * ee[:, 1]).sum()))
    for row in fp:
        poly = MP([(float(row[k + "_lon"]), float(row[k + "_lat"])) for k in ("NW", "NE", "SE", "SW")])
        r[f"mass_in_scene{row['scene']}"] = float(w[poly.contains_points(ee)].sum())
        cl_, ca = np.mean([float(row[k + "_lon"]) for k in ("NW", "NE", "SE", "SW")]), np.mean([float(row[k + "_lat"]) for k in ("NW", "NE", "SE", "SW")])
        r[f"centroid_to_scene{row['scene']}_km"] = float(G.inv(r["mean_lon"], r["mean_lat"], cl_, ca)[2] / 1000)
    plume.append(r)
with open(OUT / "plume_vs_scenes.csv", "w") as f:
    wr = csv.DictWriter(f, plume[0].keys()); wr.writeheader(); wr.writerows(plume)
inside = {}
for row in fp:
    poly = MP([(float(row[k + "_lon"]), float(row[k + "_lat"])) for k in ("NW", "NE", "SE", "SW")])
    m = scene == int(row["scene"])
    inside[row["scene"]] = [int(poly.contains_points(np.column_stack((lon[m], lat[m]))).sum()), int(m.sum())]
S["objects_inside_estimated_window"] = inside
S["grade_counts_by_scene"] = {int(s): {int(g): int(((scene == s) & (grade == g)).sum()) for g in range(1, 6)} for s in (1, 2, 3, 4)}
json.dump(S, open(OUT / "summary.json", "w"), indent=1)
print(json.dumps(S, indent=1))
