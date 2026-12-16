# Adapted from hub Study 17 (MIT)
from __future__ import annotations
import hashlib,re
from datetime import datetime
from pyproj import Transformer
from shapely.ops import unary_union
from shapely.geometry import Point, LineString
from shapely.validation import make_valid
import helpers as w6
from helpers import *
TO_M = Transformer.from_crs("EPSG:4326", "EPSG:6933", always_xy=True)

TO_DEG = Transformer.from_crs("EPSG:6933", "EPSG:4326", always_xy=True)

_SPEED_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*kts", re.I)

_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})Z?")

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

