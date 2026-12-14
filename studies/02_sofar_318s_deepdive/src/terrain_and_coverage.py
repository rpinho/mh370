"""
Terrain, Slope, Rugosity, Escarpment & Search-Coverage Analysis
for the MH370 7th Arc 31.5°S–32.5°S (core 31.8°S–32.2°S) Broken Ridge Corridor.

Data sources:
- GMRT v4.5.1 high-resolution bathymetry (~110 m native spacing, 31.4°S–32.6°S, 94.8°E–97.5°E)
- AusSeabed / ATSB 150 m multibeam bathymetry (bathy_S32_33.tif, 32.0°S–33.0°S cross-check)
- Official ATSB 2014–2017, Ocean Infinity 2018 (Seabed Constructor), OI 2024 proposed,
  and 2025–2026 Armada KML polygons/tracks.
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np
import xarray as xr
from matplotlib.path import Path as MplPath
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import uniform_filter
from scipy.optimize import brentq

# WGS84 & Inmarsat-3F1 7th Arc constants (matching mh370_sofar_3d_bathymetry_shadow)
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
    return np.array([
        (n + h_km) * c * math.cos(lon),
        (n + h_km) * c * math.sin(lon),
        (n * (1.0 - WGS84_E2) + h_km) * s,
    ], dtype=np.float64)


_P_SAT = SAT_RADIUS_KM * np.array([
    math.cos(math.radians(SAT_LAT_DEG)) * math.cos(math.radians(SAT_LON_DEG)),
    math.cos(math.radians(SAT_LAT_DEG)) * math.sin(math.radians(SAT_LON_DEG)),
    math.sin(math.radians(SAT_LAT_DEG)),
], dtype=np.float64)


def seventh_arc_lon(lat_deg: float) -> float:
    def residual(lon_deg: float) -> float:
        return float(np.linalg.norm(geod_to_ecef(lat_deg, lon_deg) - _P_SAT) - SEVENTH_ARC_SLANT_RANGE_KM)
    return float(brentq(residual, 70.0, 120.0, xtol=1e-7))


def initial_bearing_rad(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return math.atan2(y, x)


def destination_point(lat1: float, lon1: float, bearing_rad: float, dist_km: float) -> tuple[float, float]:
    p1 = math.radians(lat1)
    l1 = math.radians(lon1)
    ang = dist_km / EARTH_RADIUS_KM
    sin_p2 = math.sin(p1) * math.cos(ang) + math.cos(p1) * math.sin(ang) * math.cos(bearing_rad)
    p2 = math.asin(max(-1.0, min(1.0, sin_p2)))
    y = math.sin(bearing_rad) * math.sin(ang) * math.cos(p1)
    x = math.cos(ang) - math.sin(p1) * math.sin(p2)
    l2 = l1 + math.atan2(y, x)
    return math.degrees(p2), math.degrees(l2)


def seventh_arc_point(lat_deg: float, offset_nm: float = 0.0) -> tuple[float, float]:
    lon0 = seventh_arc_lon(lat_deg)
    if abs(offset_nm) < 1e-9:
        return lat_deg, lon0
    brg_to_sat = initial_bearing_rad(lat_deg, lon0, SAT_LAT_DEG, SAT_LON_DEG)
    return destination_point(lat_deg, lon0, brg_to_sat + math.pi, offset_nm * NM_TO_KM)


def load_gmrt_grid(nc_path: str | Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Load GMT-style GMRT NetCDF grid.
    Returns (lats_asc, lons_asc, elev_m) where elev_m has shape (nlat, nlon), negative = below sea level.
    """
    with xr.open_dataset(nc_path) as ds:
        x0, x1 = [float(v) for v in ds["x_range"].values]
        y0, y1 = [float(v) for v in ds["y_range"].values]
        nx, ny = [int(v) for v in ds["dimension"].values]
        z_flat = np.asarray(ds["z"].values, dtype=np.float64)
    # GMT grid stores rows from North (y1) to South (y0)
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
    Compute Horn's 3x3 seafloor slope (degrees), Terrain Ruggedness Index (TRI, m),
    5x5 local relief standard deviation (sigma_z, m), and surface-area rugosity ratio.
    """
    dlat_m = float(np.median(np.diff(lats))) * 111132.95
    mean_lat_rad = math.radians(float(np.mean(lats)))
    dlon_m = float(np.median(np.diff(lons))) * 111319.49 * math.cos(mean_lat_rad)

    # Fill isolated edge NaNs via nearest row/col for clean derivative computation
    z = elev_m.copy()
    valid = np.isfinite(z)
    if not np.all(valid):
        # Simple iterative neighbor fill for tiny boundary NaN strip
        for _ in range(4):
            bad = ~np.isfinite(z)
            if not np.any(bad):
                break
            z_pad = np.pad(z, 1, mode="edge")
            neighbors = np.stack([
                z_pad[:-2, 1:-1], z_pad[2:, 1:-1],
                z_pad[1:-1, :-2], z_pad[1:-1, 2:],
            ], axis=0)
            with np.errstate(all="ignore"):
                fill = np.nanmean(neighbors, axis=0)
            z = np.where(bad & np.isfinite(fill), fill, z)

    # Horn's 3x3 gradient
    zp = np.pad(z, 1, mode="edge")
    dz_dx = (
        (zp[:-2, 2:] + 2.0 * zp[1:-1, 2:] + zp[2:, 2:])
        - (zp[:-2, :-2] + 2.0 * zp[1:-1, :-2] + zp[2:, :-2])
    ) / (8.0 * dlon_m)
    dz_dy = (
        (zp[2:, :-2] + 2.0 * zp[2:, 1:-1] + zp[2:, 2:])
        - (zp[:-2, :-2] + 2.0 * zp[:-2, 1:-1] + zp[:-2, 2:])
    ) / (8.0 * dlat_m)

    grad_mag = np.hypot(dz_dx, dz_dy)
    slope_deg = np.degrees(np.arctan(grad_mag))
    # Surface-area-to-planar-area rugosity ratio = sqrt(1 + |grad z|^2)
    rugosity_ratio = np.sqrt(1.0 + grad_mag ** 2)

    # Riley et al. (1999) Terrain Ruggedness Index (TRI): RMS difference to 8 neighbors
    diff_sq = np.zeros_like(z)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy == 0 and dx == 0:
                continue
            nb = zp[1 + dy : 1 + dy + z.shape[0], 1 + dx : 1 + dx + z.shape[1]]
            diff_sq += (nb - z) ** 2
    tri_m = np.sqrt(diff_sq / 8.0)

    # 5x5 local relief std (sigma_z, m)
    mean_z = uniform_filter(z, size=5, mode="nearest")
    mean_z2 = uniform_filter(z * z, size=5, mode="nearest")
    sigma_z_m = np.sqrt(np.maximum(0.0, mean_z2 - mean_z * mean_z))

    # Restore original NaN mask
    for arr in (slope_deg, rugosity_ratio, tri_m, sigma_z_m):
        arr[~valid] = np.nan

    return {
        "depth_m": -elev_m,
        "slope_deg": slope_deg,
        "rugosity_ratio": rugosity_ratio,
        "tri_m": tri_m,
        "sigma_z_m": sigma_z_m,
        "dx_m": np.array(dlon_m),
        "dy_m": np.array(dlat_m),
    }


def koopman_pod(slope_deg: np.ndarray, sigma_z_m: np.ndarray, pod0: float = 0.90) -> np.ndarray:
    """Terrain-degraded sonar POD (Model B from mh370_sas_swath_pod_map: theta_c=15 deg, sigma_c=150 m)."""
    return pod0 * np.exp(-(slope_deg / 15.0) ** 2 - (sigma_z_m / 150.0) ** 2)


def load_search_polygons(kml_path: str | Path) -> dict[str, MplPath]:
    tree = ET.parse(kml_path)
    root = tree.getroot()
    ns = {"kml": "http://www.opengis.net/kml/2.2"}
    polys: dict[str, MplPath] = {}
    targets = {
        "Ocean Infinity 2018 search": "oi_2018",
        "Australia/China/Malaysia 2014-2017 search": "atsb_2014_2017",
        "Ocean Infinity proposed 2024 area": "oi_2024_proposed",
    }
    counts: dict[str, int] = {}
    for pm in root.findall(".//kml:Placemark", ns):
        name_el = pm.find("kml:name", ns)
        name = name_el.text.strip() if name_el is not None and name_el.text else ""
        if name in targets:
            base = targets[name]
            for c_el in pm.findall(".//kml:coordinates", ns):
                pts = []
                for tok in (c_el.text or "").split():
                    p = tok.split(",")
                    if len(p) >= 2:
                        pts.append((float(p[0]), float(p[1])))
                if len(pts) > 3:
                    counts[base] = counts.get(base, 0) + 1
                    key = base if counts[base] == 1 else f"{base}_{counts[base]}"
                    polys[key] = MplPath(np.array(pts))
    return polys


def check_armada_2025_2026_max_lat(caption_unpacked_dir: str | Path) -> dict[str, Any]:
    """Check northernmost latitude of all 2025-2026 Armada KML tracks."""
    base = Path(caption_unpacked_dir)
    ns = {"kml": "http://www.opengis.net/kml/2.2"}
    out: dict[str, Any] = {}
    for kml in sorted(base.rglob("*.kml")):
        if "Search areas" in str(kml):
            continue
        try:
            tree = ET.parse(kml)
            lats = []
            for c_el in tree.getroot().findall(".//kml:coordinates", ns):
                for tok in (c_el.text or "").split():
                    p = tok.split(",")
                    if len(p) >= 2:
                        lats.append(float(p[1]))
            if lats:
                out[kml.name] = {
                    "n_pts": len(lats),
                    "lat_min": round(min(lats), 3),
                    "lat_max": round(max(lats), 3),
                    "enters_315s_325s": bool(max(lats) >= -32.5),
                }
        except Exception:
            continue
    return out


def cross_check_ausseabed_s32_33(
    gmrt_lats: np.ndarray,
    gmrt_lons: np.ndarray,
    gmrt_elev: np.ndarray,
    aus_tif_path: str | Path,
) -> dict[str, float]:
    """Cross-check GMRT high-res bathymetry against AusSeabed 150 m bathy_S32_33.tif in 32.0°S–32.5°S."""
    im = Image.open(aus_tif_path)
    arr = np.array(im, dtype=np.float64)
    tie = im.tag_v2[33922]
    scale = im.tag_v2[33550]
    lon0, lat0 = float(tie[3]), float(tie[4])
    dlon, dlat = float(scale[0]), float(scale[1])
    ny, nx = arr.shape
    aus_lons = lon0 + np.arange(nx) * dlon
    aus_lats = lat0 - np.arange(ny) * dlat

    interp = RegularGridInterpolator(
        (gmrt_lats, gmrt_lons), gmrt_elev, method="linear", bounds_error=False, fill_value=np.nan
    )
    # Restrict to overlap in 32.0°S–32.5°S, 94.9°E–96.5°E
    lat_m = (aus_lats >= -32.5) & (aus_lats <= -32.0)
    lon_m = (aus_lons >= 94.9) & (aus_lons <= 96.5)
    sub_lats = aus_lats[lat_m]
    sub_lons = aus_lons[lon_m]
    sub_aus = arr[np.ix_(lat_m, lon_m)]
    LL, LN = np.meshgrid(sub_lats, sub_lons, indexing="ij")
    sub_gmrt = interp(np.column_stack([LL.ravel(), LN.ravel()])).reshape(sub_aus.shape)

    ok = np.isfinite(sub_aus) & np.isfinite(sub_gmrt) & (sub_aus < 0.0)
    diff = sub_gmrt[ok] - sub_aus[ok]
    return {
        "n_overlap_pixels": int(np.sum(ok)),
        "mean_bias_m": round(float(np.mean(diff)), 2),
        "rmse_m": round(float(np.sqrt(np.mean(diff ** 2))), 2),
        "p95_abs_diff_m": round(float(np.percentile(np.abs(diff), 95)), 2),
        "aus_min_depth_m": round(float(-np.nanmax(sub_aus[ok])), 1),
        "aus_max_depth_m": round(float(-np.nanmin(sub_aus[ok])), 1),
        "gmrt_min_depth_m": round(float(-np.nanmax(sub_gmrt[ok])), 1),
        "gmrt_max_depth_m": round(float(-np.nanmin(sub_gmrt[ok])), 1),
    }


def run_terrain_and_coverage_analysis(
    gmrt_high_path: str | Path,
    aus_tif_path: str | Path,
    kml_path: str | Path,
    caption_unpacked_dir: str | Path,
) -> dict[str, Any]:
    lats, lons, elev_m = load_gmrt_grid(gmrt_high_path)
    deriv = compute_terrain_derivatives(lats, lons, elev_m)
    polys = load_search_polygons(kml_path)
    armada = check_armada_2025_2026_max_lat(caption_unpacked_dir)
    aus_check = cross_check_ausseabed_s32_33(lats, lons, elev_m, aus_tif_path)

    # Dense evaluation grid inside 31.5°S–32.5°S × ±40 NM (0.02° lat × 2 NM cross-arc = 51 × 41 = 2,091 pts)
    eval_lats = np.round(np.arange(-31.50, -32.501, -0.02), 3)
    eval_offs = np.arange(-40.0, 40.1, 2.0)

    interps = {
        k: RegularGridInterpolator((lats, lons), deriv[k], method="linear", bounds_error=False, fill_value=np.nan)
        for k in ("depth_m", "slope_deg", "rugosity_ratio", "tri_m", "sigma_z_m")
    }

    pts_lat = np.zeros((len(eval_lats), len(eval_offs)))
    pts_lon = np.zeros((len(eval_lats), len(eval_offs)))
    for i, la in enumerate(eval_lats):
        for j, of in enumerate(eval_offs):
            pts_lat[i, j], pts_lon[i, j] = seventh_arc_point(float(la), float(of))

    flat_ll = np.column_stack([pts_lat.ravel(), pts_lon.ravel()])
    flat_xy = np.column_stack([pts_lon.ravel(), pts_lat.ravel()])

    fields = {k: interps[k](flat_ll).reshape(pts_lat.shape) for k in interps}
    fields["pod_b"] = koopman_pod(fields["slope_deg"], fields["sigma_z_m"])

    in_oi2018 = polys["oi_2018"].contains_points(flat_xy).reshape(pts_lat.shape)
    in_atsb = polys["atsb_2014_2017"].contains_points(flat_xy).reshape(pts_lat.shape)
    in_oi2024 = np.zeros(pts_lat.shape, dtype=bool)
    for k, p in polys.items():
        if k.startswith("oi_2024_proposed"):
            in_oi2024 |= p.contains_points(flat_xy).reshape(pts_lat.shape)

    def _summarize_mask(mask: np.ndarray) -> dict[str, Any]:
        d = fields["depth_m"][mask]
        s = fields["slope_deg"][mask]
        r = fields["rugosity_ratio"][mask]
        t = fields["tri_m"][mask]
        sz = fields["sigma_z_m"][mask]
        pb = fields["pod_b"][mask]
        ok = np.isfinite(d) & np.isfinite(s)
        return {
            "n_points": int(np.sum(ok)),
            "depth_min_m": round(float(np.min(d[ok])), 1),
            "depth_median_m": round(float(np.median(d[ok])), 1),
            "depth_max_m": round(float(np.max(d[ok])), 1),
            "slope_mean_deg": round(float(np.mean(s[ok])), 2),
            "slope_median_deg": round(float(np.median(s[ok])), 2),
            "slope_p90_deg": round(float(np.percentile(s[ok], 90)), 2),
            "slope_p95_deg": round(float(np.percentile(s[ok], 95)), 2),
            "slope_max_deg": round(float(np.max(s[ok])), 2),
            "frac_slope_gt_10deg": round(float(np.mean(s[ok] > 10.0)), 4),
            "frac_slope_gt_15deg": round(float(np.mean(s[ok] > 15.0)), 4),
            "frac_slope_gt_20deg": round(float(np.mean(s[ok] > 20.0)), 4),
            "tri_mean_m": round(float(np.mean(t[ok])), 1),
            "tri_p95_m": round(float(np.percentile(t[ok], 95)), 1),
            "sigma_z_mean_m": round(float(np.mean(sz[ok])), 1),
            "sigma_z_p95_m": round(float(np.percentile(sz[ok], 95)), 1),
            "rugosity_mean": round(float(np.mean(r[ok])), 5),
            "rugosity_p95": round(float(np.percentile(r[ok], 95)), 5),
            "mean_koopman_pod": round(float(np.mean(pb[ok])), 3),
            "frac_pod_lt_050": round(float(np.mean(pb[ok] < 0.50)), 4),
            "frac_in_atsb_2014_2017": round(float(np.mean(in_atsb[mask])), 4),
            "frac_in_oi_2018": round(float(np.mean(in_oi2018[mask])), 4),
            "frac_in_oi_2024_proposed": round(float(np.mean(in_oi2024[mask])), 4),
        }

    lat_grid = np.broadcast_to(eval_lats[:, None], pts_lat.shape)
    off_grid = np.broadcast_to(eval_offs[None, :], pts_lat.shape)

    core_mask = (lat_grid <= -31.8) & (lat_grid >= -32.2)
    full_mask = (lat_grid <= -31.5) & (lat_grid >= -32.5)
    core_inner_20 = core_mask & (np.abs(off_grid) <= 20.0)
    core_west_flank = core_mask & (off_grid < -20.0)
    core_east_flank = core_mask & (off_grid > 20.0)

    # Identify steepest escarpment wall points in 31.5°S–32.5°S × ±40 NM
    s_full = fields["slope_deg"]
    flat_idx = np.argsort(np.nan_to_num(s_full.ravel(), nan=-1.0))[::-1][:10]
    steepest_walls = []
    for fi in flat_idx:
        i, j = divmod(int(fi), pts_lat.shape[1])
        steepest_walls.append({
            "arc_lat": float(eval_lats[i]),
            "offset_nm": float(eval_offs[j]),
            "lat": round(float(pts_lat[i, j]), 4),
            "lon": round(float(pts_lon[i, j]), 4),
            "depth_m": round(float(fields["depth_m"][i, j]), 1),
            "slope_deg": round(float(fields["slope_deg"][i, j]), 2),
            "tri_m": round(float(fields["tri_m"][i, j]), 1),
            "sigma_z_m": round(float(fields["sigma_z_m"][i, j]), 1),
            "pod_b": round(float(fields["pod_b"][i, j]), 3),
            "in_oi_2018": bool(in_oi2018[i, j]),
        })

    # Per-0.1-deg exact 0 NM & ±40 NM OI 2018 boundary edges
    lat_01 = np.round(np.arange(-31.5, -32.55, -0.1), 2)
    oi2018_cross_arc_bounds = []
    for la in lat_01:
        offs_fine = np.arange(-45.0, 45.5, 1.0)
        inside = []
        for of in offs_fine:
            pla, plo = seventh_arc_point(float(la), float(of))
            if polys["oi_2018"].contains_point((plo, pla)):
                inside.append(float(of))
        la0, lo0 = seventh_arc_point(float(la), 0.0)
        d0 = float(interps["depth_m"]([[la0, lo0]])[0])
        s0 = float(interps["slope_deg"]([[la0, lo0]])[0])
        oi2018_cross_arc_bounds.append({
            "arc_lat": float(la),
            "arc_lon_0nm": round(lo0, 4),
            "depth_0nm_m": round(d0, 1),
            "slope_0nm_deg": round(s0, 2),
            "oi2018_min_offset_nm": min(inside) if inside else None,
            "oi2018_max_offset_nm": max(inside) if inside else None,
        })

    return {
        "gmrt_native_spacing_m": {
            "dx_m": round(float(deriv["dx_m"]), 1),
            "dy_m": round(float(deriv["dy_m"]), 1),
        },
        "ausseabed_s32_33_crosscheck": aus_check,
        "armada_2025_2026_tracks": armada,
        "band_315s_325s_pm40nm": _summarize_mask(full_mask),
        "core_318s_322s_pm40nm": _summarize_mask(core_mask),
        "core_318s_322s_inner_pm20nm": _summarize_mask(core_inner_20),
        "core_318s_322s_west_flank_m40_m22nm": _summarize_mask(core_west_flank),
        "core_318s_322s_east_flank_p22_p40nm": _summarize_mask(core_east_flank),
        "oi2018_cross_arc_bounds": oi2018_cross_arc_bounds,
        "top10_steepest_escarpment_points": steepest_walls,
    }


if __name__ == "__main__":
    import json
    base = Path("<LOCAL_DATA_DIR>")
    res = run_terrain_and_coverage_analysis(
        gmrt_high_path=base / "mh370_swarm_1214/02_sofar_318s_deepdive/data/gmrt_314s_326s_high.nc",
        aus_tif_path=base / "mh370_armada_residual_map/data/raw/ausseabed/bathy_S32_33.tif",
        kml_path=base / "mh370_armada_residual_map/data/raw/caption/unpacked/Search areas/doc.kml",
        caption_unpacked_dir=base / "mh370_armada_residual_map/data/raw/caption/unpacked",
    )
    print(json.dumps(res, indent=2))
