"""Run Full 40-Object (GA 2017/13 Exact 12+27=39 & All 70) March 23 Pleiades 1A Back-Drift.
ZERO X/social posts, ZERO external emails/outreach, ZERO GitHub pushes, ZERO Zenodo uploads.
"""
from __future__ import annotations

import json
from pathlib import Path
import time
from typing import Dict, List, Tuple
import numpy as np

from src.backdrift_engine import (
    BACKDRIFT_DAYS,
    BACKDRIFT_SECONDS,
    STOKES_COEFF,
    T_CRASH_UTC,
    T_PLEIADES_UTC,
    arc7_lon_for_lat,
    load_backdrift_fields,
    run_backward_ensemble,
    summarize_cloud_vs_targets,
)
from src.pleiades_catalog import (
    derive_scene_footprints,
    parse_ga_2017_13_catalog,
    sample_footprint_placebo,
)

WORK_DIR = Path(__file__).resolve().parent.parent
TOP10_JSON = Path(
    "../"
    "11_top10_holiday_pinpoint/results.json"
)

WINDAGE_GRID_PCT: Tuple[float, ...] = (0.0, 0.5, 1.0, 1.5, 2.0)
LEEWAY_GRID_DEG: Tuple[float, ...] = (0.0, -15.0)
N_PARTICLES_PER_OBJ = 2000


def load_targets() -> List[Dict]:
    """Load MH370-H01..H10 from Worker 11 plus 37.36S Zero-Loiter & CSIRO 2017 benchmarks."""
    d = json.loads(TOP10_JSON.read_text(encoding="utf-8"))
    targets: List[Dict] = []
    for t in d["top10_targets"]:
        targets.append(
            {
                "target_id": t["target_id"],
                "hypothesis": t["hypothesis"],
                "centroid_lat": float(t["centroid_lat"]),
                "centroid_lon": float(t["centroid_lon"]),
                "arc_offset_nm": float(t["arc_offset_nm"]),
                "bbox": [float(x) for x in t["bbox"]],
                "joint_score_integrated": float(t["joint_score_integrated"]),
            }
        )
    # Add explicit 37.36S Zero-Loiter fuel optimum on the exact 7th Arc
    targets.append(
        {
            "target_id": "ZERO_LOITER_3736S",
            "hypothesis": "Diamantina Zero-Loiter Benchmark",
            "centroid_lat": -37.36,
            "centroid_lon": float(arc7_lon_for_lat(-37.36)),
            "arc_offset_nm": 0.0,
            "bbox": None,
            "joint_score_integrated": None,
        }
    )
    # Add CSIRO 2017 Part III primary point (-35.6, 92.8) as prior-art benchmark
    targets.append(
        {
            "target_id": "CSIRO_2017_356S",
            "hypothesis": "CSIRO 2017 Part III Benchmark",
            "centroid_lat": -35.60,
            "centroid_lon": 92.80,
            "arc_offset_nm": 0.0,
            "bbox": None,
            "joint_score_integrated": None,
        }
    )
    return targets


