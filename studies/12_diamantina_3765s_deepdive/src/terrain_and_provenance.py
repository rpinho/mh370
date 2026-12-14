"""
Pillar 1: High-Resolution Terrain, Koopman POD & ATSB Phase 1/2 Vessel/AUV Provenance Audit
for Hypothesis B (37.18°S–37.75°S Zero-Loiter Envelope & #1 Diamantina Cluster at -37.650, 88.529).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import netCDF4
import numpy as np
import rasterio
from rasterio.features import rasterize
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import label, uniform_filter
from scipy.optimize import brentq
from shapely.geometry import shape

# WGS84 & Inmarsat-3F1 7th Arc constants (matching 02_sofar_318s_deepdive)
WGS84_A = 6378.137
WGS84_F = 1.0 / 298.257223563
WGS84_E2 = 2.0 * WGS84_F - WGS84_F * WGS84_F
EARTH_RADIUS_KM = 6371.0088
NM_TO_KM = 1.852

SAT_LAT_DEG = -1.570
SAT_LON_DEG = 64.535
SAT_RADIUS_KM = 42165.4
SEVENTH_ARC_SLANT_RANGE_KM = 37709.702


def geod_to_ecef(lat_deg: float, lon_deg: float, h_km: float = 0.0) -> np.ndarray:
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    s, c = math.sin(lat), math.cos(lat)
    n = WGS84_A / math.sqrt(1.0 - WGS84_E2 * s * s)
    return np.array(
        [
            (n + h_km) * c * math.cos(lon),
            (n + h_km) * c * math.sin(lon),
            (n * (1.0 - WGS84_E2) + h_km) * s,
        ],
        dtype=np.float64,
    )


_P_SAT = SAT_RADIUS_KM * np.array(
    [
        math.cos(math.radians(SAT_LAT_DEG)) * math.cos(math.radians(SAT_LON_DEG)),
        math.cos(math.radians(SAT_LAT_DEG)) * math.sin(math.radians(SAT_LON_DEG)),
        math.sin(math.radians(SAT_LAT_DEG)),
    ],
    dtype=np.float64,
)


def seventh_arc_lon(lat_deg: float) -> float:
    def residual(lon_deg: float) -> float:
        return float(np.linalg.norm(geod_to_ecef(lat_deg, lon_deg) - _P_SAT) - SEVENTH_ARC_SLANT_RANGE_KM)

    return float(brentq(residual, 70.0, 120.0, xtol=1e-7))


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def signed_distance_to_7th_arc(lat_deg: float, lon_deg: float) -> dict[str, float]:
    """
    Compute exact closest point on the 00:19 UTC 7th Arc and signed perpendicular offset in NM & km.
    Sign convention: negative = inside/west (closer to satellite, slant_range < R_arc),
                     positive = outside/east (farther from satellite, slant_range > R_arc).
    """
    # Coarse search then golden-section refinement over arc latitude
    cand_lats = np.linspace(lat_deg - 1.5, lat_deg + 1.5, 601)
    best_d = 1e9
    best_lat = lat_deg
    best_lon = seventh_arc_lon(lat_deg)
    for clat in cand_lats:
        clon = seventh_arc_lon(float(clat))
        d = haversine_km(lat_deg, lon_deg, float(clat), clon)
        if d < best_d:
            best_d = d
            best_lat = float(clat)
            best_lon = clon

    # Fine refinement around best_lat
    fine_lats = np.linspace(best_lat - 0.02, best_lat + 0.02, 401)
    for clat in fine_lats:
        clon = seventh_arc_lon(float(clat))
        d = haversine_km(lat_deg, lon_deg, float(clat), clon)
        if d < best_d:
            best_d = d
            best_lat = float(clat)
            best_lon = clon

    slant_km = float(np.linalg.norm(geod_to_ecef(lat_deg, lon_deg) - _P_SAT))
    sign = 1.0 if slant_km >= SEVENTH_ARC_SLANT_RANGE_KM else -1.0
    return {
        "nearest_arc_lat": round(best_lat, 5),
        "nearest_arc_lon": round(best_lon, 5),
        "signed_offset_km": round(sign * best_d, 3),
        "signed_offset_nm": round(sign * best_d / NM_TO_KM, 3),
        "abs_offset_nm": round(best_d / NM_TO_KM, 3),
        "side": "outside_east" if sign > 0 else "inside_west",
    }


def load_gmrt_netcdf(nc_path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Load GMT-style GMRT NetCDF grid -> (lats_asc, lons_asc, elev_m [nlat, nlon])."""
    with netCDF4.Dataset(nc_path, "r") as ds:
        x0, x1 = [float(v) for v in ds.variables["x_range"][:]]
        y0, y1 = [float(v) for v in ds.variables["y_range"][:]]
        nx, ny = [int(v) for v in ds.variables["dimension"][:]]
        z_flat = np.asarray(ds.variables["z"][:], dtype=np.float64)
    z_2d = z_flat.reshape((ny, nx))[::-1, :]
    lats = np.linspace(y0, y1, ny)
    lons = np.linspace(x0, x1, nx)
    return lats, lons, z_2d


