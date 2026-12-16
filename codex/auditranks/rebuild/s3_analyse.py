import os
import sys, json; sys.path.insert(0, ".")
import numpy as np
from scipy.stats import kendalltau
A = "."
D = np.load(A + "/out/s2_draws.npz"); N = 2000
AREAS = [100, 250, 500, 1000, 1500, 2000, 2500, 3000]
out = {"N": N, "draw_ranges": {k: [float(D[k].min()), float(D[k].max())] for k in ("r", "eps", "c_ais")},
       "disk_actual_area_C": D["disk_actual_area_C"].tolist(), "disk_actual_area_B": D["disk_actual_area_B"].tolist()}
for k in ("interp", "exact"):
    o = {}
    fx = D[f"{k}_fixed"]                               # (N,10)
    fr = np.round(fx, 5)
    order = np.argsort(-fr, axis=1, kind="stable")     # original rounding + stable sort
    o["fixed_leader_is_base1"] = int((order[:, 0] == 0).sum())
    o["fixed_leader_counts"] = {int(a) + 1: int(b) for a, b in zip(*np.unique(order[:, 0], return_counts=True))}
    o["fixed_full_order_identical"] = int((order == np.arange(10)).all(1).sum())
    o["fixed_top2_identical"] = int((order[:, :2] == [0, 1]).all(1).sum())
    o["fixed_top3_identical"] = int((order[:, :3] == [0, 1, 2]).all(1).sum())
    o["fixed_top5_identical"] = int((order[:, :5] == np.arange(5)).all(1).sum())
    taus = np.array([kendalltau(np.arange(10), -fx[i]).statistic for i in range(N)])
    o["fixed_kendall_tau_min_med_max"] = [float(taus.min()), float(np.median(taus)), float(taus.max())]
    ranks = np.argsort(order, axis=1) + 1              # rank of each baseline region
    o["fixed_rank_min_max_per_region"] = [[int(ranks[:, j].min()), int(ranks[:, j].max())] for j in range(10)]
    o["fixed_rank_retained_per_region"] = [int((ranks[:, j] == j + 1).sum()) for j in range(10)]
    o["fixed_mass_p05_50_95_per_region"] = [[round(float(x), 5) for x in np.percentile(fx[:, j], [5, 50, 95])] for j in range(10)]
    o["fixed_ratio_1_over_2_min_med_max"] = [float(x) for x in np.percentile(fx[:, 0] / np.delete(fx, 0, 1).max(1), [0, 50, 100])]
    # re-extracted
    jac = D[f"{k}_jac"]; ov = D[f"{k}_ov"]            # (N,10 new,10 base)
    lead_best = jac[:, 0, :].argmax(1)
    o["new_leader_bestmatch_base_counts"] = {int(a) + 1: int(b) for a, b in zip(*np.unique(lead_best, return_counts=True))}
    o["new_leader_overlaps_base1_cells>0"] = int((ov[:, 0, 0] > 0).sum())
    o["new_leader_jaccard_with_base1_min_p05_med_max"] = [float(x) for x in np.percentile(jac[:, 0, 0], [0, 5, 50, 100])]
    o["new_leader_jaccard_ge_0.5"] = int((jac[:, 0, 0] >= 0.5).sum())
    na = D[f"{k}_new_area"]; nm = D[f"{k}_new_mass_raw"]
    o["new_leader_area_min_p05_med_p95_max"] = [float(x) for x in np.percentile(na[:, 0], [0, 5, 50, 95, 100])]
    o["new_leader_mass_min_p05_med_p95_max"] = [float(x) for x in np.percentile(nm[:, 0], [0, 5, 50, 95, 100])]
    o["new_ratio_1_over_2_min_med_max"] = [float(x) for x in np.percentile(nm[:, 0] / nm[:, 1], [0, 50, 100])]
    # does base #1 absorb other baseline regions (merging)?
    o["new_leader_absorbs_other_base_regions_draws"] = int((ov[:, 0, 1:] > 0).any(1).sum())
    o["new_leader_absorbs_by_region"] = [int((ov[:, 0, j] > 0).sum()) for j in range(10)]
    # same-rank one-to-one identity (Jaccard>=0.5 at the same rank)
    same = np.array([[jac[i, j, j] >= 0.5 for j in range(10)] for i in range(N)])
    o["new_same_rank_jac>=0.5_per_rank"] = same.sum(0).tolist()
    o["new_all10_same_rank_jac>=0.5"] = int(same.all(1).sum())
    o["new_top3_same_rank_jac>=0.5"] = int(same[:, :3].all(1).sum())
    o["new_rank2_bestmatch_base_counts"] = {int(a) + 1: int(b) for a, b in zip(*np.unique(np.where(jac[:, 1, :].max(1) > 0, jac[:, 1, :].argmax(1), -2), return_counts=True))}
    # base regions with any jac>=0.5 match anywhere in new top10
    o["base_region_has_match_jac>=0.5_anywhere_in_top10"] = (jac >= 0.5).any(1).sum(0).tolist()
    o["n_base_regions_matched_min_med_max"] = [int(x) for x in np.percentile((jac >= 0.5).any(1).sum(1), [0, 50, 100])]
    o["n_kept_components_min_med_max"] = [int(x) for x in np.percentile(D[f"{k}_n_kept"], [0, 50, 100])]
    # disks
    for tag, key in [("ModelC_posterior", "diskC"), ("ModelC_posterior_clipped40NM", "diskCclip"), ("ModelB_posterior", "diskB")]:
        d = D[f"{k}_{key}"]                             # (N, 2 [C-centre, B-centre], 8)
        o[f"disk_{tag}"] = {str(a): {"C_centre_wins": int((d[:, 0, j] > d[:, 1, j]).sum()),
                                     "B_centre_wins": int((d[:, 1, j] > d[:, 0, j]).sum()),
                                     "ratio_C_over_B_min_med_max": [round(float(x), 3) for x in np.percentile(d[:, 0, j] / d[:, 1, j], [0, 50, 100])],
                                     "C_mass_med": round(float(np.median(d[:, 0, j])), 5), "B_mass_med": round(float(np.median(d[:, 1, j])), 5)}
                            for j, a in enumerate(AREAS)}
    out[k] = o
