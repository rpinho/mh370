"""3D Geometric Side-Scan Sonar (SSS) Line-of-Sight Ray-Tracing Engine.

Strictly local/private MH370 Wave 3 Worker 6 analysis over real GMRT v4.5.1
(~50 m / 100 m) multibeam bathymetry and local AusSeabed (~150-200 m) GeoTIFFs
for Top-4 Fork A targets (MH370-H01..H04).

Physics modeled (ATSB Phase 2 Deep Tow EdgeTech DT-1 / Klein SSS):
- Towfish altitude: h_alt = 100 m above cable-smoothed local nadir seabed
  (Gaussian along-track smoothing length L_cable = 400 m, range 300-500 m).
- Swath half-width: +/- 1,000 m, with +/- 60 m nadir blind zone.
- Parallel survey lines spaced 1,400 m (~30% swath overlap) oriented parallel
  to the 7th Arc (040 deg / 220 deg T) and orthogonal infill (130 deg / 310 deg T).
- Exact 3D cross-track acoustic line-of-sight (LOS) ray-tracing:
  A seabed pixel at cross-track ground range r in [r_nadir, r_max] with elevation
  z_target is geometrically occluded (100%-blind) from a towfish at (0, z_fish)
  if and only if there exists an intervening point 0 < t < r along the horizontal
  cross-track ray where terrain z(t) rises above the straight acoustic ray:
      z(t) >= z_fish + ((z_target - z_fish) / r) * t.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from rasterio.warp import Resampling, calculate_default_transform, reproject
from scipy.ndimage import gaussian_filter1d, label, map_coordinates
from shapely.geometry import shape
from shapely.ops import transform as shapely_transform


UTM_46S_EPSG = "EPSG:32746"
WGS84_EPSG = "EPSG:4326"


@dataclass
class SonarConfig:
    """ATSB Phase 2 Deep Tow EdgeTech DT-1 / Klein SSS geometric parameters."""

    altitude_m: float = 100.0
    cable_smooth_m: float = 400.0  # FWHM cable-response smoothing (300-500 m)
    min_clearance_m: float = 25.0  # Winch safety floor above sharp nadir peaks
    swath_half_width_m: float = 1000.0
    nadir_blind_half_width_m: float = 60.0
    line_spacing_m: float = 1400.0
    ray_step_m: float = 25.0
    azimuth_parallel_deg: float = 40.0  # 040/220 deg T (parallel to 7th Arc)
    azimuth_orthogonal_deg: float = 130.0  # 130/310 deg T (orthogonal infill)


def raytrace_1d_profile(
    r_m: np.ndarray,
    z_m: np.ndarray,
    z_fish_m: float,
    r_nadir_m: float = 60.0,
    r_max_m: float = 1000.0,
    enforce_horizon: bool = False,
    eps: float = 1e-7,
) -> np.ndarray:
    """Exact 1D cross-track geometric LOS illumination along a monotonic range array.

    Parameters
    ----------
    r_m : 1D array of positive horizontal ground ranges (strictly increasing, > 0).
    z_m : 1D array of seabed elevations (meters, positive upward, e.g., -4000 m).
    z_fish_m : float, towfish elevation (meters, positive upward, e.g., -3900 m).
    r_nadir_m : float, nadir blind-zone half-width (meters).
    r_max_m : float, maximum swath half-width (meters).
    enforce_horizon : bool, if True require z_m <= z_fish_m (downward-looking SSS).

    Returns
    -------
    illuminated : 1D bool array (True = unobstructed LOS & within [r_nadir, r_max]).
    """
    r_m = np.asarray(r_m, dtype=np.float64)
    z_m = np.asarray(z_m, dtype=np.float64)
    if r_m.ndim != 1 or z_m.shape != r_m.shape:
        raise ValueError("r_m and z_m must be 1D arrays of identical shape")
    if np.any(r_m <= 0):
        raise ValueError("r_m must be strictly positive")

    slopes = (z_m - z_fish_m) / r_m
    running_max = np.empty_like(slopes)
    cur_max = -np.inf
    for i in range(len(slopes)):
        running_max[i] = cur_max
        if slopes[i] > cur_max:
            cur_max = slopes[i]

    los_clear = slopes > (running_max + eps)
    in_swath = (r_m >= r_nadir_m) & (r_m <= r_max_m)
    if enforce_horizon:
        return los_clear & in_swath & (z_m <= z_fish_m)
    return los_clear & in_swath


def reproject_dem_to_utm(
    tif_path: str,
    target_res_m: float = 50.0,
    dst_crs: str = UTM_46S_EPSG,
) -> Tuple[np.ndarray, Affine, str]:
    """Reproject a geographic GeoTIFF DEM to isotropic metric UTM grid."""
    with rasterio.open(tif_path) as src:
        transform, width, height = calculate_default_transform(
            src.crs, dst_crs, src.width, src.height, *src.bounds, resolution=target_res_m
        )
        dst_arr = np.full((height, width), np.nan, dtype=np.float32)
        src_nodata = src.nodata
        reproject(
            source=rasterio.band(src, 1),
            destination=dst_arr,
            src_transform=src.transform,
            src_crs=src.crs,
            src_nodata=src_nodata,
            dst_transform=transform,
            dst_crs=dst_crs,
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )
        # Fill any tiny isolated NaN edges via nearest neighbor only if < 1%
        nan_mask = ~np.isfinite(dst_arr)
        if np.any(nan_mask) and np.mean(nan_mask) < 0.05:
            from scipy.ndimage import distance_transform_edt

            idx = distance_transform_edt(nan_mask, return_distances=False, return_indices=True)
            dst_arr = dst_arr[tuple(idx)]
    return dst_arr.astype(np.float64), transform, dst_crs


def rasterize_target_polygon(
    geojson_geom: dict,
    dem_shape: Tuple[int, int],
    transform: Affine,
    dst_crs: str = UTM_46S_EPSG,
) -> np.ndarray:
    """Rasterize a WGS84 GeoJSON polygon onto the UTM DEM grid."""
    geom_wgs = shape(geojson_geom)
    transformer = Transformer.from_crs(WGS84_EPSG, dst_crs, always_xy=True)
    geom_utm = shapely_transform(transformer.transform, geom_wgs)
    mask = rasterize(
        [(geom_utm, 1)],
        out_shape=dem_shape,
        transform=transform,
        fill=0,
        dtype=np.uint8,
        all_touched=False,
    )
    return mask.astype(bool)


def _sample_dem_bilinear(
    dem: np.ndarray,
    transform: Affine,
    x_easting: np.ndarray,
    y_northing: np.ndarray,
) -> np.ndarray:
    """Bilinearly sample UTM DEM at arbitrary (Easting, Northing) arrays."""
    # Affine: x = c + a * (col + 0.5), y = f + e * (row + 0.5)
    # Using pixel-center convention: col = (x - c)/a - 0.5, row = (y - f)/e - 0.5
    col = (x_easting - transform.c) / transform.a - 0.5
    row = (y_northing - transform.f) / transform.e - 0.5
    coords = np.vstack([row.ravel(), col.ravel()])
    vals = map_coordinates(dem, coords, order=1, mode="nearest")
    return vals.reshape(x_easting.shape)


def _compute_smoothed_towfish_z(
    dem: np.ndarray,
    transform: Affine,
    u_min: float,
    u_max: float,
    v_line: float,
    ux: float,
    uy: float,
    vx: float,
    vy: float,
    x0: float,
    y0: float,
    cfg: SonarConfig,
    u_step: float = 25.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute cable-smoothed towfish elevation z_fish(u) along one survey line."""
    pad_u = max(1000.0, 3.0 * cfg.cable_smooth_m)
    u_grid = np.arange(u_min - pad_u, u_max + pad_u + u_step, u_step, dtype=np.float64)
    x_nadir = x0 + u_grid * ux + v_line * vx
    y_nadir = y0 + u_grid * uy + v_line * vy
    z_nadir = _sample_dem_bilinear(dem, transform, x_nadir, y_nadir)

    # Cable-response Gaussian smoothing: FWHM = 2.35482 * sigma
    sigma_samples = (cfg.cable_smooth_m / 2.35482) / u_step
    if sigma_samples > 0.1:
        z_smooth = gaussian_filter1d(z_nadir, sigma=sigma_samples, mode="nearest")
    else:
        z_smooth = z_nadir.copy()

    z_fish = np.maximum(z_smooth + cfg.altitude_m, z_nadir + cfg.min_clearance_m)
    return u_grid, z_fish