def run_grid_suite(
    start_lats: np.ndarray,
    start_lons: np.ndarray,
    subset_indices: Dict[str, np.ndarray],
    fields,
    targets: List[Dict],
    current_source: str = "soda",
    wind_mode: str = "ascat_filled_monthly",
    stokes_coeff: float = STOKES_COEFF,
    n_particles: int = N_PARTICLES_PER_OBJ,
    base_seed: int = 20140323,
) -> Dict:
    """Run all 10 (windage, leeway) points and return per-point + pooled ensemble summaries."""
    per_param: List[Dict] = []
    pooled_lats: Dict[str, List[np.ndarray]] = {k: [] for k in subset_indices}
    pooled_lons: Dict[str, List[np.ndarray]] = {k: [] for k in subset_indices}

    p_idx = 0
    for w_pct in WINDAGE_GRID_PCT:
        for lee_deg in LEEWAY_GRID_DEG:
            p_idx += 1
            end_lat, end_lon = run_backward_ensemble(
                start_lats=start_lats,
                start_lons=start_lons,
                fields=fields,
                windage_pct=w_pct,
                leeway_deg=lee_deg,
                n_particles_per_obj=n_particles,
                dt_hours=6.0,
                stokes_coeff=stokes_coeff,
                current_source=current_source,
                wind_mode=wind_mode,
                seed=base_seed + p_idx * 101,
            )
            entry = {
                "windage_pct": w_pct,
                "leeway_deg": lee_deg,
                "subsets": {},
            }
            for sub_name, idx in subset_indices.items():
                sub_lat = end_lat[idx]
                sub_lon = end_lon[idx]
                entry["subsets"][sub_name] = summarize_cloud_vs_targets(
                    sub_lat, sub_lon, targets
                )
                pooled_lats[sub_name].append(sub_lat.ravel())
                pooled_lons[sub_name].append(sub_lon.ravel())
            per_param.append(entry)

    ensemble_pooled: Dict[str, Dict] = {}
    for sub_name in subset_indices:
        all_la = np.concatenate(pooled_lats[sub_name])
        all_lo = np.concatenate(pooled_lons[sub_name])
        ensemble_pooled[sub_name] = summarize_cloud_vs_targets(all_la, all_lo, targets)

    return {
        "current_source": current_source,
        "wind_mode": wind_mode,
        "stokes_coeff": stokes_coeff,
        "n_particles_per_obj": n_particles,
        "n_param_points": len(per_param),
        "per_param": per_param,
        "ensemble_pooled": ensemble_pooled,
    }


def compute_placebo_lift(real_summary: Dict, placebo_summary: Dict) -> Dict:
    """Compare real object back-drift convergence vs uniform 4-footprint placebo."""
    real_by_id = {t["target_id"]: t for t in real_summary["targets"]}
    plac_by_id = {t["target_id"]: t for t in placebo_summary["targets"]}

    real_area_1sig = np.pi * real_summary["sd_lat_km"] * real_summary["sd_lon_km"]
    plac_area_1sig = np.pi * placebo_summary["sd_lat_km"] * placebo_summary["sd_lon_km"]
    spread_reduction_pct = float(100.0 * (1.0 - real_area_1sig / plac_area_1sig))

    arc15_lift = (
        real_summary["frac_within_15nm_arc7"] / placebo_summary["frac_within_15nm_arc7"]
        if placebo_summary["frac_within_15nm_arc7"] > 0
        else None
    )

    target_lifts = {}
    for tid, rt in real_by_id.items():
        pt = plac_by_id[tid]
        kde_lift = (
            rt["kde_density_per_km2"] / pt["kde_density_per_km2"]
            if pt["kde_density_per_km2"] > 0
            else None
        )
        target_lifts[tid] = {
            "real_dist_km": rt["centroid_dist_km"],
            "placebo_dist_km": pt["centroid_dist_km"],
            "dist_improvement_km": float(pt["centroid_dist_km"] - rt["centroid_dist_km"]),
            "real_kde_per_km2": rt["kde_density_per_km2"],
            "placebo_kde_per_km2": pt["kde_density_per_km2"],
            "kde_lift_ratio": float(kde_lift) if kde_lift is not None else None,
            "real_frac_50km": rt["frac_within_50km"],
            "placebo_frac_50km": pt["frac_within_50km"],
        }

    return {
        "real_1sigma_area_km2": float(real_area_1sig),
        "placebo_1sigma_area_km2": float(plac_area_1sig),
        "spread_area_reduction_pct": spread_reduction_pct,
        "real_frac_within_15nm_arc7": real_summary["frac_within_15nm_arc7"],
        "placebo_frac_within_15nm_arc7": placebo_summary["frac_within_15nm_arc7"],
        "arc15_lift_ratio": float(arc15_lift) if arc15_lift is not None else None,
        "target_lifts": target_lifts,
    }


