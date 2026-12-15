"""MH370 2018 Ocean Infinity (Seabed Constructor) AUV Coverage Gaps & Terrain-Holiday Audit.

Separates:
  1. Surface vessel AIS track position (Seabed Constructor, Global Fishing Watch 2018)
  2. Indicative site boxes (Malaysian MOT Diagram 1, Sites 1-4)
  3. Traced accepted underwater AUV coverage (Malaysian MOT Updates #10 & #18 Diagrams 2-3)
  4. ATSB 2014-2016 Phase-2 4-layer 5 m sonar coverage (Deep Tow SSS + SAS + Fugro AUV)

Maps real GMRT ~200 m bathymetry along the entire 7th Arc (25.0S to 39.5S, +/-40 NM)
to quantify steep-slope (>15, >25, >35 deg) acoustic-shadow & altitude-tracking holidays,
and classifies every square kilometer into:
  (a) Confirmed unsearched
  (b) Searched-with-documented-holiday / steep-slope low-POD
  (c) Cleanly searched flat abyssal plain
"""
from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import rasterio
from pyproj import Geod
from rasterio.features import rasterize
from scipy.ndimage import label as nd_label
from scipy.ndimage import uniform_filter, maximum_filter, minimum_filter
from scipy.spatial import cKDTree
from shapely.geometry import Point, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

EARTH_RADIUS_KM = 6371.0088
NM_TO_KM = 1.852
CORRIDOR_HALF_WIDTH_NM = 40.0

WORK_DIR = Path("../04_oi2018_holidays")
BATHY_DIR = WORK_DIR / "data" / "bathy"
DOC_KML = Path("<LOCAL_DATA_DIR>")
SONAR_RAW_DIR = Path("<LOCAL_DATA_DIR>")
CODEX_OI_DIR = Path("<LOCAL_DIR>")

GEOD = Geod(ellps="WGS84")

BINS: List[Tuple[str, float, float, str]] = [
    ("25S-26S", -26.0, -25.0, "S25_26"),
    ("26S-27S", -27.0, -26.0, "S26_27"),
    ("27S-28S", -28.0, -27.0, "S27_28"),
    ("28S-29S", -29.0, -28.0, "S28_29"),
    ("29S-30S", -30.0, -29.0, "S29_30"),
    ("30S-31S", -31.0, -30.0, "S30_31"),
    ("31S-32S", -32.0, -31.0, "S31_32"),
    ("32S-33S", -33.0, -32.0, "S32_33"),
    ("33S-34S", -34.0, -33.0, "S33_34"),
    ("34S-35S", -35.0, -34.0, "S34_35"),
    ("35S-36S", -36.0, -35.0, "S35_36"),
    ("36S-37S", -37.0, -36.0, "S36_37"),
    ("37S-38S", -38.0, -37.0, "S37_38"),
    ("38S-39S", -39.0, -38.0, "S38_39"),
    ("39S-39.5S", -39.5, -39.0, "S39_40"),
]


