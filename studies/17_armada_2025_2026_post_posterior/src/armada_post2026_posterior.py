"""MH370 Wave 3 Worker 3: 2025-2026 Ocean Infinity Armada 78 06 / 86 05 Exact Coverage
vs. Top-10 Steep-Slope Holidays & Post-2026 Residual Bayesian Posterior.
ZERO X/social posts, ZERO external emails/outreach, ZERO GitHub pushes, ZERO Zenodo uploads.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.features import rasterize
from shapely.geometry import LineString, Point, box, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

# Paths
BASE_SWARM_1213 = Path("<LOCAL_DATA_DIR>")
SWARM_1214 = BASE_SWARM_1213 / "mh370_swarm_1214"
OUT_DIR = SWARM_1214 / "17_armada_2025_2026_post_posterior"
DATA_DIR = OUT_DIR / "data"

W4_SRC = SWARM_1214 / "04_oi2018_holidays" / "src"
W6_SRC = SWARM_1214 / "14_master_bayesian_posterior" / "src"
for p in (W4_SRC, W6_SRC):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import audit_oi2018_holidays as w4  # noqa: E402
import build_master_posterior as w6  # noqa: E402

ARMADA_RAW_DIR = BASE_SWARM_1213 / "mh370_armada_residual_map" / "data" / "raw"
TOP10_GEOJSON = SWARM_1214 / "11_top10_holiday_pinpoint" / "nci_iy57_check_targets.geojson"
TOP10_RESULTS = SWARM_1214 / "11_top10_holiday_pinpoint" / "results.json"
W6_NPZ = SWARM_1214 / "14_master_bayesian_posterior" / "data" / "master_posteriors_2d.npz"
W6_GRID_NPZ = SWARM_1214 / "14_master_bayesian_posterior" / "data" / "grid_2d_coverage_pod.npz"
W6_RESULTS = SWARM_1214 / "14_master_bayesian_posterior" / "results.json"

# Coordinate transforms (WGS84 <-> Equal-Area EPSG:6933)
TO_M = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)
TO_DEG = Transformer.from_crs("EPSG:6933", "EPSG:4326", always_xy=True)

_SPEED_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*kts", re.I)
_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})Z?")

# Empirical OI 2018 AIS-to-accepted-coverage ratio from Worker 4 (492.0 / 639.7 h)
OI2018_AIS_ACCEPT_RATIO = 492.0 / 639.7  # 0.76911

# Official Malaysia MOT reported cleared area for Phases 2 + 3 (28 operational days:
# 25-28 Mar 2025 + 31 Dec 2025 - 23 Jan 2026; The Star / MOT, 8 Mar 2026)
MOT_OFFICIAL_CLEARED_KM2 = 7571.0

# Armada 2025-2026 KML phase registry
ARMADA_PHASES: List[Dict[str, Any]] = [
    {
        "id": "phase_1_precontract",
        "label": "Phase 1 (Pre-Contract Infill, Armada 78 06, Feb 2025)",
        "vessel": "Armada 78 06",
        "contract_status": "pre_contract_unpublished",
        "path": ARMADA_RAW_DIR / "caption/unpacked/Armada-78-06-2025-02-08-to-2025-03-06-Phase1/doc.kml",
    },
    {
        "id": "phase_2_official_2025",
        "label": "Phase 2 (Armada 78 06, Mar-Apr 2025; MOT Official Mar 25-28)",
        "vessel": "Armada 78 06",
        "contract_status": "official_contract_2025",
        "path": ARMADA_RAW_DIR / "trise5631/ARMADA 78 06 - Phase 2 - MH370-CAPTION.net.kml",
    },
    {
        "id": "phase_3_official_2025_26",
        "label": "Phase 3 (Armada 86 05, Dec 2025-Jan 2026; MOT Official Window)",
        "vessel": "Armada 86 05",
        "contract_status": "official_contract_2025_26",
        "path": ARMADA_RAW_DIR / "trise5631/ARMADA 86 05 - Phase 3 - MH370-CAPTION.net.kml",
    },
    {
        "id": "phase_4_dec_2026",
        "label": "Phase 4 (Armada 86 05, Ongoing Dec 2026 Campaign)",
        "vessel": "Armada 86 05",
        "contract_status": "ongoing_contract_dec_2026",
        "path": ARMADA_RAW_DIR / "trise5631/tracking_MH370-CAPTION.net.kml",
    },
]

# Claude s34_35_coverage (R4 PASS) patch bounding boxes for direct cross-check
CLAUDE_S34_35_PATCHES: Dict[str, Dict[str, Any]] = {
    "L1_359km2_lane": {
        "description": "Main 359 km2 GA 5m blank lane (84 km x 4-5 km, NW of 7th Arc)",
        "lat_min": -34.86,
        "lat_max": -34.34,
        "lon_min": 92.63,
        "lon_max": 93.32,
        "centroid": [-34.60, 92.98],
        "area_km2": 359.1,
    },
    "L2_52km2_patch": {
        "description": "Secondary 52 km2 GA 5m blank patch on edge of OI 2018 Site 1",
        "lat_min": -34.54,
        "lat_max": -34.41,
        "lon_min": 93.21,
        "lon_max": 93.38,
        "centroid": [-34.48, 93.30],
        "area_km2": 51.7,
    },
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_kml_fixes(path: Path) -> List[Dict[str, Any]]:
    """Parse all Point Placemarks (timestamp, speed_kts, lat, lon) from a CAPTION KML."""
    root = ET.parse(path).getroot()
    fixes: List[Dict[str, Any]] = []
    for pm in root.iter():
        if not pm.tag.endswith("Placemark"):
            continue
        name = ""
        pt_el = None
        for ch in pm:
            if ch.tag.endswith("name") and ch.text:
                name = ch.text.strip()
            elif ch.tag.endswith("Point"):
                pt_el = ch
        if pt_el is None:
            continue
        c_el = next((c for c in pt_el.iter() if c.tag.endswith("coordinates") and c.text), None)
        if c_el is None:
            continue
        toks = c_el.text.strip().split()[0].split(",")
        if len(toks) < 2:
            continue
        lon, lat = float(toks[0]), float(toks[1])
        tm = _TS_RE.search(name)
        sm = _SPEED_RE.search(name)
        ts = tm.group(1) if tm else ""
        dt = datetime.strptime(ts, "%Y-%m-%d %H:%M") if ts else None
        sp = float(sm.group(1)) if sm else None
        fixes.append({
            "ts": ts,
            "dt": dt,
            "speed_kts": sp,
            "lat": lat,
            "lon": lon,
            "label": name,
        })
    fixes.sort(key=lambda x: x["ts"])
    return fixes


def classify_transit_vs_dwell(
    fixes: List[Dict[str, Any]],
    arc: w4.SeventhArc,
    max_speed_kts: float = 4.0,
    max_arc_nm: float = 65.0,
    min_cluster_pts: int = 3,
    cluster_radius_km: float = 15.0,
) -> Dict[str, Any]:
    """Strictly separate vessel transit fixes from sustained AUV tending/survey dwell fixes.

    Every input fix is assigned to exactly one of four mutually exclusive classes:
      1. out_of_corridor_or_port: outside lat [-40.5, -24.5], lon [80, 105], or |arc_offset| > max_arc_nm
      2. high_speed_transit: inside search corridor but speed > max_speed_kts (or speed missing)
      3. isolated_slow_transit: inside corridor & speed <= max_speed_kts, but < min_cluster_pts slow fixes within cluster_radius_km
      4. sustained_auv_dwell: inside corridor & speed <= max_speed_kts & >= min_cluster_pts slow fixes within cluster_radius_km
    """
    out_of_corridor: List[Dict[str, Any]] = []
    high_speed: List[Dict[str, Any]] = []
    slow_cands: List[Dict[str, Any]] = []

    if not fixes:
        return {
            "total": 0,
            "out_of_corridor_or_port": [],
            "high_speed_transit": [],
            "isolated_slow_transit": [],
            "sustained_auv_dwell": [],
        }

    lats_all = np.array([f["lat"] for f in fixes], dtype=np.float64)
    lons_all = np.array([f["lon"] for f in fixes], dtype=np.float64)
    in_bbox = (lats_all >= -40.5) & (lats_all <= -24.5) & (lons_all >= 80.0) & (lons_all <= 105.0)
    s_nm_all = np.full(len(fixes), np.nan, dtype=np.float64)
    if np.any(in_bbox):
        s_nm_all[in_bbox] = w6.signed_cross_arc_nm(arc, lats_all[in_bbox], lons_all[in_bbox])

    for i, f in enumerate(fixes):
        if not in_bbox[i] or abs(float(s_nm_all[i])) > max_arc_nm:
            out_of_corridor.append(f)
            continue
        sp = f["speed_kts"]
        if sp is None or sp > max_speed_kts:
            high_speed.append({**f, "s_nm": float(s_nm_all[i])})
            continue
        x, y = TO_M.transform(f["lon"], f["lat"])
        slow_cands.append({**f, "s_nm": float(s_nm_all[i]), "x_m": float(x), "y_m": float(y)})

    isolated_slow: List[Dict[str, Any]] = []
    sustained_dwell: List[Dict[str, Any]] = []
    if slow_cands:
        xs = np.array([c["x_m"] for c in slow_cands], dtype=np.float64)
        ys = np.array([c["y_m"] for c in slow_cands], dtype=np.float64)
        for c in slow_cands:
            d_km = np.hypot(xs - c["x_m"], ys - c["y_m"]) / 1000.0
            n_nb = int(np.sum(d_km <= cluster_radius_km))
            if n_nb >= min_cluster_pts:
                sustained_dwell.append(c)
            else:
                isolated_slow.append(c)

    assert (
        len(out_of_corridor) + len(high_speed) + len(isolated_slow) + len(sustained_dwell)
        == len(fixes)
    )
    return {
        "total": len(fixes),
        "out_of_corridor_or_port": out_of_corridor,
        "high_speed_transit": high_speed,
        "isolated_slow_transit": isolated_slow,
        "sustained_auv_dwell": sustained_dwell,
    }


def build_footprint_geom_m(
    dwell_fixes: List[Dict[str, Any]],
    radius_km: float,
    max_seg_km: float = 20.0,
    max_dt_h: float = 4.0,
):
    """Build equal-area (EPSG:6933) AUV operational coverage polygon from sustained dwell fixes."""
    if not dwell_fixes:
        return None
    r_m = radius_km * 1000.0
    geoms = []
    for i, c in enumerate(dwell_fixes):
        pt = (c["x_m"], c["y_m"])
        if i > 0:
            prev = (dwell_fixes[i - 1]["x_m"], dwell_fixes[i - 1]["y_m"])
            d_km = math.hypot(pt[0] - prev[0], pt[1] - prev[1]) / 1000.0
            dt_h = (
                (c["dt"] - dwell_fixes[i - 1]["dt"]).total_seconds() / 3600.0
                if (c["dt"] and dwell_fixes[i - 1]["dt"])
                else 999.0
            )
            if 0.001 <= d_km <= max_seg_km and dt_h <= max_dt_h:
                geoms.append(LineString([prev, pt]).buffer(r_m, quad_segs=8))
            else:
                geoms.append(Point(pt).buffer(r_m, quad_segs=8))
        else:
            geoms.append(Point(pt).buffer(r_m, quad_segs=8))
    return make_valid(unary_union(geoms))


def geom_m_to_wgs84(geom_m):
    """Transform an EPSG:6933 shapely geometry to WGS84 (EPSG:4326)."""
    if geom_m is None or geom_m.is_empty:
        return None
    import shapely

    return make_valid(
        shapely.transform(
            geom_m,
            lambda coords: np.column_stack(TO_DEG.transform(coords[:, 0], coords[:, 1])),
        )
    )


def geom_wgs84_to_m(geom_deg):
    if geom_deg is None or geom_deg.is_empty:
        return None
    import shapely

    return make_valid(
        shapely.transform(
            geom_deg,
            lambda coords: np.column_stack(TO_M.transform(coords[:, 0], coords[:, 1])),
        )
    )


def rasterize_geom_wgs84(geom_deg, shape_hw: Tuple[int, int], transform) -> np.ndarray:
    if geom_deg is None or geom_deg.is_empty:
        return np.zeros(shape_hw, dtype=bool)
    H, W = shape_hw
    x0, y0 = transform * (0, H)
    x1, y1 = transform * (W, 0)
    xmin, xmax = min(x0, x1), max(x0, x1)
    ymin, ymax = min(y0, y1), max(y0, y1)
    gx0, gy0, gx1, gy1 = geom_deg.bounds
    if gx1 < xmin or gx0 > xmax or gy1 < ymin or gy0 > ymax:
        return np.zeros(shape_hw, dtype=bool)
    return rasterize(
        [(geom_deg, 1)],
        out_shape=shape_hw,
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    ).astype(bool)


def compute_post2026_grid_pods(
    arc: w4.SeventhArc,
    scenario_geoms_deg: Dict[str, Any],
    phase_geoms_deg: Dict[str, Any],
) -> Dict[str, np.ndarray]:
    """Compute exact 60x16 2D terrain-degraded POD arrays for pre-2025 (2014-2018) and
    every post-2026 Armada scenario using Worker 4's 15 real ~200 m GMRT bathymetry tiles.
    """
    oi_covered_geoms = w6.load_geom_list(
        w4.CODEX_OI_DIR / "oi-2018-coverage-traced.geojson",
        lambda f: f["properties"].get("kind") == "covered",
    )
    atsb_deeptow_geoms = w6.load_geom_list(w4.SONAR_RAW_DIR / "phase2_sss_deeptow.geojson")

    N_LAT, N_OFF = w6.N_LAT, w6.N_OFF
    n_cells = N_LAT * N_OFF

    area_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    eff_cleared_2018 = np.zeros((N_LAT, N_OFF), dtype=np.float64)
    any_2018_km2 = np.zeros((N_LAT, N_OFF), dtype=np.float64)

    # Per-scenario accumulators
    scen_keys = list(scenario_geoms_deg.keys())
    scen_eff_cleared = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in scen_keys}
    scen_eff_cleared_disc = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in scen_keys}
    scen_armada_km2 = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in scen_keys}
    scen_new_km2 = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in scen_keys}

    # Per-phase accumulators (inside ±40 NM corridor)
    phase_keys = list(phase_geoms_deg.keys())
    phase_cov_km2 = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in phase_keys}
    phase_eff_cleared = {k: np.zeros((N_LAT, N_OFF), dtype=np.float64) for k in phase_keys}

    for lat_s, lat_n, sector in w6.TILES_15:
        tif_path = w4.BATHY_DIR / f"bathy_{sector}.tif"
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

        dy_km = dlat_deg * (math.pi / 180.0) * w6.EARTH_RADIUS_KM
        dx_km_row = dlon_deg * (math.pi / 180.0) * w6.EARTH_RADIUS_KM * np.cos(np.radians(lat_1d))
        pix_area = np.broadcast_to((dy_km * dx_km_row)[:, None], (H, W)).copy()

        s_nm = w6.signed_cross_arc_nm(arc, lat_2d, lon_2d)
        in_tile = (lat_2d >= lat_s) & (lat_2d < lat_n) & (s_nm >= -40.0) & (s_nm < 40.0)
        if not np.any(in_tile):
            continue

        z_clean = w4.fill_border_nans_nearest(z)
        slope_deg, sigma_z_m, _ = w4.compute_slope_and_relief(z_clean, lat_1d, dlon_deg, dlat_deg)

        m_atsb = w6.load_atsb_mask_fast(sector, (H, W), transform, atsb_deeptow_geoms)
        m_oi_cov = w6.rasterize_geom_list(oi_covered_geoms, (H, W), transform)
        m_any_18 = m_atsb | m_oi_cov

        pod_atsb = w4.compute_effective_pod(slope_deg, sigma_z_m, "atsb_towfish")
        pod_auv = w4.compute_effective_pod(slope_deg, sigma_z_m, "hugin_auv")

        eff_pod_18 = np.zeros((H, W), dtype=np.float64)
        only_atsb = m_atsb & (~m_oi_cov)
        only_oi = m_oi_cov & (~m_atsb)
        both_cov = m_atsb & m_oi_cov
        eff_pod_18[only_atsb] = pod_atsb[only_atsb]
        eff_pod_18[only_oi] = pod_auv[only_oi]
        eff_pod_18[both_cov] = 1.0 - (1.0 - pod_atsb[both_cov]) * (1.0 - pod_auv[both_cov])

        sel = in_tile
        lat_sel = lat_2d[sel]
        s_sel = s_nm[sel]
        w_sel = pix_area[sel]
        pod18_sel = eff_pod_18[sel]
        podauv_sel = pod_auv[sel]
        any18_sel = m_any_18[sel]

        i_lat = np.clip(np.floor((-25.0 - lat_sel) / 0.25).astype(int), 0, N_LAT - 1)
        j_off = np.clip(np.floor((s_sel + 40.0) / 5.0).astype(int), 0, N_OFF - 1)
        flat_idx = i_lat * N_OFF + j_off

        area_km2 += np.bincount(flat_idx, weights=w_sel, minlength=n_cells).reshape(N_LAT, N_OFF)
        eff_cleared_2018 += np.bincount(flat_idx, weights=w_sel * pod18_sel, minlength=n_cells).reshape(N_LAT, N_OFF)
        any_2018_km2 += np.bincount(flat_idx, weights=w_sel * any18_sel, minlength=n_cells).reshape(N_LAT, N_OFF)

        for k in scen_keys:
            m_arm = rasterize_geom_wgs84(scenario_geoms_deg[k], (H, W), transform)[sel]
            pod_arm = np.where(m_arm, podauv_sel, 0.0)
            pod_comb = 1.0 - (1.0 - pod18_sel) * (1.0 - pod_arm)
            pod_comb_disc = 1.0 - (1.0 - pod18_sel) * (1.0 - OI2018_AIS_ACCEPT_RATIO * pod_arm)
            scen_eff_cleared[k] += np.bincount(flat_idx, weights=w_sel * pod_comb, minlength=n_cells).reshape(N_LAT, N_OFF)
            scen_eff_cleared_disc[k] += np.bincount(flat_idx, weights=w_sel * pod_comb_disc, minlength=n_cells).reshape(N_LAT, N_OFF)
            scen_armada_km2[k] += np.bincount(flat_idx, weights=w_sel * m_arm, minlength=n_cells).reshape(N_LAT, N_OFF)
            scen_new_km2[k] += np.bincount(flat_idx, weights=w_sel * (m_arm & (~any18_sel)), minlength=n_cells).reshape(N_LAT, N_OFF)

        for pk in phase_keys:
            m_p = rasterize_geom_wgs84(phase_geoms_deg[pk], (H, W), transform)[sel]
            pod_p = np.where(m_p, podauv_sel, 0.0)
            pod_comb_p = 1.0 - (1.0 - pod18_sel) * (1.0 - pod_p)
            phase_cov_km2[pk] += np.bincount(flat_idx, weights=w_sel * m_p, minlength=n_cells).reshape(N_LAT, N_OFF)
            phase_eff_cleared[pk] += np.bincount(flat_idx, weights=w_sel * pod_comb_p, minlength=n_cells).reshape(N_LAT, N_OFF)

    safe_area = np.maximum(area_km2, 1e-9)
    out: Dict[str, np.ndarray] = {
        "area_km2": area_km2,
        "pod_eff_2018": np.clip(eff_cleared_2018 / safe_area, 0.0, 1.0),
        "any_2018_frac": np.clip(any_2018_km2 / safe_area, 0.0, 1.0),
    }
    for k in scen_keys:
        out[f"pod_eff_{k}"] = np.clip(scen_eff_cleared[k] / safe_area, 0.0, 1.0)
        out[f"pod_eff_{k}_ais_disc"] = np.clip(scen_eff_cleared_disc[k] / safe_area, 0.0, 1.0)
        out[f"armada_frac_{k}"] = np.clip(scen_armada_km2[k] / safe_area, 0.0, 1.0)
        out[f"armada_km2_{k}"] = scen_armada_km2[k]
        out[f"armada_new_km2_{k}"] = scen_new_km2[k]
    for pk in phase_keys:
        out[f"phase_cov_km2_{pk}"] = phase_cov_km2[pk]
        out[f"pod_eff_only_{pk}"] = np.clip(phase_eff_cleared[pk] / safe_area, 0.0, 1.0)
    return out


def bayesian_update_metrics(
    p_prior_2d: np.ndarray,
    pod_2018: np.ndarray,
    pod_2026: np.ndarray,
    armada_frac: np.ndarray,
    grid_meta: Dict[str, np.ndarray],
) -> Dict[str, Any]:
    """Compute exact pre-2025 vs post-2026 Bayesian posterior metrics and Top-10 cells."""
    u18 = p_prior_2d * (1.0 - pod_2018)
    p_unfound_18 = float(u18.sum())
    p_post_18 = u18 / p_unfound_18

    u26 = p_prior_2d * (1.0 - pod_2026)
    p_unfound_26 = float(u26.sum())
    p_post_26 = u26 / p_unfound_26

    p_cleared_18 = 1.0 - p_unfound_18
    p_cleared_26 = 1.0 - p_unfound_26
    delta_cleared_abs = p_cleared_26 - p_cleared_18  # absolute prior probability removed by Armada
    rel_residual_reduction = (p_unfound_18 - p_unfound_26) / p_unfound_18 if p_unfound_18 > 0 else 0.0

    # Rank cells post-2018 for rank-shift tracking
    order18 = np.argsort(p_post_18.ravel())[::-1]
    rank18_map = {int(idx): r + 1 for r, idx in enumerate(order18)}

    order26 = np.argsort(p_post_26.ravel())[::-1]
    N_OFF = w6.N_OFF
    top_cells = []
    cum26 = 0.0
    for r, flat_i in enumerate(order26[:10], start=1):
        i, j = divmod(int(flat_i), N_OFF)
        p_po26 = float(p_post_26[i, j])
        p_po18 = float(p_post_18[i, j])
        cum26 += p_po26
        any18_f = float(grid_meta["any_sonar_frac"][i, j])
        atsb_f = float(grid_meta["atsb_frac"][i, j])
        oi_f = float(grid_meta["oi_frac"][i, j])
        hol_f = float(grid_meta["holiday_frac"][i, j])
        arm_f = float(armada_frac[i, j])
        pod18_v = float(pod_2018[i, j])
        pod26_v = float(pod_2026[i, j])
        base_status = w6.classify_cell_search_status(any18_f, atsb_f, oi_f, hol_f, pod18_v)
        if arm_f >= 0.05:
            status26 = f"{base_status} + Armada ({100*arm_f:.0f}%)"
        else:
            status26 = f"{base_status} (0% Armada)"
        top_cells.append({
            "rank_post2026": r,
            "rank_post2018": rank18_map[int(flat_i)],
            "lat_idx": i,
            "off_idx": j,
            "lat_center_deg": round(float(grid_meta["cell_lat"][i, j]), 4),
            "lon_center_deg": round(float(grid_meta["cell_lon"][i, j]), 4),
            "lat_bin": [round(float(w6.LAT_EDGES[i + 1]), 2), round(float(w6.LAT_EDGES[i]), 2)],
            "offset_bin_nm": [float(w6.OFF_EDGES[j]), float(w6.OFF_EDGES[j + 1])],
            "offset_center_nm": float(w6.OFF_CENTERS[j]),
            "area_km2": round(float(grid_meta["area_km2"][i, j]), 1),
            "search_status_post2026": status26,
            "armada_cov_frac": round(arm_f, 4),
            "pod_2018": round(pod18_v, 4),
            "pod_2026": round(pod26_v, 4),
            "mean_slope_deg": round(float(grid_meta["mean_slope_deg"][i, j]), 2),
            "max_slope_deg": round(float(grid_meta["max_slope_deg"][i, j]), 2),
            "pre_search_prior": round(float(p_prior_2d[i, j]), 6),
            "residual_post2018": round(p_po18, 6),
            "residual_post2026": round(p_po26, 6),
            "cumulative_post2026": round(cum26, 6),
        })

    # Corridor band shares
    def band_sum(arr: np.ndarray, lat_hi: float, lat_lo: float) -> float:
        m = (w6.LAT_CENTERS <= lat_hi) & (w6.LAT_CENTERS >= lat_lo)
        return float(arr[m, :].sum())

    corridors = {
        "34.0S_35.0S": {"post2018": round(band_sum(p_post_18, -34.0, -35.0), 5), "post2026": round(band_sum(p_post_26, -34.0, -35.0), 5)},
        "35.0S_36.0S": {"post2018": round(band_sum(p_post_18, -35.0, -36.0), 5), "post2026": round(band_sum(p_post_26, -35.0, -36.0), 5)},
        "34.5S_35.75S_fork_a": {"post2018": round(band_sum(p_post_18, -34.5, -35.75), 5), "post2026": round(band_sum(p_post_26, -34.5, -35.75), 5)},
        "37.0S_38.0S_diamantina": {"post2018": round(band_sum(p_post_18, -37.0, -38.0), 5), "post2026": round(band_sum(p_post_26, -37.0, -38.0), 5)},
        "38.0S_39.0S": {"post2018": round(band_sum(p_post_18, -38.0, -39.0), 5), "post2026": round(band_sum(p_post_26, -38.0, -39.0), 5)},
    }

    mean_lat_18 = float(np.sum(w6.LAT_CENTERS * p_post_18.sum(axis=1)))
    mean_lat_26 = float(np.sum(w6.LAT_CENTERS * p_post_26.sum(axis=1)))

    return {
        "p_cleared_2014_2018": round(p_cleared_18, 6),
        "p_unfound_2014_2018": round(p_unfound_18, 6),
        "p_cleared_post2026": round(p_cleared_26, 6),
        "p_unfound_post2026": round(p_unfound_26, 6),
        "delta_prior_mass_cleared_by_armada": round(delta_cleared_abs, 6),
        "relative_residual_reduction_pct": round(100.0 * rel_residual_reduction, 3),
        "posterior_mean_lat_2018_deg": round(mean_lat_18, 3),
        "posterior_mean_lat_2026_deg": round(mean_lat_26, 3),
        "corridors": corridors,
        "top_5_cells": top_cells[:5],
        "top_10_cells": top_cells,
        "p_post_26": p_post_26,
    }


def crosscheck_top10_and_claude_patches(
    phase_dwell: Dict[str, List[Dict[str, Any]]],
    phase_geoms_m_r55: Dict[str, Any],
    phase_geoms_m_r30: Dict[str, Any],
    phase_geoms_m_r80: Dict[str, Any],
) -> Dict[str, Any]:
    """Cross-check all 10 targets (MH370-H01..H10) and Claude's S34_35 L1/L2 gaps against
    every Armada phase (distinguishing pre-contract Feb 2025 vs official Phases 2-3 vs Phase 4).
    """
    gj = json.loads(TOP10_GEOJSON.read_text(encoding="utf-8"))
    top10_meta = {t["target_id"]: t for t in json.loads(TOP10_RESULTS.read_text(encoding="utf-8"))["top10_targets"]}

    claude_boxes_m = {
        k: geom_wgs84_to_m(box(v["lon_min"], v["lat_min"], v["lon_max"], v["lat_max"]))
        for k, v in CLAUDE_S34_35_PATCHES.items()
    }

    def min_dist_km_to_fixes(geom_m, fixes_list: List[Dict[str, Any]]) -> float | None:
        if not fixes_list or geom_m is None or geom_m.is_empty:
            return None
        dmin = min(geom_m.distance(Point(c["x_m"], c["y_m"])) for c in fixes_list)
        return round(dmin / 1000.0, 2)

    def overlap_pct(geom_m, cov_m) -> float:
        if geom_m is None or geom_m.is_empty or cov_m is None or cov_m.is_empty:
            return 0.0
        inter = geom_m.intersection(cov_m)
        return round(100.0 * inter.area / max(geom_m.area, 1e-6), 2)

    official_23_r55 = make_valid(unary_union([g for k in ("phase_2_official_2025", "phase_3_official_2025_26") if (g := phase_geoms_m_r55[k]) is not None]))
    contract_234_r55 = make_valid(unary_union([g for k in ("phase_2_official_2025", "phase_3_official_2025_26", "phase_4_dec_2026") if (g := phase_geoms_m_r55[k]) is not None]))
    all_1234_r55 = make_valid(unary_union([g for g in phase_geoms_m_r55.values() if g is not None]))
    all_1234_r30 = make_valid(unary_union([g for g in phase_geoms_m_r30.values() if g is not None]))
    all_1234_r80 = make_valid(unary_union([g for g in phase_geoms_m_r80.values() if g is not None]))

    targets_out = []
    for feat in gj["features"]:
        props = feat["properties"]
        tid = props["target_id"]
        g_deg = make_valid(shape(feat["geometry"]))
        g_m = geom_wgs84_to_m(g_deg)
        meta = top10_meta.get(tid, {})

        ov_p1 = overlap_pct(g_m, phase_geoms_m_r55["phase_1_precontract"])
        ov_p2 = overlap_pct(g_m, phase_geoms_m_r55["phase_2_official_2025"])
        ov_p3 = overlap_pct(g_m, phase_geoms_m_r55["phase_3_official_2025_26"])
        ov_p4 = overlap_pct(g_m, phase_geoms_m_r55["phase_4_dec_2026"])
        ov_off23 = overlap_pct(g_m, official_23_r55)
        ov_con234 = overlap_pct(g_m, contract_234_r55)
        ov_all_r55 = overlap_pct(g_m, all_1234_r55)
        ov_all_r30 = overlap_pct(g_m, all_1234_r30)
        ov_all_r80 = overlap_pct(g_m, all_1234_r80)

        d_p1 = min_dist_km_to_fixes(g_m, phase_dwell["phase_1_precontract"])
        d_off23 = min_dist_km_to_fixes(g_m, phase_dwell["phase_2_official_2025"] + phase_dwell["phase_3_official_2025_26"])
        d_p4 = min_dist_km_to_fixes(g_m, phase_dwell["phase_4_dec_2026"])
        d_all = min_dist_km_to_fixes(g_m, sum(phase_dwell.values(), []))

        ov_l1 = overlap_pct(g_m, claude_boxes_m["L1_359km2_lane"])
        ov_l2 = overlap_pct(g_m, claude_boxes_m["L2_52km2_patch"])

        if ov_all_r55 == 0.0:
            armada_verdict = "100% UNTOUCHED BY ALL ARMADA 2025-2026"
        elif ov_con234 == 0.0 and ov_p1 > 0.0:
            armada_verdict = f"PRE-CONTRACT FEB 2025 INFILL ONLY ({ov_p1:.1f}%, unpublished; 0% official/Phase 4)"
        elif ov_off23 == 0.0 and ov_p4 > 0.0:
            armada_verdict = f"PHASE 4 DEC 2026 PARTIAL OVERLAP ({ov_p4:.1f}%; 0% official Phases 2-3)"
        else:
            armada_verdict = f"PARTIAL ARMADA OVERLAP ({ov_all_r55:.1f}%)"

        targets_out.append({
            "rank_w2": props["rank"],
            "target_id": tid,
            "hypothesis": props["hypothesis"],
            "target_type": props["candidate_type"],
            "centroid_lat": props["centroid_lat"],
            "centroid_lon": props["centroid_lon"],
            "arc_offset_label": props["arc_offset_label"],
            "area_km2": props["area_km2"],
            "pod_pre_armada": props.get("mean_pod_pre_armada", meta.get("mean_pod_pre_armada")),
            "pod_post_armada_w2": props.get("mean_pod_post_armada", meta.get("mean_pod_post_armada")),
            "overlap_pct_r5p5": {
                "phase_1_precontract": ov_p1,
                "phase_2_official_2025": ov_p2,
                "phase_3_official_2025_26": ov_p3,
                "phase_4_dec_2026": ov_p4,
                "official_23_only": ov_off23,
                "contract_234": ov_con234,
                "all_1234": ov_all_r55,
            },
            "overlap_pct_all1234_r3p0": ov_all_r30,
            "overlap_pct_all1234_r8p0": ov_all_r80,
            "min_dist_km_to_dwell": {
                "phase_1_precontract": d_p1,
                "official_23": d_off23,
                "phase_4_dec_2026": d_p4,
                "any_armada": d_all,
            },
            "claude_s34_35_bbox_overlap_pct": {
                "L1_359km2_lane": ov_l1,
                "L2_52km2_patch": ov_l2,
            },
            "armada_verdict": armada_verdict,
        })

    # Also summarize Claude's L1 & L2 patches directly
    claude_out = {}
    for cname, g_m in claude_boxes_m.items():
        claude_out[cname] = {
            **CLAUDE_S34_35_PATCHES[cname],
            "overlap_pct_r5p5": {
                "phase_1_precontract": overlap_pct(g_m, phase_geoms_m_r55["phase_1_precontract"]),
                "phase_2_official_2025": overlap_pct(g_m, phase_geoms_m_r55["phase_2_official_2025"]),
                "phase_3_official_2025_26": overlap_pct(g_m, phase_geoms_m_r55["phase_3_official_2025_26"]),
                "phase_4_dec_2026": overlap_pct(g_m, phase_geoms_m_r55["phase_4_dec_2026"]),
            },
            "min_dist_km_to_dwell": {
                "phase_1_precontract": min_dist_km_to_fixes(g_m, phase_dwell["phase_1_precontract"]),
                "phase_2_official_2025": min_dist_km_to_fixes(g_m, phase_dwell["phase_2_official_2025"]),
                "phase_3_official_2025_26": min_dist_km_to_fixes(g_m, phase_dwell["phase_3_official_2025_26"]),
                "phase_4_dec_2026": min_dist_km_to_fixes(g_m, phase_dwell["phase_4_dec_2026"]),
            },
        }

    n_untouched_all = sum(1 for t in targets_out if t["overlap_pct_r5p5"]["all_1234"] == 0.0)
    n_untouched_off23 = sum(1 for t in targets_out if t["overlap_pct_r5p5"]["official_23_only"] == 0.0)
    n_untouched_con234 = sum(1 for t in targets_out if t["overlap_pct_r5p5"]["contract_234"] == 0.0)

    return {
        "counts": {
            "total_targets": len(targets_out),
            "untouched_by_official_phases_2_3": n_untouched_off23,
            "untouched_by_contract_phases_2_3_4": n_untouched_con234,
            "untouched_by_all_phases_1_2_3_4_r5p5": n_untouched_all,
            "untouched_by_all_phases_1_2_3_4_r3p0": sum(1 for t in targets_out if t["overlap_pct_all1234_r3p0"] == 0.0),
        },
        "targets": targets_out,
        "claude_s34_35_patches": claude_out,
    }


def run_pipeline() -> Dict[str, Any]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    arc = w4.SeventhArc(w4.DOC_KML)

    # 1. Inventory & transit vs AUV dwell separation across all 4 Armada phases
    inventory = []
    phase_classified: Dict[str, Dict[str, Any]] = {}
    phase_dwell: Dict[str, List[Dict[str, Any]]] = {}
    phase_geoms_m_r30: Dict[str, Any] = {}
    phase_geoms_m_r55: Dict[str, Any] = {}
    phase_geoms_m_r80: Dict[str, Any] = {}
    phase_geoms_deg_r55: Dict[str, Any] = {}

    for ph in ARMADA_PHASES:
        pid = ph["id"]
        path = ph["path"]
        fixes = parse_kml_fixes(path)
        cl = classify_transit_vs_dwell(fixes, arc, max_speed_kts=4.0, max_arc_nm=65.0, min_cluster_pts=3, cluster_radius_km=15.0)
        phase_classified[pid] = cl
        dwell = cl["sustained_auv_dwell"]
        phase_dwell[pid] = dwell

        g30 = build_footprint_geom_m(dwell, 3.0)
        g55 = build_footprint_geom_m(dwell, 5.5)
        g80 = build_footprint_geom_m(dwell, 8.0)
        phase_geoms_m_r30[pid] = g30
        phase_geoms_m_r55[pid] = g55
        phase_geoms_m_r80[pid] = g80
        phase_geoms_deg_r55[pid] = geom_m_to_wgs84(g55)

        lats = [c["lat"] for c in dwell]
        lons = [c["lon"] for c in dwell]
        snms = [c["s_nm"] for c in dwell]

        inventory.append({
            "phase_id": pid,
            "label": ph["label"],
            "vessel": ph["vessel"],
            "contract_status": ph["contract_status"],
            "file_path": str(path),
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
            "fix_partition": {
                "total_fixes": cl["total"],
                "out_of_corridor_or_port": len(cl["out_of_corridor_or_port"]),
                "high_speed_transit_gt4kt": len(cl["high_speed_transit"]),
                "isolated_slow_transit_lt3nb": len(cl["isolated_slow_transit"]),
                "sustained_auv_dwell_le4kt": len(dwell),
                "transit_rejected_pct": round(100.0 * (cl["total"] - len(dwell)) / max(cl["total"], 1), 2),
            },
            "date_range_all": [fixes[0]["ts"], fixes[-1]["ts"]] if fixes else None,
            "date_range_dwell": [dwell[0]["ts"], dwell[-1]["ts"]] if dwell else None,
            "dwell_lat_range": [round(min(lats), 3), round(max(lats), 3)] if dwell else None,
            "dwell_lon_range": [round(min(lons), 3), round(max(lons), 3)] if dwell else None,
            "dwell_offset_nm_range": [round(min(snms), 1), round(max(snms), 1)] if dwell else None,
            "footprint_total_km2": {
                "r3p0_km": round(g30.area / 1e6, 1) if g30 else 0.0,
                "r5p5_km": round(g55.area / 1e6, 1) if g55 else 0.0,
                "r8p0_km": round(g80.area / 1e6, 1) if g80 else 0.0,
            },
        })

    # 2. MOT 7,571 km2 benchmark calibration
    # Strict MOT 28-day window: Phase 2 on/after 2025-03-25 + Phase 3 (Dec 30 2025 - Jan 23 2026)
    p2_strict_dwell = [c for c in phase_dwell["phase_2_official_2025"] if c["ts"] >= "2025-03-25"]
    p3_dwell = phase_dwell["phase_3_official_2025_26"]
    mot_calibration = {}
    for r in (3.0, 3.2, 4.0, 5.5, 8.0):
        g_strict = make_valid(unary_union([
            g for g in (build_footprint_geom_m(p2_strict_dwell, r), build_footprint_geom_m(p3_dwell, r)) if g is not None
        ]))
        g_full23 = make_valid(unary_union([
            g for g in (build_footprint_geom_m(phase_dwell["phase_2_official_2025"], r), build_footprint_geom_m(p3_dwell, r)) if g is not None
        ]))
        a_strict = g_strict.area / 1e6
        a_full23 = g_full23.area / 1e6
        mot_calibration[f"r{str(r).replace('.', 'p')}_km"] = {
            "strict_28day_mot_window_km2": round(a_strict, 1),
            "ratio_strict_vs_mot_7571": round(a_strict / MOT_OFFICIAL_CLEARED_KM2, 3),
            "full_phase2_plus_phase3_km2": round(a_full23, 1),
            "ratio_full23_vs_mot_7571": round(a_full23 / MOT_OFFICIAL_CLEARED_KM2, 3),
        }

    # 3. Build scenario polygons (WGS84) for exact 200 m GMRT rasterization on 60x16 grid
    def union_deg(geoms_m_list):
        valid = [g for g in geoms_m_list if g is not None and not g.is_empty]
        return geom_m_to_wgs84(make_valid(unary_union(valid))) if valid else None

    scenario_geoms_deg = {
        "official_23_r5p5": union_deg([phase_geoms_m_r55["phase_2_official_2025"], phase_geoms_m_r55["phase_3_official_2025_26"]]),
        "contract_234_r5p5": union_deg([phase_geoms_m_r55["phase_2_official_2025"], phase_geoms_m_r55["phase_3_official_2025_26"], phase_geoms_m_r55["phase_4_dec_2026"]]),
        "all_1234_r5p5": union_deg(list(phase_geoms_m_r55.values())),
        "all_1234_r3p0": union_deg(list(phase_geoms_m_r30.values())),
        "all_1234_r8p0": union_deg(list(phase_geoms_m_r80.values())),
    }

    grid_cache = DATA_DIR / "grid_pods_cache.npz"
    if grid_cache.exists():
        zc = np.load(grid_cache)
        grid_pods = {k: zc[k] for k in zc.files}
    else:
        grid_pods = compute_post2026_grid_pods(arc, scenario_geoms_deg, phase_geoms_deg_r55)
        np.savez_compressed(grid_cache, **grid_pods)

    # 4. Load Worker 6's exact 960-cell master posteriors & grid metadata, and verify exact match
    w6_npz = np.load(W6_NPZ)
    w6_grid = np.load(W6_GRID_NPZ)
    grid_meta = {k: w6_grid[k] for k in w6_grid.files}
    max_pod18_diff = float(np.max(np.abs(grid_pods["pod_eff_2018"] - w6_npz["pod_eff"])))

    regimes_spec = [
        ("regime_1_zero_loiter", "Regime 1: Zero-Loiter Autopilot (sigma_cross = 10 NM)", w6_npz["r1_prior"]),
        ("regime_2_late_fmt_delay", "Regime 2: Late-FMT / IGOGU Hold 0-35 min (sigma_cross = 10 NM)", w6_npz["r2_prior"]),
        ("regime_3_glide_ber_edge", "Regime 3: Controlled Glide / BER-Corruption Edge Case (sigma_cross = 45 NM)", w6_npz["r3_prior"]),
    ]

    regimes_out: Dict[str, Any] = {}
    npz_save: Dict[str, np.ndarray] = {
        "lat_edges": w6.LAT_EDGES,
        "lat_centers": w6.LAT_CENTERS,
        "off_edges": w6.OFF_EDGES,
        "off_centers": w6.OFF_CENTERS,
        "pod_eff_2018": grid_pods["pod_eff_2018"],
        "pod_eff_official_23_r5p5": grid_pods["pod_eff_official_23_r5p5"],
        "pod_eff_contract_234_r5p5": grid_pods["pod_eff_contract_234_r5p5"],
        "pod_eff_all_1234_r5p5": grid_pods["pod_eff_all_1234_r5p5"],
        "pod_eff_all_1234_r5p5_ais_disc": grid_pods["pod_eff_all_1234_r5p5_ais_disc"],
    }

    for rkey, rlabel, p_prior in regimes_spec:
        scen_results = {}
        for skey in ("official_23_r5p5", "contract_234_r5p5", "all_1234_r5p5", "all_1234_r3p0", "all_1234_r8p0"):
            m = bayesian_update_metrics(
                p_prior_2d=p_prior,
                pod_2018=grid_pods["pod_eff_2018"],
                pod_2026=grid_pods[f"pod_eff_{skey}"],
                armada_frac=grid_pods[f"armada_frac_{skey}"],
                grid_meta=grid_meta,
            )
            p_post_arr = m.pop("p_post_26")
            if skey in ("official_23_r5p5", "contract_234_r5p5", "all_1234_r5p5"):
                npz_save[f"{rkey}_{skey}_post"] = p_post_arr
            scen_results[skey] = m

        # Also AIS-discounted all_1234_r5p5 (Worker 4 empirical 76.91% acceptance ratio)
        m_disc = bayesian_update_metrics(
            p_prior_2d=p_prior,
            pod_2018=grid_pods["pod_eff_2018"],
            pod_2026=grid_pods["pod_eff_all_1234_r5p5_ais_disc"],
            armada_frac=grid_pods["armada_frac_all_1234_r5p5"],
            grid_meta=grid_meta,
        )
        npz_save[f"{rkey}_all_1234_r5p5_ais_disc_post"] = m_disc.pop("p_post_26")
        scen_results["all_1234_r5p5_ais_discounted_76p9pct"] = m_disc

        # Per-phase standalone marginal clearance (each phase applied alone on top of 2014-2018)
        per_phase_marginal = {}
        for ph in ARMADA_PHASES:
            pid = ph["id"]
            mp = bayesian_update_metrics(
                p_prior_2d=p_prior,
                pod_2018=grid_pods["pod_eff_2018"],
                pod_2026=grid_pods[f"pod_eff_only_{pid}"],
                armada_frac=np.clip(grid_pods[f"phase_cov_km2_{pid}"] / np.maximum(grid_pods["area_km2"], 1e-9), 0.0, 1.0),
                grid_meta=grid_meta,
            )
            per_phase_marginal[pid] = {
                "delta_prior_mass_cleared": mp["delta_prior_mass_cleared_by_armada"],
                "relative_residual_reduction_pct": mp["relative_residual_reduction_pct"],
                "corridor_40nm_footprint_km2": round(float(grid_pods[f"phase_cov_km2_{pid}"].sum()), 1),
            }

        regimes_out[rkey] = {
            "label": rlabel,
            "scenarios": scen_results,
            "per_phase_standalone_r5p5": per_phase_marginal,
        }

    np.savez_compressed(DATA_DIR / "post2026_posteriors_2d.npz", **npz_save)

    # 5. Cross-check Top-10 steep-slope holidays & Claude S34_35 L1/L2 patches
    top10_check = crosscheck_top10_and_claude_patches(
        phase_dwell=phase_dwell,
        phase_geoms_m_r55=phase_geoms_m_r55,
        phase_geoms_m_r30=phase_geoms_m_r30,
        phase_geoms_m_r80=phase_geoms_m_r80,
    )

    # 6. Corridor coverage summary inside ±40 NM
    corridor_40nm_summary = {}
    for skey in ("official_23_r5p5", "contract_234_r5p5", "all_1234_r5p5", "all_1234_r3p0", "all_1234_r8p0"):
        tot_arm = float(grid_pods[f"armada_km2_{skey}"].sum())
        new_arm = float(grid_pods[f"armada_new_km2_{skey}"].sum())
        corridor_40nm_summary[skey] = {
            "armada_in_40nm_km2": round(tot_arm, 1),
            "newly_searched_in_40nm_km2": round(new_arm, 1),
            "re_searched_overlap_in_40nm_km2": round(tot_arm - new_arm, 1),
        }

    out = {
        "metadata": {
            "title": "MH370 Wave 3 Worker 3: 2025-2026 Ocean Infinity Armada Exact Coverage & Post-2026 Bayesian Posterior",
            "social_media_policy": "no social-media posts about MH370 until the owner's go-ahead",
            "transit_filter_spec": {
                "max_speed_kts": 4.0,
                "max_arc_offset_nm": 65.0,
                "min_cluster_pts": 3,
                "cluster_radius_km": 15.0,
                "auv_radii_km": {"conservative": 3.0, "baseline": 5.5, "optimistic": 8.0},
                "oi2018_ais_acceptance_discount": round(OI2018_AIS_ACCEPT_RATIO, 4),
            },
            "worker_06_pod18_max_abs_diff": max_pod18_diff,
            "mot_official_cleared_km2": MOT_OFFICIAL_CLEARED_KM2,
        },
        "armada_phase_inventory": inventory,
        "mot_7571km2_calibration": mot_calibration,
        "corridor_40nm_coverage_summary": corridor_40nm_summary,
        "regimes": regimes_out,
        "top10_and_claude_crosscheck": top10_check,
    }

    (OUT_DIR / "results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_pipeline()
    print(f"W6 POD_2018 exact verification max abs diff: {res['metadata']['worker_06_pod18_max_abs_diff']:.2e}")
    print("\n=== MOT 7,571 km2 Calibration ===")
    for k, v in res["mot_7571km2_calibration"].items():
        print(f"  {k}: strict28d={v['strict_28day_mot_window_km2']} km2 (ratio {v['ratio_strict_vs_mot_7571']}), fullP2+P3={v['full_phase2_plus_phase3_km2']} km2 (ratio {v['ratio_full23_vs_mot_7571']})")
    print("\n=== Post-2026 Bayesian Posterior Impact ===")
    for rk, rv in res["regimes"].items():
        print(f"\n{rv['label']}:")
        for sk in ("official_23_r5p5", "contract_234_r5p5", "all_1234_r5p5", "all_1234_r5p5_ais_discounted_76p9pct"):
            s = rv["scenarios"][sk]
            print(
                f"  {sk:38s}: P_unfound {100*s['p_unfound_2014_2018']:.2f}% -> {100*s['p_unfound_post2026']:.2f}% "
                f"(Armada removed {100*s['delta_prior_mass_cleared_by_armada']:.3f} pp prior / {s['relative_residual_reduction_pct']:.2f}% of residual)"
            )
    c = res["top10_and_claude_crosscheck"]["counts"]
    print(f"\nTop-10 Untouched Counts: official P2+P3={c['untouched_by_official_phases_2_3']}/10, contract P2+P3+P4={c['untouched_by_contract_phases_2_3_4']}/10, all P1-4(r5.5)={c['untouched_by_all_phases_1_2_3_4_r5p5']}/10")