def compute_terrain_derivatives(
    lats: np.ndarray,
    lons: np.ndarray,
    elev_m: np.ndarray,
) -> dict[str, np.ndarray]:
    """
    Horn's 3x3 seafloor slope (deg), 5x5 local relief sigma_z (m),
    Terrain Ruggedness Index (TRI, m), and Koopman POD for Deep Tow SSS and HUGIN AUV.
    """
    dlat_m = float(np.median(np.diff(lats))) * 111132.95
    mean_lat_rad = math.radians(float(np.mean(lats)))
    dlon_m = float(np.median(np.diff(lons))) * 111319.49 * math.cos(mean_lat_rad)

    z = np.asarray(elev_m, dtype=np.float64)
    finite_mask = np.isfinite(z)
    if not np.all(finite_mask):
        # Fill any rare GMRT nodata pixels via nearest-neighbor for derivative filters, then mask back
        from scipy.ndimage import distance_transform_edt

        _, nearest_idx = distance_transform_edt(~finite_mask, return_indices=True)
        z_filled = z[tuple(nearest_idx)]
    else:
        z_filled = z

    # Pad edges by replication to prevent edge-NaN cliff artifacts
    z_pad = np.pad(z_filled, 1, mode="edge")
    dz_dx = (
        (z_pad[:-2, 2:] + 2.0 * z_pad[1:-1, 2:] + z_pad[2:, 2:])
        - (z_pad[:-2, :-2] + 2.0 * z_pad[1:-1, :-2] + z_pad[2:, :-2])
    ) / (8.0 * dlon_m)
    dz_dy = (
        (z_pad[2:, :-2] + 2.0 * z_pad[2:, 1:-1] + z_pad[2:, 2:])
        - (z_pad[:-2, :-2] + 2.0 * z_pad[:-2, 1:-1] + z_pad[:-2, 2:])
    ) / (8.0 * dlat_m)
    slope_deg = np.degrees(np.arctan(np.hypot(dz_dx, dz_dy)))

    # 5x5 local relief std (sigma_z)
    mean_z = uniform_filter(z_filled, size=5, mode="nearest")
    mean_z2 = uniform_filter(z_filled * z_filled, size=5, mode="nearest")
    sigma_z = np.sqrt(np.maximum(0.0, mean_z2 - mean_z * mean_z))

    # 3x3 TRI (mean absolute diff to 8 neighbors)
    diffs = [
        np.abs(z_filled - z_pad[:-2, :-2]),
        np.abs(z_filled - z_pad[:-2, 1:-1]),
        np.abs(z_filled - z_pad[:-2, 2:]),
        np.abs(z_filled - z_pad[1:-1, :-2]),
        np.abs(z_filled - z_pad[1:-1, 2:]),
        np.abs(z_filled - z_pad[2:, :-2]),
        np.abs(z_filled - z_pad[2:, 1:-1]),
        np.abs(z_filled - z_pad[2:, 2:]),
    ]
    tri_m = np.mean(diffs, axis=0)

    # Koopman POD models (matching mh370_sas_swath_pod_map Model B & 04_oi2018_holidays)
    # Deep Tow SSS: POD0 = 0.90, theta_c = 15 deg, sigma_c = 150 m
    pod_deeptow = 0.90 * np.exp(-((slope_deg / 15.0) ** 2) - ((sigma_z / 150.0) ** 2))
    # HUGIN 6000 AUV: POD0 = 0.92, theta_c = 25 deg, sigma_c = 200 m (pitch/altitude tracking limit ~25 deg)
    pod_auv = 0.92 * np.exp(-((slope_deg / 25.0) ** 2) - ((sigma_z / 200.0) ** 2))

    return {
        "dlat_m": dlat_m,
        "dlon_m": dlon_m,
        "n_nan_pixels": int(np.sum(~finite_mask)),
        "elev_filled_m": z_filled,
        "slope_deg": slope_deg,
        "sigma_z_m": sigma_z,
        "tri_m": tri_m,
        "pod_deeptow": pod_deeptow,
        "pod_auv": pod_auv,
    }