# interp vs exact discrepancies
out["interp_vs_exact"] = {
    "TV_posterior_min_med_max": [float(x) for x in np.percentile(D["tv_interp_vs_exact"], [0, 50, 100])],
    "max_abs_fixed_mass_diff": float(np.abs(D["interp_fixed"] - D["exact_fixed"]).max()),
    "max_abs_fixed_mass_diff_region1": float(np.abs(D["interp_fixed"][:, 0] - D["exact_fixed"][:, 0]).max()),
    "max_abs_new_leader_mass_diff": float(np.abs(D["interp_new_mass_raw"][:, 0] - D["exact_new_mass_raw"][:, 0]).max()),
    "max_abs_new_leader_area_diff_km2": float(np.abs(D["interp_new_area"][:, 0] - D["exact_new_area"][:, 0]).max()),
    "max_abs_disk_mass_diff": float(np.abs(D["interp_diskC"] - D["exact_diskC"]).max()),
    "fixed_order_differs_draws": int((np.argsort(-np.round(D["interp_fixed"], 5), 1, kind="stable") != np.argsort(-np.round(D["exact_fixed"], 5), 1, kind="stable")).any(1).sum()),
    "new_top10_mass_vector_differs_draws": int((~np.isclose(D["interp_new_mass"], D["exact_new_mass"], atol=1e-9, equal_nan=True)).any(1).sum()),
    "leader_identity_differs_draws": int((D["interp_jac"][:, 0, :].argmax(1) != D["exact_jac"][:, 0, :].argmax(1)).sum()),
    "disk_winner_differs_any_area_draws": int((((D["interp_diskC"][:, 0] > D["interp_diskC"][:, 1]) != (D["exact_diskC"][:, 0] > D["exact_diskC"][:, 1])).any(1)).sum()),
}
json.dump(out, open(A + "/out/s3_draw_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
