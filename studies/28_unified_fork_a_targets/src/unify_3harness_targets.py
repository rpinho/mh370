"""MH370 Wave 4 Worker 6: Master 3-Harness Fork A Target Unification.

Unifies ALL targets from Antigravity, Claude, and Codex into a single,
deduplicated, zero-drop Master Target Registry & NCI iy57 (pending NCI `iy57` data request)
Verification Package, with:
  1. Exact pairwise WGS84 geodesic distances (km) & UTM 46S polygon overlaps,
  2. Exact 7th Arc signed perpendicular offsets (NM, +E / -W),
  3. Exact Armada 2025-2026 sustained AUV-dwell proximity & overlap (Phases 1-4),
  4. Explicit Codex `markalltiles` 4-layer native GA Phase 2 sonar mosaic check
     (gp.tif, dhj_full.tif, phase0.tif, phase1.tif — both DHJ-zero conventions),
  5. 50 m GMRT geometric sonar shadow pocket cross-matching,
  6. Unified RFC 7946 GeoJSON (`unified_3harness_targets.geojson`) + results.json.
ZERO X/social posts, ZERO external emails/outreach, ZERO GitHub pushes,
ZERO Zenodo uploads.
"""
from __future__ import annotations

import csv
import json
import math
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import rasterio
from pyproj import Geod, Transformer
from rasterio.windows import from_bounds as win_from_bounds
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon, box, mapping, shape
from shapely.ops import transform as shp_transform, unary_union
from shapely.validation import make_valid

# ---------------------------------------------------------------------------
# Paths (strictly read-only inputs; all outputs stay inside OUT_DIR)
# ---------------------------------------------------------------------------
SWARM_DIR = Path("<LOCAL_DATA_DIR>")
OUT_DIR = SWARM_DIR / "28_unified_fork_a_targets"

AGY_H10_JSON = SWARM_DIR / "11_top10_holiday_pinpoint" / "results.json"
AGY_H10_GEOJSON = SWARM_DIR / "11_top10_holiday_pinpoint" / "nci_iy57_check_targets.geojson"
AGY_RAYTRACE_JSON = SWARM_DIR / "20_fork_a_sonar_raytrace" / "results.json"
AGY_ARMADA_JSON = SWARM_DIR / "17_armada_2025_2026_post_posterior" / "results.json"
AGY_ARC7_KML = Path(
    "<LOCAL_DATA_DIR>"
)

CLAUDE_DIR = Path("<LOCAL_DATA_DIR>")
CLAUDE_PATCHES_GEOJSON = CLAUDE_DIR / "s34_35_coverage" / "results" / "patches.geojson"
CLAUDE_BLOBS_JSON = CLAUDE_DIR / "s34_35_check" / "blobs_z13.json"
CLAUDE_AUV_PARTB_JSON = CLAUDE_DIR / "s34_35_coverage" / "auv_widen" / "results" / "part_b.json"
CLAUDE_AUV_SCAN_JSON = CLAUDE_DIR / "s34_35_coverage" / "auv_widen" / "results" / "along_arc_scan.json"

CODEX_WORK = Path(
    "<LOCAL_DIR>"
)
CODEX_PRIMARY_CSV = CODEX_WORK / "markwide" / "clean" / "primary_enclosed_refined.csv"
CODEX_DHJ0_CSV = CODEX_WORK / "markwide" / "clean" / "dhj0valid_enclosed_refined.csv"
CODEX_MATCHES_CSV = CODEX_WORK / "markcatalog" / "src" / "matches.csv"

NATIVE_TIFS: Dict[str, Path] = {
    "gp": CODEX_WORK / "surveygap" / "raw" / "gp.tif",
    "dhj": CODEX_WORK / "turncomplete" / "raw" / "dhj_full.tif",
    "auv_p0": CODEX_WORK / "markrepeat" / "raw" / "phase0.tif",
    "dt_p1": CODEX_WORK / "markrepeat" / "raw" / "phase1.tif",
}

# Constants
EARTH_RADIUS_KM = 6371.0088
NM_TO_KM = 1.852
SAT_LAT_DEG = 1.648
SAT_LON_DEG = 64.467
KML_NS = {"k": "http://www.opengis.net/kml/2.2"}
_SPEED_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*kts", re.IGNORECASE)

GEOD = Geod(ellps="WGS84")
TO_UTM46S = Transformer.from_crs("EPSG:4326", "EPSG:32746", always_xy=True).transform
FROM_UTM46S = Transformer.from_crs("EPSG:32746", "EPSG:4326", always_xy=True).transform


# ---------------------------------------------------------------------------
# Geometry & Geodesy Helpers
# ---------------------------------------------------------------------------
def geodesic_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    _, _, dist_m = GEOD.inv(lon1, lat1, lon2, lat2)
    return float(dist_m) / 1000.0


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
    """Exact 7th Arc (00:19:29Z, 20,000 ft) signed perpendicular offset evaluator."""

    def __init__(self, kml_path: Path = AGY_ARC7_KML):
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

    def signed_offset_nm(self, lat: float, lon: float) -> float:
        ecef = latlon_to_ecef_km(np.array([lat]), np.array([lon]))
        chord_km, idx = self._tree.query(ecef)
        half_ratio = np.clip(chord_km[0] / (2.0 * EARTH_RADIUS_KM), 0.0, 1.0)
        arc_km = 2.0 * EARTH_RADIUS_KM * math.asin(float(half_ratio))
        d_sat = float(haversine_km(SAT_LAT_DEG, SAT_LON_DEG, lat, lon))
        sign = 1.0 if d_sat >= float(self._dense_sat_km[int(idx[0])]) else -1.0
        return sign * arc_km / NM_TO_KM


def format_arc_label(offset_nm: float) -> str:
    side = "E" if offset_nm >= 0.0 else "W"
    return f"{abs(offset_nm):.1f} NM {side}"


def point_disk_utm(lat: float, lon: float, radius_m: float):
    x, y = TO_UTM46S(lon, lat)
    return Point(x, y).buffer(max(radius_m, 50.0), resolution=16)


def geom_to_utm(geom):
    return make_valid(shp_transform(TO_UTM46S, geom))