def compute_grid_arc_offsets(lats: np.ndarray, lons: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Fast vectorized signed distance (NM) and nearest arc latitude for every pixel in (lats, lons).
    """
    # Sample 7th Arc finely from -39.0 to -36.0
    arc_lats = np.linspace(-39.0, -36.0, 601)
    arc_lons = np.array([seventh_arc_lon(float(a)) for a in arc_lats])
    # ECEF coordinates of arc points
    arc_ecef = np.array([geod_to_ecef(float(a), float(o)) for a, o in zip(arc_lats, arc_lons)])

    lat_grid, lon_grid = np.meshgrid(lats, lons, indexing="ij")
    # Downsample by 4x then bilinearly interpolate (offset varies smoothly at ~100 km scale!)
    sub_y = np.arange(0, len(lats), 4)
    if sub_y[-1] != len(lats) - 1:
        sub_y = np.append(sub_y, len(lats) - 1)
    sub_x = np.arange(0, len(lons), 4)
    if sub_x[-1] != len(lons) - 1:
        sub_x = np.append(sub_x, len(lons) - 1)

    slat = lats[sub_y]
    slon = lons[sub_x]
    glat, glon = np.meshgrid(slat, slon, indexing="ij")
    glat_r = np.radians(glat)
    glon_r = np.radians(glon)
    s = np.sin(glat_r)
    c = np.cos(glat_r)
    n = WGS84_A / np.sqrt(1.0 - WGS84_E2 * s * s)
    px = n * c * np.cos(glon_r)
    py = n * c * np.sin(glon_r)
    pz = n * (1.0 - WGS84_E2) * s

    pts = np.stack([px, py, pz], axis=-1).reshape(-1, 3)
    # Chunked distance to arc_ecef
    n_pts = pts.shape[0]
    min_dist_km = np.empty(n_pts, dtype=np.float64)
    near_lat = np.empty(n_pts, dtype=np.float64)
    chunk = 5000
    for i in range(0, n_pts, chunk):
        p = pts[i : i + chunk]
        d2 = np.sum((p[:, None, :] - arc_ecef[None, :, :]) ** 2, axis=-1)
        idx = np.argmin(d2, axis=1)
        # Chord length to great-circle distance is accurate to <0.001% over <100 km
        min_dist_km[i : i + chunk] = np.sqrt(d2[np.arange(len(p)), idx])
        near_lat[i : i + chunk] = arc_lats[idx]

    slant_km = np.linalg.norm(pts - _P_SAT[None, :], axis=1)
    sign = np.where(slant_km >= SEVENTH_ARC_SLANT_RANGE_KM, 1.0, -1.0)
    signed_nm_sub = (sign * min_dist_km / NM_TO_KM).reshape(len(slat), len(slon))
    near_lat_sub = near_lat.reshape(len(slat), len(slon))

    interp_nm = RegularGridInterpolator((slat, slon), signed_nm_sub, method="linear")
    interp_lat = RegularGridInterpolator((slat, slon), near_lat_sub, method="linear")
    query = np.column_stack([lat_grid.ravel(), lon_grid.ravel()])
    return (
        interp_nm(query).reshape(len(lats), len(lons)),
        interp_lat(query).reshape(len(lats), len(lons)),
    )


def rasterize_geojson_to_grid(geojson_path: Path, lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
    """Rasterize GeoJSON features onto (lats_asc, lons_asc) boolean mask."""
    data = json.loads(geojson_path.read_text())
    geoms = [(shape(f["geometry"]), 1) for f in data.get("features", []) if f.get("geometry")]
    if not geoms:
        return np.zeros((len(lats), len(lons)), dtype=bool)
    dlat = float(np.median(np.diff(lats)))
    dlon = float(np.median(np.diff(lons)))
    # rasterio affine goes north-to-south (lats descending)
    transform = rasterio.transform.from_origin(
        float(lons[0]) - dlon / 2.0,
        float(lats[-1]) + dlat / 2.0,
        dlon,
        dlat,
    )
    arr_ns = rasterize(
        geoms,
        out_shape=(len(lats), len(lons)),
        transform=transform,
        fill=0,
        dtype=np.uint8,
        all_touched=False,
    )
    return arr_ns[::-1, :] > 0


def sample_geotiff_to_grid(tif_path: Path, lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
    """Sample a GeoTIFF (e.g. bathy_S37_38.tif or mosaic5m_z10_S37_38.tif) onto (lats_asc, lons_asc)."""
    with rasterio.open(tif_path) as ds:
        arr = ds.read(1).astype(np.float64)
        nodata = ds.nodata
        if nodata is not None:
            arr = np.where(arr == nodata, np.nan, arr)
        b = ds.bounds
        t_lons = np.linspace(b.left, b.right, ds.width)
        # rasterio row 0 is north (b.top)
        t_lats = np.linspace(b.bottom, b.top, ds.height)
        arr_sn = arr[::-1, :]

    interp = RegularGridInterpolator(
        (t_lats, t_lons), arr_sn, method="nearest", bounds_error=False, fill_value=np.nan
    )
    lat_g, lon_g = np.meshgrid(lats, lons, indexing="ij")
    return interp(np.column_stack([lat_g.ravel(), lon_g.ravel()])).reshape(len(lats), len(lons))


def summarize_mask(
    mask: np.ndarray,
    elev_m: np.ndarray,
    deriv: dict[str, np.ndarray],
    pixel_area_km2: np.ndarray,
    cov_masks: dict[str, np.ndarray],
) -> dict[str, Any]:
    if not np.any(mask):
        return {"area_km2": 0.0, "n_pixels": 0}
    area = float(np.sum(pixel_area_km2[mask]))
    depth = -elev_m[mask]  # positive depth in meters
    slope = deriv["slope_deg"][mask]
    sig_z = deriv["sigma_z_m"][mask]
    tri = deriv["tri_m"][mask]
    pod_dt = deriv["pod_deeptow"][mask]
    pod_auv = deriv["pod_auv"][mask]
    pa = pixel_area_km2[mask]

    def area_frac(cond: np.ndarray) -> tuple[float, float]:
        a = float(np.sum(pa[cond]))
        return round(a, 2), round(100.0 * a / area, 2)

    a15, f15 = area_frac(slope > 15.0)
    a25, f25 = area_frac(slope > 25.0)
    a35, f35 = area_frac(slope > 35.0)
    apod50_dt, fpod50_dt = area_frac(pod_dt < 0.50)
    apod20_dt, fpod20_dt = area_frac(pod_dt < 0.20)
    apod50_auv, fpod50_auv = area_frac(pod_auv < 0.50)

    cov_stats = {}
    for k, cm in cov_masks.items():
        ca = float(np.sum(pa[cm[mask]]))
        cov_stats[k] = {"area_km2": round(ca, 2), "pct": round(100.0 * ca / area, 2)}

    return {
        "n_pixels": int(np.sum(mask)),
        "area_km2": round(area, 2),
        "depth_m": {
            "min": round(float(np.min(depth)), 1),
            "median": round(float(np.median(depth)), 1),
            "mean": round(float(np.mean(depth)), 1),
            "max": round(float(np.max(depth)), 1),
            "relief_m": round(float(np.max(depth) - np.min(depth)), 1),
        },
        "slope_deg": {
            "mean": round(float(np.mean(slope)), 2),
            "p95": round(float(np.percentile(slope, 95)), 2),
            "max": round(float(np.max(slope)), 2),
            "gt15_km2": a15,
            "gt15_pct": f15,
            "gt25_km2": a25,
            "gt25_pct": f25,
            "gt35_km2": a35,
            "gt35_pct": f35,
        },
        "sigma_z_m": {
            "mean": round(float(np.mean(sig_z)), 1),
            "p95": round(float(np.percentile(sig_z, 95)), 1),
            "max": round(float(np.max(sig_z)), 1),
        },
        "tri_m": {
            "mean": round(float(np.mean(tri)), 1),
            "p95": round(float(np.percentile(tri, 95)), 1),
            "max": round(float(np.max(tri)), 1),
        },
        "koopman_pod_deeptow": {
            "mean": round(float(np.sum(pod_dt * pa) / area), 4),
            "min": round(float(np.min(pod_dt)), 4),
            "eff_uncleared_km2": round(float(np.sum((1.0 - pod_dt) * pa)), 2),
            "pod_lt_050_km2": apod50_dt,
            "pod_lt_050_pct": fpod50_dt,
            "pod_lt_020_km2": apod20_dt,
            "pod_lt_020_pct": fpod20_dt,
        },
        "koopman_pod_auv_hugin": {
            "mean": round(float(np.sum(pod_auv * pa) / area), 4),
            "min": round(float(np.min(pod_auv)), 4),
            "eff_uncleared_km2": round(float(np.sum((1.0 - pod_auv) * pa)), 2),
            "pod_lt_050_km2": apod50_auv,
            "pod_lt_050_pct": fpod50_auv,
        },
        "coverage": cov_stats,
    }


def run_pillar1(
    gmrt_high_path: Path,
    sonar_raw_dir: Path,
) -> dict[str, Any]:
    lats, lons, elev_m = load_gmrt_netcdf(gmrt_high_path)
    deriv = compute_terrain_derivatives(lats, lons, elev_m)

    # Pixel area array (km^2)
    dlat_km = float(np.median(np.diff(lats))) * 111.13295
    dlon_km_row = float(np.median(np.diff(lons))) * 111.31949 * np.cos(np.radians(lats))
    pixel_area_km2 = np.repeat((dlat_km * dlon_km_row)[:, None], len(lons), axis=1)

    # Cross-check high-res GMRT against local AusSeabed/GMRT bathy_S37_38.tif
    aus_bathy_path = sonar_raw_dir / "bathy_S37_38.tif"
    aus_elev = sample_geotiff_to_grid(aus_bathy_path, lats, lons)
    valid_cmp = np.isfinite(aus_elev) & np.isfinite(elev_m)
    diff_bathy = elev_m[valid_cmp] - aus_elev[valid_cmp]
    bathy_crosscheck = {
        "n_overlap_pixels": int(np.sum(valid_cmp)),
        "mean_bias_m": round(float(np.mean(diff_bathy)), 2),
        "rmse_m": round(float(np.sqrt(np.mean(diff_bathy ** 2))), 2),
        "p95_abs_diff_m": round(float(np.percentile(np.abs(diff_bathy), 95)), 2),
        "gmrt_native_spacing_m": [round(deriv["dlat_m"], 1), round(deriv["dlon_m"], 1)],
    }

    # Exact signed distances to 7th Arc for key targets
    key_points = {
        "diamantina_rank1_cluster": (-37.650, 88.529),
        "diamantina_rank7_cluster": (-37.375, 89.119),
        "diamantina_rank10_cluster": (-37.124, 88.898),
        "zero_loiter_37p36S_0NM": (-37.360, seventh_arc_lon(-37.360)),
        "zero_loiter_37p65S_0NM": (-37.650, seventh_arc_lon(-37.650)),
        "zero_loiter_37p18S_0NM": (-37.180, seventh_arc_lon(-37.180)),
        "zero_loiter_37p75S_0NM": (-37.750, seventh_arc_lon(-37.750)),
    }
    point_geometry = {}
    for name, (plat, plon) in key_points.items():
        dinfo = signed_distance_to_7th_arc(plat, plon)
        iy = int(np.argmin(np.abs(lats - plat)))
        ix = int(np.argmin(np.abs(lons - plon)))
        point_geometry[name] = {
            "lat": round(plat, 5),
            "lon": round(plon, 5),
            **dinfo,
            "depth_m": round(float(-elev_m[iy, ix]), 1),
            "local_slope_deg": round(float(deriv["slope_deg"][iy, ix]), 2),
            "local_pod_deeptow": round(float(deriv["pod_deeptow"][iy, ix]), 4),
            "local_pod_auv": round(float(deriv["pod_auv"][iy, ix]), 4),
        }

    # Vectorized arc offset & nearest arc lat
    signed_nm, near_lat = compute_grid_arc_offsets(lats, lons)

    # Search provenance masks
    p1_bathy_mask = rasterize_geojson_to_grid(sonar_raw_dir / "phase1_bathy_150m.geojson", lats, lons)
    p2_deeptow_mask = rasterize_geojson_to_grid(sonar_raw_dir / "phase2_sss_deeptow.geojson", lats, lons)
    p2_dhj_wfs_mask = rasterize_geojson_to_grid(sonar_raw_dir / "phase2_sas_dhj.geojson", lats, lons)
    p2_gophx_wfs_mask = rasterize_geojson_to_grid(sonar_raw_dir / "phase2_sas_gophoenix.geojson", lats, lons)

    # Complete 4-layer 5m mosaic (z10) composited across S36_37, S37_38, S38_39 (no latitude cutoff!)
    p2_mosaic4_mask = np.zeros((len(lats), len(lons)), dtype=bool)
    for sec in ("S36_37", "S37_38", "S38_39"):
        mpath = sonar_raw_dir / f"mosaic5m_z10_{sec}.tif"
        if mpath.exists():
            mv = sample_geotiff_to_grid(mpath, lats, lons)
            p2_mosaic4_mask |= np.isfinite(mv) & (mv > 0)
    # AUV-infill-only pixels: covered by 4-layer mosaic, NOT by Deep Tow SSS WFS
    auv_only_infill_mask = p2_mosaic4_mask & (~p2_deeptow_mask)
    # Use filled elevation for summary statistics so zero NaNs appear
    elev_clean = deriv["elev_filled_m"]

    cov_masks = {
        "phase1_bathy_150m": p1_bathy_mask,
        "phase2_deeptow_sss": p2_deeptow_mask,
        "phase2_dhj_sas_wfs_box": p2_dhj_wfs_mask,
        "phase2_gophoenix_sas": p2_gophx_wfs_mask,
        "phase2_4layer_mosaic5m_incl_auv": p2_mosaic4_mask,
        "auv_only_infill_beyond_deeptow": auv_only_infill_mask,
    }

    # Identify connected steep-slope holiday cluster containing (-37.650, 88.529)
    # Using Worker 4's exact Class B threshold: slope > 15 deg OR sigma_z > 150 m OR pod_deeptow < 0.50
    steep_mask = (deriv["slope_deg"] > 15.0) | (deriv["sigma_z_m"] > 150.0) | (deriv["pod_deeptow"] < 0.50)
    labeled, _ = label(steep_mask)
    iy0 = int(np.argmin(np.abs(lats - (-37.650))))
    ix0 = int(np.argmin(np.abs(lons - 88.529)))
    # Find nearest steep pixel within 5 km of (-37.650, 88.529)
    win_r = 50
    sub_lab = labeled[max(0, iy0 - win_r) : iy0 + win_r + 1, max(0, ix0 - win_r) : ix0 + win_r + 1]
    unique_labs, counts = np.unique(sub_lab[sub_lab > 0], return_counts=True)
    if len(unique_labs) > 0:
        main_lab = int(unique_labs[np.argmax(counts)])
        cluster1_mask = labeled == main_lab
    else:
        cluster1_mask = np.zeros_like(steep_mask)

    # Also compute a clean 20 km x 20 km local box centered on (-37.650, 88.529)
    lat_g, lon_g = np.meshgrid(lats, lons, indexing="ij")
    box_20km_mask = (
        (np.abs(lat_g - (-37.650)) <= 10.0 / 111.13)
        & (np.abs(lon_g - 88.529) <= 10.0 / (111.32 * math.cos(math.radians(-37.650))))
    )

    # Hypothesis B Zero-Loiter Envelope: 37.18S–37.75S x ±25 NM (and ±40 NM)
    in_lat_band = (near_lat >= -37.75) & (near_lat <= -37.18)
    corridor_25nm = in_lat_band & (np.abs(signed_nm) <= 25.0)
    corridor_10nm = in_lat_band & (np.abs(signed_nm) <= 10.0)
    corridor_west_flank = in_lat_band & (signed_nm >= -25.0) & (signed_nm < -10.0)
    corridor_east_flank = in_lat_band & (signed_nm > 10.0) & (signed_nm <= 25.0)
    corridor_40nm = in_lat_band & (np.abs(signed_nm) <= 40.0)

    # Cluster #1 exact offset range from 7th Arc
    c1_offsets = signed_nm[cluster1_mask] if np.any(cluster1_mask) else np.array([np.nan])
    c1_lats = lat_g[cluster1_mask] if np.any(cluster1_mask) else np.array([np.nan])
    c1_lons = lon_g[cluster1_mask] if np.any(cluster1_mask) else np.array([np.nan])

    return {
        "bathy_crosscheck": {**bathy_crosscheck, "gmrt_nan_pixels_filled": deriv["n_nan_pixels"]},
        "key_points": point_geometry,
        "cluster1_connected_steep": {
            **summarize_mask(cluster1_mask, elev_clean, deriv, pixel_area_km2, cov_masks),
            "centroid_lat": round(float(np.mean(c1_lats)), 4),
            "centroid_lon": round(float(np.mean(c1_lons)), 4),
            "lat_bounds": [round(float(np.min(c1_lats)), 4), round(float(np.max(c1_lats)), 4)],
            "lon_bounds": [round(float(np.min(c1_lons)), 4), round(float(np.max(c1_lons)), 4)],
            "arc_offset_nm_range": [round(float(np.min(c1_offsets)), 2), round(float(np.max(c1_offsets)), 2)],
            "arc_offset_nm_median": round(float(np.median(c1_offsets)), 2),
        },
        "cluster1_20km_box": summarize_mask(box_20km_mask, elev_clean, deriv, pixel_area_km2, cov_masks),
        "corridor_3718S_3775S_pm25NM": summarize_mask(corridor_25nm, elev_clean, deriv, pixel_area_km2, cov_masks),
        "corridor_3718S_3775S_pm10NM": summarize_mask(corridor_10nm, elev_clean, deriv, pixel_area_km2, cov_masks),
        "corridor_3718S_3775S_west_m25_m10NM": summarize_mask(
            corridor_west_flank, elev_clean, deriv, pixel_area_km2, cov_masks
        ),
        "corridor_3718S_3775S_east_p10_p25NM": summarize_mask(
            corridor_east_flank, elev_clean, deriv, pixel_area_km2, cov_masks
        ),
        "corridor_3718S_3775S_pm40NM": summarize_mask(corridor_40nm, elev_clean, deriv, pixel_area_km2, cov_masks),
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    res = run_pillar1(
        gmrt_high_path=root / "data/gmrt_369s_381s_high.nc",
        sonar_raw_dir=Path("<LOCAL_DATA_DIR>"),
    )
    out = root / "results/pillar1_terrain_provenance.json"
    out.write_text(json.dumps(res, indent=2))
    print(json.dumps(res, indent=2))
