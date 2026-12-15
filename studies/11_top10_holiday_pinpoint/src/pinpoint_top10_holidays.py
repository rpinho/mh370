"""MH370 Wave 2 Worker 3: Exact Coordinate Pinpoint & Multi-Constraint Scoring
of the Top 10 Steep-Slope Sonar Holidays (34.0S-36.0S Fork A & 37.0S-38.0S Diamantina).
ZERO X/social posts, ZERO external emails/outreach, ZERO GitHub pushes, ZERO Zenodo uploads.
"""
from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import rasterio
from pyproj import Geod
from rasterio.features import rasterize, shapes
from rasterio.warp import Resampling, reproject
from scipy.ndimage import distance_transform_edt, label as nd_label
from scipy.ndimage import maximum_filter, minimum_filter, uniform_filter
from scipy.spatial import cKDTree
from shapely.geometry import mapping, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

EARTH_RADIUS_KM = 6371.0088
NM_TO_KM = 1.852
SAT_LAT_DEG = 1.648
SAT_LON_DEG = 64.467
KML_NS = {"k": "http://www.opengis.net/kml/2.2"}
_SPEED_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*kts", re.IGNORECASE)

# Input paths (read-only)
SWARM_DIR = Path("<LOCAL_DATA_DIR>")
WORK_DIR = SWARM_DIR / "11_top10_holiday_pinpoint"
BATHY_DIR = SWARM_DIR / "04_oi2018_holidays" / "data" / "bathy"
WORKER4_RESULTS = SWARM_DIR / "04_oi2018_holidays" / "results.json"
WORKER5_RESULTS = SWARM_DIR / "05_bfo_ocxo_bayesian" / "results.json"
WORKER6_RESULTS = SWARM_DIR / "06_barnacle_sst_drift" / "results.json"
ARMADA_DIR = Path("<LOCAL_DATA_DIR>")
DOC_KML = ARMADA_DIR / "doc.kml"
SONAR_RAW_DIR = Path("<LOCAL_DATA_DIR>")
CODEX_OI_DIR = Path("<LOCAL_DIR>")

GEOD = Geod(ellps="WGS84")

# Scoring & extraction constants
MAX_ARC_OFFSET_NM = 20.0
ARC_PRIOR_SIGMA_NM = 10.0
POD_HOLIDAY_THRESHOLD = 0.35
MIN_CLUSTER_AREA_KM2 = 10.0
MIN_STEEP_WALL_DEG = 20.0
ARMADA_RADIUS_KM = 5.5

TARGET_SECTORS: List[Tuple[str, str, float, float]] = [
    ("Fork A (34.0S-35.0S)", "S34_35", -35.0, -34.0),
    ("Fork A (35.0S-36.0S)", "S35_36", -36.0, -35.0),
    ("Diamantina (37.0S-38.0S)", "S37_38", -38.0, -37.0),
]


