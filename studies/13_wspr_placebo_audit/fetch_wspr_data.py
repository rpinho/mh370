"""Fetch real public WSPRnet archive data from db1.wspr.live ClickHouse API.

Downloads 8 nights (7 placebo nights: 2014-03-01..07, plus MH370 night: 2014-03-08),
each spanning 16:00 UTC (previous day) to 02:00 UTC (target date), so that the
18:00-00:30 UTC analysis window has a full +/- 1.5h to +/- 2h buffer for the
per-link +/- 1 hour SNR baseline calculation.

Zero synthetic data. All files stored locally under data/.
"""

from __future__ import annotations

import gzip
import json
import math
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np

DATA_DIR = Path(__file__).resolve().parent / "data"
WSPR_LIVE_URL = "https://db1.wspr.live/"

# Search box: Indian Ocean / SE Asia / Australia
BOX_LAT_MIN = -45.0
BOX_LAT_MAX = 15.0
BOX_LON_MIN = 75.0
BOX_LON_MAX = 130.0

# 7 placebo nights (ending 2014-03-01 .. 2014-03-07) + MH370 night (ending 2014-03-08)
NIGHT_LABELS = [
    "2014-03-01",  # Placebo 1 (Sat)
    "2014-03-02",  # Placebo 2 (Sun)
    "2014-03-03",  # Placebo 3 (Mon)
    "2014-03-04",  # Placebo 4 (Tue)
    "2014-03-05",  # Placebo 5 (Wed)
    "2014-03-06",  # Placebo 6 (Thu)
    "2014-03-07",  # Placebo 7 (Fri)
    "2014-03-08",  # MH370 Target Night (Sat)
]


def night_utc_bounds(night_label: str) -> Tuple[str, str]:
    """Return (start_utc_str, end_utc_str) for 16:00 prev day to 02:00 target day."""
    end_dt = datetime.strptime(night_label, "%Y-%m-%d").replace(
        hour=2, minute=0, second=0, tzinfo=timezone.utc
    )
    start_dt = end_dt - timedelta(hours=10)
    return start_dt.strftime("%Y-%m-%d %H:%M:%S"), end_dt.strftime("%Y-%m-%d %H:%M:%S")


def fetch_night_tsv_gz(night_label: str, force: bool = False) -> Path:
    """Download raw TSV from db1.wspr.live and save as gzipped file."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    out_path = DATA_DIR / f"raw_{night_label}.tsv.gz"
    if out_path.exists() and not force and out_path.stat().st_size > 1000:
        return out_path

    start_s, end_s = night_utc_bounds(night_label)
    query = (
        "SELECT toUnixTimestamp(time), band, tx_sign, tx_lat, tx_lon, "
        "rx_sign, rx_lat, rx_lon, snr, drift, distance "
        "FROM wspr.rx "
        f"WHERE time >= '{start_s}' AND time <= '{end_s}' "
        "ORDER BY time "
        "FORMAT TabSeparated"
    )
    url = WSPR_LIVE_URL + "?query=" + urllib.parse.quote(query, safe="")
    req = urllib.request.Request(
        url,
        headers={
            "Accept-Encoding": "gzip",
            "User-Agent": "mh370-wspr-placebo-audit/1.0",
        },
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw_bytes = resp.read()
        encoding = resp.headers.get("Content-Encoding", "")
        if "gzip" in encoding.lower():
            # Already gzipped on the wire; verify and write directly
            data_plain = gzip.decompress(raw_bytes)
        else:
            data_plain = raw_bytes

    with gzip.open(out_path, "wb", compresslevel=6) as f:
        f.write(data_plain)
    elapsed = time.time() - t0
    n_lines = data_plain.count(b"\n")
    print(
        f"[fetch] {night_label} ({start_s} .. {end_s}): "
        f"{n_lines:,} global spots ({len(data_plain)/1e6:.2f} MB raw, "
        f"{out_path.stat().st_size/1e6:.2f} MB gz) in {elapsed:.1f}s",
        flush=True,
    )
    return out_path


def latlon_to_unit_xyz(lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    """Convert lat/lon in degrees to (N, 3) unit vectors on the sphere."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    clat = np.cos(lat)
    return np.stack([clat * np.cos(lon), clat * np.sin(lon), np.sin(lat)], axis=-1)


