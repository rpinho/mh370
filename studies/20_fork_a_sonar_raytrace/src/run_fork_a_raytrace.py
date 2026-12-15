"""Run 3D Geometric SSS Ray-Tracing across Top-4 Fork A targets (MH370-H01..H04).

MH370 Wave 3 Worker 6 computation. No social-media posts about MH370 until the owner's go-ahead.
Outputs:
  - results.json
  - blind_pockets.geojson
"""

from __future__ import annotations

import json
import os
import time
from typing import Dict, List

import numpy as np
from rasterio.warp import Resampling, reproject

from sonar_raytrace import (
    UTM_46S_EPSG,
    SonarConfig,
    extract_blind_pockets,
    rasterize_target_polygon,
    reproject_dem_to_utm,
    trace_parallel_survey,
)

BASE_DIR = "../20_fork_a_sonar_raytrace"
DATA_DIR = os.path.join(BASE_DIR, "data")
TARGETS_GEOJSON = "../11_top10_holiday_pinpoint/nci_iy57_check_targets.geojson"
AUSSEABED_DIR = "<LOCAL_DATA_DIR>"

TARGET_IDS = ["MH370-H01", "MH370-H02", "MH370-H03", "MH370-H04"]
TARGET_AUSSEABED_TIF = {
    "MH370-H01": os.path.join(AUSSEABED_DIR, "bathy_S34_35.tif"),
    "MH370-H02": os.path.join(AUSSEABED_DIR, "bathy_S35_36.tif"),
    "MH370-H03": os.path.join(AUSSEABED_DIR, "bathy_S35_36.tif"),
    "MH370-H04": os.path.join(AUSSEABED_DIR, "bathy_S34_35.tif"),
}


