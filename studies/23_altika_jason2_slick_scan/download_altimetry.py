#!/usr/bin/env python3
"""Download real zero-auth SARAL/AltiKa (NOAA STAR RADS) and Jason-2 GDR-D (NOAA NCEI)
NetCDF passes intersecting the MH370 7th Arc corridor (28S-40S, 85E-102E) for
2014-03-01 through 2014-03-12 (placebo: Mar 1-7; event: Mar 8-12).

Zero synthetic data is generated or used anywhere in this pipeline.
No social-media posts about MH370 until the owner's go-ahead.
"""

from __future__ import annotations

import concurrent.futures
import datetime as dt
import hashlib
import json
import math
import re
from pathlib import Path
from typing import Any

import netCDF4 as nc
import numpy as np
import requests

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SARAL_DIR = DATA_DIR / "saral"
JASON2_DIR = DATA_DIR / "jason2"
MANIFEST_PATH = DATA_DIR / "manifest.json"

# Corridor bounds (degrees)
LAT_MIN = -40.0
LAT_MAX = -28.0
LON_MIN = 85.0
LON_MAX = 102.0

# Time window (UTC)
WINDOW_START = dt.datetime(2014, 3, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
EVENT_START = dt.datetime(2014, 3, 8, 0, 19, 0, tzinfo=dt.timezone.utc)  # 7th Arc BTO time
WINDOW_END = dt.datetime(2014, 3, 12, 23, 59, 59, tzinfo=dt.timezone.utc)

# Inmarsat-3F1 7th Arc parameters (consistent with Wave 1/2 swarm)
SUBSAT_LAT_DEG = -1.64
SUBSAT_LON_DEG = 64.51
ARC_ANGLE_DEG = 42.68
EARTH_RADIUS_KM = 6371.0088

# Key target zones along the 7th Arc
# Fork A: 34.5S-35.6S (~93.0E), Diamantina: 37.2S-37.8S (~89.3E)
FORK_A_CENTER = (-35.05, 93.05)
DIAMANTINA_CENTER = (-37.50, 89.35)

SARAL_BASE_URL = "https://www.star.nesdis.noaa.gov/pub/sod/lsa/rads/data/sa/a/c011/"
JASON2_BASE_URL = "https://www.ncei.noaa.gov/data/oceans/jason2/gdr_d/gdr/"


def haversine_km(lat1: np.ndarray | float, lon1: np.ndarray | float, lat2: float, lon2: float) -> np.ndarray:
    """Great-circle distance in km from (lat1, lon1) to (lat2, lon2)."""
    phi1 = np.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = phi1 - phi2
    dlam = np.radians(np.asarray(lon1) - lon2)
    a = np.sin(dphi / 2.0) ** 2 + math.cos(phi2) * np.cos(phi1) * np.sin(dlam / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def dist_to_7th_arc_km(lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
    """Signed great-circle distance (km) from the Inmarsat-3F1 7th Arc."""
    ang_km = haversine_km(lats, lons, SUBSAT_LAT_DEG, SUBSAT_LON_DEG)
    arc_km = math.radians(ARC_ANGLE_DEG) * EARTH_RADIUS_KM
    return ang_km - arc_km


def circular_lon_dist(lon1: float, lon2: float) -> float:
    d = (lon1 - lon2 + 180.0) % 360.0 - 180.0
    return abs(d)


def predict_saral_candidates() -> list[tuple[int, str]]:
    """Predict all SARAL/AltiKa cycle 011 passes (2014-03-01..2014-03-12)
    whose ground track passes within +-20 deg of [85E, 102E] at 34S."""
    # p0050 starts 2014-02-28 22:43 UTC; p0400 is ~2014-03-13 04:00 UTC
    step_2p = 12600.0 / 501.0  # 25.1497006 deg westward per 2 passes
    cands: list[tuple[int, str]] = []
    for p in range(48, 405):
        if p % 2 == 0:
            lon_est = (275.81 - ((p - 50) / 2.0) * step_2p) % 360.0
        else:
            lon_est = (99.57 - ((p - 51) / 2.0) * step_2p) % 360.0
        # Corridor center is 93.5E, half-width 8.5 deg; use 25 deg margin
        if circular_lon_dist(lon_est, 93.5) <= 25.0:
            fname = f"sap{p:04d}c011.nc"
            cands.append((p, SARAL_BASE_URL + fname))
    return cands


def list_jason2_candidates() -> list[tuple[int, int, str]]:
    """List Jason-2 GDR-D cycle 208 & 209 passes (2014-03-01..2014-03-12)
    whose ground track passes within +-25 deg of 93.5E at 34S."""
    step_2p = 3600.0 / 127.0  # 28.3464567 deg westward per 2 passes
    valid_passes: set[int] = set()
    for p in range(1, 255):
        if p % 2 == 0:
            lon_est = (121.45 - ((p - 64) / 2.0) * step_2p) % 360.0
        else:
            lon_est = (258.41 - ((p - 65) / 2.0) * step_2p) % 360.0
        if circular_lon_dist(lon_est, 93.5) <= 25.0:
            valid_passes.add(p)

    cands: list[tuple[int, int, str]] = []
    for cyc in (208, 209):
        url_dir = f"{JASON2_BASE_URL}cycle{cyc:03d}/"
        r = requests.get(url_dir, timeout=30)
        r.raise_for_status()
        files = re.findall(r'href="(JA2_GPN_2Pd[^"]+\.nc)"', r.text)
        for f in files:
            m = re.search(r"2PdP(\d{3})_(\d{3})_(\d{8})_(\d{6})_(\d{8})_(\d{6})\.nc$", f)
            if not m:
                continue
            pnum = int(m.group(2))
            if pnum not in valid_passes:
                continue
            t0 = dt.datetime.strptime(m.group(3) + m.group(4), "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)
            t1 = dt.datetime.strptime(m.group(5) + m.group(6), "%Y%m%d%H%M%S").replace(tzinfo=dt.timezone.utc)
            if t1 < WINDOW_START or t0 > WINDOW_END:
                continue
            cands.append((cyc, pnum, url_dir + f))
    return cands


def _download_and_check(
    mission: str,
    cycle: int,
    pass_num: int,
    url: str,
    dest_dir: Path,
) -> dict[str, Any] | None:
    fname = url.rsplit("/", 1)[-1]
    fpath = dest_dir / fname

    http_status = 200
    if not fpath.exists() or fpath.stat().st_size == 0:
        r = requests.get(url, timeout=60)
        http_status = r.status_code
        if http_status != 200:
            return None
        fpath.write_bytes(r.content)

    raw_bytes = fpath.read_bytes()
    size_bytes = len(raw_bytes)
    sha256 = hashlib.sha256(raw_bytes).hexdigest()

    # Inspect NetCDF geometry and time
    with nc.Dataset(fpath, "r") as ds:
        lats = np.asarray(ds.variables["lat"][:], dtype=np.float64)
        lons = np.asarray(ds.variables["lon"][:], dtype=np.float64) % 360.0
        t_var = ds.variables["time"]
        t_raw = np.asarray(t_var[:], dtype=np.float64)
        t_units = t_var.units
        valid = np.isfinite(lats) & np.isfinite(lons) & np.isfinite(t_raw)
        if not np.any(valid):
            fpath.unlink(missing_ok=True)
            return None

        in_box = (
            valid
            & (lats >= LAT_MIN)
            & (lats <= LAT_MAX)
            & (lons >= LON_MIN)
            & (lons <= LON_MAX)
        )
        if not np.any(in_box):
            fpath.unlink(missing_ok=True)
            return None

        # Convert in-box times to UTC datetime
        t_box = t_raw[in_box]
        dt_start = nc.num2date(float(t_box[0]), t_units)
        dt_end = nc.num2date(float(t_box[-1]), t_units)
        t_start_utc = dt.datetime(
            dt_start.year, dt_start.month, dt_start.day,
            dt_start.hour, dt_start.minute, dt_start.second,
            tzinfo=dt.timezone.utc,
        )
        t_end_utc = dt.datetime(
            dt_end.year, dt_end.month, dt_end.day,
            dt_end.hour, dt_end.minute, dt_end.second,
            tzinfo=dt.timezone.utc,
        )
        if t_end_utc < WINDOW_START or t_start_utc > WINDOW_END:
            fpath.unlink(missing_ok=True)
            return None

        box_lats = lats[in_box]
        box_lons = lons[in_box]
        arc_dists = np.abs(dist_to_7th_arc_km(box_lats, box_lons))
        min_arc_idx = int(np.argmin(arc_dists))
        min_arc_km = float(arc_dists[min_arc_idx])
        min_arc_lat = float(box_lats[min_arc_idx])
        min_arc_lon = float(box_lons[min_arc_idx])
        t_min_arc_dt = nc.num2date(float(t_box[min_arc_idx]), t_units)
        t_min_arc_utc = dt.datetime(
            t_min_arc_dt.year, t_min_arc_dt.month, t_min_arc_dt.day,
            t_min_arc_dt.hour, t_min_arc_dt.minute, t_min_arc_dt.second,
            tzinfo=dt.timezone.utc,
        )

        fork_a_km = float(np.min(haversine_km(box_lats, box_lons, FORK_A_CENTER[0], FORK_A_CENTER[1])))
        diamantina_km = float(np.min(haversine_km(box_lats, box_lons, DIAMANTINA_CENTER[0], DIAMANTINA_CENTER[1])))

        # Classify event vs placebo using exact 00:19 UTC Mar 8 boundary
        window = "event" if t_min_arc_utc >= EVENT_START else "placebo"
        hours_since_arc7 = (t_min_arc_utc - EVENT_START).total_seconds() / 3600.0
        direction = "ascending" if float(box_lats[-1] - box_lats[0]) > 0 else "descending"

    return {
        "mission": mission,
        "cycle": cycle,
        "pass": pass_num,
        "direction": direction,
        "filename": fname,
        "local_path": str(fpath),
        "url": url,
        "http_status": http_status,
        "size_bytes": size_bytes,
        "sha256": sha256,
        "window": window,
        "t_box_start_utc": t_start_utc.isoformat(),
        "t_box_end_utc": t_end_utc.isoformat(),
        "t_closest_arc_utc": t_min_arc_utc.isoformat(),
        "hours_since_arc7": round(hours_since_arc7, 3),
        "n_points_in_box": int(np.sum(in_box)),
        "min_dist_7th_arc_km": round(min_arc_km, 2),
        "closest_arc_lat": round(min_arc_lat, 4),
        "closest_arc_lon": round(min_arc_lon, 4),
        "min_dist_fork_a_km": round(fork_a_km, 2),
        "min_dist_diamantina_km": round(diamantina_km, 2),
    }


def main() -> None:
    SARAL_DIR.mkdir(parents=True, exist_ok=True)
    JASON2_DIR.mkdir(parents=True, exist_ok=True)

    saral_cands = predict_saral_candidates()
    j2_cands = list_jason2_candidates()
    print(f"Candidate passes to verify: SARAL/AltiKa={len(saral_cands)}, Jason-2={len(j2_cands)}")

    records: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = []
        for p, url in saral_cands:
            futs.append(ex.submit(_download_and_check, "SARAL/AltiKa", 11, p, url, SARAL_DIR))
        for cyc, p, url in j2_cands:
            futs.append(ex.submit(_download_and_check, "Jason-2", cyc, p, url, JASON2_DIR))
        for fut in concurrent.futures.as_completed(futs):
            rec = fut.result()
            if rec is not None:
                records.append(rec)

    records.sort(key=lambda r: (r["mission"], r["t_box_start_utc"]))
    MANIFEST_PATH.write_text(json.dumps(records, indent=2))

    for m in ("SARAL/AltiKa", "Jason-2"):
        sub = [r for r in records if r["mission"] == m]
        ev = [r for r in sub if r["window"] == "event"]
        pl = [r for r in sub if r["window"] == "placebo"]
        within150_ev = [r for r in ev if r["min_dist_7th_arc_km"] <= 150.0]
        within150_pl = [r for r in pl if r["min_dist_7th_arc_km"] <= 150.0]
        total_mb = sum(r["size_bytes"] for r in sub) / 1e6
        print(
            f"{m:14s}: total={len(sub):2d} ({total_mb:.1f} MB) | "
            f"event={len(ev):2d} (<=150km: {len(within150_ev):2d}) | "
            f"placebo={len(pl):2d} (<=150km: {len(within150_pl):2d})"
        )
    print(f"Saved manifest to {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