def main() -> None:
    t0 = time.time()
    objects = parse_ga_2017_13_catalog()
    footprints = derive_scene_footprints(objects)
    targets = load_targets()
    fields = load_backdrift_fields(include_daily_ncep=True)

    start_lats = np.array([o.lat for o in objects], dtype=np.float64)
    start_lons = np.array([o.lon for o in objects], dtype=np.float64)

    idx_cat5 = np.array([i for i, o in enumerate(objects) if o.origin_rating == 5], dtype=int)
    idx_cat45 = np.array([i for i, o in enumerate(objects) if o.origin_rating in (4, 5)], dtype=int)
    idx_all70 = np.arange(len(objects), dtype=int)
    idx_phr4_cat5 = np.array(
        [i for i, o in enumerate(objects) if o.scene == "PHR_4" and o.origin_rating == 5],
        dtype=int,
    )
    subset_indices = {
        "cat5_12": idx_cat5,
        "cat45_39": idx_cat45,
        "all70": idx_all70,
        "phr4_cat5_9": idx_phr4_cat5,
    }

    print(f"Loaded {len(objects)} GA 2017/13 objects: Cat-5={len(idx_cat5)}, Cat-4+5={len(idx_cat45)}, PHR_4 Cat-5={len(idx_phr4_cat5)}")

    # 1. PRIMARY MODEL: SODA 3.3.1 + Claude gap-filled ASCAT+NCEP monthly winds + GDP Kh + 1.2% Stokes
    print("Running Primary Model (SODA 3.3.1 + ASCAT+NCEP filled monthly, 10 param pts x 70 obj x 2000 particles)...")
    primary = run_grid_suite(
        start_lats, start_lons, subset_indices, fields, targets,
        current_source="soda", wind_mode="ascat_filled_monthly", stokes_coeff=STOKES_COEFF,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20140323,
    )

    # 2. PLACEBO A: 40 uniform random points across the 4 equal-area footprints (10 per scene)
    print("Running Placebo A (40 uniform random points across PHR_1..PHR_4, 10/scene)...")
    plac_unif_pts = sample_footprint_placebo(
        footprints, {"PHR_1": 10, "PHR_2": 10, "PHR_3": 10, "PHR_4": 10}, seed=20261214
    )
    p_u_lat = np.array([p[1] for p in plac_unif_pts], dtype=np.float64)
    p_u_lon = np.array([p[2] for p in plac_unif_pts], dtype=np.float64)
    placebo_uniform_40 = run_grid_suite(
        p_u_lat, p_u_lon, {"placebo_uniform_40": np.arange(40, dtype=int)}, fields, targets,
        current_source="soda", wind_mode="ascat_filled_monthly", stokes_coeff=STOKES_COEFF,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20261214,
    )

    # 3. PLACEBO B: 39 random points stratified by observed Cat-4+5 scene counts [3, 6, 3, 27]
    print("Running Placebo B (39 scene-stratified random points matching PHR_1..4 Cat-4+5 counts)...")
    cat45_scene_counts = {
        sc: sum(1 for o in objects if o.scene == sc and o.origin_rating in (4, 5))
        for sc in ("PHR_1", "PHR_2", "PHR_3", "PHR_4")
    }
    plac_strat_pts = sample_footprint_placebo(footprints, cat45_scene_counts, seed=20261215)
    p_s_lat = np.array([p[1] for p in plac_strat_pts], dtype=np.float64)
    p_s_lon = np.array([p[2] for p in plac_strat_pts], dtype=np.float64)
    placebo_stratified_39 = run_grid_suite(
        p_s_lat, p_s_lon, {"placebo_stratified_39": np.arange(len(plac_strat_pts), dtype=int)}, fields, targets,
        current_source="soda", wind_mode="ascat_filled_monthly", stokes_coeff=STOKES_COEFF,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20261215,
    )

    # 4. SENSITIVITY 1: SODA 3.3.1 + ASCAT+NCEP filled + Daily NCEP Mar 8-23 Synoptic Anomaly (39 Cat-4+5 objects)
    print("Running Sensitivity 1 (SODA 3.3.1 + ASCAT+NCEP + Daily NCEP Mar 8-23 synoptic winds)...", flush=True)
    lat_45 = start_lats[idx_cat45]
    lon_45 = start_lons[idx_cat45]
    sub_idx_45 = {
        "cat5_12": np.array([i for i, orig_i in enumerate(idx_cat45) if objects[orig_i].origin_rating == 5], dtype=int),
        "cat45_39": np.arange(len(idx_cat45), dtype=int),
    }
    sens_daily_ncep = run_grid_suite(
        lat_45, lon_45, sub_idx_45, fields, targets,
        current_source="soda", wind_mode="ascat_plus_ncep_daily", stokes_coeff=STOKES_COEFF,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20140324,
    )

    # 5. SENSITIVITY 2: NOAA GDP March Climatology Currents + ASCAT+NCEP filled winds
    print("Running Sensitivity 2 (NOAA GDP March undrogued currents + ASCAT+NCEP filled)...", flush=True)
    sens_gdp_clim = run_grid_suite(
        lat_45, lon_45, sub_idx_45, fields, targets,
        current_source="gdp", wind_mode="ascat_filled_monthly", stokes_coeff=STOKES_COEFF,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20140325,
    )

    # 6. SENSITIVITY 3: SODA 3.3.1 + ASCAT+NCEP filled, Stokes = 0.0% (pure windage)
    print("Running Sensitivity 3 (SODA 3.3.1 + ASCAT+NCEP filled, Stokes = 0.0%)...", flush=True)
    sens_no_stokes = run_grid_suite(
        lat_45, lon_45, sub_idx_45, fields, targets,
        current_source="soda", wind_mode="ascat_filled_monthly", stokes_coeff=0.0,
        n_particles=N_PARTICLES_PER_OBJ, base_seed=20140326,
    )

    # Placebo lift comparisons
    placebo_lifts = {
        "cat5_12_vs_uniform_40": compute_placebo_lift(
            primary["ensemble_pooled"]["cat5_12"],
            placebo_uniform_40["ensemble_pooled"]["placebo_uniform_40"],
        ),
        "cat45_39_vs_uniform_40": compute_placebo_lift(
            primary["ensemble_pooled"]["cat45_39"],
            placebo_uniform_40["ensemble_pooled"]["placebo_uniform_40"],
        ),
        "cat45_39_vs_stratified_39": compute_placebo_lift(
            primary["ensemble_pooled"]["cat45_39"],
            placebo_stratified_39["ensemble_pooled"]["placebo_stratified_39"],
        ),
    }

    results = {
        "metadata": {
            "social_embargo": True,
            "embargo_notice": "HARD MH370 SOCIAL EMBARGO: strictly local and private research only.",
            "source_report": "Geoscience Australia Record 2017/13 (Minchin et al., 2017; eCat 111041)",
            "catalog_audit_note": (
                "Official GA Record 2017/13 Tables 1-4 contain exactly 70 objects: "
                "12 Rating-5 ('probably man-made') + 27 Rating-4 ('possible man-made') = 39 man-made candidates "
                "(secondary press summaries often misquoted 12+28=40), plus 17 Rating-3, 12 Rating-2, 2 Rating-1. "
                "Table 2 PHR_2 Point 12^ had a printed lat/lon column swap (91.29775, -35.275048), corrected here."
            ),
            "t_pleiades_utc": T_PLEIADES_UTC.isoformat(),
            "t_crash_utc": T_CRASH_UTC.isoformat(),
            "backdrift_days": BACKDRIFT_DAYS,
            "backdrift_seconds": BACKDRIFT_SECONDS,
            "windage_grid_pct": list(WINDAGE_GRID_PCT),
            "leeway_grid_deg": list(LEEWAY_GRID_DEG),
            "n_particles_per_obj": N_PARTICLES_PER_OBJ,
            "stokes_coeff_primary": STOKES_COEFF,
            "runtime_seconds": round(time.time() - t0, 2),
        },
        "catalog_summary": {
            "n_total": len(objects),
            "n_cat5": len(idx_cat5),
            "n_cat4": int(sum(1 for o in objects if o.origin_rating == 4)),
            "n_cat45": len(idx_cat45),
            "cat45_by_scene": cat45_scene_counts,
            "swapped_ga_pdf_objects": [o.obj_id for o in objects if o.ga_pdf_latlon_swapped],
        },
        "scene_footprints": {k: v.to_dict() for k, v in footprints.items()},
        "objects": [o.to_dict() for o in objects],
        "primary_soda_ascat_monthly": primary,
        "placebo_uniform_40": placebo_uniform_40,
        "placebo_stratified_39": placebo_stratified_39,
        "placebo_lifts": placebo_lifts,
        "sensitivity_daily_ncep_synoptic": sens_daily_ncep,
        "sensitivity_gdp_march_currents": sens_gdp_clim,
        "sensitivity_no_stokes": sens_no_stokes,
    }

    out_json = WORK_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nSaved {out_json} in {time.time() - t0:.1f}s")

    # Print crisp executive diagnostic tables
    for label, sub in [
        ("PRIMARY Cat-5 (12 prob man-made)", primary["ensemble_pooled"]["cat5_12"]),
        ("PRIMARY Cat-4+5 (39 man-made)", primary["ensemble_pooled"]["cat45_39"]),
        ("PRIMARY All 70 objects", primary["ensemble_pooled"]["all70"]),
        ("PLACEBO Uniform 40 (10/scene)", placebo_uniform_40["ensemble_pooled"]["placebo_uniform_40"]),
        ("SENS Daily NCEP Cat-5 (12)", sens_daily_ncep["ensemble_pooled"]["cat5_12"]),
        ("SENS Daily NCEP Cat-4+5 (39)", sens_daily_ncep["ensemble_pooled"]["cat45_39"]),
        ("SENS GDP March Cat-5 (12)", sens_gdp_clim["ensemble_pooled"]["cat5_12"]),
        ("SENS GDP March Cat-4+5 (39)", sens_gdp_clim["ensemble_pooled"]["cat45_39"]),
        ("SENS No-Stokes Cat-5 (12)", sens_no_stokes["ensemble_pooled"]["cat5_12"]),
    ]:
        print(
            f"\n=== {label} ===\n"
            f"  Mar 8 Origin Mean: ({sub['origin_mean_lat']:.3f}, {sub['origin_mean_lon']:.3f}) | "
            f"Median: ({sub['origin_median_lat']:.3f}, {sub['origin_median_lon']:.3f})\n"
            f"  1σ spread: ({sub['sd_lat_km']:.1f} km N-S, {sub['sd_lon_km']:.1f} km E-W) | "
            f"7th Arc offset: {sub['mean_arc_offset_nm']:+.1f} NM | "
            f"Within ±15 NM: {100*sub['frac_within_15nm_arc7']:.2f}% | "
            f"Arc-cond lat: {sub['arc7_conditioned_lat_mean']:.2f}° ± {sub['arc7_conditioned_lat_sd']:.2f}°\n"
            f"  Best by KDE: {sub['best_target_by_kde']} | Best by Dist: {sub['best_target_by_dist']}"
        )
        ranked = sorted(sub["targets"], key=lambda x: x["kde_density_per_km2"], reverse=True)
        for r in ranked[:6]:
            bf = f"{r['bf_vs_3736s']:.1f}x" if r["bf_vs_3736s"] is not None else "N/A"
            print(
                f"    {r['target_id']:18s} | dist={r['centroid_dist_km']:5.1f} km | "
                f"<50km={100*r['frac_within_50km']:5.2f}% | <100km={100*r['frac_within_100km']:5.2f}% | "
                f"KDE={r['kde_density_per_km2']:.3e} | vs37.36S={bf}"
            )
        ref = next(x for x in sub["targets"] if x["target_id"] == "ZERO_LOITER_3736S")
        print(
            f"    {ref['target_id']:18s} | dist={ref['centroid_dist_km']:5.1f} km | "
            f"<50km={100*ref['frac_within_50km']:5.2f}% | <100km={100*ref['frac_within_100km']:5.2f}% | "
            f"KDE={ref['kde_density_per_km2']:.3e}"
        )


if __name__ == "__main__":
    main()