def great_circle_intersects_box(
    tx_lat: np.ndarray,
    tx_lon: np.ndarray,
    rx_lat: np.ndarray,
    rx_lon: np.ndarray,
    lat_min: float = BOX_LAT_MIN,
    lat_max: float = BOX_LAT_MAX,
    lon_min: float = BOX_LON_MIN,
    lon_max: float = BOX_LON_MAX,
    step_km: float = 75.0,
) -> np.ndarray:
    """Exact spherical SLERP check for whether each (tx->rx) great-circle arc intersects box."""
    n = len(tx_lat)
    if n == 0:
        return np.zeros(0, dtype=bool)

    u1 = latlon_to_unit_xyz(tx_lat, tx_lon)
    u2 = latlon_to_unit_xyz(rx_lat, rx_lon)

    dot = np.clip(np.sum(u1 * u2, axis=-1), -1.0, 1.0)
    omega = np.arccos(dot)  # radians
    dist_km = omega * 6371.0088

    # First check endpoints directly
    hit = (
        (tx_lat >= lat_min)
        & (tx_lat <= lat_max)
        & (tx_lon >= lon_min)
        & (tx_lon <= lon_max)
    ) | (
        (rx_lat >= lat_min)
        & (rx_lat <= lat_max)
        & (rx_lon >= lon_min)
        & (rx_lon <= lon_max)
    )

    # For remaining pairs with omega > 1e-6, sample along the great circle via SLERP
    todo = np.where((~hit) & (omega > 1e-6))[0]
    if len(todo) == 0:
        return hit

    # Max samples needed across all todo paths (~20000 km / 75 km ~ 267)
    max_steps = int(np.ceil(np.max(dist_km[todo]) / step_km))
    max_steps = max(2, min(max_steps, 400))

    # Process in chunks to keep memory tiny
    chunk_size = 2048
    t_grid = np.linspace(0.0, 1.0, max_steps + 1)[1:-1]  # interior points (M,)
    for start in range(0, len(todo), chunk_size):
        idx = todo[start : start + chunk_size]
        om = omega[idx, None]  # (C, 1)
        sin_om = np.sin(om)
        # Guard near-antipodal (sin_om ~ 0)
        valid = sin_om[:, 0] > 1e-6
        if not np.any(valid):
            continue
        idx = idx[valid]
        om = om[valid]
        sin_om = sin_om[valid]

        a = np.sin((1.0 - t_grid[None, :]) * om) / sin_om  # (C, M)
        b = np.sin(t_grid[None, :] * om) / sin_om  # (C, M)

        p = a[:, :, None] * u1[idx, None, :] + b[:, :, None] * u2[idx, None, :]
        lat_p = np.rad2deg(np.arcsin(np.clip(p[:, :, 2], -1.0, 1.0)))
        lon_p = np.rad2deg(np.arctan2(p[:, :, 1], p[:, :, 0]))

        in_box = (
            (lat_p >= lat_min)
            & (lat_p <= lat_max)
            & (lon_p >= lon_min)
            & (lon_p <= lon_max)
        )
        hit[idx] = np.any(in_box, axis=1)

    return hit


