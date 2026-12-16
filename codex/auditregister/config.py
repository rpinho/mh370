"""Preregistered constants, 7th-arc geometry, coastal zones, and frozen debris catalog."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"

# Crash epoch: 2014-03-08 00:19:29 UTC
CRASH_EPOCH = datetime(2014, 3, 8, 0, 19, 29, tzinfo=timezone.utc)

# Inmarsat-3F1 00:19 UTC 7th-arc parameters (spherical earth)
SAT_LAT_DEG = 1.58
SAT_LON_DEG = 64.53
ARC7_CENTRAL_ANGLE_DEG = 45.60
EARTH_RADIUS_KM = 6371.0

# 31 discrete 7th-arc latitudes: -25.0 to -40.0 in 0.5 deg steps
ARC_LATS = np.linspace(-25.0, -40.0, 31)

# Simulation horizon
MAX_DRIFT_DAYS = 1100
TIME_BIN_DAYS = 5  # 5-day bins -> 220 bins
N_TIME_BINS = MAX_DRIFT_DAYS // TIME_BIN_DAYS
TIME_GRID_DAYS = (np.arange(N_TIME_BINS) + 0.5) * TIME_BIN_DAYS

# Fixed master RNG seeds for reproducibility
SEED_MODEL_A = 20140308
SEED_CONTROLS_INJ = 20261213
SEED_CONTROLS_NULL = 20261214


def arc7_lon_for_lat(lat_deg: np.ndarray | float) -> np.ndarray | float:
    """Solve exact spherical 7th-arc longitude (deg E) for given latitude(s) (deg N)."""
    phi_s = np.deg2rad(SAT_LAT_DEG)
    lam_s = np.deg2rad(SAT_LON_DEG)
    th = np.deg2rad(ARC7_CENTRAL_ANGLE_DEG)
    phi = np.deg2rad(lat_deg)
    cos_dl = (np.cos(th) - np.sin(phi_s) * np.sin(phi)) / (np.cos(phi_s) * np.cos(phi))
    cos_dl = np.clip(cos_dl, -1.0, 1.0)
    lon = np.rad2deg(lam_s + np.arccos(cos_dl))
    return float(lon) if np.ndim(lat_deg) == 0 else lon


ARC_LONS = arc7_lon_for_lat(ARC_LATS)


@dataclass(frozen=True)
class CoastalRegion:
    name: str
    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float
    prior_beach_delay_days: float  # Prior median/mean beaching-to-discovery delay beta_0
    rep_lat: float
    rep_lon: float


# 7 non-overlapping coastal capture zones (matching FREEZE.md)
COASTAL_REGIONS: Tuple[CoastalRegion, ...] = (
    CoastalRegion("Reunion", -21.8, -20.2, 54.5, 56.5, 45.0, -21.0, 55.6),
    CoastalRegion("Mauritius", -20.8, -19.5, 56.8, 58.6, 45.0, -20.2, 57.7),
    CoastalRegion("Rodrigues", -20.5, -19.0, 62.5, 64.5, 60.0, -19.7, 63.4),
    CoastalRegion("Madagascar_E", -25.5, -12.0, 47.0, 51.5, 120.0, -18.0, 49.5),
    CoastalRegion("Mozambique", -26.5, -11.0, 32.5, 41.5, 110.0, -22.0, 35.5),
    CoastalRegion("Tanzania_Pemba", -11.0, -3.5, 38.5, 41.5, 120.0, -6.0, 39.8),
    CoastalRegion("South_Africa", -35.5, -26.5, 18.0, 33.5, 50.0, -33.5, 25.0),
)

REGION_NAMES: Tuple[str, ...] = tuple(r.name for r in COASTAL_REGIONS)
REGION_TO_IDX: Dict[str, int] = {r.name: i for i, r in enumerate(COASTAL_REGIONS)}
N_REGIONS = len(COASTAL_REGIONS)


@dataclass(frozen=True)
class DebrisItem:
    item_id: str
    region: str
    location: str
    lat: float
    lon: float
    date_str: str
    dt_days: float
    status: str  # "confirmed", "almost_certain", "highly_likely"
    leeway_class: str  # "low", "moderate", "high_flaperon"


# Frozen real MH370 debris catalog (ONLY accessed by src/unblind.py after controls pass)
_REAL_DEBRIS_CATALOG: Tuple[DebrisItem, ...] = (
    DebrisItem("D01", "Reunion", "St-Andre, Reunion", -20.96, 55.65, "2015-07-29", 508.0, "confirmed", "high_flaperon"),
    DebrisItem("D02", "Mozambique", "Xai-Xai, Mozambique", -25.12, 33.74, "2015-12-27", 659.0, "almost_certain", "moderate"),
    DebrisItem("D03", "Mozambique", "Vilankulo, Mozambique", -22.00, 35.32, "2016-02-28", 722.0, "almost_certain", "low"),
    DebrisItem("D04", "South_Africa", "Mossel Bay, South Africa", -34.18, 22.15, "2016-03-21", 744.0, "almost_certain", "moderate"),
    DebrisItem("D05", "Rodrigues", "Rodrigues Island, Mauritius", -19.72, 63.42, "2016-03-30", 753.0, "almost_certain", "low"),
    DebrisItem("D06", "Mauritius", "Mauritius (main island)", -20.20, 57.78, "2016-05-10", 794.0, "confirmed", "moderate"),
    DebrisItem("D07", "Madagascar_E", "Riake Beach, Nosy Boraha", -16.92, 49.94, "2016-06-06", 821.0, "almost_certain", "low"),
    DebrisItem("D08", "Tanzania_Pemba", "Pemba Island, Tanzania", -5.05, 39.80, "2016-06-23", 838.0, "confirmed", "moderate"),
    DebrisItem("D09", "Madagascar_E", "Antsiraka, East Madagascar", -17.50, 49.55, "2016-06-18", 833.0, "highly_likely", "low"),
    DebrisItem("D10", "South_Africa", "Nature's Valley, South Africa", -33.98, 23.56, "2016-04-22", 776.0, "almost_certain", "moderate"),
)


def get_real_debris_catalog(subset: str = "primary") -> List[DebrisItem]:
    """Return frozen MH370 debris catalog subset. Must only be called during unblinding."""
    items = list(_REAL_DEBRIS_CATALOG)
    if subset == "primary":
        return items
    if subset == "confirmed_only":
        return [d for d in items if d.status == "confirmed"]
    if subset == "confirmed_almost_certain_7":
        return [d for d in items if d.item_id in {"D01", "D02", "D03", "D04", "D05", "D06", "D08"}]
    if subset == "no_flaperon":
        return [d for d in items if d.item_id != "D01"]
    raise ValueError(f"Unknown subset: {subset}")
