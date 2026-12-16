import os
"""Nominal-radius (5.5 km, c_ais 0.85) image-floor sweep 0..1 step 0.005 + bisection around leader transitions."""
import sys, json; sys.path.insert(0, ".")
from lib import *
S = surv_C(arm(5.5))
baseL = np.load(A + "/cache/baseC_labels.npy").reshape(10, -1)
base_lab = np.zeros(ny * nx, int)
for i in range(10): base_lab[baseL[i]] = i + 1
NORTH = lat2d.ravel() > -36.6     # leader family: Pleiades flank (north) vs Broken Ridge (south)
AREAS = [100, 250, 500, 1000, 1500, 2000, 2500, 3000]
dk = {k: [disk(*c, a) for a in AREAS] for k, c in {"C": (-35.707, 92.632), "B": (-37.740, 88.530)}.items()}
def state(eps, **kw):
    post = post_C(prior1, eps, S)
    pk, info = extract(post, return_all=True, **kw)
    pf = post.ravel()
    top = []
    for p in pk[:3]:
        d = describe(p, post); cnt = np.bincount(base_lab[p["cells"]], minlength=11)[1:]
        d["base_overlap"] = {int(j + 1): int(c) for j, c in enumerate(cnt) if c}
        d["mass_raw"] = p["mass_raw"]; top.append(d)
    lead = pk[0]
    fam = "N" if NORTH[lead["cells"]].mean() > 0.5 else "S"
    # best north and best south component (raw mass)
    bn = max((p for p in pk if NORTH[p["cells"]].mean() > 0.5), key=lambda p: p["mass_raw"], default=None)
    bs = max((p for p in pk if NORTH[p["cells"]].mean() <= 0.5), key=lambda p: p["mass_raw"], default=None)
    return {"eps": eps, "leader_family": fam, "top3": top, "info": info,
            "bestN": [bn["mass_raw"], bn["area"]] if bn else None, "bestS": [bs["mass_raw"], bs["area"]] if bs else None,
            "fixed10": [float(pf[baseL[i]].sum()) for i in range(10)],
            "diskC": [float(pf[d].sum()) for d in dk["C"]], "diskB": [float(pf[d].sum()) for d in dk["B"]]}, post, pk
grid_eps = [round(0.005 * i, 3) for i in range(201)]
rows = [state(e)[0] for e in grid_eps]
trans = []
for a, b in zip(rows[:-1], rows[1:]):
    if a["leader_family"] != b["leader_family"]:
        lo, hi = a["eps"], b["eps"]
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if state(mid)[0]["leader_family"] == a["leader_family"]: lo = mid
            else: hi = mid
        trans.append({"from": a["leader_family"], "to": b["leader_family"], "eps_lo": lo, "eps_hi": hi})
# also any jump discontinuities in best-S / best-N mass (merge events): fine sampling 0.0005 everywhere
fine = [round(0.0005 * i, 4) for i in range(2001)]
frows = [state(e)[0] for e in fine]
json.dump({"coarse": rows, "fine": frows, "transitions": trans}, open(A + "/out/s4_sweep.json", "w"))
print("transitions", trans)
print("eps  fam  leadMass leadArea | bestN mass/area | bestS mass/area | fixed1 fixed2 | diskC1000 diskB1000 | nkept")
for r in rows[::4] + [rows[-1]]:
    print(f"{r['eps']:.3f} {r['leader_family']} {r['top3'][0]['mass_raw']:.5f} {r['top3'][0]['area_km2']:7.1f} | {r['bestN'][0]:.5f} {r['bestN'][1]:7.1f} | {r['bestS'][0]:.5f} {r['bestS'][1]:7.1f} | {r['fixed10'][0]:.5f} {r['fixed10'][1]:.5f} | {r['diskC'][3]:.5f} {r['diskB'][3]:.5f} | {r['info']['n_kept']}")
# jumps
print("largest relative jumps of bestS / bestN mass between fine steps (0.0005):")
for key in ("bestS", "bestN"):
    m = np.array([r[key][0] for r in frows]); j = np.abs(np.diff(m)) / m[:-1]
    for i in np.argsort(-j)[:8]:
        print(key, fine[i], "->", fine[i + 1], f"{m[i]:.5f} -> {m[i+1]:.5f}", "area", round(frows[i][key][1], 1), "->", round(frows[i + 1][key][1], 1))