def latlon_to_ecef_km(lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    lat = np.radians(lat_deg)
    lon = np.radians(lon_deg)
    cl = np.cos(lat)
    return np.column_stack([
        EARTH_RADIUS_KM * cl * np.cos(lon),
        EARTH_RADIUS_KM * cl * np.sin(lon),
        EARTH_RADIUS_KM * np.sin(lat),
    ])


class SeventhArc:
    """Exact 7th Arc (00:19:29Z, 20,000 ft) geodesic cross-track distance evaluator."""

    def __init__(self, kml_path: Path = DOC_KML):
        ns = {"k": "http://www.opengis.net/kml/2.2"}
        root = ET.parse(kml_path).getroot()
        pts = []
        for pm in root.findall(".//k:Placemark", ns):
            if pm.findtext("k:name", "", ns) == "Arc 7 at 20000ft":
                ls = pm.find(".//k:LineString/k:coordinates", ns)
                if ls is not None and ls.text:
                    for tok in ls.text.strip().split():
                        parts = tok.split(",")
                        pts.append((float(parts[0]), float(parts[1])))
                    break
        if len(pts) < 10:
            raise ValueError(f"Could not parse Arc 7 from {kml_path}")
        arr = np.array(pts, dtype=np.float64)
        mask = (arr[:, 1] >= -42.0) & (arr[:, 1] <= -20.0) & (arr[:, 0] > 70.0)
        seg = arr[mask]
        order = np.argsort(seg[:, 1])
        self.raw_lat = seg[order, 1]
        self.raw_lon = seg[order, 0]
        self.dense_lat = np.linspace(self.raw_lat[0], self.raw_lat[-1], 16000)
        self.dense_lon = np.interp(self.dense_lat, self.raw_lat, self.raw_lon)
        self._tree = cKDTree(latlon_to_ecef_km(self.dense_lat, self.dense_lon))

    def cross_arc_distance_nm(self, lat_grid: np.ndarray, lon_grid: np.ndarray) -> np.ndarray:
        """Unsigned great-circle distance (NM) to the 7th Arc."""
        ecef = latlon_to_ecef_km(lat_grid.ravel(), lon_grid.ravel())
        chord_km, _ = self._tree.query(ecef, workers=-1)
        # Convert chord to exact great-circle arc length
        half_ratio = np.clip(chord_km / (2.0 * EARTH_RADIUS_KM), 0.0, 1.0)
        arc_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(half_ratio)
        return (arc_km / NM_TO_KM).reshape(lat_grid.shape)

    def arc_lon_at_lat(self, lat: float) -> float:
        return float(np.interp(lat, self.raw_lat, self.raw_lon))


def fill_border_nans_nearest(z: np.ndarray) -> np.ndarray:
    """Fill border/isolated NaNs by nearest finite neighbor (never tile median, which creates fake cliffs)."""
    arr = np.asarray(z, dtype=np.float64).copy()
    if np.all(np.isfinite(arr)):
        return arr
    # Fast row-wise nearest-row fill for top/bottom NaN rows, plus fallback distance transform
    valid_rows = np.where(np.any(np.isfinite(arr), axis=1))[0]
    if len(valid_rows) > 0:
        first_r, last_r = int(valid_rows[0]), int(valid_rows[-1])
        for r in range(0, first_r):
            arr[r, :] = arr[first_r, :]
        for r in range(last_r + 1, arr.shape[0]):
            arr[r, :] = arr[last_r, :]
    if not np.all(np.isfinite(arr)):
        from scipy.ndimage import distance_transform_edt
        invalid = ~np.isfinite(arr)
        _, idx = distance_transform_edt(invalid, return_indices=True)
        arr[invalid] = arr[tuple(idx[:, invalid])]
    return arr


def compute_slope_and_relief(
    z: np.ndarray,
    lat_1d: np.ndarray,
    dlon_deg: float,
    dlat_deg: float,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute local bathymetric slope (deg), 5x5 std relief (m), and 5x5 range (m).

    Uses central differences scaled by exact local meters-per-degree, with nearest-neighbor
    border NaN replication to prevent artificial edge cliffs.
    """
    z_clean = fill_border_nans_nearest(z)
    dy_m = abs(dlat_deg) * (math.pi / 180.0) * EARTH_RADIUS_KM * 1000.0
    dx_m_row = abs(dlon_deg) * (math.pi / 180.0) * EARTH_RADIUS_KM * 1000.0 * np.cos(np.radians(lat_1d))
    dx_m = dx_m_row[:, None]

    # Central differences (np.gradient handles edges with 1st-order diffs)
    dz_dy = np.gradient(z_clean, axis=0) / dy_m
    dz_dx = np.gradient(z_clean, axis=1) / dx_m
    slope_deg = np.degrees(np.arctan(np.hypot(dz_dx, dz_dy)))

    # 5x5 (~1 km x 1 km) local relief metrics
    mean_z = uniform_filter(z_clean, size=5, mode="nearest")
    mean_z2 = uniform_filter(z_clean * z_clean, size=5, mode="nearest")
    sigma_z = np.sqrt(np.maximum(mean_z2 - mean_z * mean_z, 0.0))
    relief_range = maximum_filter(z_clean, size=5, mode="nearest") - minimum_filter(z_clean, size=5, mode="nearest")
    return slope_deg, sigma_z, relief_range


def compute_effective_pod(
    slope_deg: np.ndarray,
    sigma_z_m: np.ndarray,
    sensor: str = "hugin_auv",
) -> np.ndarray:
    """Terrain-degraded effective POD for HUGIN 6000 AUV vs ATSB Deep Tow / SAS.

    - atsb_towfish: POD_0 = 0.90, theta_c = 15.0 deg, sigma_c = 150.0 m (matches mh370_sas_swath_pod_map Model B)
    - hugin_auv:    POD_0 = 0.92, theta_c = 25.0 deg, sigma_c = 220.0 m (reflects AUV closer terrain-following)
    """
    if sensor == "atsb_towfish":
        pod0, theta_c, sigma_c = 0.90, 15.0, 150.0
    elif sensor == "hugin_auv":
        pod0, theta_c, sigma_c = 0.92, 25.0, 220.0
    else:
        raise ValueError(f"Unknown sensor: {sensor}")
    return pod0 * np.exp(-((slope_deg / theta_c) ** 2) - ((sigma_z_m / sigma_c) ** 2))


def load_geoms(path: Path, filter_fn=None):
    data = json.load(path.open("r", encoding="utf-8"))
    geoms = []
    for feat in data.get("features", []):
        if filter_fn is None or filter_fn(feat):
            g = make_valid(shape(feat["geometry"]))
            if not g.is_empty:
                geoms.append(g)
    return unary_union(geoms) if geoms else None


def geodetic_area_km2(geom) -> float:
    if geom is None or geom.is_empty:
        return 0.0
    a, _ = GEOD.geometry_area_perimeter(geom)
    return abs(a) / 1e6


def audit_vessel_vs_auv_coverage(
    ship_path: Path,
    oi_sites_union,
    oi_covered_union,
    oi_site4_north,
    atsb_union,
    arc: SeventhArc,
) -> Dict[str, Any]:
    """Separate Seabed Constructor AIS vessel track events from accepted underwater AUV coverage."""
    ship = json.load(ship_path.open("r", encoding="utf-8"))
    events = ship.get("features", [])

    counts = {
        "total_events": len(events),
        "total_hours": 0.0,
        "in_oi_traced_covered": 0,
        "in_oi_traced_covered_hours": 0.0,
        "in_site4_north_unmapped": 0,
        "in_site4_north_unmapped_hours": 0.0,
        "in_oi_site_box_only_gap": 0,
        "in_oi_site_box_only_gap_hours": 0.0,
        "in_atsb_only_outside_oi": 0,
        "in_atsb_only_outside_oi_hours": 0.0,
        "outside_all_oi_and_atsb": 0,
        "outside_all_oi_and_atsb_hours": 0.0,
        "after_official_end_events": 0,
        "after_official_end_hours": 0.0,
    }
    outside_examples = []
    distances_km = []

    for feat in events:
        lon, lat = feat["geometry"]["coordinates"][:2]
        pt = Point(lon, lat)
        props = feat["properties"]
        hrs = float(props.get("hours", 0.0))
        after = bool(props.get("after_official_end", False))
        counts["total_hours"] += hrs
        if after:
            counts["after_official_end_events"] += 1
            counts["after_official_end_hours"] += hrs

        in_cov = oi_covered_union.contains(pt)
        in_s4n = oi_site4_north is not None and oi_site4_north.contains(pt)
        in_box = oi_sites_union.contains(pt)
        in_atsb = atsb_union is not None and atsb_union.contains(pt)

        # Nearest distance to traced AUV coverage (approx km via deg * 111.32 * cos(lat) for speed, exact geod if >0)
        if in_cov:
            dist_km = 0.0
            counts["in_oi_traced_covered"] += 1
            counts["in_oi_traced_covered_hours"] += hrs
            cat = "in_oi_traced_covered"
        else:
            # Find nearest point on boundary of oi_covered_union
            d_deg = oi_covered_union.distance(pt)
            dist_km = d_deg * 111.32 * math.cos(math.radians(lat))
            if in_s4n:
                counts["in_site4_north_unmapped"] += 1
                counts["in_site4_north_unmapped_hours"] += hrs
                cat = "in_site4_north_unmapped"
            elif in_box:
                counts["in_oi_site_box_only_gap"] += 1
                counts["in_oi_site_box_only_gap_hours"] += hrs
                cat = "in_oi_site_box_only_gap"
            elif in_atsb:
                counts["in_atsb_only_outside_oi"] += 1
                counts["in_atsb_only_outside_oi_hours"] += hrs
                cat = "in_atsb_only_outside_oi"
            else:
                counts["outside_all_oi_and_atsb"] += 1
                counts["outside_all_oi_and_atsb_hours"] += hrs
                cat = "outside_all_oi_and_atsb"

            d_arc = float(arc.cross_arc_distance_nm(np.array([[lat]]), np.array([[lon]]))[0, 0])
            outside_examples.append({
                "from_utc": props.get("from_utc"),
                "hours": hrs,
                "lat": round(lat, 4),
                "lon": round(lon, 4),
                "category": cat,
                "after_official_end": after,
                "dist_to_traced_cov_km": round(dist_km, 2),
                "dist_to_arc7_nm": round(d_arc, 2),
            })

        distances_km.append(dist_km)

    non_cov_events = counts["total_events"] - counts["in_oi_traced_covered"]
    non_cov_hours = counts["total_hours"] - counts["in_oi_traced_covered_hours"]
    counts["non_covered_events"] = non_cov_events
    counts["non_covered_event_frac"] = round(non_cov_events / max(counts["total_events"], 1), 4)
    counts["non_covered_hours"] = round(non_cov_hours, 2)
    counts["non_covered_hours_frac"] = round(non_cov_hours / max(counts["total_hours"], 1e-9), 4)
    counts["total_hours"] = round(counts["total_hours"], 2)
    for k in list(counts.keys()):
        if k.endswith("_hours"):
            counts[k] = round(counts[k], 2)

    # Sort outside examples by distance descending, keep top 15
    outside_examples.sort(key=lambda x: (-x["hours"], -x["dist_to_traced_cov_km"]))
    return {
        "summary": counts,
        "top_unmapped_or_outside_loitering_events": outside_examples[:15],
    }


def rasterize_geom(geom, shape_hw: Tuple[int, int], transform) -> np.ndarray:
    if geom is None or geom.is_empty:
        return np.zeros(shape_hw, dtype=bool)
    arr = rasterize(
        [(geom, 1)],
        out_shape=shape_hw,
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    )
    return arr.astype(bool)


def load_atsb_4layer_mask_for_tile(sector: str, shape_hw: Tuple[int, int], transform, deeptow_geom) -> np.ndarray:
    """Combine exact GA 5 m 4-layer mosaic mask (where available, S32_33..S38_39) with Deep Tow polygon."""
    mask = rasterize_geom(deeptow_geom, shape_hw, transform)
    mosaic_path = SONAR_RAW_DIR / f"mosaic5m_z10_{sector}.tif"
    if mosaic_path.exists():
        from rasterio.warp import reproject, Resampling
        with rasterio.open(mosaic_path) as mds:
            dst = np.zeros(shape_hw, dtype=np.uint8)
            reproject(
                source=rasterio.band(mds, 1),
                destination=dst,
                src_transform=mds.transform,
                src_crs=mds.crs,
                dst_transform=transform,
                dst_crs="EPSG:4326",
                resampling=Resampling.nearest,
            )
            mask = mask | (dst > 0)
    return mask


def extract_clusters(
    mask: np.ndarray,
    pixel_area_km2: np.ndarray,
    lat_2d: np.ndarray,
    lon_2d: np.ndarray,
    slope_deg: np.ndarray,
    sigma_z_m: np.ndarray,
    z_m: np.ndarray,
    eff_uncleared_km2: np.ndarray,
    coverage_label: str,
    min_area_km2: float = 5.0,
) -> List[Dict[str, Any]]:
    """Extract connected components of a risk/holiday mask with physical stats."""
    labeled, n_comp = nd_label(mask)
    clusters = []
    if n_comp == 0:
        return clusters
    # Vectorized bincount for fast area filtering
    areas = np.bincount(labeled.ravel(), weights=pixel_area_km2.ravel())
    cand_ids = np.where(areas >= min_area_km2)[0]
    for cid in cand_ids:
        if cid == 0:
            continue
        sel = labeled == cid
        a_km2 = float(areas[cid])
        w = pixel_area_km2[sel]
        w_sum = float(w.sum())
        c_lat = float((lat_2d[sel] * w).sum() / w_sum)
        c_lon = float((lon_2d[sel] * w).sum() / w_sum)
        sl = slope_deg[sel]
        sz = sigma_z_m[sel]
        zz = z_m[sel]
        unc = float(eff_uncleared_km2[sel].sum())
        clusters.append({
            "type": coverage_label,
            "area_km2": round(a_km2, 2),
            "eff_uncleared_km2": round(unc, 2),
            "centroid_lat": round(c_lat, 4),
            "centroid_lon": round(c_lon, 4),
            "lat_min": round(float(lat_2d[sel].min()), 3),
            "lat_max": round(float(lat_2d[sel].max()), 3),
            "lon_min": round(float(lon_2d[sel].min()), 3),
            "lon_max": round(float(lon_2d[sel].max()), 3),
            "mean_slope_deg": round(float(sl.mean()), 2),
            "max_slope_deg": round(float(sl.max()), 2),
            "area_gt25_km2": round(float(w[sl > 25.0].sum()), 2),
            "area_gt35_km2": round(float(w[sl > 35.0].sum()), 2),
            "mean_sigma_z_m": round(float(sz.mean()), 1),
            "mean_depth_m": round(float(zz.mean()), 1),
            "min_depth_m": round(float(zz.max()), 1),  # shallowest (least negative)
            "max_depth_m": round(float(zz.min()), 1),  # deepest (most negative)
        })
    return clusters


def run_audit() -> Dict[str, Any]:
    arc = SeventhArc(DOC_KML)

    # Load all vector coverage layers
    oi_sites_union = load_geoms(CODEX_OI_DIR / "oi-2018-sites.geojson")
    oi_site2_broken_ridge = load_geoms(
        CODEX_OI_DIR / "oi-2018-sites.geojson",
        lambda f: f["properties"].get("site") == "site-2-area-2",
    )
    oi_covered_union = load_geoms(
        CODEX_OI_DIR / "oi-2018-coverage-traced.geojson",
        lambda f: f["properties"].get("kind") == "covered",
    )
    oi_site4_north = load_geoms(
        CODEX_OI_DIR / "oi-2018-coverage-traced.geojson",
        lambda f: f["properties"].get("site") == "site-4-north",
    )
    atsb_deeptow_union = load_geoms(SONAR_RAW_DIR / "phase2_sss_deeptow.geojson")
    atsb_phase1_bathy_union = load_geoms(SONAR_RAW_DIR / "phase1_bathy_150m.geojson")

    # 1. Vessel track vs accepted AUV coverage audit
    vessel_audit = audit_vessel_vs_auv_coverage(
        CODEX_OI_DIR / "oi-2018-ship.geojson",
        oi_sites_union,
        oi_covered_union,
        oi_site4_north,
        atsb_deeptow_union,
        arc,
    )

    # 2. Per-bin & corridor-wide bathymetry + coverage + holiday audit
    bin_rows: List[Dict[str, Any]] = []
    all_terrain_clusters: List[Dict[str, Any]] = []
    all_unsearched_clusters: List[Dict[str, Any]] = []

    # Track special target corridors
    corridors = {
        "sofar_shadow_31.8S_32.2S": {"lat_s": -32.2, "lat_n": -31.8, "stats": None},
        "fork_a_34.5S_35.6S": {"lat_s": -35.6, "lat_n": -34.5, "stats": None},
        "broken_ridge_core_30.5S_33.0S": {"lat_s": -33.0, "lat_n": -30.5, "stats": None},
        "northern_unsearched_25.0S_27.0S": {"lat_s": -27.0, "lat_n": -25.0, "stats": None},
    }
    corr_accum = {
        k: {
            "corridor_area_km2": 0.0,
            "atsb_covered_km2": 0.0,
            "oi2018_covered_km2": 0.0,
            "oi2018_site_box_km2": 0.0,
            "oi2018_site4_north_unmapped_km2": 0.0,
            "any_sonar_covered_km2": 0.0,
            "class_a_unsearched_km2": 0.0,
            "class_a_oi_box_gap_km2": 0.0,
            "class_b_searched_holiday_lowpod_km2": 0.0,
            "class_c_cleanly_searched_flat_km2": 0.0,
            "slope_gt15_km2": 0.0,
            "slope_gt25_km2": 0.0,
            "slope_gt35_km2": 0.0,
            "searched_slope_gt15_km2": 0.0,
            "searched_slope_gt25_km2": 0.0,
            "searched_slope_gt35_km2": 0.0,
            "eff_cleared_km2": 0.0,
            "eff_uncleared_km2": 0.0,
            "max_slope_deg": 0.0,
        }
        for k in corridors
    }

    totals = {k: 0.0 for k in corr_accum["sofar_shadow_31.8S_32.2S"]}

    for label, lat_s, lat_n, sector in BINS:
        tif_path = BATHY_DIR / f"bathy_{sector}.tif"
        with rasterio.open(tif_path) as ds:
            z = ds.read(1).astype(np.float64)
            transform = ds.transform
            H, W = z.shape
            dlon_deg = abs(transform.a)
            dlat_deg = abs(transform.e)
            cols = np.arange(W) + 0.5
            rows = np.arange(H) + 0.5
            lon_1d = transform.c + cols * transform.a
            lat_1d = transform.f + rows * transform.e
            lon_2d, lat_2d = np.meshgrid(lon_1d, lat_1d)

        # Compute exact pixel areas (km^2)
        dy_km = dlat_deg * (math.pi / 180.0) * EARTH_RADIUS_KM
        dx_km_row = dlon_deg * (math.pi / 180.0) * EARTH_RADIUS_KM * np.cos(np.radians(lat_1d))
        pixel_area_km2 = np.broadcast_to((dy_km * dx_km_row)[:, None], (H, W)).copy()

        # Cross-arc distance mask (|d| <= 40 NM) & latitude bin clip
        d_nm = arc.cross_arc_distance_nm(lat_2d, lon_2d)
        in_corridor = (d_nm <= CORRIDOR_HALF_WIDTH_NM) & (lat_2d >= lat_s) & (lat_2d < lat_n)

        # Slope & relief on full tile (avoid edge artifacts)
        slope_deg, sigma_z_m, relief_m = compute_slope_and_relief(z, lat_1d, dlon_deg, dlat_deg)

        # Rasterize coverage layers
        m_atsb = load_atsb_4layer_mask_for_tile(sector, (H, W), transform, atsb_deeptow_union)
        m_oi_cov = rasterize_geom(oi_covered_union, (H, W), transform)
        m_oi_box = rasterize_geom(oi_sites_union, (H, W), transform)
        m_oi_s4n = rasterize_geom(oi_site4_north, (H, W), transform)
        m_phase1 = rasterize_geom(atsb_phase1_bathy_union, (H, W), transform)
        m_any = m_atsb | m_oi_cov

        # Sensor-specific effective POD on searched pixels
        # If covered by both ATSB & OI 2018, independent pass combination: 1 - (1 - P_atsb)*(1 - P_oi)
        pod_atsb = compute_effective_pod(slope_deg, sigma_z_m, "atsb_towfish")
        pod_oi = compute_effective_pod(slope_deg, sigma_z_m, "hugin_auv")
        eff_pod = np.zeros((H, W), dtype=np.float64)
        only_atsb = m_atsb & (~m_oi_cov)
        only_oi = m_oi_cov & (~m_atsb)
        both_cov = m_atsb & m_oi_cov
        eff_pod[only_atsb] = pod_atsb[only_atsb]
        eff_pod[only_oi] = pod_oi[only_oi]
        eff_pod[both_cov] = 1.0 - (1.0 - pod_atsb[both_cov]) * (1.0 - pod_oi[both_cov])

        # Three-way classification inside corridor:
        # (a) Confirmed unsearched: ~m_any
        # (b) Searched-with-holiday / steep-slope low-POD: m_any & (slope > 15 deg OR sigma_z > 150 m OR eff_pod < 0.50)
        # (c) Cleanly searched flat abyssal plain: m_any & ~class_b
        class_a = in_corridor & (~m_any)
        class_a_oi_box_gap = class_a & m_oi_box & (~m_oi_s4n)
        class_a_s4n = class_a & m_oi_s4n
        class_b = in_corridor & m_any & ((slope_deg > 15.0) | (sigma_z_m > 150.0) | (eff_pod < 0.50))
        class_c = in_corridor & m_any & (~class_b)

        # Effective cleared & uncleared area
        eff_cleared = pixel_area_km2 * eff_pod * in_corridor
        eff_uncleared = pixel_area_km2 * (1.0 - eff_pod) * in_corridor

        def area_of(mask_bool: np.ndarray) -> float:
            return float(pixel_area_km2[mask_bool].sum())

        c_area = area_of(in_corridor)
        row = {
            "bin": label,
            "lat_s": lat_s,
            "lat_n": lat_n,
            "arc7_lon_mid": round(arc.arc_lon_at_lat(0.5 * (lat_s + lat_n)), 3),
            "corridor_area_km2": round(c_area, 1),
            "atsb_phase1_bathy_km2": round(area_of(in_corridor & m_phase1), 1),
            "atsb_covered_km2": round(area_of(in_corridor & m_atsb), 1),
            "oi2018_site_box_km2": round(area_of(in_corridor & m_oi_box), 1),
            "oi2018_covered_km2": round(area_of(in_corridor & m_oi_cov), 1),
            "oi2018_site4_north_unmapped_km2": round(area_of(class_a_s4n), 1),
            "any_sonar_covered_km2": round(area_of(in_corridor & m_any), 1),
            "class_a_unsearched_km2": round(area_of(class_a), 1),
            "class_a_unsearched_frac": round(area_of(class_a) / max(c_area, 1e-9), 4),
            "class_a_oi_box_gap_km2": round(area_of(class_a_oi_box_gap), 1),
            "class_b_searched_holiday_lowpod_km2": round(area_of(class_b), 1),
            "class_b_searched_holiday_frac": round(area_of(class_b) / max(c_area, 1e-9), 4),
            "class_c_cleanly_searched_flat_km2": round(area_of(class_c), 1),
            "class_c_cleanly_searched_frac": round(area_of(class_c) / max(c_area, 1e-9), 4),
            "slope_gt15_km2": round(area_of(in_corridor & (slope_deg > 15.0)), 1),
            "slope_gt15_frac": round(area_of(in_corridor & (slope_deg > 15.0)) / max(c_area, 1e-9), 4),
            "slope_gt25_km2": round(area_of(in_corridor & (slope_deg > 25.0)), 1),
            "slope_gt25_frac": round(area_of(in_corridor & (slope_deg > 25.0)) / max(c_area, 1e-9), 4),
            "slope_gt35_km2": round(area_of(in_corridor & (slope_deg > 35.0)), 1),
            "slope_gt35_frac": round(area_of(in_corridor & (slope_deg > 35.0)) / max(c_area, 1e-9), 4),
            "searched_slope_gt15_km2": round(area_of(in_corridor & m_any & (slope_deg > 15.0)), 1),
            "searched_slope_gt25_km2": round(area_of(in_corridor & m_any & (slope_deg > 25.0)), 1),
            "searched_slope_gt35_km2": round(area_of(in_corridor & m_any & (slope_deg > 35.0)), 1),
            "mean_slope_deg": round(float(slope_deg[in_corridor].mean()), 2),
            "p95_slope_deg": round(float(np.percentile(slope_deg[in_corridor], 95)), 2),
            "max_slope_deg": round(float(slope_deg[in_corridor].max()), 2),
            "mean_depth_m": round(float(z[in_corridor].mean()), 1),
            "eff_cleared_km2": round(float(eff_cleared.sum()), 1),
            "eff_uncleared_km2": round(float(eff_uncleared.sum()), 1),
            "unsearched_plus_lowpod_km2": round(area_of(class_a) + area_of(class_b), 1),
        }
        bin_rows.append(row)

        # Accumulate global totals
        for k in totals:
            if k == "max_slope_deg":
                totals[k] = max(totals[k], row["max_slope_deg"])
            elif k in row:
                totals[k] += row[k]

        # Accumulate special target corridors
        for cname, cspec in corridors.items():
            sub = in_corridor & (lat_2d >= cspec["lat_s"]) & (lat_2d < cspec["lat_n"])
            if not np.any(sub):
                continue
            acc = corr_accum[cname]
            acc["corridor_area_km2"] += area_of(sub)
            acc["atsb_covered_km2"] += area_of(sub & m_atsb)
            acc["oi2018_covered_km2"] += area_of(sub & m_oi_cov)
            acc["oi2018_site_box_km2"] += area_of(sub & m_oi_box)
            acc["oi2018_site4_north_unmapped_km2"] += area_of(sub & class_a_s4n)
            acc["any_sonar_covered_km2"] += area_of(sub & m_any)
            acc["class_a_unsearched_km2"] += area_of(sub & class_a)
            acc["class_a_oi_box_gap_km2"] += area_of(sub & class_a_oi_box_gap)
            acc["class_b_searched_holiday_lowpod_km2"] += area_of(sub & class_b)
            acc["class_c_cleanly_searched_flat_km2"] += area_of(sub & class_c)
            acc["slope_gt15_km2"] += area_of(sub & (slope_deg > 15.0))
            acc["slope_gt25_km2"] += area_of(sub & (slope_deg > 25.0))
            acc["slope_gt35_km2"] += area_of(sub & (slope_deg > 35.0))
            acc["searched_slope_gt15_km2"] += area_of(sub & m_any & (slope_deg > 15.0))
            acc["searched_slope_gt25_km2"] += area_of(sub & m_any & (slope_deg > 25.0))
            acc["searched_slope_gt35_km2"] += area_of(sub & m_any & (slope_deg > 35.0))
            acc["eff_cleared_km2"] += float((pixel_area_km2 * eff_pod)[sub].sum())
            acc["eff_uncleared_km2"] += float((pixel_area_km2 * (1.0 - eff_pod))[sub].sum())
            acc["max_slope_deg"] = max(acc["max_slope_deg"], float(slope_deg[sub].max()))

        # Extract terrain-holiday clusters (Class B) & OI site-box gap clusters
        b_clusters = extract_clusters(
            class_b, pixel_area_km2, lat_2d, lon_2d, slope_deg, sigma_z_m, z,
            pixel_area_km2 * (1.0 - eff_pod), f"searched_terrain_holiday_{label}", min_area_km2=10.0,
        )
        for cl in b_clusters:
            # Tag whether OI 2018 or ATSB
            pt = Point(cl["centroid_lon"], cl["centroid_lat"])
            in_o = oi_covered_union.contains(pt)
            in_a = atsb_deeptow_union.contains(pt)
            cl["survey_overlap"] = "ATSB+OI2018" if (in_o and in_a) else ("OI2018" if in_o else "ATSB")
        all_terrain_clusters.extend(b_clusters)

        gap_clusters = extract_clusters(
            class_a_oi_box_gap, pixel_area_km2, lat_2d, lon_2d, slope_deg, sigma_z_m, z,
            pixel_area_km2, f"oi2018_site_box_gap_{label}", min_area_km2=15.0,
        )
        all_unsearched_clusters.extend(gap_clusters)

    # Finalize corridor summaries
    corridor_summaries = {}
    for cname, acc in corr_accum.items():
        ca = max(acc["corridor_area_km2"], 1e-9)
        corridor_summaries[cname] = {
            k: round(v, 2) for k, v in acc.items()
        }
        corridor_summaries[cname]["class_a_unsearched_frac"] = round(acc["class_a_unsearched_km2"] / ca, 4)
        corridor_summaries[cname]["class_b_searched_holiday_frac"] = round(acc["class_b_searched_holiday_lowpod_km2"] / ca, 4)
        corridor_summaries[cname]["class_c_cleanly_searched_frac"] = round(acc["class_c_cleanly_searched_flat_km2"] / ca, 4)
        corridor_summaries[cname]["slope_gt15_frac"] = round(acc["slope_gt15_km2"] / ca, 4)
        corridor_summaries[cname]["slope_gt25_frac"] = round(acc["slope_gt25_km2"] / ca, 4)
        corridor_summaries[cname]["slope_gt35_frac"] = round(acc["slope_gt35_km2"] / ca, 4)

    # Global totals summary
    t_ca = max(totals["corridor_area_km2"], 1e-9)
    totals_out = {k: round(v, 2) for k, v in totals.items()}
    totals_out["class_a_unsearched_frac"] = round(totals["class_a_unsearched_km2"] / t_ca, 4)
    totals_out["class_b_searched_holiday_frac"] = round(totals["class_b_searched_holiday_lowpod_km2"] / t_ca, 4)
    totals_out["class_c_cleanly_searched_frac"] = round(totals["class_c_cleanly_searched_flat_km2"] / t_ca, 4)
    totals_out["slope_gt15_frac"] = round(totals["slope_gt15_km2"] / t_ca, 4)
    totals_out["slope_gt25_frac"] = round(totals["slope_gt25_km2"] / t_ca, 4)
    totals_out["slope_gt35_frac"] = round(totals["slope_gt35_km2"] / t_ca, 4)

    # Sort clusters
    all_terrain_clusters.sort(key=lambda x: -x["eff_uncleared_km2"])
    all_unsearched_clusters.sort(key=lambda x: -x["area_km2"])

    # Ranked bins by (1) unsearched + low-POD area and (2) terrain-holiday density (slope > 15 deg frac)
    bins_by_unsearched_lowpod = sorted(bin_rows, key=lambda r: -r["unsearched_plus_lowpod_km2"])
    bins_by_terrain_holiday_density = sorted(bin_rows, key=lambda r: -r["slope_gt15_frac"])

    results = {
        "metadata": {
            "title": "MH370 2018 Ocean Infinity AUV Coverage Gaps & Terrain-Holiday Audit (25S-39.5S, +/-40 NM)",
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "corridor_lat_range": [-39.5, -25.0],
            "corridor_half_width_nm": CORRIDOR_HALF_WIDTH_NM,
            "bathy_source": "GMRT GridServer resolution=med (~200 m native grid, incorporating GA Phase 1/2 multibeam + GEBCO/SRTM15+)",
            "oi2018_sites_geodetic_area_km2": round(geodetic_area_km2(oi_sites_union), 1),
            "oi2018_traced_covered_geodetic_area_km2": round(geodetic_area_km2(oi_covered_union), 1),
            "oi2018_site4_north_unmapped_geodetic_area_km2": round(geodetic_area_km2(oi_site4_north), 1),
            "oi2018_site2_broken_ridge_geodetic_area_km2": round(geodetic_area_km2(oi_site2_broken_ridge), 1),
            "atsb_deeptow_geodetic_area_km2": round(geodetic_area_km2(atsb_deeptow_union), 1),
            "atsb_phase1_bathy_geodetic_area_km2": round(geodetic_area_km2(atsb_phase1_bathy_union), 1),
        },
        "vessel_track_vs_auv_coverage": vessel_audit,
        "corridor_totals_25S_39_5S": totals_out,
        "per_1deg_latitude_bins": bin_rows,
        "target_corridors": corridor_summaries,
        "rankings": {
            "top_bins_by_unsearched_plus_lowpod_area": [
                {
                    "rank": i + 1,
                    "bin": r["bin"],
                    "unsearched_plus_lowpod_km2": r["unsearched_plus_lowpod_km2"],
                    "class_a_unsearched_km2": r["class_a_unsearched_km2"],
                    "class_b_searched_holiday_lowpod_km2": r["class_b_searched_holiday_lowpod_km2"],
                    "slope_gt15_frac": r["slope_gt15_frac"],
                    "slope_gt25_frac": r["slope_gt25_frac"],
                }
                for i, r in enumerate(bins_by_unsearched_lowpod[:8])
            ],
            "top_bins_by_terrain_holiday_density": [
                {
                    "rank": i + 1,
                    "bin": r["bin"],
                    "slope_gt15_frac": r["slope_gt15_frac"],
                    "slope_gt25_frac": r["slope_gt25_frac"],
                    "slope_gt35_frac": r["slope_gt35_frac"],
                    "slope_gt15_km2": r["slope_gt15_km2"],
                    "searched_slope_gt15_km2": r["searched_slope_gt15_km2"],
                    "max_slope_deg": r["max_slope_deg"],
                }
                for i, r in enumerate(bins_by_terrain_holiday_density[:8])
            ],
        },
        "top_searched_terrain_holiday_clusters": all_terrain_clusters[:20],
        "top_oi2018_site_box_gap_clusters": all_unsearched_clusters[:15],
    }

    out_path = WORK_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path}")
    return results


if __name__ == "__main__":
    res = run_audit()
    print("\n=== VESSEL TRACK VS AUV COVERAGE ===")
    print(json.dumps(res["vessel_track_vs_auv_coverage"]["summary"], indent=2))
    print("\n=== CORRIDOR TOTALS (25S-39.5S, +/-40 NM) ===")
    print(json.dumps(res["corridor_totals_25S_39_5S"], indent=2))
    print("\n=== TARGET CORRIDORS ===")
    print(json.dumps(res["target_corridors"], indent=2))