# ---------------------------------------------------------------------------
# Armada 2025-2026 Sustained AUV-Dwell Parser (matches Worker 17 exactly)
# ---------------------------------------------------------------------------
def load_armada_dwell_fixes(arc7: SeventhArc) -> Dict[str, np.ndarray]:
    """Load sustained AUV-dwell fixes (<=4 kt, >=3 fixes within 15 km, |arc|<=65 NM)
    for all 4 Armada phases from the exact KML files recorded in Worker 17."""
    with open(AGY_ARMADA_JSON) as f:
        w17 = json.load(f)

    phases: Dict[str, np.ndarray] = {}
    for ph in w17["armada_phase_inventory"]:
        pid = ph["phase_id"]
        kml_path = Path(ph["file_path"])
        root = ET.parse(kml_path).getroot()
        slow_pts: List[Tuple[float, float]] = []
        for pm in root.findall(".//k:Placemark", KML_NS):
            pt = pm.find(".//k:Point/k:coordinates", KML_NS)
            if pt is None or not pt.text:
                continue
            parts = pt.text.strip().split(",")
            if len(parts) < 2:
                continue
            lon, lat = float(parts[0]), float(parts[1])
            if not (-41.0 <= lat <= -30.0 and 85.0 <= lon <= 100.0):
                continue
            desc = (pm.findtext("k:description", "", KML_NS) or "") + " " + (pm.findtext("k:name", "", KML_NS) or "")
            m = _SPEED_RE.search(desc)
            if m is None:
                continue
            spd = float(m.group(1))
            if spd > 4.0:
                continue
            off_nm = abs(arc7.signed_offset_nm(lat, lon))
            if off_nm > 65.0:
                continue
            slow_pts.append((lat, lon))

        if not slow_pts:
            phases[pid] = np.empty((0, 2), dtype=np.float64)
            continue

        arr = np.asarray(slow_pts, dtype=np.float64)
        ecef = latlon_to_ecef_km(arr[:, 0], arr[:, 1])
        tree = cKDTree(ecef)
        nbrs = tree.query_ball_point(ecef, r=15.0)
        keep = np.array([len(n) >= 3 for n in nbrs], dtype=bool)
        phases[pid] = arr[keep]
    return phases


def evaluate_armada_overlap(
    geom_utm,
    centroid_lat: float,
    centroid_lon: float,
    phase_utm_trees: Dict[str, Tuple[Optional[cKDTree], Any, Any]],
) -> Dict[str, Any]:
    """Compute exact Armada 2025-26 distance & polygon overlap fraction."""
    cx, cy = TO_UTM46S(centroid_lon, centroid_lat)
    out: Dict[str, Any] = {}
    for key, (tree, union_r55, union_r30) in phase_utm_trees.items():
        if tree is None:
            out[key] = {"min_dist_km": 999.0, "overlap_r5p5_pct": 0.0, "overlap_r3p0_pct": 0.0}
            continue
        dist_m, _ = tree.query([cx, cy])
        area_m2 = geom_utm.area
        if area_m2 > 1.0:
            ov55 = (geom_utm.intersection(union_r55).area / area_m2) * 100.0
            ov30 = (geom_utm.intersection(union_r30).area / area_m2) * 100.0
        else:
            ov55 = 100.0 if union_r55.contains(Point(cx, cy)) else 0.0
            ov30 = 100.0 if union_r30.contains(Point(cx, cy)) else 0.0
        out[key] = {
            "min_dist_km": round(float(dist_m) / 1000.0, 2),
            "overlap_r5p5_pct": round(float(ov55), 2),
            "overlap_r3p0_pct": round(float(ov30), 2),
        }
    return out


# ---------------------------------------------------------------------------
# Explicit Codex `markalltiles` 4-Layer Native GA Phase 2 Mosaic Checker
# ---------------------------------------------------------------------------
class NativeMosaicChecker:
    """Samples all 4 native 5 m GA Phase 2 GeoTIFFs (gp, dhj, auv_p0, dt_p1)
    under both DHJ-zero conventions (primary: 0&256=blank; dhj0valid: 256=blank)."""

    def __init__(self, tif_paths: Dict[str, Path] = NATIVE_TIFS):
        self.srcs = {k: rasterio.open(p) for k, p in tif_paths.items()}

    def close(self) -> None:
        for s in self.srcs.values():
            s.close()

    def _sample_points_active(
        self, lons: np.ndarray, lats: np.ndarray
    ) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
        """Return (active_primary_bool, active_dhj0valid_bool, per_layer_active_pct)."""
        n = len(lons)
        active_primary = np.zeros(n, dtype=bool)
        active_dhj0 = np.zeros(n, dtype=bool)
        per_layer_pct: Dict[str, float] = {}

        coords = list(zip(lons.tolist(), lats.tolist()))
        for name, src in self.srcs.items():
            b = src.bounds
            in_b = (lons >= b.left) & (lons <= b.right) & (lats >= b.bottom) & (lats <= b.top)
            layer_act_p = np.zeros(n, dtype=bool)
            layer_act_a = np.zeros(n, dtype=bool)
            if np.any(in_b):
                idxs = np.where(in_b)[0]
                sub_coords = [coords[i] for i in idxs]
                vals = np.array([v[0] for v in src.sample(sub_coords)], dtype=np.int32)
                if name == "dhj":
                    act_p = (vals >= 1) & (vals <= 255)
                    act_a = (vals >= 0) & (vals <= 255)
                else:
                    act_p = (vals >= 1) & (vals <= 255)
                    act_a = act_p
                layer_act_p[idxs] = act_p
                layer_act_a[idxs] = act_a
            active_primary |= layer_act_p
            active_dhj0 |= layer_act_a
            per_layer_pct[name] = round(float(np.mean(layer_act_p)) * 100.0, 2)

        return active_primary, active_dhj0, per_layer_pct

    def check_target(
        self, geom_wgs84, centroid_lat: float, centroid_lon: float, is_point: bool = False
    ) -> Dict[str, Any]:
        """Run both polygon-interior stratified check AND native 250 m centroid window check."""
        # 1. Native 250 m x 250 m window around centroid (11x11 grid at ~25 m spacing)
        dlat = 0.001125  # ~125 m half-width
        dlon = dlat / math.cos(math.radians(centroid_lat))
        glons = np.linspace(centroid_lon - dlon, centroid_lon + dlon, 11)
        glats = np.linspace(centroid_lat - dlat, centroid_lat + dlat, 11)
        xx, yy = np.meshgrid(glons, glats)
        c_act_p, c_act_a, c_layers = self._sample_points_active(xx.ravel(), yy.ravel())
        centroid_blank_primary_pct = round(float(np.mean(~c_act_p)) * 100.0, 2)
        centroid_blank_dhj0_pct = round(float(np.mean(~c_act_a)) * 100.0, 2)

        # 2. Polygon-wide stratified sample (24x24 grid masked to polygon interior)
        if is_point:
            poly_blank_primary_pct = centroid_blank_primary_pct
            poly_blank_dhj0_pct = centroid_blank_dhj0_pct
            poly_layers = c_layers
            n_pts = int(xx.size)
        else:
            minx, miny, maxx, maxy = geom_wgs84.bounds
            xs = np.linspace(minx, maxx, 24)
            ys = np.linspace(miny, maxy, 24)
            px, py = np.meshgrid(xs, ys)
            cand_x = px.ravel()
            cand_y = py.ravel()
            inside = np.array(
                [geom_wgs84.contains(Point(x, y)) for x, y in zip(cand_x, cand_y)], dtype=bool
            )
            if np.sum(inside) < 9:
                # Fallback for thin/irregular polygons: include centroid + bbox samples
                lons_use = np.append(cand_x[inside], centroid_lon)
                lats_use = np.append(cand_y[inside], centroid_lat)
            else:
                lons_use = cand_x[inside]
                lats_use = cand_y[inside]
            p_act_p, p_act_a, poly_layers = self._sample_points_active(lons_use, lats_use)
            poly_blank_primary_pct = round(float(np.mean(~p_act_p)) * 100.0, 2)
            poly_blank_dhj0_pct = round(float(np.mean(~p_act_a)) * 100.0, 2)
            n_pts = int(len(lons_use))

        return {
            "n_polygon_samples": n_pts,
            "polygon_blank_primary_pct": poly_blank_primary_pct,
            "polygon_blank_dhj0valid_pct": poly_blank_dhj0_pct,
            "centroid_250m_blank_primary_pct": centroid_blank_primary_pct,
            "centroid_250m_blank_dhj0valid_pct": centroid_blank_dhj0_pct,
            "per_layer_imaged_pct": poly_layers,
        }