def compute_slope_stats(dem: np.ndarray, res_m: float, mask: np.ndarray) -> dict:
    gy, gx = np.gradient(dem, res_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    s = slope_deg[mask]
    z = dem[mask]
    return {
        "depth_shallowest_m": round(float(np.max(z)), 1),
        "depth_deepest_m": round(float(np.min(z)), 1),
        "relief_m": round(float(np.max(z) - np.min(z)), 1),
        "mean_slope_deg": round(float(np.mean(s)), 2),
        "p95_slope_deg": round(float(np.percentile(s, 95)), 2),
        "max_slope_deg": round(float(np.max(s)), 2),
    }


def evaluate_dem_for_target(
    dem: np.ndarray,
    transform,
    target_mask: np.ndarray,
    cfg: SonarConfig,
    phases_m: List[float] = [0.0, 350.0, 700.0, 1050.0],
    extract_pockets: bool = True,
) -> dict:
    pix_area_km2 = abs(transform.a * transform.e) / 1e6
    n_target = int(np.sum(target_mask))
    total_area_km2 = n_target * pix_area_km2

    # 1. Single-pass 040/220 deg T (1,400 m spacing) across 4 phases
    sp_par_blind_pct = []
    sp_par_terrain_pct = []
    sp_par_nadir_pct = []
    sp_par_masks = {}

    for ph in phases_m:
        res = trace_parallel_survey(
            dem, transform, target_mask, cfg.azimuth_parallel_deg, cfg, phase_offset_m=ph
        )
        sp_par_masks[ph] = res
        sp_par_blind_pct.append(float(np.sum(res["blind_total"]) / n_target * 100.0))
        sp_par_terrain_pct.append(float(np.sum(res["terrain_shadow"]) / n_target * 100.0))
        sp_par_nadir_pct.append(float(np.sum(res["nadir_blind"]) / n_target * 100.0))

    # 2. Strict unidirectional look (starboard SE 130T only vs port NW 310T only, 700 m spacing so every pixel is in-swath from 1 side)
    cfg_dense = SonarConfig(**{**cfg.__dict__, "line_spacing_m": 700.0})
    res_se_only = trace_parallel_survey(
        dem, transform, target_mask, cfg.azimuth_parallel_deg, cfg_dense, phase_offset_m=0.0, look_side="starboard"
    )
    res_nw_only = trace_parallel_survey(
        dem, transform, target_mask, cfg.azimuth_parallel_deg, cfg_dense, phase_offset_m=0.0, look_side="port"
    )
    se_only_blind_pct = float(np.sum(res_se_only["blind_total"]) / n_target * 100.0)
    nw_only_blind_pct = float(np.sum(res_nw_only["blind_total"]) / n_target * 100.0)

    # 3. Dual-look opposite-heading 040/220 deg T (pass 1 at ph, pass 2 at ph + 700 m)
    dual_par_pairs = [(0.0, 700.0), (350.0, 1050.0)]
    dual_par_blind_pct = []
    dual_par_masks = []
    for p1, p2 in dual_par_pairs:
        illum = sp_par_masks[p1]["illuminated"] | sp_par_masks[p2]["illuminated"]
        blind = target_mask & (~illum)
        dual_par_masks.append(blind)
        dual_par_blind_pct.append(float(np.sum(blind) / n_target * 100.0))

    # Phase-invariant dual-look blind mask (blind under BOTH (0,700) and (350,1050))
    dual_par_invariant = dual_par_masks[0] & dual_par_masks[1]
    dual_par_invariant_pct = float(np.sum(dual_par_invariant) / n_target * 100.0)

    # 4. Orthogonal infill 130/310 deg T (1,400 m spacing, single-pass & dual-look)
    sp_orth_masks = {}
    sp_orth_blind_pct = []
    for ph in [0.0, 700.0]:
        res = trace_parallel_survey(
            dem, transform, target_mask, cfg.azimuth_orthogonal_deg, cfg, phase_offset_m=ph
        )
        sp_orth_masks[ph] = res
        sp_orth_blind_pct.append(float(np.sum(res["blind_total"]) / n_target * 100.0))

    dual_orth_illum = sp_orth_masks[0.0]["illuminated"] | sp_orth_masks[700.0]["illuminated"]
    dual_orth_blind = target_mask & (~dual_orth_illum)
    dual_orth_blind_pct = float(np.sum(dual_orth_blind) / n_target * 100.0)

    # 5. Combined: Dual-look 040/220 + Single-pass 130/310, and Quad-look (Dual 040/220 + Dual 130/310)
    dual_par_plus_sp_orth_blind = dual_par_masks[0] & sp_orth_masks[0.0]["blind_total"]
    quad_look_blind = dual_par_masks[0] & dual_orth_blind
    dual_par_plus_sp_orth_pct = float(np.sum(dual_par_plus_sp_orth_blind) / n_target * 100.0)
    quad_look_blind_pct = float(np.sum(quad_look_blind) / n_target * 100.0)

    # 5b. Realistic downward-looking SSS transducer horizon (z_target <= z_fish)
    sp_hor_pct = []
    sp_hor_masks = {}
    for ph in phases_m:
        rh = trace_parallel_survey(
            dem, transform, target_mask, cfg.azimuth_parallel_deg, cfg,
            phase_offset_m=ph, enforce_horizon=True
        )
        sp_hor_masks[ph] = rh
        sp_hor_pct.append(float(np.sum(rh["blind_total"]) / n_target * 100.0))
    dual_hor_pct = []
    for p1, p2 in dual_par_pairs:
        illum_h = sp_hor_masks[p1]["illuminated"] | sp_hor_masks[p2]["illuminated"]
        dual_hor_pct.append(float(np.sum(target_mask & (~illum_h)) / n_target * 100.0))

    # Canonical summary metrics
    sp_mean = float(np.mean(sp_par_blind_pct))
    sp_std = float(np.std(sp_par_blind_pct))
    sp_terr_mean = float(np.mean(sp_par_terrain_pct))
    sp_nadir_mean = float(np.mean(sp_par_nadir_pct))
    dual_mean = float(np.mean(dual_par_blind_pct))
    dual_std = float(np.std(dual_par_blind_pct))
    orth_sp_mean = float(np.mean(sp_orth_blind_pct))

    out = {
        "n_target_pixels": n_target,
        "pixel_res_m": round(float(abs(transform.a)), 1),
        "total_area_km2": round(total_area_km2, 3),
        "single_pass_parallel_040T": {
            "blind_pct_mean": round(sp_mean, 2),
            "blind_pct_std": round(sp_std, 2),
            "blind_area_km2_mean": round(total_area_km2 * sp_mean / 100.0, 3),
            "terrain_shadow_pct_mean": round(sp_terr_mean, 2),
            "terrain_shadow_km2_mean": round(total_area_km2 * sp_terr_mean / 100.0, 3),
            "nadir_blind_pct_mean": round(sp_nadir_mean, 2),
            "nadir_blind_km2_mean": round(total_area_km2 * sp_nadir_mean / 100.0, 3),
            "by_phase_pct": [round(x, 2) for x in sp_par_blind_pct],
        },
        "unidirectional_asymmetry": {
            "look_SE_130T_only_blind_pct": round(se_only_blind_pct, 2),
            "look_SE_130T_only_blind_km2": round(total_area_km2 * se_only_blind_pct / 100.0, 3),
            "look_NW_310T_only_blind_pct": round(nw_only_blind_pct, 2),
            "look_NW_310T_only_blind_km2": round(total_area_km2 * nw_only_blind_pct / 100.0, 3),
        },
        "dual_look_parallel_040T": {
            "surviving_blind_pct_mean": round(dual_mean, 2),
            "surviving_blind_pct_std": round(dual_std, 2),
            "surviving_blind_km2_mean": round(total_area_km2 * dual_mean / 100.0, 3),
            "by_phase_pair_pct": [round(x, 2) for x in dual_par_blind_pct],
            "phase_invariant_blind_pct": round(dual_par_invariant_pct, 2),
            "phase_invariant_blind_km2": round(total_area_km2 * dual_par_invariant_pct / 100.0, 3),
        },
        "downward_transducer_horizon_040T": {
            "single_pass_blind_pct_mean": round(float(np.mean(sp_hor_pct)), 2),
            "single_pass_blind_km2_mean": round(total_area_km2 * float(np.mean(sp_hor_pct)) / 100.0, 3),
            "dual_look_surviving_blind_pct_mean": round(float(np.mean(dual_hor_pct)), 2),
            "dual_look_surviving_blind_km2_mean": round(total_area_km2 * float(np.mean(dual_hor_pct)) / 100.0, 3),
        },
        "orthogonal_infill_130T": {
            "standalone_single_pass_blind_pct": round(orth_sp_mean, 2),
            "standalone_single_pass_blind_km2": round(total_area_km2 * orth_sp_mean / 100.0, 3),
            "standalone_dual_look_blind_pct": round(dual_orth_blind_pct, 2),
            "standalone_dual_look_blind_km2": round(total_area_km2 * dual_orth_blind_pct / 100.0, 3),
            "dual_040T_plus_single_130T_blind_pct": round(dual_par_plus_sp_orth_pct, 2),
            "dual_040T_plus_single_130T_blind_km2": round(total_area_km2 * dual_par_plus_sp_orth_pct / 100.0, 3),
            "quad_look_blind_pct": round(quad_look_blind_pct, 2),
            "quad_look_blind_km2": round(total_area_km2 * quad_look_blind_pct / 100.0, 3),
            "orthogonal_shadow_reduction_pct": round(
                (1.0 - quad_look_blind_pct / max(dual_mean, 1e-6)) * 100.0, 1
            ),
        },
    }

    if extract_pockets:
        # Extract largest contiguous 100%-blind pockets
        min_pix = 4 if abs(transform.a) <= 60.0 else 2
        out["pockets_single_pass_040T_terrain_only"] = extract_blind_pockets(
            sp_par_masks[0.0]["terrain_shadow"],
            dem,
            transform,
            top_n=5,
            min_pixels=min_pix,
            orth_blind_mask=dual_orth_blind,
        )
        out["pockets_dual_look_040T_surviving"] = extract_blind_pockets(
            dual_par_masks[0],
            dem,
            transform,
            top_n=5,
            min_pixels=min_pix,
            orth_blind_mask=dual_orth_blind,
        )
        out["pockets_phase_invariant_dual_040T"] = extract_blind_pockets(
            dual_par_invariant,
            dem,
            transform,
            top_n=5,
            min_pixels=min_pix,
            orth_blind_mask=dual_orth_blind,
        )
        out["pockets_quad_look_surviving"] = extract_blind_pockets(
            quad_look_blind,
            dem,
            transform,
            top_n=5,
            min_pixels=min_pix,
        )

    return out


def main() -> None:
    t0 = time.time()
    with open(TARGETS_GEOJSON) as f:
        gj = json.load(f)

    features = {
        feat["properties"]["target_id"]: feat
        for feat in gj["features"]
        if feat["properties"]["target_id"] in TARGET_IDS
    }

    cfg = SonarConfig()
    results = {
        "metadata": {
            "study": "MH370 Wave 3 Worker 6 — 3D Geometric SSS Line-of-Sight Ray-Tracing (Top-4 Fork A Targets)",
            "social_media_policy": True,
            "embargo_notice": "no social-media posts about MH370 until the owner's go-ahead",
            "crs": UTM_46S_EPSG,
            "sonar_config": cfg.__dict__,
            "primary_dem": "GMRT v4.5.1 max-resolution multibeam (~50 m native, plus 100 m resampled check)",
            "cross_verify_dem": "AusSeabed Phase 1 local GeoTIFFs (~150-200 m, bathy_S34_35.tif & bathy_S35_36.tif)",
        },
        "targets": {},
    }

    geojson_features = []

    for tid in TARGET_IDS:
        feat = features[tid]
        props = feat["properties"]
        geom = feat["geometry"]
        gmrt_tif = os.path.join(DATA_DIR, f"gmrt_{tid}.tif")
        aus_tif = TARGET_AUSSEABED_TIF[tid]

        print(f"\n=== Processing {tid} ({props['centroid_lat']:.4f}, {props['centroid_lon']:.4f}) ===")

        # 1. Primary: GMRT ~50 m native UTM
        dem_50, tf_50, _ = reproject_dem_to_utm(gmrt_tif, target_res_m=50.0)
        mask_50 = rasterize_target_polygon(geom, dem_50.shape, tf_50)
        slope_50 = compute_slope_stats(dem_50, 50.0, mask_50)
        res_50 = evaluate_dem_for_target(dem_50, tf_50, mask_50, cfg, extract_pockets=True)
        print(
            f"  [GMRT 50m]  area={res_50['total_area_km2']:.2f} km2 | "
            f"1-pass 040T blind={res_50['single_pass_parallel_040T']['blind_pct_mean']:.1f}% "
            f"(terrain={res_50['single_pass_parallel_040T']['terrain_shadow_pct_mean']:.1f}%, "
            f"nadir={res_50['single_pass_parallel_040T']['nadir_blind_pct_mean']:.1f}%) | "
            f"Dual-look 040T={res_50['dual_look_parallel_040T']['surviving_blind_pct_mean']:.1f}% "
            f"({res_50['dual_look_parallel_040T']['surviving_blind_km2_mean']:.2f} km2) | "
            f"Quad-look={res_50['orthogonal_infill_130T']['quad_look_blind_pct']:.1f}% "
            f"({res_50['orthogonal_infill_130T']['quad_look_blind_km2']:.2f} km2)"
        )

        # 2. GMRT 100 m resampled UTM (explicit 100 m comparison)
        dem_100, tf_100, _ = reproject_dem_to_utm(gmrt_tif, target_res_m=100.0)
        mask_100 = rasterize_target_polygon(geom, dem_100.shape, tf_100)
        slope_100 = compute_slope_stats(dem_100, 100.0, mask_100)
        res_100 = evaluate_dem_for_target(dem_100, tf_100, mask_100, cfg, extract_pockets=False)
        print(
            f"  [GMRT 100m] area={res_100['total_area_km2']:.2f} km2 | "
            f"1-pass 040T blind={res_100['single_pass_parallel_040T']['blind_pct_mean']:.1f}% | "
            f"Dual-look 040T={res_100['dual_look_parallel_040T']['surviving_blind_pct_mean']:.1f}% "
            f"({res_100['dual_look_parallel_040T']['surviving_blind_km2_mean']:.2f} km2) | "
            f"Quad-look={res_100['orthogonal_infill_130T']['quad_look_blind_pct']:.1f}%"
        )

        # 3. Cross-verify against local AusSeabed (~150-200 m) GeoTIFF
        dem_aus, tf_aus, _ = reproject_dem_to_utm(aus_tif, target_res_m=150.0)
        mask_aus = rasterize_target_polygon(geom, dem_aus.shape, tf_aus)
        slope_aus = compute_slope_stats(dem_aus, 150.0, mask_aus)
        res_aus = evaluate_dem_for_target(dem_aus, tf_aus, mask_aus, cfg, extract_pockets=False)

        # Direct elevation cross-check: sample AusSeabed onto GMRT 100m grid inside mask_100
        aus_on_100 = np.full(dem_100.shape, np.nan, dtype=np.float64)
        reproject(
            source=dem_aus,
            destination=aus_on_100,
            src_transform=tf_aus,
            src_crs=UTM_46S_EPSG,
            dst_transform=tf_100,
            dst_crs=UTM_46S_EPSG,
            resampling=Resampling.bilinear,
        )
        valid_cmp = mask_100 & np.isfinite(aus_on_100) & np.isfinite(dem_100)
        diff = dem_100[valid_cmp] - aus_on_100[valid_cmp]
        elev_xcheck = {
            "gmrt_minus_ausseabed_mean_m": round(float(np.mean(diff)), 2),
            "gmrt_minus_ausseabed_rmse_m": round(float(np.sqrt(np.mean(diff**2))), 2),
            "gmrt_minus_ausseabed_p95_abs_m": round(float(np.percentile(np.abs(diff), 95)), 2),
            "pearson_r": round(float(np.corrcoef(dem_100[valid_cmp], aus_on_100[valid_cmp])[0, 1]), 5),
        }
        print(
            f"  [AusSeabed 150m] 1-pass={res_aus['single_pass_parallel_040T']['blind_pct_mean']:.1f}% | "
            f"Dual-look={res_aus['dual_look_parallel_040T']['surviving_blind_pct_mean']:.1f}% | "
            f"GMRT vs AusSeabed: bias={elev_xcheck['gmrt_minus_ausseabed_mean_m']} m, "
            f"RMSE={elev_xcheck['gmrt_minus_ausseabed_rmse_m']} m, r={elev_xcheck['pearson_r']}"
        )

        # 4. Cable-smoothing sensitivity (300 m vs 400 m vs 500 m) on H01 & H02
        cable_sens = {}
        if tid in ("MH370-H01", "MH370-H02"):
            for lc in (300.0, 400.0, 500.0):
                cfg_s = SonarConfig(**{**cfg.__dict__, "cable_smooth_m": lc})
                r_p1 = trace_parallel_survey(dem_50, tf_50, mask_50, 40.0, cfg_s, phase_offset_m=0.0)
                r_p2 = trace_parallel_survey(dem_50, tf_50, mask_50, 40.0, cfg_s, phase_offset_m=700.0)
                dual_b = mask_50 & (~(r_p1["illuminated"] | r_p2["illuminated"]))
                cable_sens[f"cable_{int(lc)}m"] = {
                    "single_pass_blind_pct": round(float(np.sum(r_p1["blind_total"]) / np.sum(mask_50) * 100.0), 2),
                    "dual_look_blind_pct": round(float(np.sum(dual_b) / np.sum(mask_50) * 100.0), 2),
                }

        results["targets"][tid] = {
            "target_id": tid,
            "centroid_lat": props["centroid_lat"],
            "centroid_lon": props["centroid_lon"],
            "arc_offset_label": props["arc_offset_label"],
            "wave2_area_km2": props["area_km2"],
            "wave2_pod_post_armada": props["mean_pod_post_armada"],
            "provenance": props["provenance"],
            "gmrt_50m_terrain": slope_50,
            "gmrt_100m_terrain": slope_100,
            "ausseabed_150m_terrain": slope_aus,
            "gmrt_vs_ausseabed_elevation_xcheck": elev_xcheck,
            "gmrt_50m_raytrace": res_50,
            "gmrt_100m_raytrace": res_100,
            "ausseabed_150m_raytrace": res_aus,
            "cable_smoothing_sensitivity": cable_sens,
        }

        # Add top dual-look surviving pockets to GeoJSON
        for p in res_50["pockets_dual_look_040T_surviving"][:3]:
            geojson_features.append(
                {
                    "type": "Feature",
                    "properties": {
                        "target_id": tid,
                        "pocket_type": "dual_look_040T_surviving",
                        **p,
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [p["centroid_lon"], p["centroid_lat"]],
                    },
                }
            )

    # Aggregate totals across Top-4 Fork A targets
    tot_area = sum(results["targets"][t]["gmrt_50m_raytrace"]["total_area_km2"] for t in TARGET_IDS)
    tot_sp = sum(
        results["targets"][t]["gmrt_50m_raytrace"]["single_pass_parallel_040T"]["blind_area_km2_mean"]
        for t in TARGET_IDS
    )
    tot_dual = sum(
        results["targets"][t]["gmrt_50m_raytrace"]["dual_look_parallel_040T"]["surviving_blind_km2_mean"]
        for t in TARGET_IDS
    )
    tot_quad = sum(
        results["targets"][t]["gmrt_50m_raytrace"]["orthogonal_infill_130T"]["quad_look_blind_km2"]
        for t in TARGET_IDS
    )
    results["summary_totals_gmrt_50m"] = {
        "total_target_area_km2": round(tot_area, 3),
        "single_pass_040T_blind_km2": round(tot_sp, 3),
        "single_pass_040T_blind_pct": round(tot_sp / tot_area * 100.0, 2),
        "dual_look_040T_surviving_blind_km2": round(tot_dual, 3),
        "dual_look_040T_surviving_blind_pct": round(tot_dual / tot_area * 100.0, 2),
        "quad_look_surviving_blind_km2": round(tot_quad, 3),
        "quad_look_surviving_blind_pct": round(tot_quad / tot_area * 100.0, 2),
        "runtime_sec": round(time.time() - t0, 2),
    }

    out_json = os.path.join(BASE_DIR, "results.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)

    out_gj = os.path.join(BASE_DIR, "blind_pockets.geojson")
    with open(out_gj, "w") as f:
        json.dump({"type": "FeatureCollection", "features": geojson_features}, f, indent=2)

    print(f"\nDone in {time.time() - t0:.1f}s -> {out_json}")


if __name__ == "__main__":
    main()
