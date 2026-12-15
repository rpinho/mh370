#!/usr/bin/env python3
"""MH370 Wave 2 Worker 1: March 8-10, 2014 MODIS 250 m Sun-Glint Oil-Slick Scan.

Analyzes real downloaded NASA MODIS Terra & Aqua 250 m CorrectedReflectance
(TrueColor + Bands 7-2-1) imagery over the 7th Arc (33.5S-38.5S) on March 8-10, 2014
against March 5-7, 2014 placebo days.
Zero synthetic imagery is used for the search (synthetic templates are used ONLY
for empirical injection-recovery completeness calibration on real clear-ocean pixels).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy import ndimage

from download_imagery import (
    ALL_DATES,
    ARC_ANGLE_DEG,
    BBOX_LAT_MAX,
    BBOX_LAT_MIN,
    BBOX_LON_MAX,
    BBOX_LON_MIN,
    DATA_DIR,
    DATES_EVENT,
    DATES_PLACEBO,
    EARTH_RADIUS_KM,
    IMG_HEIGHT,
    IMG_WIDTH,
    SUBSAT_LAT_DEG,
    SUBSAT_LON_DEG,
)

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "figures"

# Cloud-masking parameters (calibrated on real Bands721 + TrueColor histograms)
SWIR_CLOUD_THRESH = 12.0       # Band 7 (2130 nm) DN (clear ocean ~0 DN; thin clouds >12)
NIR_CLOUD_THRESH = 25.0        # Band 2 (859 nm, 250 m) DN
TC_RED_CLOUD_THRESH = 58.0     # TrueColor Red (645 nm, 250 m) DN
TC_LUM_CLOUD_THRESH = 68.0     # TrueColor Luminance DN
CLOUD_DILATION_PX = 5          # 5 px (~1.25 km) circular dilation removes cloud halos & adjacent shadows
MIN_LOCAL_CLEAR_WEIGHT = 0.45  # Exclude tiny cloud-trapped potholes (<45% clear in local 8 km Gaussian)

# Anomaly detection parameters
BG_GAUSSIAN_SIGMA_PX = 32.0    # ~8.0 km local clear-ocean background scale (prevents self-subtraction of 5-10 km^2 slicks)
MAD_GAUSSIAN_SIGMA_PX = 40.0   # ~10.0 km local scatter scale
NOISE_FLOOR_DN = 2.0           # Minimum local sigma (DN) to avoid 8-bit quantization blow-up
Z_THRESH = 4.5                 # Standardized local contrast threshold
MIN_BLOB_PX = 4                # >= 4 px (~0.25 km^2) minimum coherent slick area
SWIR_CLOUD_VETO_DN = 2.0       # Bright anomaly with mean local dSWIR > 2 DN is sub-pixel cloud/haze
MIN_CLOUD_ISOLATION_KM = 2.5   # Require >= 2.5 km from raw cloud to reject broken-cumulus skirts


def make_disk_footprint(radius: int) -> np.ndarray:
    y, x = np.ogrid[-radius : radius + 1, -radius : radius + 1]
    return (x * x + y * y) <= (radius * radius)


def build_coordinate_grids(
    height: int = IMG_HEIGHT,
    width: int = IMG_WIDTH,
    lat_min: float = BBOX_LAT_MIN,
    lat_max: float = BBOX_LAT_MAX,
    lon_min: float = BBOX_LON_MIN,
    lon_max: float = BBOX_LON_MAX,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return 1D lat (N->S), 1D lon (W->E), 2D signed dist_to_7th_arc_km, 1D pixel_area_km2 per row."""
    dlat = (lat_max - lat_min) / height
    dlon = (lon_max - lon_min) / width
    lats = lat_max - (np.arange(height, dtype=np.float64) + 0.5) * dlat
    lons = lon_min + (np.arange(width, dtype=np.float64) + 0.5) * dlon

    lat_rad = np.radians(lats)[:, None]
    lon_rad = np.radians(lons)[None, :]
    sub_lat = math.radians(SUBSAT_LAT_DEG)
    sub_lon = math.radians(SUBSAT_LON_DEG)

    dphi = lat_rad - sub_lat
    dlam = lon_rad - sub_lon
    a = np.sin(dphi / 2.0) ** 2 + math.cos(sub_lat) * np.cos(lat_rad) * np.sin(dlam / 2.0) ** 2
    central_ang_deg = np.degrees(2.0 * np.arcsin(np.minimum(1.0, np.sqrt(a))))
    dist_km = np.radians(central_ang_deg - ARC_ANGLE_DEG) * EARTH_RADIUS_KM

    # Exact spherical pixel area per row
    dlat_rad = math.radians(dlat)
    dlon_rad = math.radians(dlon)
    px_area_km2 = (EARTH_RADIUS_KM ** 2) * np.cos(np.radians(lats)) * dlat_rad * dlon_rad
    return lats, lons, dist_km.astype(np.float32), px_area_km2.astype(np.float64)