def parse_and_filter_night(night_label: str) -> Dict[str, int]:
    """Parse raw TSV.gz, filter to SIO/SE-Asia/AU great-circle box, save compact .npz."""
    raw_path = DATA_DIR / f"raw_{night_label}.tsv.gz"
    npz_path = DATA_DIR / f"box_{night_label}.npz"

    times: List[int] = []
    bands: List[int] = []
    tx_signs: List[str] = []
    tx_lats: List[float] = []
    tx_lons: List[float] = []
    rx_signs: List[str] = []
    rx_lats: List[float] = []
    rx_lons: List[float] = []
    snrs: List[int] = []
    drifts: List[int] = []
    dists: List[int] = []

    with gzip.open(raw_path, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 11:
                continue
            times.append(int(parts[0]))
            bands.append(int(parts[1]))
            tx_signs.append(parts[2])
            tx_lats.append(float(parts[3]))
            tx_lons.append(float(parts[4]))
            rx_signs.append(parts[5])
            rx_lats.append(float(parts[6]))
            rx_lons.append(float(parts[7]))
            snrs.append(int(parts[8]))
            drifts.append(int(parts[9]))
            dists.append(int(parts[10]))

    n_global = len(times)
    t_arr = np.array(times, dtype=np.int64)
    b_arr = np.array(bands, dtype=np.int16)
    tx_lat_arr = np.array(tx_lats, dtype=np.float32)
    tx_lon_arr = np.array(tx_lons, dtype=np.float32)
    rx_lat_arr = np.array(rx_lats, dtype=np.float32)
    rx_lon_arr = np.array(rx_lons, dtype=np.float32)
    snr_arr = np.array(snrs, dtype=np.int16)
    drift_arr = np.array(drifts, dtype=np.int16)
    dist_arr = np.array(dists, dtype=np.int32)

    # Deduplicate station coordinate pairs for fast exact SLERP intersection
    coords = np.stack([tx_lat_arr, tx_lon_arr, rx_lat_arr, rx_lon_arr], axis=1)
    uniq_coords, inv_idx = np.unique(coords, axis=0, return_inverse=True)
    uniq_hit = great_circle_intersects_box(
        uniq_coords[:, 0].astype(np.float64),
        uniq_coords[:, 1].astype(np.float64),
        uniq_coords[:, 2].astype(np.float64),
        uniq_coords[:, 3].astype(np.float64),
    )
    mask = uniq_hit[inv_idx]
    idx = np.where(mask)[0]

    tx_sign_box = np.array([tx_signs[i] for i in idx], dtype="U16")
    rx_sign_box = np.array([rx_signs[i] for i in idx], dtype="U16")

    np.savez_compressed(
        npz_path,
        time=t_arr[idx],
        band=b_arr[idx],
        tx_sign=tx_sign_box,
        tx_lat=tx_lat_arr[idx],
        tx_lon=tx_lon_arr[idx],
        rx_sign=rx_sign_box,
        rx_lat=rx_lat_arr[idx],
        rx_lon=rx_lon_arr[idx],
        snr=snr_arr[idx],
        drift=drift_arr[idx],
        distance=dist_arr[idx],
        n_global=np.int64(n_global),
    )

    n_box = int(len(idx))
    n_uniq_box = int(np.sum(uniq_hit))
    print(
        f"[filter] {night_label}: {n_box:,} / {n_global:,} spots intersect SIO box "
        f"({100.0 * n_box / max(1, n_global):.2f}%, {n_uniq_box:,} unique tx-rx paths)",
        flush=True,
    )
    return {
        "night": night_label,
        "n_global": n_global,
        "n_box": n_box,
        "n_unique_paths_box": n_uniq_box,
    }


def main() -> None:
    manifest: List[Dict[str, int]] = []
    for night in NIGHT_LABELS:
        fetch_night_tsv_gz(night)
        info = parse_and_filter_night(night)
        manifest.append(info)
    manifest_path = DATA_DIR / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    total_global = sum(m["n_global"] for m in manifest)
    total_box = sum(m["n_box"] for m in manifest)
    print(
        f"\n[done] 8 nights downloaded & filtered: {total_global:,} total global spots, "
        f"{total_box:,} SIO-box intersecting spots. Saved manifest -> {manifest_path}"
    )


if __name__ == "__main__":
    main()
