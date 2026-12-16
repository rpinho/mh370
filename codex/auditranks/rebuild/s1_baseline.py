import os
import sys, json; sys.path.insert(0, ".")
from lib import *
out = {}
d = json.load(open(A + "/inputs/dstg_fig10_3_digitized.json"))
p_chk = prior_from_table(d["lat"], d["p"])
out["prior_rebuild_max_abs_diff"] = float(np.abs(p_chk - prior1).max())
for name, post, pub in [("Model_C", post_C(prior1, 0.05, surv_C(arm(5.5))), published("Model_C")),
                        ("Model_B", post_B(prior1, surv_B(arm(5.5))), published("Model_B"))]:
    pk, info = extract(post, return_all=True)
    rows = [describe(p, post) for p in pk[:10]]
    keys = ["lat_min", "lat_max", "lon_min", "lon_max", "centroid_lat", "centroid_lon", "area_km2", "posterior_mass"]
    maxd = {k: max(abs(rows[i][k] - float(pub[i][k])) for i in range(10)) for k in keys}
    out[name] = {"info": info, "regions": rows, "max_abs_discrepancy_vs_published": maxd,
                 "n_components_ge_15km2": len(pk), "mass_rank11": pk[10]["mass"] if len(pk) > 10 else None,
                 "top10_mass_sum": round(sum(p["mass_raw"] for p in pk[:10]), 5),
                 "posterior_in_c40": float(post[c40].sum())}
    print(name, info, "maxdiff", maxd)
    for i, r in enumerate(rows): print(i + 1, r)
    if name == "Model_C":
        np.save(A + "/cache/baseC_labels.npy", np.array([np.isin(np.arange(ny*nx), p["cells"]) for p in pk[:10]]).astype(bool).reshape(10, ny, nx))
        # cross-check with ORIGINAL run_model_c via lightweight shims
        class G: pass
        g = G(); g.shape = (ny, nx); g.cell_area_km2 = area; g.lat2d = lat2d; g.lon2d = lon2d; g.arc_dist_km = arc_dist; g.corridor_40nm = c40
        t = G(); t.slope_p90 = slope; t.tri_mean = tri; t.depth_mean = Z["depth_mean"]
        res = run_model_c(prior1, 0.95 * MIX + 0.05, g, t, sss, sas, atsb_outer, oi2018, arm(5.5))
        out["orig_code_vs_mine_posterior_max_abs"] = float(np.abs(res.posterior - post).max())
        out["orig_code_pockets_match_published"] = all(
            abs(res.pockets[i]["posterior_mass"] - float(pub[i]["posterior_mass"])) < 1e-9 and abs(res.pockets[i]["area_km2"] - float(pub[i]["area_km2"])) < 1e-9 for i in range(10))
        print("orig vs mine", out["orig_code_vs_mine_posterior_max_abs"], out["orig_code_pockets_match_published"])
json.dump(out, open(A + "/out/s1_baseline.json", "w"), indent=1)