def compute_cloud_and_clear_masks(
    tc_rgba: np.ndarray,
    b721_rgba: np.ndarray,
    dilation_px: int = CLOUD_DILATION_PX,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute (valid_mask, cloud_raw_mask, clear_ocean_mask) from TrueColor + Bands721."""
    r = tc_rgba[:, :, 0].astype(np.float32)
    g = tc_rgba[:, :, 1].astype(np.float32)
    b = tc_rgba[:, :, 2].astype(np.float32)
    alpha = tc_rgba[:, :, 3] if tc_rgba.shape[2] >= 4 else np.full(r.shape, 255, dtype=np.uint8)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    swir = b721_rgba[:, :, 0].astype(np.float32)
    nir = b721_rgba[:, :, 1].astype(np.float32)

    valid = (alpha > 0) & ((r + g + b) > 0)
    cloud_raw = valid & (
        (swir > SWIR_CLOUD_THRESH)
        | (nir > NIR_CLOUD_THRESH)
        | (r > TC_RED_CLOUD_THRESH)
        | (lum > TC_LUM_CLOUD_THRESH)
    )
    if dilation_px > 0:
        cloud_dilated = ndimage.binary_dilation(cloud_raw, structure=make_disk_footprint(dilation_px))
    else:
        cloud_dilated = cloud_raw

    # Also exclude near-black deep shadows (< 6 DN luminance)
    dark_shadow = valid & (lum < 6.0)
    clear_ocean = valid & (~cloud_dilated) & (~dark_shadow)
    return valid, cloud_raw, clear_ocean


def compute_local_contrast(
    signal: np.ndarray,
    clear_mask: np.ndarray,
    sigma_bg: float = BG_GAUSSIAN_SIGMA_PX,
    sigma_mad: float = MAD_GAUSSIAN_SIGMA_PX,
    min_weight: float = MIN_LOCAL_CLEAR_WEIGHT,
    noise_floor: float = NOISE_FLOOR_DN,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Normalized-convolution local clear-ocean background subtraction and robust Z-score map.

    Returns (residual, z_score, local_sigma, analysis_mask).
    """
    w = clear_mask.astype(np.float32)
    w_smooth = ndimage.gaussian_filter(w, sigma=sigma_bg, mode="nearest")
    analysis_mask = clear_mask & (w_smooth >= min_weight)

    s_weighted = np.where(clear_mask, signal, 0.0).astype(np.float32)
    s_smooth = ndimage.gaussian_filter(s_weighted, sigma=sigma_bg, mode="nearest")
    bg = np.divide(s_smooth, np.maximum(w_smooth, 1e-6))
    residual = np.where(analysis_mask, signal - bg, 0.0).astype(np.float32)

    # Local robust scale from smoothed |residual| over clear pixels
    # For a Gaussian distribution, E[|X|] = sqrt(2/pi) * sigma -> sigma = 1.2533 * E[|X|]
    abs_res = np.where(analysis_mask, np.abs(residual), 0.0).astype(np.float32)
    w_mad = ndimage.gaussian_filter(analysis_mask.astype(np.float32), sigma=sigma_mad, mode="nearest")
    abs_smooth = ndimage.gaussian_filter(abs_res, sigma=sigma_mad, mode="nearest")
    local_mad_mean = np.divide(abs_smooth, np.maximum(w_mad, 1e-6))
    local_sigma = np.maximum(1.253314 * local_mad_mean, noise_floor).astype(np.float32)

    z_score = np.where(analysis_mask, residual / local_sigma, 0.0).astype(np.float32)
    return residual, z_score, local_sigma, analysis_mask


def extract_candidates(
    z_score: np.ndarray,
    residual: np.ndarray,
    swir_res: np.ndarray,
    swir_raw: np.ndarray,
    corridor_mask: np.ndarray,
    cloud_dist_px: np.ndarray,
    lats: np.ndarray,
    lons: np.ndarray,
    dist_km: np.ndarray,
    px_area_km2: np.ndarray,
    z_thresh: float = Z_THRESH,
    min_px: int = MIN_BLOB_PX,
) -> list[dict[str, Any]]:
    """Detect connected bright and dark slick candidates inside the corridor."""
    candidates: list[dict[str, Any]] = []
    px_size_km = 0.25  # approximate isotropic pixel spacing for distance-to-cloud

    for polarity, binary in [
        ("bright", corridor_mask & (z_score >= z_thresh)),
        ("dark", corridor_mask & (z_score <= -z_thresh)),
    ]:
        labeled, n_comp = ndimage.label(binary, structure=np.ones((3, 3), dtype=int))
        if n_comp == 0:
            continue
        slices = ndimage.find_objects(labeled)
        for comp_id, sl in enumerate(slices, start=1):
            if sl is None:
                continue
            sub = labeled[sl] == comp_id
            n_px = int(sub.sum())
            if n_px < min_px:
                continue
            ys, xs = np.nonzero(sub)
            ys = ys + sl[0].start
            xs = xs + sl[1].start

            area_km2 = float(px_area_km2[ys].sum())
            z_vals = z_score[ys, xs]
            res_vals = residual[ys, xs]
            swir_r_vals = swir_res[ys, xs]
            swir_vals = swir_raw[ys, xs]
            cdist_vals = cloud_dist_px[ys, xs]

            # Centroid weighted by |Z|
            weights = np.abs(z_vals)
            cy = float(np.sum(ys * weights) / np.sum(weights))
            cx = float(np.sum(xs * weights) / np.sum(weights))
            lat_c = float(lats[int(round(cy))])
            lon_c = float(lons[int(round(cx))])
            arc_d = float(dist_km[int(round(cy)), int(round(cx))])

            # Elongation from covariance eigenvalues
            if n_px >= 5:
                cov = np.cov(np.vstack([ys.astype(float), xs.astype(float)]))
                evals = np.sort(np.maximum(np.linalg.eigvalsh(cov), 1e-4))
                elongation = float(math.sqrt(evals[1] / evals[0]))
            else:
                elongation = 1.0

            mean_dswir = float(np.mean(swir_r_vals))
            mean_swir = float(np.mean(swir_vals))
            min_cloud_km = float(np.min(cdist_vals)) * px_size_km

            # Physical classification: sub-pixel cloud/haze fragment vs clean ocean/glint anomaly
            if polarity == "bright" and (mean_dswir > SWIR_CLOUD_VETO_DN or mean_swir > 5.0):
                veto_reason = "swir_cloud_fragment"
            elif min_cloud_km < MIN_CLOUD_ISOLATION_KM:
                veto_reason = "near_cloud_margin"
            else:
                veto_reason = None

            candidates.append(
                {
                    "polarity": polarity,
                    "n_pixels": n_px,
                    "area_km2": round(area_km2, 3),
                    "lat": round(lat_c, 4),
                    "lon": round(lon_c, 4),
                    "row": int(round(cy)),
                    "col": int(round(cx)),
                    "dist_to_7th_arc_km": round(arc_d, 2),
                    "peak_abs_z": round(float(np.max(np.abs(z_vals))), 2),
                    "mean_z": round(float(np.mean(z_vals)), 2),
                    "mean_delta_dn": round(float(np.mean(res_vals)), 2),
                    "mean_delta_pct": round(float(np.mean(res_vals)) / 255.0 * 100.0, 2),
                    "mean_swir_dn": round(mean_swir, 2),
                    "mean_delta_swir_dn": round(mean_dswir, 2),
                    "elongation": round(elongation, 2),
                    "min_dist_to_cloud_km": round(min_cloud_km, 2),
                    "veto_reason": veto_reason,
                }
            )

    candidates.sort(key=lambda c: c["peak_abs_z"], reverse=True)
    return candidates


def run_injection_recovery(
    signal_list: list[tuple[np.ndarray, np.ndarray, np.ndarray]],
    px_area_km2_mean: float = 0.0625,
    n_trials_per_cell: int = 30,
    seed: int = 20140308,
) -> dict[str, Any]:
    """Empirical injection-recovery directly on REAL March 8-10 clear-ocean pixels.

    Each item in signal_list is (signal_2d, clear_mask_2d, corridor_analysis_mask_2d).
    Injects elongated (3:1 aspect ratio) Gaussian oil-slick templates of varying area
    and contrast (both bright and dark) onto random real clear-ocean locations and
    measures exact recovery rate through the full background-subtraction + Z-threshold detector.
    """
    rng = np.random.default_rng(seed)
    areas_km2 = [0.25, 0.5, 1.0, 2.0, 5.0, 10.0]
    contrasts_dn = [8.0, 12.0, 18.0, 25.0, 35.0, 50.0]  # ~3.1% to 19.6% of full scale

    patch_half = 64  # 129x129 (~32 km x 32 km) local cutout around each injection point
    # Pre-extract eligible center coordinates across real Mar 8-10 passes
    pools = []
    for sig, clr, corr_an in signal_list:
        inner = corr_an.copy()
        inner[: patch_half + 1, :] = False
        inner[-(patch_half + 1) :, :] = False
        inner[:, : patch_half + 1] = False
        inner[:, -(patch_half + 1) :] = False
        ys, xs = np.nonzero(inner)
        if len(ys) > 100:
            pools.append((sig, clr, ys, xs))

    if not pools:
        return {"error": "No eligible clear-ocean pools"}

    grid_results: dict[str, dict[str, float]] = {}

    for polarity_sign, pol_name in [(+1.0, "bright"), (-1.0, "dark")]:
        mat = np.zeros((len(areas_km2), len(contrasts_dn)), dtype=float)
        for ia, area_km2 in enumerate(areas_km2):
            area_px = area_km2 / px_area_km2_mean
            sigma_minor = math.sqrt(area_px / (math.pi * 3.0 * 2.0 * math.log(2.0)))
            sigma_major = 3.0 * sigma_minor

            for ic, contrast_dn in enumerate(contrasts_dn):
                detected = 0
                for _ in range(n_trials_per_cell):
                    sig, clr, ys, xs = pools[int(rng.integers(0, len(pools)))]
                    idx = int(rng.integers(0, len(ys)))
                    cy, cx = int(ys[idx]), int(xs[idx])

                    s_patch = sig[cy - patch_half : cy + patch_half + 1, cx - patch_half : cx + patch_half + 1].copy()
                    c_patch = clr[cy - patch_half : cy + patch_half + 1, cx - patch_half : cx + patch_half + 1]

                    yy, xx = np.mgrid[-patch_half : patch_half + 1, -patch_half : patch_half + 1]
                    theta = float(rng.uniform(0, math.pi))
                    xr = xx * math.cos(theta) + yy * math.sin(theta)
                    yr = -xx * math.sin(theta) + yy * math.cos(theta)
                    template = np.exp(-0.5 * ((xr / sigma_major) ** 2 + (yr / sigma_minor) ** 2))

                    s_inj = np.clip(s_patch + polarity_sign * contrast_dn * template, 0.0, 255.0)
                    _, z_patch, _, an_patch = compute_local_contrast(s_inj, c_patch)

                    center_box = (yy * yy + xx * xx) <= (10 * 10)
                    if polarity_sign > 0:
                        hits = int((an_patch & center_box & (z_patch >= Z_THRESH)).sum())
                    else:
                        hits = int((an_patch & center_box & (z_patch <= -Z_THRESH)).sum())
                    if hits >= MIN_BLOB_PX:
                        detected += 1

                mat[ia, ic] = round(detected / n_trials_per_cell, 3)

        grid_results[pol_name] = {
            f"area_{a}_km2": {f"dDN_{int(c)}": mat[ia, ic] for ic, c in enumerate(contrasts_dn)}
            for ia, a in enumerate(areas_km2)
        }

    # Summarize 90% completeness threshold
    summary_90 = {}
    for pol_name in ("bright", "dark"):
        min_area_by_contrast = {}
        for c in contrasts_dn:
            found = None
            for a in areas_km2:
                if grid_results[pol_name][f"area_{a}_km2"][f"dDN_{int(c)}"] >= 0.90:
                    found = a
                    break
            min_area_by_contrast[f"dDN_{int(c)}_({round(c/255*100,1)}pct)"] = found
        summary_90[pol_name] = min_area_by_contrast

    return {
        "areas_km2": areas_km2,
        "contrasts_dn": contrasts_dn,
        "contrasts_pct_fullscale": [round(c / 255.0 * 100.0, 2) for c in contrasts_dn],
        "n_trials_per_cell": n_trials_per_cell,
        "template_aspect_ratio": 3.0,
        "detection_prob": grid_results,
        "min_detectable_area_90pct_km2": summary_90,
    }


def analyze_all() -> dict[str, Any]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    lats, lons, dist_km, px_area_km2 = build_coordinate_grids()
    corr_60 = np.abs(dist_km) <= 60.0
    corr_120 = np.abs(dist_km) <= 120.0
    area_grid = np.broadcast_to(px_area_km2[:, None], dist_km.shape)
    corridor_60_area_km2 = float(area_grid[corr_60].sum())
    corridor_120_area_km2 = float(area_grid[corr_120].sum())

    pass_results: list[dict[str, Any]] = []
    mar8_10_pools: list[tuple[np.ndarray, np.ndarray, np.ndarray]] = []
    overview_panels: list[tuple[str, np.ndarray, np.ndarray, np.ndarray]] = []
    top_cutouts: list[dict[str, Any]] = []

    z_samples_event = []
    z_samples_placebo = []

    for date_str in ALL_DATES:
        is_event = date_str in DATES_EVENT
        # Primary corridor: +-60 km on March 8 (and matched +-60 km on March 5 for placebo),
        # +-120 km on March 9-10 (and matched +-120 km on March 6-7 for placebo)
        primary_hw_km = 60 if date_str in ("2014-03-08", "2014-03-05") else 120
        primary_corr = corr_60 if primary_hw_km == 60 else corr_120

        for sat in ("terra", "aqua"):
            tc_path = DATA_DIR / f"{date_str}_{sat}_truecolor.png"
            b7_path = DATA_DIR / f"{date_str}_{sat}_bands721.png"
            tc = np.array(Image.open(tc_path))
            b7 = np.array(Image.open(b7_path))

            valid, cloud_raw, clear_ocean = compute_cloud_and_clear_masks(tc, b7)

            # Native 250 m reflectance proxy: Band 1 Red (645 nm, native 250 m) + TrueColor luminance
            # Using TrueColor luminance preserves 250 m spatial detail sharpened by Band 1 while reducing single-channel noise
            tc_r = tc[:, :, 0].astype(np.float32)
            tc_g = tc[:, :, 1].astype(np.float32)
            tc_b = tc[:, :, 2].astype(np.float32)
            signal = 0.299 * tc_r + 0.587 * tc_g + 0.114 * tc_b
            swir = b7[:, :, 0].astype(np.float32)

            residual, z_score, local_sigma, analysis_mask = compute_local_contrast(signal, clear_ocean)
            swir_res, _, _, _ = compute_local_contrast(swir, clear_ocean)
            cloud_dist_px = ndimage.distance_transform_edt(~cloud_raw).astype(np.float32)

            # Metrics on primary corridor AND both 60/120 corridors
            in_primary = primary_corr & valid
            clear_primary = primary_corr & clear_ocean
            an_primary = primary_corr & analysis_mask

            total_corr_area = float(area_grid[in_primary].sum())
            clear_corr_area = float(area_grid[clear_primary].sum())
            an_corr_area = float(area_grid[an_primary].sum())
            clear_frac_pct = 100.0 * clear_corr_area / max(total_corr_area, 1.0)
            an_frac_pct = 100.0 * an_corr_area / max(total_corr_area, 1.0)

            candidates = extract_candidates(
                z_score=z_score,
                residual=residual,
                swir_res=swir_res,
                swir_raw=swir,
                corridor_mask=an_primary,
                cloud_dist_px=cloud_dist_px,
                lats=lats,
                lons=lons,
                dist_km=dist_km,
                px_area_km2=px_area_km2,
            )

            surviving = [c for c in candidates if c["veto_reason"] is None]
            surv_bright = [c for c in surviving if c["polarity"] == "bright"]
            surv_dark = [c for c in surviving if c["polarity"] == "dark"]
            vetoed_swir = [c for c in candidates if c["veto_reason"] == "swir_cloud_fragment"]
            vetoed_margin = [c for c in candidates if c["veto_reason"] == "near_cloud_margin"]

            z_valid = z_score[an_primary]
            if len(z_valid) > 0:
                step = max(1, len(z_valid) // 25000)
                if is_event:
                    z_samples_event.append(z_valid[::step])
                else:
                    z_samples_placebo.append(z_valid[::step])

            med_sig = float(np.median(local_sigma[an_primary])) if an_primary.any() else 0.0
            med_lum = float(np.median(signal[an_primary])) if an_primary.any() else 0.0

            rec = {
                "date": date_str,
                "group": "event" if is_event else "placebo",
                "satellite": sat,
                "corridor_half_width_km": primary_hw_km,
                "corridor_area_km2": round(total_corr_area, 1),
                "clear_ocean_area_km2": round(clear_corr_area, 1),
                "clear_ocean_pct": round(clear_frac_pct, 2),
                "analyzed_clear_area_km2": round(an_corr_area, 1),
                "analyzed_clear_pct": round(an_frac_pct, 2),
                "median_clear_lum_dn": round(med_lum, 2),
                "median_local_sigma_dn": round(med_sig, 2),
                "n_raw_candidates": len(candidates),
                "n_vetoed_swir_cloud": len(vetoed_swir),
                "n_vetoed_cloud_margin": len(vetoed_margin),
                "n_surviving_candidates": len(surviving),
                "n_surviving_bright": len(surv_bright),
                "n_surviving_dark": len(surv_dark),
                "surviving_rate_per_1000km2": round(len(surviving) / max(an_corr_area / 1000.0, 1e-6), 3),
                "top_surviving": surviving[:10],
            }
            pass_results.append(rec)
            print(
                f"[{rec['group']:7s}] {date_str} {sat:5s} (±{primary_hw_km:3d}km): "
                f"clear={clear_frac_pct:5.1f}% (analyzed={an_frac_pct:5.1f}%, {an_corr_area:7.0f} km2) | "
                f"raw={len(candidates):3d}, swir_veto={len(vetoed_swir):3d}, margin_veto={len(vetoed_margin):2d}, "
                f"SURV={len(surviving):3d} (B:{len(surv_bright):3d}/D:{len(surv_dark):2d}, {rec['surviving_rate_per_1000km2']:.2f}/1000km2)"
            )

            if is_event:
                mar8_10_pools.append((signal, clear_ocean, an_primary))
                # Downsample 4x for overview figure
                overview_panels.append(
                    (
                        f"{date_str} MODIS {sat.title()} (±{primary_hw_km} km)\n"
                        f"Clear: {clear_frac_pct:.1f}% | Analyzed: {an_frac_pct:.1f}% | Surviving: {len(surviving)}",
                        tc[::4, ::4, :3],
                        an_primary[::4, ::4],
                        primary_corr[::4, ::4],
                    )
                )

            # Save cutouts of top surviving candidates for visual QA
            for cand in surviving[:2]:
                r0, c0 = cand["row"], cand["col"]
                pad = 60
                if r0 - pad >= 0 and r0 + pad < IMG_HEIGHT and c0 - pad >= 0 and c0 + pad < IMG_WIDTH:
                    top_cutouts.append(
                        {
                            "label": f"{date_str} {sat.title()} ({'EVENT' if is_event else 'PLACEBO'})\n"
                            f"{cand['polarity']} | Z={cand['peak_abs_z']:.1f} | {cand['area_km2']:.2f} km² | "
                            f"arc={cand['dist_to_7th_arc_km']:+.1f} km",
                            "group": "event" if is_event else "placebo",
                            "peak_abs_z": cand["peak_abs_z"],
                            "tc": tc[r0 - pad : r0 + pad, c0 - pad : c0 + pad, :3].copy(),
                            "b7": b7[r0 - pad : r0 + pad, c0 - pad : c0 + pad, :3].copy(),
                            "z": z_score[r0 - pad : r0 + pad, c0 - pad : c0 + pad].copy(),
                        }
                    )

    # Aggregate Event vs Placebo comparison
    ev = [p for p in pass_results if p["group"] == "event"]
    pl = [p for p in pass_results if p["group"] == "placebo"]

    ev_an_area = sum(p["analyzed_clear_area_km2"] for p in ev)
    pl_an_area = sum(p["analyzed_clear_area_km2"] for p in pl)
    ev_surv = sum(p["n_surviving_candidates"] for p in ev)
    pl_surv = sum(p["n_surviving_candidates"] for p in pl)
    ev_rate = ev_surv / max(ev_an_area / 1000.0, 1e-6)
    pl_rate = pl_surv / max(pl_an_area / 1000.0, 1e-6)
    rate_ratio = ev_rate / pl_rate if pl_rate > 0 else (float("inf") if ev_rate > 0 else 1.0)

    # Empirical injection-recovery on real March 8-10 clear-ocean pixels
    print("\nRunning empirical injection-recovery on real March 8-10 clear-ocean pixels...")
    inj = run_injection_recovery(mar8_10_pools, n_trials_per_cell=30)
    print("90% minimum detectable area (km^2):", json.dumps(inj["min_detectable_area_90pct_km2"], indent=2))

    # --- Figures ---
    # Fig 1: March 8-10 6-panel overview
    fig, axes = plt.subplots(3, 2, figsize=(14, 13), constrained_layout=True)
    arc_lons = []
    arc_lats = np.linspace(BBOX_LAT_MIN, BBOX_LAT_MAX, 200)
    for la in arc_lats:
        # find closest lon on grid
        row_idx = int(np.argmin(np.abs(lats - la)))
        col_idx = int(np.argmin(np.abs(dist_km[row_idx])))
        arc_lons.append(lons[col_idx])
    for ax, (title, rgb_small, an_small, corr_small) in zip(axes.flat, overview_panels):
        ax.imshow(
            rgb_small,
            extent=[BBOX_LON_MIN, BBOX_LON_MAX, BBOX_LAT_MIN, BBOX_LAT_MAX],
            origin="upper",
            aspect="auto",
        )
        # Overlay analyzed clear ocean in subtle cyan tint
        overlay = np.zeros((*an_small.shape, 4), dtype=np.float32)
        overlay[an_small] = [0.0, 0.9, 1.0, 0.25]
        ax.imshow(
            overlay,
            extent=[BBOX_LON_MIN, BBOX_LON_MAX, BBOX_LAT_MIN, BBOX_LAT_MAX],
            origin="upper",
            aspect="auto",
        )
        ax.plot(arc_lons, arc_lats, color="yellow", lw=1.6, ls="--", label="7th Arc")
        ax.contour(
            lons[::4],
            lats[::4],
            corr_small.astype(float),
            levels=[0.5],
            colors=["lime"],
            linewidths=1.0,
        )
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Longitude (°E)")
        ax.set_ylabel("Latitude (°N)")
    fig.suptitle(
        "MH370 7th Arc (33.5°S–38.5°S): Real NASA MODIS 250 m Passes (March 8–10, 2014)\n"
        "Yellow = 7th Arc | Green = Search Corridor (±60/±120 km) | Cyan = Analyzed Clear-Ocean Gaps",
        fontsize=12,
        fontweight="bold",
    )
    fig.savefig(FIG_DIR / "fig1_march8_10_overview.png", dpi=160)
    plt.close(fig)

    # Fig 2: Placebo vs Event clear-ocean fraction, candidate rate, and Z distribution
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5), constrained_layout=True)
    labels = [f"{p['date'][5:]}\n{p['satellite'][0].upper()}" for p in pass_results]
    colors = ["#4C78A8" if p["group"] == "placebo" else "#E45756" for p in pass_results]
    axes[0].bar(labels, [p["analyzed_clear_pct"] for p in pass_results], color=colors)
    axes[0].set_ylabel("Analyzed Clear Ocean (%)")
    axes[0].set_title("Clear-Ocean Fraction in Corridor")
    axes[0].grid(axis="y", alpha=0.3)

    axes[1].bar(labels, [p["surviving_rate_per_1000km2"] for p in pass_results], color=colors)
    axes[1].axhline(pl_rate, color="#4C78A8", ls="--", lw=1.5, label=f"Placebo mean: {pl_rate:.2f}")
    axes[1].axhline(ev_rate, color="#E45756", ls="--", lw=1.5, label=f"Event mean: {ev_rate:.2f}")
    axes[1].set_ylabel("Surviving Anomalies / 1,000 km²")
    axes[1].set_title("Event vs Placebo Anomaly Rate")
    axes[1].legend(fontsize=8)
    axes[1].grid(axis="y", alpha=0.3)

    ze = np.concatenate(z_samples_event) if z_samples_event else np.array([0.0])
    zp = np.concatenate(z_samples_placebo) if z_samples_placebo else np.array([0.0])
    bins = np.linspace(-6, 6, 61)
    axes[2].hist(zp, bins=bins, density=True, histtype="step", lw=2, color="#4C78A8", label="Placebo (Mar 5–7)")
    axes[2].hist(ze, bins=bins, density=True, histtype="step", lw=2, color="#E45756", label="Event (Mar 8–10)")
    axes[2].axvline(Z_THRESH, color="k", ls=":", lw=1.2)
    axes[2].axvline(-Z_THRESH, color="k", ls=":", lw=1.2)
    axes[2].set_yscale("log")
    axes[2].set_xlabel("Local Contrast Z-score")
    axes[2].set_ylabel("Probability Density")
    axes[2].set_title("Clear-Ocean Contrast Distribution")
    axes[2].legend(fontsize=8)
    axes[2].grid(alpha=0.3)
    fig.savefig(FIG_DIR / "fig2_placebo_vs_event_stats.png", dpi=160)
    plt.close(fig)

    # Fig 3: Injection-recovery completeness heatmap
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), constrained_layout=True)
    areas = inj["areas_km2"]
    conts = inj["contrasts_dn"]
    for ax, pol in zip(axes, ("bright", "dark")):
        mat = np.array(
            [[inj["detection_prob"][pol][f"area_{a}_km2"][f"dDN_{int(c)}"] for c in conts] for a in areas]
        )
        im = ax.imshow(mat, origin="lower", cmap="viridis", vmin=0, vmax=1, aspect="auto")
        for i in range(len(areas)):
            for j in range(len(conts)):
                ax.text(j, i, f"{mat[i, j]*100:.0f}%", ha="center", va="center", color="white" if mat[i, j] < 0.65 else "black", fontsize=9)
        ax.set_xticks(range(len(conts)))
        ax.set_xticklabels([f"{int(c)} DN\n({c/255*100:.1f}%)" for c in conts], fontsize=8)
        ax.set_yticks(range(len(areas)))
        ax.set_yticklabels([f"{a} km²" for a in areas], fontsize=9)
        ax.set_xlabel("Peak Reflectance Contrast (ΔDN / % full scale)")
        ax.set_ylabel("Slick Area (3:1 elongated template)")
        ax.set_title(f"{pol.title()} Slick Recovery (Real Mar 8–10 Ocean)")
    fig.colorbar(im, ax=axes.ravel().tolist(), label="Detection Completeness")
    fig.suptitle("Empirical Oil-Slick Detection Limits inside Real March 8–10 MODIS 250 m Clear-Ocean Gaps", fontsize=11, fontweight="bold")
    fig.savefig(FIG_DIR / "fig3_detection_limits.png", dpi=160)
    plt.close(fig)

    # Fig 4: Top surviving candidates visual QA (up to 6: top 3 event + top 3 placebo)
    ev_cuts = sorted([c for c in top_cutouts if c["group"] == "event"], key=lambda x: x["peak_abs_z"], reverse=True)[:3]
    pl_cuts = sorted([c for c in top_cutouts if c["group"] == "placebo"], key=lambda x: x["peak_abs_z"], reverse=True)[:3]
    qa_cuts = ev_cuts + pl_cuts
    if qa_cuts:
        fig, axes = plt.subplots(len(qa_cuts), 3, figsize=(10.5, 3.0 * len(qa_cuts)), constrained_layout=True)
        if len(qa_cuts) == 1:
            axes = np.array([axes])
        for row_i, cut in enumerate(qa_cuts):
            axes[row_i, 0].imshow(cut["tc"])
            axes[row_i, 0].set_title(cut["label"], fontsize=8.5)
            axes[row_i, 1].imshow(cut["b7"])
            axes[row_i, 1].set_title("Bands 7-2-1 (SWIR-NIR-Red)", fontsize=8.5)
            imz = axes[row_i, 2].imshow(cut["z"], cmap="RdBu_r", vmin=-6, vmax=6)
            axes[row_i, 2].set_title("Local Contrast Z-score", fontsize=8.5)
            for col_i in range(3):
                axes[row_i, col_i].plot(60, 60, "+", color="yellow", ms=8, mew=1.5)
                axes[row_i, col_i].set_xticks([])
                axes[row_i, col_i].set_yticks([])
        fig.colorbar(imz, ax=axes[:, 2].tolist(), shrink=0.7, label="Z-score")
        fig.suptitle("Visual QA Cutouts (30 × 30 km) of Top Surviving Anomalies (Event vs Placebo)", fontsize=11, fontweight="bold")
        fig.savefig(FIG_DIR / "fig4_top_candidates_zoom.png", dpi=150)
        plt.close(fig)

    # Load manifest metadata
    manifest = json.loads((BASE_DIR / "data" / "manifest.json").read_text())

    results = {
        "metadata": {
            "study": "MH370 Wave 2 Worker 1: March 8-10, 2014 MODIS 250 m + MISR 275 m Sun-Glint Oil-Slick Scan",
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "bbox_lat_lon": [BBOX_LAT_MIN, BBOX_LON_MIN, BBOX_LAT_MAX, BBOX_LON_MAX],
            "resolution_deg_per_px": (BBOX_LON_MAX - BBOX_LON_MIN) / IMG_WIDTH,
            "mean_pixel_area_km2": round(float(np.mean(px_area_km2)), 5),
            "corridor_60km_total_area_km2": round(corridor_60_area_km2, 1),
            "corridor_120km_total_area_km2": round(corridor_120_area_km2, 1),
            "cloud_mask_params": {
                "swir_thresh_dn": SWIR_CLOUD_THRESH,
                "nir_thresh_dn": NIR_CLOUD_THRESH,
                "tc_red_thresh_dn": TC_RED_CLOUD_THRESH,
                "tc_lum_thresh_dn": TC_LUM_CLOUD_THRESH,
                "dilation_px": CLOUD_DILATION_PX,
                "min_local_clear_weight": MIN_LOCAL_CLEAR_WEIGHT,
            },
            "detector_params": {
                "bg_sigma_px": BG_GAUSSIAN_SIGMA_PX,
                "mad_sigma_px": MAD_GAUSSIAN_SIGMA_PX,
                "noise_floor_dn": NOISE_FLOOR_DN,
                "z_thresh": Z_THRESH,
                "min_blob_px": MIN_BLOB_PX,
                "swir_cloud_veto_dn": SWIR_CLOUD_VETO_DN,
            },
        },
        "endpoint_access_audit": manifest["endpoint_access_audit"],
        "modis_mar8_10_granules_31s_39s": manifest["modis_mar8_10_granules_31s_39s"],
        "misr_mar8_10_orbits": manifest["misr_mar8_10_orbits"],
        "pass_results": pass_results,
        "event_vs_placebo_summary": {
            "event_dates": DATES_EVENT,
            "placebo_dates": DATES_PLACEBO,
            "event_total_analyzed_clear_km2": round(ev_an_area, 1),
            "placebo_total_analyzed_clear_km2": round(pl_an_area, 1),
            "event_mean_clear_pct": round(float(np.mean([p["clear_ocean_pct"] for p in ev])), 2),
            "event_mean_analyzed_clear_pct": round(float(np.mean([p["analyzed_clear_pct"] for p in ev])), 2),
            "placebo_mean_clear_pct": round(float(np.mean([p["clear_ocean_pct"] for p in pl])), 2),
            "placebo_mean_analyzed_clear_pct": round(float(np.mean([p["analyzed_clear_pct"] for p in pl])), 2),
            "event_surviving_candidates": ev_surv,
            "placebo_surviving_candidates": pl_surv,
            "event_rate_per_1000km2": round(ev_rate, 3),
            "placebo_rate_per_1000km2": round(pl_rate, 3),
            "event_to_placebo_rate_ratio": round(rate_ratio, 3) if math.isfinite(rate_ratio) else None,
        },
        "injection_recovery_limits": inj,
    }

    out_json = BASE_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"\nSaved {out_json}")
    return results


if __name__ == "__main__":
    analyze_all()