def trace_parallel_survey(
    dem: np.ndarray,
    transform: Affine,
    target_mask: np.ndarray,
    azimuth_deg: float,
    cfg: SonarConfig,
    phase_offset_m: float = 0.0,
    look_side: str = "both",
    enforce_horizon: bool = False,
    eps: float = 1e-7,
) -> Dict[str, np.ndarray]:
    """Ray-trace a full grid of parallel SSS lines over all pixels in target_mask.

    Parameters
    ----------
    dem : 2D float64 UTM elevation array (meters, positive upward).
    transform : Affine transform of `dem`.
    target_mask : 2D bool array indicating pixels inside the target polygon.
    azimuth_deg : Survey track heading clockwise from True North (e.g., 40 or 130).
    cfg : SonarConfig parameters.
    phase_offset_m : Lateral shift of the 1,400 m line grid along cross-track axis.
    look_side : "both" (normal dual-sided SSS), "starboard" (+v only), or "port" (-v only).

    Returns
    -------
    dict with 2D bool arrays (same shape as dem) restricted to target_mask:
      - "illuminated": True if pixel has unobstructed LOS from >= 1 line
      - "nadir_blind": True if pixel is inside +/-60 m nadir zone of a line and not illuminated by any other line
      - "terrain_shadow": True if pixel is in swath of >= 1 line, not nadir-only, and geometrically occluded by terrain
      - "blind_total": True if pixel is inside target_mask and NOT illuminated (100%-blind)
      - "look_count": uint8 array of how many distinct lines illuminate each pixel
    """
    rows, cols = np.where(target_mask)
    if len(rows) == 0:
        raise ValueError("target_mask has zero True pixels")

    # Pixel center coordinates in UTM
    x_pts = transform.c + (cols + 0.5) * transform.a
    y_pts = transform.f + (rows + 0.5) * transform.e
    z_pts = dem[rows, cols]

    # Origin at target center for numerical precision
    x0 = float(np.mean(x_pts))
    y0 = float(np.mean(y_pts))

    az_rad = math.radians(azimuth_deg)
    ux, uy = math.sin(az_rad), math.cos(az_rad)  # along-track unit vector
    vx, vy = math.cos(az_rad), -math.sin(az_rad)  # starboard cross-track unit vector

    dx_p = x_pts - x0
    dy_p = y_pts - y0
    u_pts = dx_p * ux + dy_p * uy
    v_pts = dx_p * vx + dy_p * vy

    u_min, u_max = float(np.min(u_pts)), float(np.max(u_pts))
    v_min, v_max = float(np.min(v_pts)), float(np.max(v_pts))

    # Build parallel survey lines covering [v_min - swath, v_max + swath]
    k_start = math.floor((v_min - cfg.swath_half_width_m - phase_offset_m) / cfg.line_spacing_m)
    k_end = math.ceil((v_max + cfg.swath_half_width_m - phase_offset_m) / cfg.line_spacing_m)
    v_lines = [phase_offset_m + k * cfg.line_spacing_m for k in range(k_start, k_end + 1)]

    n_pts = len(rows)
    look_count = np.zeros(n_pts, dtype=np.uint8)
    in_any_valid_swath = np.zeros(n_pts, dtype=bool)
    in_nadir_zone = np.zeros(n_pts, dtype=bool)

    dr = cfg.ray_step_m

    for v_line in v_lines:
        dv = v_pts - v_line  # signed cross-track distance (+ = starboard, - = port)
        r_abs = np.abs(dv)

        if look_side == "starboard":
            side_ok = dv > 0
        elif look_side == "port":
            side_ok = dv < 0
        else:
            side_ok = np.ones(n_pts, dtype=bool)

        in_nadir_zone |= r_abs < cfg.nadir_blind_half_width_m

        cand_idx = np.where(
            side_ok
            & (r_abs >= cfg.nadir_blind_half_width_m)
            & (r_abs <= cfg.swath_half_width_m)
        )[0]
        if len(cand_idx) == 0:
            continue

        in_any_valid_swath[cand_idx] = True

        # Compute cable-smoothed towfish elevation along this line
        u_grid, z_fish_grid = _compute_smoothed_towfish_z(
            dem=dem,
            transform=transform,
            u_min=float(np.min(u_pts[cand_idx])),
            u_max=float(np.max(u_pts[cand_idx])),
            v_line=v_line,
            ux=ux,
            uy=uy,
            vx=vx,
            vy=vy,
            x0=x0,
            y0=y0,
            cfg=cfg,
        )

        u_c = u_pts[cand_idx]
        dv_c = dv[cand_idx]
        r_c = r_abs[cand_idx]
        z_c = z_pts[cand_idx]
        sign_c = np.sign(dv_c)

        z_f = np.interp(u_c, u_grid, z_fish_grid)
        target_slope = (z_c - z_f) / r_c

        # Vectorized ray marching from t = dr to max(r_c) - dr in steps of dr
        max_r = float(np.max(r_c))
        t_steps = np.arange(dr, max_r, dr, dtype=np.float64)
        occluded = np.zeros(len(cand_idx), dtype=bool)
        if enforce_horizon:
            occluded |= z_c > z_f

        # Base nadir UTM coordinates for candidate pixels
        x_nadir_c = x0 + u_c * ux + v_line * vx
        y_nadir_c = y0 + u_c * uy + v_line * vy

        for t in t_steps:
            # Only test candidates not yet occluded and with r_c > t + 0.5*dr
            active = (~occluded) & (r_c > (t + 0.25 * dr))
            if not np.any(active):
                break
            a_idx = np.where(active)[0]
            x_t = x_nadir_c[a_idx] + (sign_c[a_idx] * t) * vx
            y_t = y_nadir_c[a_idx] + (sign_c[a_idx] * t) * vy
            z_t = _sample_dem_bilinear(dem, transform, x_t, y_t)
            slope_t = (z_t - z_f[a_idx]) / t
            hit = slope_t >= (target_slope[a_idx] - eps)
            if np.any(hit):
                occluded[a_idx[hit]] = True

        illum_local = ~occluded
        look_count[cand_idx[illum_local]] += 1

    # Map back to 2D arrays
    illum_2d = np.zeros(dem.shape, dtype=bool)
    blind_2d = np.zeros(dem.shape, dtype=bool)
    nadir_2d = np.zeros(dem.shape, dtype=bool)
    shadow_2d = np.zeros(dem.shape, dtype=bool)
    count_2d = np.zeros(dem.shape, dtype=np.uint8)

    illum_pts = look_count > 0
    blind_pts = ~illum_pts
    nadir_only_pts = blind_pts & (~in_any_valid_swath) & in_nadir_zone
    terrain_shadow_pts = blind_pts & in_any_valid_swath

    illum_2d[rows, cols] = illum_pts
    blind_2d[rows, cols] = blind_pts
    nadir_2d[rows, cols] = nadir_only_pts
    shadow_2d[rows, cols] = terrain_shadow_pts
    count_2d[rows, cols] = look_count

    return {
        "illuminated": illum_2d,
        "blind_total": blind_2d,
        "nadir_blind": nadir_2d,
        "terrain_shadow": shadow_2d,
        "look_count": count_2d,
    }