def latlon_to_ecef_km(lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    cl = np.cos(lat)
    return np.column_stack([
        EARTH_RADIUS_KM * cl * np.cos(lon),
        EARTH_RADIUS_KM * cl * np.sin(lon),
        EARTH_RADIUS_KM * np.sin(lat),
    ])


def haversine_km(lat1: np.ndarray, lon1: np.ndarray, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    p1 = np.deg2rad(lat1)
    p2 = np.deg2rad(lat2)
    dp = p2 - p1
    dl = np.deg2rad(lon2 - lon1)
    a = np.sin(dp / 2.0) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def parse_kml_coords(text: str) -> np.ndarray:
    pts = []
    for tok in text.strip().split():
        parts = tok.split(",")
        if len(parts) >= 2:
            pts.append((float(parts[0]), float(parts[1])))
    return np.asarray(pts, dtype=np.float64)


class SeventhArc:
    """Exact 7th Arc (00:19:29Z, 20,000 ft) signed perpendicular distance evaluator."""

    def __init__(self, kml_path: Path = DOC_KML):
        root = ET.parse(kml_path).getroot()
        arc_pts = None
        for pm in root.findall(".//k:Placemark", KML_NS):
            if pm.findtext("k:name", "", KML_NS) == "Arc 7 at 20000ft":
                ls = pm.find(".//k:LineString/k:coordinates", KML_NS)
                if ls is not None and ls.text:
                    arc_pts = parse_kml_coords(ls.text)
                    break
        if arc_pts is None or len(arc_pts) < 10:
            raise ValueError(f"Could not parse Arc 7 from {kml_path}")
        mask = (arc_pts[:, 1] >= -42.0) & (arc_pts[:, 1] <= -20.0) & (arc_pts[:, 0] > 70.0)
        seg = arc_pts[mask]
        order = np.argsort(seg[:, 1])
        self.raw_lat = seg[order, 1]
        self.raw_lon = seg[order, 0]
        self.dense_lat = np.linspace(self.raw_lat[0], self.raw_lat[-1], 16000)
        self.dense_lon = np.interp(self.dense_lat, self.raw_lat, self.raw_lon)
        self._dense_sat_km = haversine_km(SAT_LAT_DEG, SAT_LON_DEG, self.dense_lat, self.dense_lon)
        self._tree = cKDTree(latlon_to_ecef_km(self.dense_lat, self.dense_lon))

    def signed_cross_arc_nm(self, lat_grid: np.ndarray, lon_grid: np.ndarray) -> np.ndarray:
        """Signed great-circle distance (NM) to 7th Arc (+ = East/SE outside arc, - = West/NW inside)."""
        orig_shape = np.shape(lat_grid)
        lat_f = np.asarray(lat_grid, dtype=np.float64).ravel()
        lon_f = np.asarray(lon_grid, dtype=np.float64).ravel()
        ecef = latlon_to_ecef_km(lat_f, lon_f)
        chord_km, idx = self._tree.query(ecef, workers=-1)
        half_ratio = np.clip(chord_km / (2.0 * EARTH_RADIUS_KM), 0.0, 1.0)
        arc_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(half_ratio)
        d_sat = haversine_km(SAT_LAT_DEG, SAT_LON_DEG, lat_f, lon_f)
        sign = np.where(d_sat >= self._dense_sat_km[idx], 1.0, -1.0)
        return (sign * arc_km / NM_TO_KM).reshape(orig_shape)


def fill_border_nans_nearest(z: np.ndarray) -> np.ndarray:
    arr = np.asarray(z, dtype=np.float64).copy()
    if np.all(np.isfinite(arr)):
        return arr
    valid_rows = np.where(np.any(np.isfinite(arr), axis=1))[0]
    if len(valid_rows) > 0:
        first_r, last_r = int(valid_rows[0]), int(valid_rows[-1])
        for r in range(0, first_r):
            arr[r, :] = arr[first_r, :]
        for r in range(last_r + 1, arr.shape[0]):
            arr[r, :] = arr[last_r, :]
    if not np.all(np.isfinite(arr)):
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
    z_clean = fill_border_nans_nearest(z)
    dy_m = abs(dlat_deg) * (math.pi / 180.0) * EARTH_RADIUS_KM * 1000.0
    dx_m_row = abs(dlon_deg) * (math.pi / 180.0) * EARTH_RADIUS_KM * 1000.0 * np.cos(np.radians(lat_1d))
    dx_m = dx_m_row[:, None]
    dz_dy = np.gradient(z_clean, axis=0) / dy_m
    dz_dx = np.gradient(z_clean, axis=1) / dx_m
    slope_deg = np.degrees(np.arctan(np.hypot(dz_dx, dz_dy)))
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
    """Koopman terrain-degraded POD (identical to Worker 4 & mh370_sas_swath_pod_map Model B)."""
    if sensor == "atsb_towfish":
        pod0, theta_c, sigma_c = 0.90, 15.0, 150.0
    elif sensor == "hugin_auv":
        pod0, theta_c, sigma_c = 0.92, 25.0, 220.0
    else:
        raise ValueError(f"Unknown sensor: {sensor}")
    return pod0 * np.exp(-((slope_deg / theta_c) ** 2) - ((sigma_z_m / sigma_c) ** 2))


def arc_offset_prior(d_arc_nm: np.ndarray, sigma_nm: float = ARC_PRIOR_SIGMA_NM) -> np.ndarray:
    """Worker 5 steep-dive lateral offset prior: Gaussian exp(-d^2 / (2 * sigma^2))."""
    return np.exp(-0.5 * (np.asarray(d_arc_nm, dtype=np.float64) / sigma_nm) ** 2)


class BarnacleDriftLikelihood:
    """Interpolator for Worker 6 real NOAA OISST v2.1 Barnacle-SST x Drift posterior."""

    def __init__(self, worker6_path: Path = WORKER6_RESULTS):
        data = json.load(worker6_path.open("r", encoding="utf-8"))
        lats = np.array([r["lat"] for r in data["arc7_sst_profile"]], dtype=np.float64)
        j = data["sensitivity_grid"]["advected_soda"]["lag14d_sig1.0C"]["joint"]
        p_soda = np.array(j["A_soda_synoptic"]["posterior"], dtype=np.float64)
        p_gdp = np.array(j["B_undrogued"]["posterior"], dtype=np.float64)
        order = np.argsort(lats)
        self.lats = lats[order]
        self.p_soda = p_soda[order]
        self.p_gdp = p_gdp[order]
        self.p_ens = 0.5 * (self.p_soda + self.p_gdp)
        self.p_ens = self.p_ens / np.sum(self.p_ens)

    def eval_ensemble(self, lat_deg: np.ndarray) -> np.ndarray:
        return np.interp(lat_deg, self.lats, self.p_ens)

    def eval_soda(self, lat_deg: np.ndarray) -> np.ndarray:
        return np.interp(lat_deg, self.lats, self.p_soda)

    def eval_gdp(self, lat_deg: np.ndarray) -> np.ndarray:
        return np.interp(lat_deg, self.lats, self.p_gdp)


def load_geoms(path: Path, filter_fn=None):
    data = json.load(path.open("r", encoding="utf-8"))
    geoms = []
    for feat in data.get("features", []):
        if filter_fn is None or filter_fn(feat):
            g = make_valid(shape(feat["geometry"]))
            if not g.is_empty:
                geoms.append(g)
    return unary_union(geoms) if geoms else None


def rasterize_geom(geom, shape_hw: Tuple[int, int], transform) -> np.ndarray:
    if geom is None or geom.is_empty:
        return np.zeros(shape_hw, dtype=bool)
    return rasterize(
        [(geom, 1)],
        out_shape=shape_hw,
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    ).astype(bool)


def load_atsb_phase2_mask(sector: str, shape_hw: Tuple[int, int], transform, phase2_geom) -> np.ndarray:
    mask = rasterize_geom(phase2_geom, shape_hw, transform)
    mosaic_path = SONAR_RAW_DIR / f"mosaic5m_z10_{sector}.tif"
    if mosaic_path.exists():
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


def load_armada_kdtree(armada_dir: Path = ARMADA_DIR, max_speed_kts: float = 5.0) -> Tuple[cKDTree, Dict[str, int]]:
    phase_files = {
        "Phase_1_Armada_78_06": armada_dir / "ARMADA 78 06 - Phase 1 - MH370-CAPTION.net.kml",
        "Phase_2_Armada_78_06": armada_dir / "ARMADA 78 06 - Phase 2 - MH370-CAPTION.net.kml",
        "Phase_3_Armada_86_05": armada_dir / "ARMADA 86 05 - Phase 3 - MH370-CAPTION.net.kml",
        "Phase_4_Armada_86_05": armada_dir / "tracking_MH370-CAPTION.net.kml",
    }
    all_pts: List[Tuple[float, float]] = []
    counts: Dict[str, int] = {}
    for label, path in phase_files.items():
        root = ET.parse(path).getroot()
        n_on = 0
        for pm in root.findall(".//k:Placemark", KML_NS):
            pt = pm.find(".//k:Point/k:coordinates", KML_NS)
            if pt is None or not pt.text:
                continue
            nm = pm.findtext("k:name", "", KML_NS)
            m = _SPEED_RE.search(nm)
            if m is None:
                continue
            spd = float(m.group(1))
            coords = parse_kml_coords(pt.text)
            if len(coords) == 0:
                continue
            lon_v, lat_v = float(coords[0, 0]), float(coords[0, 1])
            if spd < max_speed_kts and -41.0 <= lat_v <= -25.0 and 82.0 <= lon_v <= 104.0:
                all_pts.append((lat_v, lon_v))
                n_on += 1
        counts[label] = n_on
    arr = np.asarray(all_pts, dtype=np.float64)
    return cKDTree(latlon_to_ecef_km(arr[:, 0], arr[:, 1])), counts


def query_armada_mask(lat_2d: np.ndarray, lon_2d: np.ndarray, tree: cKDTree, radius_km: float = ARMADA_RADIUS_KM) -> np.ndarray:
    chord_km = 2.0 * EARTH_RADIUS_KM * np.sin(radius_km / (2.0 * EARTH_RADIUS_KM))
    xyz = latlon_to_ecef_km(lat_2d.ravel(), lon_2d.ravel())
    dists, _ = tree.query(xyz, k=1, distance_upper_bound=chord_km, workers=-1)
    return np.isfinite(dists).reshape(lat_2d.shape)


def polygonize_cluster(mask_sel: np.ndarray, transform):
    """Convert a boolean cluster raster mask into a clean, valid WGS84 (Multi)Polygon."""
    geoms = []
    for geom_dict, val in shapes(mask_sel.astype(np.uint8), mask=mask_sel, transform=transform):
        if val == 1:
            g = make_valid(shape(geom_dict))
            if not g.is_empty:
                geoms.append(g)
    if not geoms:
        return None
    merged = unary_union(geoms)
    return make_valid(merged.simplify(0.0005, preserve_topology=True))


def classify_provenance(
    atsb_p1_frac: float,
    atsb_p2_frac: float,
    oi_cov_frac: float,
    oi_box_frac: float,
    armada_frac: float,
    unsearched_frac: float,
) -> str:
    if unsearched_frac >= 0.50:
        if oi_box_frac >= 0.50:
            base = "Unsearched OI 2018 Site-Box Gap"
        else:
            base = "Unsearched Gap"
        if atsb_p1_frac >= 0.50:
            base += " (ATSB Phase 1 bathy only)"
    else:
        if atsb_p2_frac >= 0.15 and oi_cov_frac >= 0.15:
            base = "ATSB Phase 2 + OI 2018 overlap"
        elif oi_cov_frac >= 0.50:
            base = "OI 2018 only"
        elif atsb_p2_frac >= 0.50:
            base = "ATSB Phase 2 only"
        else:
            base = "Mixed ATSB/OI 2018 edge"
    if armada_frac >= 0.05:
        base += f" + Armada 2025/26 overlap ({armada_frac * 100:.0f}%)"
    else:
        base += " (no Armada 2025/26)"
    return base


def extract_sector_candidates(
    zone_name: str,
    sector: str,
    lat_s: float,
    lat_n: float,
    arc: SeventhArc,
    bdrift: BarnacleDriftLikelihood,
    atsb_p1_geom,
    atsb_p2_geom,
    oi_cov_geom,
    oi_box_geom,
    armada_tree: cKDTree,
) -> Tuple[List[Dict[str, Any]], List[Any]]:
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

    dy_km = dlat_deg * (math.pi / 180.0) * EARTH_RADIUS_KM
    dx_km_row = dlon_deg * (math.pi / 180.0) * EARTH_RADIUS_KM * np.cos(np.radians(lat_1d))
    pixel_area_km2 = np.broadcast_to((dy_km * dx_km_row)[:, None], (H, W)).copy()

    d_arc_signed_nm = arc.signed_cross_arc_nm(lat_2d, lon_2d)
    in_corridor = (np.abs(d_arc_signed_nm) <= MAX_ARC_OFFSET_NM) & (lat_2d >= lat_s) & (lat_2d < lat_n)

    slope_deg, sigma_z_m, _ = compute_slope_and_relief(z, lat_1d, dlon_deg, dlat_deg)

    m_atsb_p1 = rasterize_geom(atsb_p1_geom, (H, W), transform)
    m_atsb_p2 = load_atsb_phase2_mask(sector, (H, W), transform, atsb_p2_geom)
    m_oi_cov = rasterize_geom(oi_cov_geom, (H, W), transform)
    m_oi_box = rasterize_geom(oi_box_geom, (H, W), transform)
    m_armada = query_armada_mask(lat_2d, lon_2d, armada_tree)
    m_any_hist = m_atsb_p2 | m_oi_cov

    # Koopman POD (pre-Armada historical ATSB + OI 2018, and post-Armada including Armada AIS proxy)
    pod_atsb = compute_effective_pod(slope_deg, sigma_z_m, "atsb_towfish")
    pod_hugin = compute_effective_pod(slope_deg, sigma_z_m, "hugin_auv")

    miss_hist = np.ones((H, W), dtype=np.float64)
    miss_hist[m_atsb_p2] *= (1.0 - pod_atsb[m_atsb_p2])
    miss_hist[m_oi_cov] *= (1.0 - pod_hugin[m_oi_cov])
    pod_hist = 1.0 - miss_hist

    miss_full = miss_hist.copy()
    miss_full[m_armada] *= (1.0 - pod_hugin[m_armada])
    pod_full = 1.0 - miss_full

    # Multi-physics pixel score field:
    # (1 - POD_full) * exp(-d_arc^2 / (2 * 10^2)) * P_drift_sst(lat)
    w_arc = arc_offset_prior(d_arc_signed_nm, ARC_PRIOR_SIGMA_NM)
    p_ens = bdrift.eval_ensemble(lat_2d)
    p_soda = bdrift.eval_soda(lat_2d)
    p_gdp = bdrift.eval_gdp(lat_2d)

    pixel_score_full = pixel_area_km2 * (1.0 - pod_full) * w_arc * p_ens
    pixel_score_hist = pixel_area_km2 * (1.0 - pod_hist) * w_arc * p_ens

    # Two candidate mask classes inside +/-20 NM:
    # 1. Steep-slope searched holidays: searched by ATSB/OI2018, POD_hist < 0.35
    mask_steep_holiday = in_corridor & m_any_hist & (pod_hist < POD_HOLIDAY_THRESHOLD)
    # 2. Unsearched OI 2018 site-box gaps inside +/-20 NM
    mask_oi_gap = in_corridor & (~m_any_hist) & m_oi_box

    candidates: List[Dict[str, Any]] = []
    cand_geoms: List[Any] = []

    for ctype, cmask, require_steep in [
        ("steep_slope_holiday", mask_steep_holiday, True),
        ("unsearched_oi_box_gap", mask_oi_gap, False),
    ]:
        labeled, n_comp = nd_label(cmask)
        if n_comp == 0:
            continue
        areas = np.bincount(labeled.ravel(), weights=pixel_area_km2.ravel())
        for cid in np.where(areas >= MIN_CLUSTER_AREA_KM2)[0]:
            if cid == 0:
                continue
            sel = labeled == cid
            sl = slope_deg[sel]
            max_sl = float(sl.max())
            if require_steep and max_sl < MIN_STEEP_WALL_DEG:
                continue
            w = pixel_area_km2[sel]
            a_km2 = float(w.sum())
            c_lat = float((lat_2d[sel] * w).sum() / a_km2)
            c_lon = float((lon_2d[sel] * w).sum() / a_km2)
            d_c_nm = float(arc.signed_cross_arc_nm(np.array([c_lat]), np.array([c_lon]))[0])
            mean_d_nm = float((d_arc_signed_nm[sel] * w).sum() / a_km2)

            atsb_p1_frac = float(w[m_atsb_p1[sel]].sum() / a_km2)
            atsb_p2_frac = float(w[m_atsb_p2[sel]].sum() / a_km2)
            oi_cov_frac = float(w[m_oi_cov[sel]].sum() / a_km2)
            oi_box_frac = float(w[m_oi_box[sel]].sum() / a_km2)
            armada_frac = float(w[m_armada[sel]].sum() / a_km2)
            unsearched_frac = float(w[(~m_any_hist[sel])].sum() / a_km2)

            mean_pod_hist = float((pod_hist[sel] * w).sum() / a_km2)
            mean_pod_full = float((pod_full[sel] * w).sum() / a_km2)
            eff_unc_hist = float(((1.0 - pod_hist[sel]) * w).sum())
            eff_unc_full = float(((1.0 - pod_full[sel]) * w).sum())

            score_int_full = float(pixel_score_full[sel].sum())
            score_int_hist = float(pixel_score_hist[sel].sum())
            score_dens_full = score_int_full / a_km2

            zz = z[sel]
            sz = sigma_z_m[sel]

            poly = polygonize_cluster(sel, transform)
            prov = classify_provenance(
                atsb_p1_frac, atsb_p2_frac, oi_cov_frac, oi_box_frac, armada_frac, unsearched_frac
            )
            hypothesis = "Fork A (34.0S-36.0S)" if c_lat > -36.5 else "Diamantina (37.0S-38.0S)"

            candidates.append({
                "candidate_type": ctype,
                "hypothesis": hypothesis,
                "sector": sector,
                "zone_label": zone_name,
                "centroid_lat": round(c_lat, 4),
                "centroid_lon": round(c_lon, 4),
                "bbox": [
                    round(float(lat_2d[sel].min()), 4),
                    round(float(lat_2d[sel].max()), 4),
                    round(float(lon_2d[sel].min()), 4),
                    round(float(lon_2d[sel].max()), 4),
                ],
                "arc_offset_nm": round(d_c_nm, 2),
                "arc_offset_side": "E" if d_c_nm >= 0 else "W",
                "arc_offset_label": f"{abs(d_c_nm):.1f} NM {'E' if d_c_nm >= 0 else 'W'}",
                "mean_pixel_arc_offset_nm": round(mean_d_nm, 2),
                "area_km2": round(a_km2, 2),
                "eff_uncleared_hist_km2": round(eff_unc_hist, 2),
                "eff_uncleared_post_armada_km2": round(eff_unc_full, 2),
                "depth_shallowest_m": round(float(zz.max()), 1),
                "depth_deepest_m": round(float(zz.min()), 1),
                "depth_mean_m": round(float(zz.mean()), 1),
                "mean_slope_deg": round(float(sl.mean()), 2),
                "p95_slope_deg": round(float(np.percentile(sl, 95)), 2),
                "max_slope_deg": round(max_sl, 2),
                "area_gt20_km2": round(float(w[sl > 20.0].sum()), 2),
                "area_gt25_km2": round(float(w[sl > 25.0].sum()), 2),
                "area_gt35_km2": round(float(w[sl > 35.0].sum()), 2),
                "mean_sigma_z_m": round(float(sz.mean()), 1),
                "mean_pod_pre_armada": round(mean_pod_hist, 4),
                "mean_pod_post_armada": round(mean_pod_full, 4),
                "mean_miss_prob_post_armada": round(1.0 - mean_pod_full, 4),
                "provenance": prov,
                "coverage_fractions": {
                    "atsb_phase1_bathy": round(atsb_p1_frac, 3),
                    "atsb_phase2_sonar": round(atsb_p2_frac, 3),
                    "oi2018_traced_auv": round(oi_cov_frac, 3),
                    "oi2018_site_box": round(oi_box_frac, 3),
                    "armada_2025_2026": round(armada_frac, 3),
                    "unsearched_pre_armada": round(unsearched_frac, 3),
                },
                "arc_prior_weight": round(float(arc_offset_prior(d_c_nm, ARC_PRIOR_SIGMA_NM)), 4),
                "barnacle_drift_ens": round(float(bdrift.eval_ensemble(c_lat)), 5),
                "barnacle_drift_soda": round(float(bdrift.eval_soda(c_lat)), 5),
                "barnacle_drift_gdp": round(float(bdrift.eval_gdp(c_lat)), 5),
                "joint_score_integrated": round(score_int_full, 4),
                "joint_score_integrated_pre_armada": round(score_int_hist, 4),
                "joint_score_density": round(score_dens_full, 5),
            })
            cand_geoms.append(poly)

    return candidates, cand_geoms


def select_top10_dual_hypothesis(
    candidates: List[Dict[str, Any]],
    geoms: List[Any],
    min_diamantina: int = 3,
    top_n: int = 10,
) -> Tuple[List[Dict[str, Any]], List[Any]]:
    """Rank candidates by joint_score_integrated while guaranteeing coverage of both hypotheses."""
    paired = list(zip(candidates, geoms))
    paired.sort(key=lambda x: -x[0]["joint_score_integrated"])

    # Check how many Diamantina targets naturally land in top_n
    top_natural = paired[:top_n]
    n_diam_natural = sum(1 for c, _ in top_natural if c["hypothesis"].startswith("Diamantina"))

    if n_diam_natural >= min_diamantina:
        selected = top_natural
    else:
        diam_all = [p for p in paired if p[0]["hypothesis"].startswith("Diamantina")]
        fork_all = [p for p in paired if p[0]["hypothesis"].startswith("Fork A")]
        take_diam = diam_all[:min_diamantina]
        take_fork = fork_all[: (top_n - len(take_diam))]
        selected = take_fork + take_diam
        selected.sort(key=lambda x: -x[0]["joint_score_integrated"])

    sel_cands = []
    sel_geoms = []
    max_score = max(c["joint_score_integrated"] for c, _ in selected) if selected else 1.0
    total_score = sum(c["joint_score_integrated"] for c, _ in selected) if selected else 1.0

    for rank, (c, g) in enumerate(selected, start=1):
        c_out = dict(c)
        c_out["rank"] = rank
        c_out["target_id"] = f"MH370-H{rank:02d}"
        c_out["normalized_score_100"] = round(100.0 * c["joint_score_integrated"] / max_score, 1)
        c_out["top10_score_share_pct"] = round(100.0 * c["joint_score_integrated"] / total_score, 2)
        c_out["within_15nm_steep_dive"] = abs(c["arc_offset_nm"]) <= 15.0
        sel_cands.append(c_out)
        sel_geoms.append(g)

    return sel_cands, sel_geoms


def run_pinpoint() -> Dict[str, Any]:
    arc = SeventhArc(DOC_KML)
    bdrift = BarnacleDriftLikelihood(WORKER6_RESULTS)
    armada_tree, armada_counts = load_armada_kdtree(ARMADA_DIR)

    atsb_p1_geom = load_geoms(SONAR_RAW_DIR / "phase1_bathy_150m.geojson")
    atsb_p2_parts = [
        load_geoms(SONAR_RAW_DIR / "phase2_sss_deeptow.geojson"),
        load_geoms(SONAR_RAW_DIR / "phase2_sas_dhj.geojson"),
        load_geoms(SONAR_RAW_DIR / "phase2_sas_gophoenix.geojson"),
    ]
    atsb_p2_geom = unary_union([g for g in atsb_p2_parts if g is not None])
    oi_cov_geom = load_geoms(
        CODEX_OI_DIR / "oi-2018-coverage-traced.geojson",
        lambda f: f["properties"].get("kind") == "covered",
    )
    oi_box_geom = load_geoms(CODEX_OI_DIR / "oi-2018-sites.geojson")

    all_cands: List[Dict[str, Any]] = []
    all_geoms: List[Any] = []
    for zone_name, sector, lat_s, lat_n in TARGET_SECTORS:
        cands, geoms = extract_sector_candidates(
            zone_name, sector, lat_s, lat_n,
            arc, bdrift, atsb_p1_geom, atsb_p2_geom, oi_cov_geom, oi_box_geom, armada_tree,
        )
        all_cands.extend(cands)
        all_geoms.extend(geoms)

    # Sort full catalog by joint score
    full_paired = sorted(zip(all_cands, all_geoms), key=lambda x: -x[0]["joint_score_integrated"])
    top10_cands, top10_geoms = select_top10_dual_hypothesis(all_cands, all_geoms, min_diamantina=2, top_n=10)

    # Build NCI iy57 check GeoJSON
    features = []
    for c, g in zip(top10_cands, top10_geoms):
        props = {k: v for k, v in c.items() if k != "coverage_fractions"}
        for ck, cv in c["coverage_fractions"].items():
            props[f"cov_{ck}"] = cv
        features.append({
            "type": "Feature",
            "id": c["target_id"],
            "properties": props,
            "geometry": mapping(g) if g is not None else {
                "type": "Point",
                "coordinates": [c["centroid_lon"], c["centroid_lat"]],
            },
        })

    geojson_obj = {
        "type": "FeatureCollection",
        "name": "mh370_nci_iy57_check_targets_top10",
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:OGC:1.3:CRS84"}},
        "metadata": {
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "purpose": "Immediate GIS polygon intersection against NCI iy57 Phase 2 sonar holiday polygons (pending NCI `iy57` data request)",
            "constraints": {
                "max_arc_offset_nm": MAX_ARC_OFFSET_NM,
                "arc_prior_sigma_nm": ARC_PRIOR_SIGMA_NM,
                "pod_holiday_threshold": POD_HOLIDAY_THRESHOLD,
                "min_cluster_area_km2": MIN_CLUSTER_AREA_KM2,
                "min_steep_wall_deg": MIN_STEEP_WALL_DEG,
            },
        },
        "features": features,
    }
    geojson_path = WORK_DIR / "nci_iy57_check_targets.geojson"
    geojson_path.write_text(json.dumps(geojson_obj, indent=2) + "\n", encoding="utf-8")

    # Summary statistics
    n_fork_all = sum(1 for c in all_cands if c["hypothesis"].startswith("Fork A"))
    n_diam_all = sum(1 for c in all_cands if c["hypothesis"].startswith("Diamantina"))
    n_oi_gaps_all = sum(1 for c in all_cands if c["candidate_type"] == "unsearched_oi_box_gap")
    n_steep_all = sum(1 for c in all_cands if c["candidate_type"] == "steep_slope_holiday")

    results = {
        "metadata": {
            "title": "MH370 Top 10 Steep-Slope Sonar Holiday Pinpoint & Multi-Constraint Dossier",
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "nci_ticket": "pending NCI `iy57` data request (NCI iy57 Phase 2 sonar holiday polygons)",
            "scoring_formula": "sum_pixels(area_km2 * (1 - POD_post_armada) * exp(-d_arc_nm^2 / (2 * 10^2)) * P_barnacle_drift_ens(lat))",
            "thresholds": {
                "max_arc_offset_nm": MAX_ARC_OFFSET_NM,
                "arc_prior_sigma_nm": ARC_PRIOR_SIGMA_NM,
                "pod_holiday_threshold": POD_HOLIDAY_THRESHOLD,
                "min_cluster_area_km2": MIN_CLUSTER_AREA_KM2,
                "min_steep_wall_deg": MIN_STEEP_WALL_DEG,
                "armada_radius_km": ARMADA_RADIUS_KM,
            },
            "armada_on_station_fix_counts": armada_counts,
            "total_candidates_extracted": len(all_cands),
            "candidates_by_type": {
                "steep_slope_holiday": n_steep_all,
                "unsearched_oi_box_gap": n_oi_gaps_all,
            },
            "candidates_by_hypothesis": {
                "fork_a_34S_36S": n_fork_all,
                "diamantina_37S_38S": n_diam_all,
            },
        },
        "top10_targets": top10_cands,
        "all_candidates_ranked": [c for c, _ in full_paired[:30]],
    }

    out_path = WORK_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return results


if __name__ == "__main__":
    res = run_pinpoint()
    print(f"Total candidates extracted: {res['metadata']['total_candidates_extracted']} "
          f"({res['metadata']['candidates_by_type']}, {res['metadata']['candidates_by_hypothesis']})")
    print("\n=== TOP 10 TARGETS ===")
    for t in res["top10_targets"]:
        print(
            f"{t['target_id']} | {t['hypothesis'][:10]:10s} | {t['candidate_type'][:12]:12s} | "
            f"({t['centroid_lat']:7.4f}, {t['centroid_lon']:7.4f}) | {t['arc_offset_label']:>10s} | "
            f"{t['area_km2']:6.1f} km2 | max {t['max_slope_deg']:4.1f} deg | POD {t['mean_pod_post_armada']:.3f} | "
            f"score {t['joint_score_integrated']:6.3f} ({t['normalized_score_100']:5.1f}) | {t['provenance']}"
        )