# ---------------------------------------------------------------------------
# Harness Ingestion (ZERO DROP)
# ---------------------------------------------------------------------------
def ingest_all_targets(arc7: SeventhArc) -> List[Dict[str, Any]]:
    targets: List[Dict[str, Any]] = []

    # 1. Antigravity: Top 10 targets (MH370-H01..H10) + Worker 20 GMRT 50 m raytrace
    with open(AGY_H10_JSON) as f:
        agy_h10 = json.load(f)
    with open(AGY_H10_GEOJSON) as f:
        agy_gj = json.load(f)
    with open(AGY_RAYTRACE_JSON) as f:
        agy_rt = json.load(f)

    gj_by_id = {feat["properties"]["target_id"]: shape(feat["geometry"]) for feat in agy_gj["features"]}

    for t in agy_h10["top10_targets"]:
        tid = t["target_id"]
        geom = make_valid(gj_by_id[tid])
        rt_info = agy_rt["targets"].get(tid)
        rt_summary = None
        if rt_info is not None:
            g50 = rt_info["gmrt_50m_raytrace"]
            rt_summary = {
                "gmrt_50m_max_slope_deg": rt_info["gmrt_50m_terrain"]["max_slope_deg"],
                "gmrt_50m_relief_m": rt_info["gmrt_50m_terrain"]["relief_m"],
                "single_pass_blind_pct": g50["single_pass_parallel_040T"]["blind_pct_mean"],
                "single_pass_terrain_shadow_km2": g50["single_pass_parallel_040T"]["terrain_shadow_km2_mean"],
                "dual_look_surviving_blind_pct": g50["dual_look_parallel_040T"]["surviving_blind_pct_mean"],
                "dual_look_surviving_blind_km2": g50["dual_look_parallel_040T"]["surviving_blind_km2_mean"],
                "phase_invariant_blind_km2": g50["dual_look_parallel_040T"]["phase_invariant_blind_km2"],
                "quad_look_surviving_km2": g50["orthogonal_infill_130T"]["quad_look_blind_km2"],
                "top_dual_look_pockets": g50["pockets_dual_look_040T_surviving"][:5],
                "top_phase_invariant_pockets": g50["pockets_phase_invariant_dual_040T"][:5],
                "top_single_pass_pockets": g50["pockets_single_pass_040T_terrain_only"][:5],
            }

        off_nm = arc7.signed_offset_nm(t["centroid_lat"], t["centroid_lon"])
        targets.append({
            "id": tid,
            "harness": "Antigravity",
            "source_study": "11_top10_holiday_pinpoint + 20_fork_a_sonar_raytrace",
            "category": t["candidate_type"],
            "region_band": "Fork A (34.0S-36.0S)" if "Fork A" in t["hypothesis"] else "Diamantina (37.0S-38.0S)",
            "lat": float(t["centroid_lat"]),
            "lon": float(t["centroid_lon"]),
            "arc_offset_nm": round(off_nm, 2),
            "arc_offset_label": format_arc_label(off_nm),
            "area_km2": float(t["area_km2"]),
            "radius_m": None,
            "mean_slope_deg": float(t["mean_slope_deg"]),
            "max_slope_deg": float(t["max_slope_deg"]),
            "agy_rank": int(t["rank"]),
            "agy_score": float(t["joint_score_integrated"]),
            "oi2018_status": (
                f"traced_auv={t['coverage_fractions']['oi2018_traced_auv']*100:.1f}%, "
                f"site_box={t['coverage_fractions']['oi2018_site_box']*100:.1f}%"
            ),
            "gmrt_50m_raytrace": rt_summary,
            "geom_wgs84": geom,
            "is_point": False,
            "notes": t["provenance"],
        })

    # 2. Claude: L1 (359.1 km2), L2 (51.7 km2), B3-B8 z13 blobs, Equator AUV cluster
    with open(CLAUDE_PATCHES_GEOJSON) as f:
        cl_gj = json.load(f)
    with open(CLAUDE_BLOBS_JSON) as f:
        cl_blobs = json.load(f)
    with open(CLAUDE_AUV_PARTB_JSON) as f:
        cl_partb = json.load(f)
    with open(CLAUDE_AUV_SCAN_JSON) as f:
        cl_scan = json.load(f)

    for feat in cl_gj["features"]:
        name = feat["properties"]["name"]
        if name not in ("L1", "L2"):
            continue
        geom = make_valid(shape(feat["geometry"]))
        lon, lat = feat["properties"]["centroid"]
        off_nm = arc7.signed_offset_nm(lat, lon)
        pb = cl_partb["patches"][name]
        if name == "L1":
            oi_str = "241.1 km2 >=3km inside OI 2018 bulge; 85.5 km2 (SW end) >=3km outside; 32.4 km2 within 3km edge"
            note = (
                f"Main 84x4.5 km S34_35 GA mosaic lane. Standalone GA 5m AUV COG: {pb['AUV_5m_imaged_share']*100:.2f}% "
                f"imaged ({pb['verdict']}). ATSB Fig 65 draws Equator AUV tracks over 95.6% of SW end (south of 34.7S, 104.7 km2)."
            )
        else:
            oi_str = "46.5/51.7 km2 within 3 km of OI 2018 edge; 5.2 km2 inside"
            note = (
                f"Secondary S34_35 GA mosaic patch. Standalone GA 5m AUV COG: {pb['AUV_5m_imaged_share']*100:.2f}% "
                f"imaged ({pb['verdict']})."
            )
        targets.append({
            "id": f"CLAUDE-{name}",
            "harness": "Claude",
            "source_study": "s34_35_coverage (R4 PASS) + auv_widen",
            "category": "ga_5m_mosaic_blank_lane",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": float(lat),
            "lon": float(lon),
            "arc_offset_nm": round(off_nm, 2),
            "arc_offset_label": format_arc_label(off_nm),
            "area_km2": float(feat["properties"]["km2"]),
            "radius_m": None,
            "mean_slope_deg": 7.4 if name == "L1" else 5.5,
            "max_slope_deg": None,
            "agy_rank": None,
            "agy_score": None,
            "oi2018_status": oi_str,
            "gmrt_50m_raytrace": None,
            "claude_auv_cog_partb": pb,
            "geom_wgs84": geom,
            "is_point": False,
            "notes": note,
        })

    # Secondary Claude z13 blobs #3..#8 (blobs #1 and #2 are L1 and L2)
    for idx, blob in enumerate(cl_blobs["largest"][2:], start=3):
        lat = float(blob["centroid_lat"])
        lon = float(blob["centroid_lon"])
        minx, miny, maxx, maxy = blob["bounds"]
        geom = box(minx, miny, maxx, maxy)
        off_nm = arc7.signed_offset_nm(lat, lon)
        targets.append({
            "id": f"CLAUDE-B{idx}",
            "harness": "Claude",
            "source_study": "s34_35_check/blobs_z13.json",
            "category": "ga_z13_mosaic_blank_blob",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": lat,
            "lon": lon,
            "arc_offset_nm": round(off_nm, 2),
            "arc_offset_label": format_arc_label(off_nm),
            "area_km2": float(blob["km2"]),
            "radius_m": None,
            "mean_slope_deg": float(blob["mean_slope_deg"]),
            "max_slope_deg": None,
            "agy_rank": None,
            "agy_score": None,
            "oi2018_status": "See parent S34_35 OI 2018 georeference",
            "gmrt_50m_raytrace": None,
            "geom_wgs84": geom,
            "is_point": False,
            "notes": f"Claude z13 blank blob #{idx} ({blob['km2']} km2, mean slope {blob['mean_slope_deg']} deg)",
        })

    # Claude Equator AUV unsupported cluster
    eq = cl_scan["regions_ge10px"][0]
    eq_lon, eq_lat = eq["centroid"]
    eq_geom = box(eq["lon"][0], eq["lat"][0], eq["lon"][1], eq["lat"][1])
    off_nm = arc7.signed_offset_nm(eq_lat, eq_lon)
    targets.append({
        "id": "CLAUDE-EQ-175",
        "harness": "Claude",
        "source_study": "s34_35_coverage/auv_widen/along_arc_scan.json",
        "category": "equator_auv_unsupported_cluster",
        "region_band": "Fork A (34.0S-36.0S)",
        "lat": float(eq_lat),
        "lon": float(eq_lon),
        "arc_offset_nm": round(off_nm, 2),
        "arc_offset_label": format_arc_label(off_nm),
        "area_km2": None,
        "radius_m": None,
        "mean_slope_deg": None,
        "max_slope_deg": None,
        "agy_rank": None,
        "agy_score": None,
        "oi2018_status": "Spans L1/FE0194/FE0196 corridor; Equator Fig 65 magenta on blank GA tiles",
        "gmrt_50m_raytrace": None,
        "geom_wgs84": eq_geom,
        "is_point": False,
        "notes": "175-px Equator AUV track cluster (~107 km track, 0% in deep-tow; Supporter/Harmony 0.0% unsupported).",
    })

    # 3. Codex: All 19 enclosed native-image blanks (>=120 m radius)
    # Build lookup of dhj0valid survivors by (lat, lon) proximity (<20 m)
    dhj0_yes_pts: List[Tuple[float, float]] = []
    with open(CODEX_DHJ0_CSV) as f:
        for row in csv.DictReader(f):
            if row["has_disk"] == "yes":
                dhj0_yes_pts.append((float(row["test_lat"]), float(row["test_lon"])))

    # Build lookup of markcatalog historical matches (area & C-label)
    match_rows: List[Dict[str, Any]] = []
    with open(CODEX_MATCHES_CSV) as f:
        for row in csv.DictReader(f):
            match_rows.append({
                "match_id": row["id"],
                "lat": float(row["lat"]),
                "lon": float(row["lon"]),
                "approx_area_km2": float(row["approx_area_km2"]),
                "sim": row["sim"],
            })

    with open(CODEX_PRIMARY_CSV) as f:
        for row in csv.DictReader(f):
            if row["has_disk"] != "yes":
                continue
            comp = row["component"]
            lat = float(row["test_lat"])
            lon = float(row["test_lon"])
            lower_m = float(row["lower_m"])
            upper_m = float(row["upper_m"])
            inside_gp = int(row["inside_gp"]) == 1

            survives_both = any(geodesic_km(lat, lon, dlat, dlon) < 0.05 for dlat, dlon in dhj0_yes_pts)
            # Match historical label
            cat_label = None
            approx_area = math.pi * (lower_m / 1000.0) ** 2
            for mr in match_rows:
                if geodesic_km(lat, lon, mr["lat"], mr["lon"]) < 0.05:
                    approx_area = mr["approx_area_km2"]
                    if mr["sim"] and mr["sim"] != "-":
                        cat_label = mr["sim"]
                    break
            if comp == "1302":
                cat_label = "C4 native (historical)"

            if -36.0 <= lat <= -34.0:
                band = "Fork A (34.0S-36.0S)"
            elif lat > -34.0:
                band = "North of Fork A (32.9S-34.0S)"
            elif -37.0 <= lat < -36.0:
                band = "South Transition (36.0S-37.0S)"
            else:
                band = "Diamantina (37.0S-38.0S)"

            off_nm = arc7.signed_offset_nm(lat, lon)
            disk_wgs = shp_transform(FROM_UTM46S, point_disk_utm(lat, lon, lower_m))
            targets.append({
                "id": f"CODEX-B{comp}",
                "harness": "Codex",
                "source_study": "markwide + markfullscan + markcatalog",
                "category": "native_4product_enclosed_blank",
                "region_band": band,
                "lat": lat,
                "lon": lon,
                "arc_offset_nm": round(off_nm, 2),
                "arc_offset_label": format_arc_label(off_nm),
                "area_km2": round(float(approx_area), 4),
                "radius_m": round(lower_m, 1),
                "radius_bracket_m": [round(lower_m, 1), round(upper_m, 1)],
                "inside_gp_rect": inside_gp,
                "survives_both_dhj0": survives_both,
                "historical_label": cat_label,
                "mean_slope_deg": None,
                "max_slope_deg": None,
                "agy_rank": None,
                "agy_score": None,
                "oi2018_status": "Unresolved 2018 infill (native 4-product 2014-17 census)",
                "gmrt_50m_raytrace": None,
                "geom_wgs84": disk_wgs,
                "is_point": True,
                "notes": (
                    f"Codex native 4-product blank #{comp} (r={lower_m:.1f}-{upper_m:.1f} m, "
                    f"survives_both_dhj0={survives_both}, GP_rect={inside_gp}"
                    + (f", match={cat_label}" if cat_label else "")
                    + ")."
                ),
            })

    # 4. Codex Special Fork A Sites, Equator contacts, 1005, and U2b Control
    u2b_lon, u2b_lat = FROM_UTM46S(399289.58, 6093679.66)
    special_codex = [
        {
            "id": "CODEX-SITE-A",
            "source_study": "simmap + pairclock + finalheight",
            "category": "codex_fork_a_candidate_site",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": -34.81045,
            "lon": 92.69278,
            "radius_m": 250.0,
            "oi2018_status": "Unresolved; indistinguishable from 12062 on BTO/BFO (<2 us)",
            "notes": "Site A lies inside southwestern L1, 10.60 km from FE0196. Accepted coverage remains unknown.",
        },
        {
            "id": "CODEX-SITE-12062",
            "source_study": "simmap + aisfull + aisref + aisterrain + finalheight",
            "category": "codex_fork_a_candidate_site",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": -34.83235,
            "lon": 92.67003,
            "radius_m": 250.0,
            "oi2018_status": "Unresolved; historical ship fix 141 m away on 2015-07-10 08:46:55Z; depth <=4458 m",
            "notes": "Codex Site 12062 (3.20 km SW of A; sits inside AGY MH370-H04 bbox & 2.5 km N of Claude B7).",
        },
        {
            "id": "CODEX-SITE-1005",
            "source_study": "markaltarc + markaltjoint + marktimesweep",
            "category": "codex_alternative_opening",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": -35.82356,
            "lon": 92.40706,
            "radius_m": 250.0,
            "oi2018_status": "Alternative opening 1005; high vertical jerk (23.85 m/s3) & failed shuffle control (2715/4096)",
            "notes": "Codex alternative opening 1005 at 35.82356S, 92.40706E (timing-only 5/10; high jerk caveat).",
        },
        {
            "id": "CODEX-1005-ALT-ENC",
            "source_study": "markwide (dhj0valid alternate-only topological witness)",
            "category": "native_4product_alt_enclosure",
            "region_band": "South Transition (36.0S-37.0S)",
            "lat": -36.1608375,
            "lon": 92.0316875,
            "radius_m": 240.0,
            "oi2018_status": "Topological artifact witness (only encloses when DHJ 0 counts as present)",
            "notes": "Codex markwide component 1005 (alternate-only DHJ0 witness, >=240 m example).",
        },
        {
            "id": "CODEX-M167-FE0194",
            "source_study": "aiscast + aisdisplay + aisproof + MH370-records-request.txt",
            "category": "ga_m167_records_contact",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": -34.6815672,
            "lon": 92.7710170,
            "radius_m": 500.0,
            "oi2018_status": "Blank 5 m AUV display at the catalog point. Accepted coverage remains unknown.",
            "notes": (
                "Fugro Equator FE0194 (2017-01-09, Block 13C, ping 115900, "
                "8282_tM165_001_SSL_20170109_111438_Eq_HuginES7_GA4426_P_compressed.xtf). The tM165 contact point lies about 3.61 km outside L1."
            ),
        },
        {
            "id": "CODEX-M167-FE0196",
            "source_study": "aiscast + aisclock + aisdisplay + aisproof + MH370-records-request.txt",
            "category": "ga_m167_records_contact",
            "region_band": "Fork A (34.0S-36.0S)",
            "lat": -34.7605047,
            "lon": 92.7915425,
            "radius_m": 500.0,
            "oi2018_status": "Visible AUV imagery at the contact point. Accepted coverage remains unknown.",
            "notes": (
                "Fugro Equator FE0196 (2017-01-12, Block 13A, ping 87831, "
                "8377_M167_004_SSL_20170112_042826_Eq_HuginES7_GA4426_P_compressed.xtf). The contact point lies about 134 m outside mapped L1. The 500 m comparison disk overlaps L1 by 33.93% of its area."
            ),
        },
        {
            "id": "CODEX-CTRL-U2B",
            "source_study": "mark18ind + markmaptruth + marktrackpositive + marktrackref",
            "category": "positive_control_caveat",
            "region_band": "Positive Control (2018 OI Geological Contact)",
            "lat": round(float(u2b_lat), 6),
            "lon": round(float(u2b_lon), 6),
            "radius_m": 250.0,
            "oi2018_status": "KNOWN 2018 OI contact (0/42 green map readings, 0 slow AIS <=5kt within 5km) — MANDATORY NPV CAVEAT",
            "notes": (
                "Documented Malaysian Update 2 geological contact U2b (UTM 46S 399289.58E, 6093679.66N). "
                "Proves missing green shading + missing slow AIS is necessary-but-NOT-sufficient to prove an unsearched hole."
            ),
        },
    ]

    for sc in special_codex:
        off_nm = arc7.signed_offset_nm(sc["lat"], sc["lon"])
        disk_wgs = shp_transform(FROM_UTM46S, point_disk_utm(sc["lat"], sc["lon"], sc["radius_m"]))
        targets.append({
            "id": sc["id"],
            "harness": "Codex",
            "source_study": sc["source_study"],
            "category": sc["category"],
            "region_band": sc["region_band"],
            "lat": sc["lat"],
            "lon": sc["lon"],
            "arc_offset_nm": round(off_nm, 2),
            "arc_offset_label": format_arc_label(off_nm),
            "area_km2": None,
            "radius_m": sc["radius_m"],
            "mean_slope_deg": None,
            "max_slope_deg": None,
            "agy_rank": None,
            "agy_score": None,
            "oi2018_status": sc["oi2018_status"],
            "gmrt_50m_raytrace": None,
            "geom_wgs84": disk_wgs,
            "is_point": True,
            "notes": sc["notes"],
        })

    return targets