def extract_blind_pockets(
    blind_mask: np.ndarray,
    dem: np.ndarray,
    transform: Affine,
    top_n: int = 5,
    min_pixels: int = 4,
    orth_blind_mask: Optional[np.ndarray] = None,
) -> List[dict]:
    """Extract the largest contiguous 100%-blind acoustic-shadow pockets."""
    structure = np.ones((3, 3), dtype=int)  # 8-connectivity
    labeled, n_comp = label(blind_mask, structure=structure)
    if n_comp == 0:
        return []

    pix_area_m2 = abs(transform.a * transform.e)
    to_wgs = Transformer.from_crs(UTM_46S_EPSG, WGS84_EPSG, always_xy=True)

    counts = np.bincount(labeled.ravel())
    counts[0] = 0
    comp_ids = np.where(counts >= min_pixels)[0]
    comp_ids = comp_ids[np.argsort(counts[comp_ids])[::-1]]

    pockets: List[dict] = []
    for rank, cid in enumerate(comp_ids[:top_n], start=1):
        rr, cc = np.where(labeled == cid)
        xs = transform.c + (cc + 0.5) * transform.a
        ys = transform.f + (rr + 0.5) * transform.e
        zs = dem[rr, cc]

        cx, cy = float(np.mean(xs)), float(np.mean(ys))
        clon, clat = to_wgs.transform(cx, cy)

        # Bounding box in WGS84
        lons, lats = to_wgs.transform(xs, ys)
        area_m2 = float(len(rr) * pix_area_m2)

        pocket = {
            "rank": rank,
            "n_pixels": int(len(rr)),
            "area_m2": round(area_m2, 1),
            "area_km2": round(area_m2 / 1e6, 4),
            "centroid_lat": round(float(clat), 5),
            "centroid_lon": round(float(clon), 5),
            "bbox": [
                round(float(np.min(lats)), 5),
                round(float(np.max(lats)), 5),
                round(float(np.min(lons)), 5),
                round(float(np.max(lons)), 5),
            ],
            "depth_shallowest_m": round(float(np.max(zs)), 1),
            "depth_deepest_m": round(float(np.min(zs)), 1),
            "local_relief_m": round(float(np.max(zs) - np.min(zs)), 1),
        }
        if orth_blind_mask is not None:
            surv = orth_blind_mask[rr, cc]
            pocket["survives_orthogonal_pct"] = round(float(np.mean(surv) * 100.0), 1)
            pocket["survives_orthogonal_km2"] = round(float(np.sum(surv) * pix_area_m2 / 1e6), 4)
        pockets.append(pocket)

    return pockets
