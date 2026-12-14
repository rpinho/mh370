"""Exact parser & catalog for Geoscience Australia Record 2017/13 (March 23, 2014 Pleiades 1A).
Primary source: Minchin et al. (2017), Geoscience Australia Record 2017/13 (eCat 111041),
Tables 1-4 (PHR_1..PHR_4), acquired 2014-03-23 ~04:00 UTC over the southern Indian Ocean.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
from typing import Dict, List, Tuple
import numpy as np

WORK_DIR = Path(__file__).resolve().parent.parent
GA_TXT_PATH = WORK_DIR / "data" / "ga_2017_13.txt"

# GA Record 2017/13 Section 2.1: each Pleiades 1A scene is ~25 km (E-W) x 20 km (N-S)
SCENE_WIDTH_KM = 25.0
SCENE_HEIGHT_KM = 20.0
KM_PER_DEG_LAT = 111.1949


@dataclass(frozen=True)
class PleiadesObject:
    obj_id: str
    scene: str
    point_label: str
    lat: float
    lon: float
    n_pixels: int
    area_m2: float
    origin_rating: int  # 1=prob natural .. 4=possible man-made, 5=probably man-made
    mod_co_detected: bool
    ga_pdf_latlon_swapped: bool

    def to_dict(self) -> Dict:
        return asdict(self)


@dataclass(frozen=True)
class SceneFootprint:
    scene: str
    center_lat: float
    center_lon: float
    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float
    width_km: float
    height_km: float
    n_total: int
    n_cat5: int
    n_cat4: int

    def to_dict(self) -> Dict:
        return asdict(self)


def parse_ga_2017_13_catalog(txt_path: Path = GA_TXT_PATH) -> List[PleiadesObject]:
    """Parse all 70 objects from Geoscience Australia Record 2017/13 Tables 1-4.

    Explicitly detects and corrects the upstream GA Record 2017/13 Table 2 typo
    on PHR_2 Point 12^ where Latitude (91.29775) and Longitude (-35.275048) were
    printed in swapped columns.
    """
    text = txt_path.read_text(encoding="utf-8")
    scene: str | None = None
    objects: List[PleiadesObject] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if "Table 1 :" in line or "Table 1:" in line:
            scene = "PHR_1"
            continue
        if "Table 2 :" in line or "Table 2:" in line:
            scene = "PHR_2"
            continue
        if "Table 3 :" in line or "Table 3:" in line:
            scene = "PHR_3"
            continue
        if "Table 4 :" in line or "Table 4:" in line:
            scene = "PHR_4"
            continue
        if "3.2.5 Probable man-made objects" in line:
            scene = None
            continue

        if scene is None:
            continue

        m = re.match(
            r"^(\d+\^?)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+(\d+)\s+(\d+)\s+([1-5])$",
            line,
        )
        if not m:
            continue

        pt_label, c1_s, c2_s, px_s, area_s, orig_s = m.groups()
        c1, c2 = float(c1_s), float(c2_s)
        swapped = False
        if c1 > 0.0 and c2 < 0.0:
            # Known GA Table 2 PHR_2 point 12^ column swap
            lat, lon = c2, c1
            swapped = True
        else:
            lat, lon = c1, c2

        pt_num = pt_label.rstrip("^")
        mod_flag = pt_label.endswith("^")
        objects.append(
            PleiadesObject(
                obj_id=f"{scene}_{int(pt_num):02d}",
                scene=scene,
                point_label=pt_label,
                lat=lat,
                lon=lon,
                n_pixels=int(px_s),
                area_m2=float(area_s),
                origin_rating=int(orig_s),
                mod_co_detected=mod_flag,
                ga_pdf_latlon_swapped=swapped,
            )
        )

    if len(objects) != 70:
        raise ValueError(f"Expected 70 GA 2017/13 objects, parsed {len(objects)}")
    return objects


def derive_scene_footprints(objects: List[PleiadesObject]) -> Dict[str, SceneFootprint]:
    """Derive exact 25 km x 20 km WGS84 footprints for PHR_1..PHR_4 enclosing all detected objects."""
    footprints: Dict[str, SceneFootprint] = {}
    for sc in ("PHR_1", "PHR_2", "PHR_3", "PHR_4"):
        sub = [o for o in objects if o.scene == sc]
        lats = np.array([o.lat for o in sub], dtype=float)
        lons = np.array([o.lon for o in sub], dtype=float)
        c_lat = 0.5 * (float(lats.min()) + float(lats.max()))
        c_lon = 0.5 * (float(lons.min()) + float(lons.max()))

        half_dlat = (0.5 * SCENE_HEIGHT_KM) / KM_PER_DEG_LAT
        half_dlon = (0.5 * SCENE_WIDTH_KM) / (KM_PER_DEG_LAT * np.cos(np.deg2rad(c_lat)))

        # Ensure full containment of all observed objects in the scene
        lat_min = min(c_lat - half_dlat, float(lats.min()) - 0.005)
        lat_max = max(c_lat + half_dlat, float(lats.max()) + 0.005)
        lon_min = min(c_lon - half_dlon, float(lons.min()) - 0.005)
        lon_max = max(c_lon + half_dlon, float(lons.max()) + 0.005)

        actual_h = (lat_max - lat_min) * KM_PER_DEG_LAT
        actual_w = (lon_max - lon_min) * KM_PER_DEG_LAT * np.cos(np.deg2rad(c_lat))

        footprints[sc] = SceneFootprint(
            scene=sc,
            center_lat=c_lat,
            center_lon=c_lon,
            lat_min=lat_min,
            lat_max=lat_max,
            lon_min=lon_min,
            lon_max=lon_max,
            width_km=float(actual_w),
            height_km=float(actual_h),
            n_total=len(sub),
            n_cat5=sum(1 for o in sub if o.origin_rating == 5),
            n_cat4=sum(1 for o in sub if o.origin_rating == 4),
        )
    return footprints


def sample_footprint_placebo(
    footprints: Dict[str, SceneFootprint],
    counts_by_scene: Dict[str, int],
    seed: int = 20261214,
) -> List[Tuple[str, float, float]]:
    """Sample uniform random points inside the 4 Pleiades footprints for placebo controls."""
    rng = np.random.default_rng(seed)
    pts: List[Tuple[str, float, float]] = []
    for sc in ("PHR_1", "PHR_2", "PHR_3", "PHR_4"):
        n = int(counts_by_scene.get(sc, 0))
        if n <= 0:
            continue
        fp = footprints[sc]
        lats = rng.uniform(fp.lat_min, fp.lat_max, size=n)
        lons = rng.uniform(fp.lon_min, fp.lon_max, size=n)
        for la, lo in zip(lats, lons):
            pts.append((sc, float(la), float(lo)))
    return pts