# ---------------------------------------------------------------------------
# Cross-Matching, Deduplication & Consensus Clustering
# ---------------------------------------------------------------------------
def build_pairwise_and_clusters(targets: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    n = len(targets)
    utms = [geom_to_utm(t["geom_wgs84"]) for t in targets]

    cross_matches: List[Dict[str, Any]] = []
    # Adjacency for deduplication clustering (excluding U2b positive control from target clusters)
    adj: Dict[int, set] = {i: set() for i in range(n)}

    for i in range(n):
        for j in range(i + 1, n):
            ti, tj = targets[i], targets[j]
            dist_km = geodesic_km(ti["lat"], ti["lon"], tj["lat"], tj["lon"])
            inter_area_km2 = 0.0
            edge_dist_km = float(utms[i].distance(utms[j])) / 1000.0
            if edge_dist_km == 0.0:
                inter_area_km2 = float(utms[i].intersection(utms[j]).area) / 1e6

            if ti["harness"] != tj["harness"] and (dist_km <= 25.0 or edge_dist_km <= 5.0):
                cross_matches.append({
                    "id_a": ti["id"],
                    "harness_a": ti["harness"],
                    "id_b": tj["id"],
                    "harness_b": tj["harness"],
                    "centroid_dist_km": round(dist_km, 3),
                    "edge_dist_km": round(edge_dist_km, 3),
                    "overlap_area_km2": round(inter_area_km2, 4),
                    "spatially_overlapping": edge_dist_km == 0.0,
                })

            # Cluster link rule: exclude positive control U2b and broad 107 km Equator bounding box
            # from swallowing unrelated targets; link if polygon/disk overlaps OR centroid <= 4.0 km
            skip_ids = {"CODEX-CTRL-U2B", "CLAUDE-EQ-175"}
            if ti["id"] in skip_ids or tj["id"] in skip_ids:
                continue
            if edge_dist_km == 0.0 or dist_km <= 4.0:
                adj[i].add(j)
                adj[j].add(i)

    cross_matches.sort(key=lambda r: (not r["spatially_overlapping"], r["edge_dist_km"], r["centroid_dist_km"]))

    # Connected components for deduplicated master clusters
    visited = set()
    clusters: List[Dict[str, Any]] = []
    for i in range(n):
        if i in visited or targets[i]["id"] == "CODEX-CTRL-U2B":
            continue
        comp = []
        stack = [i]
        visited.add(i)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in visited:
                    visited.add(v)
                    stack.append(v)

        members = [targets[idx] for idx in comp]
        harnesses = sorted({m["harness"] for m in members})
        n_harnesses = len(harnesses)

        # Representative target: prefer Antigravity ranked > Claude L1/L2 > largest Codex blank
        def rep_key(m: Dict[str, Any]) -> Tuple[int, float]:
            if m["agy_rank"] is not None:
                return (0, float(m["agy_rank"]))
            if m["id"] in ("CLAUDE-L1", "CLAUDE-L2"):
                return (1, -(m["area_km2"] or 0.0))
            return (2, -(m["area_km2"] or (m["radius_m"] or 0.0) / 1000.0))

        members_sorted = sorted(members, key=rep_key)
        rep = members_sorted[0]

        # Aggregate evidence flags across cluster
        has_gmrt_shadow = any(
            m.get("gmrt_50m_raytrace") is not None
            and m["gmrt_50m_raytrace"]["dual_look_surviving_blind_km2"] > 0.0
            for m in members
        )
        has_phase_inv_shadow = any(
            m.get("gmrt_50m_raytrace") is not None
            and m["gmrt_50m_raytrace"]["phase_invariant_blind_km2"] > 0.0
            for m in members
        )
        has_native_blank = any(
            m["category"] in ("native_4product_enclosed_blank", "ga_5m_mosaic_blank_lane", "ga_z13_mosaic_blank_blob")
            or m["markalltiles"]["polygon_blank_primary_pct"] >= 50.0
            or m["markalltiles"]["centroid_250m_blank_primary_pct"] >= 50.0
            for m in members
        )
        survives_both_dhj0 = any(
            m.get("survives_both_dhj0") is True
            or m["markalltiles"]["polygon_blank_dhj0valid_pct"] >= 50.0
            or m["markalltiles"]["centroid_250m_blank_dhj0valid_pct"] >= 50.0
            for m in members
        )
        # Official Armada Phases 2-4 overlap (conservative check: min overlap across members, plus max)
        official_armada_ov_max = max(m["armada"]["official_234"]["overlap_r5p5_pct"] for m in members)
        official_armada_min_dist = min(m["armada"]["official_234"]["min_dist_km"] for m in members)
        phase1_armada_ov_max = max(m["armada"]["phase_1_precontract"]["overlap_r5p5_pct"] for m in members)
        zero_official_armada = official_armada_ov_max == 0.0

        # Region band
        in_fork_a = any(m["region_band"] == "Fork A (34.0S-36.0S)" for m in members)
        if in_fork_a:
            band = "Fork A (34.0S-36.0S)"
        else:
            band = rep["region_band"]

        # Deterministic Consensus Score (Fork A targets ranked first)
        arc_wt = math.exp(-0.5 * (rep["arc_offset_nm"] / 15.0) ** 2)
        score = (
            (30.0 * n_harnesses)
            + (20.0 if has_native_blank and survives_both_dhj0 else (8.0 if has_native_blank else 0.0))
            + (20.0 if has_phase_inv_shadow else (12.0 if has_gmrt_shadow else 0.0))
            + (15.0 if zero_official_armada else 0.0)
            + (15.0 * arc_wt)
            + (10.0 if rep["agy_rank"] is not None and rep["agy_rank"] <= 4 else 0.0)
        )
        if not in_fork_a:
            score *= 0.35

        if in_fork_a and n_harnesses >= 2 and (has_native_blank or has_gmrt_shadow):
            tier = "TIER 1 — MULTI-HARNESS CONVERGENCE"
        elif in_fork_a and (has_gmrt_shadow or (has_native_blank and survives_both_dhj0 and zero_official_armada)):
            tier = "TIER 2 — SINGLE-HARNESS VERIFIED FORK A"
        elif in_fork_a:
            tier = "TIER 3 — FORK A SECONDARY / RECORDS CHECK"
        else:
            tier = f"ANNEX — {band.upper()}"

        clusters.append({
            "rep_id": rep["id"],
            "member_ids": [m["id"] for m in members_sorted],
            "n_members": len(members_sorted),
            "harnesses": harnesses,
            "n_harnesses": n_harnesses,
            "region_band": band,
            "in_fork_a": in_fork_a,
            "tier": tier,
            "lat": round(rep["lat"], 5),
            "lon": round(rep["lon"], 5),
            "arc_offset_nm": rep["arc_offset_nm"],
            "arc_offset_label": rep["arc_offset_label"],
            "has_proven_50m_gmrt_shadow": has_gmrt_shadow,
            "has_phase_invariant_gmrt_shadow": has_phase_inv_shadow,
            "has_proven_phase2_mosaic_blank": has_native_blank,
            "survives_both_dhj0_conventions": survives_both_dhj0,
            "zero_official_armada_234": zero_official_armada,
            "official_armada_234_overlap_pct": round(official_armada_ov_max, 2),
            "official_armada_234_min_dist_km": round(official_armada_min_dist, 2),
            "phase1_precontract_overlap_pct": round(phase1_armada_ov_max, 2),
            "consensus_score": round(score, 2),
        })

    clusters.sort(key=lambda c: (-int(c["in_fork_a"]), -c["consensus_score"], -c["n_harnesses"], abs(c["arc_offset_nm"])))
    for idx, c in enumerate(clusters, start=1):
        c["unified_id"] = f"U-{idx:02d}"
        c["consensus_rank"] = idx

    return cross_matches, clusters


# ---------------------------------------------------------------------------
# Main Execution Pipeline
# ---------------------------------------------------------------------------
def run_unification() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    arc7 = SeventhArc(AGY_ARC7_KML)

    # 1. Load Armada sustained AUV-dwell fixes & build UTM trees/buffers
    phase_fixes = load_armada_dwell_fixes(arc7)
    official_pts = np.vstack([
        phase_fixes["phase_2_official_2025"],
        phase_fixes["phase_3_official_2025_26"],
        phase_fixes["phase_4_dec_2026"],
    ])
    all_pts = np.vstack([phase_fixes["phase_1_precontract"], official_pts])

    def build_utm_layer(pts: np.ndarray):
        if len(pts) == 0:
            return (None, None, None)
        xs, ys = TO_UTM46S(pts[:, 1], pts[:, 0])
        xy = np.column_stack([xs, ys])
        tree = cKDTree(xy)
        u55 = unary_union([Point(x, y).buffer(5500.0, resolution=8) for x, y in xy])
        u30 = unary_union([Point(x, y).buffer(3000.0, resolution=8) for x, y in xy])
        return (tree, u55, u30)

    armada_layers = {
        "phase_1_precontract": build_utm_layer(phase_fixes["phase_1_precontract"]),
        "official_234": build_utm_layer(official_pts),
        "all_1234": build_utm_layer(all_pts),
    }

    # 2. Ingest ALL targets from all 3 harnesses (ZERO DROP)
    targets = ingest_all_targets(arc7)

    # 3. Evaluate Armada overlap + explicit Codex `markalltiles` 4-layer native mosaic check
    mosaic_checker = NativeMosaicChecker(NATIVE_TIFS)
    try:
        for t in targets:
            utm_geom = geom_to_utm(t["geom_wgs84"])
            t["armada"] = evaluate_armada_overlap(utm_geom, t["lat"], t["lon"], armada_layers)
            mt = mosaic_checker.check_target(t["geom_wgs84"], t["lat"], t["lon"], is_point=t["is_point"])
            # Classify markalltiles verdict
            p_blank = mt["polygon_blank_primary_pct"]
            c_blank = mt["centroid_250m_blank_primary_pct"]
            if p_blank >= 95.0:
                mt["verdict"] = "UNSEARCHED_OR_FULLY_BLANK_PHASE2_MOSAIC"
            elif p_blank >= 50.0 or c_blank >= 50.0:
                mt["verdict"] = "CONFIRMED_PHASE2_MOSAIC_BLANK"
            elif p_blank >= 5.0 or c_blank >= 5.0:
                mt["verdict"] = "PARTIAL_PHASE2_MOSAIC_BLANK"
            else:
                mt["verdict"] = "IMAGED_IN_PHASE2_MOSAIC_SLOPE_SHADOW_ONLY"
            t["markalltiles"] = mt

        # 4. Also cross-check AGY 50 m GMRT blind pockets directly against Codex blanks & native mosaic!
        pocket_cross_checks: List[Dict[str, Any]] = []
        codex_blanks = [t for t in targets if t["harness"] == "Codex" and t["category"] == "native_4product_enclosed_blank"]
        for t in targets:
            rt = t.get("gmrt_50m_raytrace")
            if not rt:
                continue
            for ptype in ("top_phase_invariant_pockets", "top_dual_look_pockets"):
                for p in rt[ptype]:
                    plat, plon = float(p["centroid_lat"]), float(p["centroid_lon"])
                    nearest_cb = min(codex_blanks, key=lambda cb: geodesic_km(plat, plon, cb["lat"], cb["lon"]))
                    d_cb_km = geodesic_km(plat, plon, nearest_cb["lat"], nearest_cb["lon"])
                    mt_p = mosaic_checker.check_target(Point(plon, plat), plat, plon, is_point=True)
                    pocket_cross_checks.append({
                        "agy_target": t["id"],
                        "pocket_type": ptype,
                        "pocket_rank": p["rank"],
                        "lat": plat,
                        "lon": plon,
                        "area_km2": p["area_km2"],
                        "local_relief_m": p["local_relief_m"],
                        "nearest_codex_blank_id": nearest_cb["id"],
                        "nearest_codex_blank_dist_km": round(d_cb_km, 3),
                        "mosaic_250m_blank_primary_pct": mt_p["centroid_250m_blank_primary_pct"],
                        "mosaic_250m_blank_dhj0valid_pct": mt_p["centroid_250m_blank_dhj0valid_pct"],
                    })
    finally:
        mosaic_checker.close()

    # 5. Pairwise cross-matches & deduplicated master clusters
    cross_matches, clusters = build_pairwise_and_clusters(targets)

    # 6. Write unified_3harness_targets.geojson (RFC 7946)
    features = []
    # Map target ID -> unified cluster ID
    tid_to_uid = {}
    for c in clusters:
        for mid in c["member_ids"]:
            tid_to_uid[mid] = c["unified_id"]

    for t in targets:
        props = {
            "id": t["id"],
            "unified_cluster_id": tid_to_uid.get(t["id"], "CONTROL"),
            "harness": t["harness"],
            "source_study": t["source_study"],
            "category": t["category"],
            "region_band": t["region_band"],
            "lat": t["lat"],
            "lon": t["lon"],
            "arc_offset_nm": t["arc_offset_nm"],
            "arc_offset_label": t["arc_offset_label"],
            "area_km2": t["area_km2"],
            "radius_m": t["radius_m"],
            "markalltiles_verdict": t["markalltiles"]["verdict"],
            "mosaic_blank_primary_pct": t["markalltiles"]["polygon_blank_primary_pct"],
            "mosaic_blank_dhj0valid_pct": t["markalltiles"]["polygon_blank_dhj0valid_pct"],
            "armada_official_234_overlap_r5p5_pct": t["armada"]["official_234"]["overlap_r5p5_pct"],
            "armada_official_234_min_dist_km": t["armada"]["official_234"]["min_dist_km"],
            "armada_phase1_overlap_r5p5_pct": t["armada"]["phase_1_precontract"]["overlap_r5p5_pct"],
            "oi2018_status": t["oi2018_status"],
            "notes": t["notes"],
        }
        features.append({
            "type": "Feature",
            "geometry": mapping(t["geom_wgs84"]),
            "properties": props,
        })

    geojson_obj = {
        "type": "FeatureCollection",
        "name": "MH370_Unified_3Harness_ForkA_Targets_NCI_iy57",
        "metadata": {
            "social_embargo": "HARD MH370 SOCIAL EMBARGO — STRICTLY LOCAL & PRIVATE RESEARCH ONLY",
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nci_ticket": "pending NCI `iy57` data request",
            "total_features": len(features),
        },
        "features": features,
    }
    geojson_path = OUT_DIR / "unified_3harness_targets.geojson"
    with open(geojson_path, "w") as f:
        json.dump(geojson_obj, f, indent=2)

    # 7. Strip shapely objects for results.json
    targets_clean = [{k: v for k, v in t.items() if k != "geom_wgs84"} for t in targets]

    counts_by_harness = {
        h: sum(1 for t in targets_clean if t["harness"] == h)
        for h in ("Antigravity", "Claude", "Codex")
    }
    multi_harness_clusters = [c for c in clusters if c["n_harnesses"] >= 2]
    triple_verified_clusters = [
        c for c in clusters
        if c["in_fork_a"]
        and c["zero_official_armada_234"]
        and c["has_proven_50m_gmrt_shadow"]
        and c["has_proven_phase2_mosaic_blank"]
    ]

    results = {
        "metadata": {
            "title": "MH370 Wave 4 Worker 6: Master 3-Harness Fork A Target Unification & NCI iy57 Package",
            "social_embargo": "HARD MH370 SOCIAL EMBARGO — STRICTLY LOCAL & PRIVATE RESEARCH ONLY",
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nci_ticket": "pending NCI `iy57` data request",
            "total_raw_targets_ingested": len(targets_clean),
            "counts_by_harness": counts_by_harness,
            "total_deduplicated_clusters": len(clusters),
            "fork_a_clusters": sum(1 for c in clusters if c["in_fork_a"]),
            "multi_harness_clusters": len(multi_harness_clusters),
            "triple_criteria_fork_a_clusters": [c["unified_id"] for c in triple_verified_clusters],
            "armada_sustained_dwell_fix_counts": {k: int(len(v)) for k, v in phase_fixes.items()},
        },
        "master_clusters": clusters,
        "cross_harness_matches": cross_matches,
        "gmrt_pocket_vs_codex_mosaic_checks": pocket_cross_checks,
        "all_targets": targets_clean,
        "nci_iy57_and_m167_checklist": {
            "nci_ticket": "pending NCI `iy57` data request",
            "ga_records_contacts": ["CODEX-M167-FE0194", "CODEX-M167-FE0196"],
            "mandatory_positive_control": "CODEX-CTRL-U2B",
            "verification_script": str(OUT_DIR / "src" / "verify_nci_iy57_package.py"),
            "target_geojson": str(geojson_path),
        },
    }

    results_path = OUT_DIR / "results.json"
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)

    return results


if __name__ == "__main__":
    res = run_unification()
    m = res["metadata"]
    print(f"UNIFICATION COMPLETE: {m['total_raw_targets_ingested']} raw targets -> {m['total_deduplicated_clusters']} clusters")
    print(f"By harness: {m['counts_by_harness']}")
    print(f"Multi-harness clusters: {m['multi_harness_clusters']}")
    print(f"Triple-criteria (0% Official Armada + 50m GMRT shadow + Phase 2 blank): {m['triple_criteria_fork_a_clusters']}")
    print("\n--- TOP 15 MASTER CLUSTERS ---")
    for c in res["master_clusters"][:15]:
        print(
            f"{c['unified_id']} | Rank {c['consensus_rank']:2d} | {','.join(c['harnesses']):25s} | "
            f"{c['lat']:.4f}, {c['lon']:.4f} | {c['arc_offset_label']:9s} | "
            f"GMRT={int(c['has_proven_50m_gmrt_shadow'])} Blank={int(c['has_proven_phase2_mosaic_blank'])} "
            f"Arm234={c['official_armada_234_overlap_pct']:5.1f}% | {c['member_ids']}"
        )
