# Adapted hub Studies 04 and 14 at 7e23ed7 under MIT, see LICENSE
import math,json
from pathlib import Path
from typing import Any,List,Tuple
import numpy as np
import rasterio
from scipy.spatial import cKDTree
from scipy.ndimage import uniform_filter,minimum_filter,maximum_filter
from shapely.geometry import shape
from rasterio.features import rasterize
import xml.etree.ElementTree as ET
SAT_LAT_DEG=1.58
SAT_LON_DEG=64.53
EARTH_RADIUS_KM=6371.0088
NM_TO_KM=1.852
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

    def __init__(self, kml_path: Path):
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
        chord_km, _ = self._tree.query(ecef, workers=4)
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


def great_circle_km(lat1: np.ndarray, lon1: np.ndarray, lat2: float, lon2: float) -> np.ndarray:
    """Vectorized spherical great-circle distance (km) from (lat1, lon1) to (lat2, lon2)."""
    p1 = np.radians(lat1)
    p2 = math.radians(lat2)
    dp = p1 - p2
    dl = np.radians(lon1 - lon2)
    a = np.sin(0.5 * dp) ** 2 + np.cos(p1) * math.cos(p2) * np.sin(0.5 * dl) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.clip(np.sqrt(a), 0.0, 1.0))


def signed_cross_arc_nm(arc: SeventhArc, lat_2d: np.ndarray, lon_2d: np.ndarray) -> np.ndarray:
    """Signed cross-arc distance (NM): negative = NW/inside (toward Inmarsat-3F1), positive = SE/outside."""
    ecef = latlon_to_ecef_km(lat_2d.ravel(), lon_2d.ravel())
    chord_km, idx = arc._tree.query(ecef, workers=4)
    half_ratio = np.clip(chord_km / (2.0 * EARTH_RADIUS_KM), 0.0, 1.0)
    arc_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(half_ratio)
    unsigned_nm = (arc_km / NM_TO_KM).reshape(lat_2d.shape)

    # Sign: compare range from Inmarsat-3F1 sub-satellite point vs nearest 7th-Arc point
    r_pt = great_circle_km(lat_2d, lon_2d, SAT_LAT_DEG, SAT_LON_DEG)
    near_lat = arc.dense_lat[idx].reshape(lat_2d.shape)
    near_lon = arc.dense_lon[idx].reshape(lat_2d.shape)
    r_arc = great_circle_km(near_lat, near_lon, SAT_LAT_DEG, SAT_LON_DEG)
    sign = np.where(r_pt >= r_arc, 1.0, -1.0)
    return sign * unsigned_nm


def load_geom_list(path: Path, filter_fn=None) -> List[Any]:
    data = json.load(path.open("r", encoding="utf-8"))
    geoms = []
    for feat in data.get("features", []):
        if filter_fn is None or filter_fn(feat):
            g = shape(feat["geometry"])
            if not g.is_empty:
                geoms.append(g)
    return geoms


def rasterize_geom_list(geoms: List[Any], shape_hw: Tuple[int, int], transform) -> np.ndarray:
    if not geoms:
        return np.zeros(shape_hw, dtype=bool)
    H, W = shape_hw
    x0, y0 = transform * (0, H)
    x1, y1 = transform * (W, 0)
    xmin, xmax = min(x0, x1), max(x0, x1)
    ymin, ymax = min(y0, y1), max(y0, y1)
    active = []
    for g in geoms:
        gx0, gy0, gx1, gy1 = g.bounds
        if gx1 >= xmin and gx0 <= xmax and gy1 >= ymin and gy0 <= ymax:
            active.append((g, 1))
    if not active:
        return np.zeros(shape_hw, dtype=bool)
    arr = rasterize(
        active,
        out_shape=shape_hw,
        transform=transform,
        fill=0,
        dtype="uint8",
        all_touched=False,
    )
    return arr.astype(bool)


