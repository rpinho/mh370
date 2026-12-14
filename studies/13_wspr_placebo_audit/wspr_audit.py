"""Blind Placebo-Controlled Audit of Public WSPRnet Archive (wspr.live) for MH370.

Evaluates whether 2014-03-07/08 (18:25-00:19 UTC) exhibits any statistically
significant excess of WSPR SNR or frequency-drift anomalies along 4 candidate
MH370 Southern Indian Ocean tracks compared to:
  1. 7 placebo control nights (2014-03-01 through 2014-03-07, same UTC hours), and
  2. 100 matched spatially shifted (50) and circularly time-shifted (50) null tracks
     evaluated on 2014-03-08 itself.

All data are real public WSPRnet spots from https://db1.wspr.live/.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy import stats

from fetch_wspr_data import (
    BOX_LAT_MAX,
    BOX_LAT_MIN,
    BOX_LON_MAX,
    BOX_LON_MIN,
    DATA_DIR,
    NIGHT_LABELS,
    latlon_to_unit_xyz,
)

R_EARTH_KM = 6371.0088
TARGET_NIGHT = "2014-03-08"
PLACEBO_NIGHTS = [n for n in NIGHT_LABELS if n != TARGET_NIGHT]

# HF bands (MHz): 7 (40m), 10 (30m), 14 (20m), 18 (17m), 21 (15m), 24 (12m), 28 (10m)
HF_BANDS = {7, 10, 14, 18, 21, 24, 28}


def rel_sec_from_hm(hour: int, minute: int) -> int:
    """Seconds relative to 16:00 UTC on the night's starting day.

    16:00 -> 0, 18:25 -> 8700, 00:00 -> 28800, 00:19 -> 29940, 02:00 -> 36000.
    """
    if hour >= 16:
        return (hour - 16) * 3600 + minute * 60
    return (hour + 8) * 3600 + minute * 60


# Analysis windows in relative seconds from 16:00 UTC
FLIGHT_START_REL = rel_sec_from_hm(18, 25)  # 8700 s (18:25 UTC)
FLIGHT_END_REL = rel_sec_from_hm(0, 19)     # 29940 s (00:19 UTC)
BOX_WIN_START_REL = rel_sec_from_hm(18, 0)  # 7200 s (18:00 UTC)
BOX_WIN_END_REL = rel_sec_from_hm(0, 30)    # 30600 s (00:30 UTC)


@dataclass(frozen=True)
class TrackSpec:
    track_id: str
    name: str
    description: str
    # Waypoints: (rel_sec_from_1600_utc, lat_deg, lon_deg)
    waypoints: Tuple[Tuple[int, float, float], ...]


CANDIDATE_TRACKS: List[TrackSpec] = [
    TrackSpec(
        track_id="track_A_fork_a_34_5S",
        name="Track A: Fork A (34.5S / 35.6S)",
        description=(
            "Late-FMT / Fork A trajectory consistent with barnacle SST + debris drift "
            "MAP (34.5S, 93.7E at 00:19 UTC)."
        ),
        waypoints=(
            (rel_sec_from_hm(18, 25), 6.55, 96.35),
            (rel_sec_from_hm(18, 55), 4.80, 94.30),
            (rel_sec_from_hm(19, 41), -1.50, 93.80),
            (rel_sec_from_hm(20, 41), -9.20, 93.60),
            (rel_sec_from_hm(21, 41), -16.80, 93.50),
            (rel_sec_from_hm(22, 41), -24.20, 93.50),
            (rel_sec_from_hm(23, 14), -28.10, 93.60),
            (rel_sec_from_hm(0, 19), -34.50, 93.70),
        ),
    ),
    TrackSpec(
        track_id="track_B_zero_loiter_37_36S",
        name="Track B: Zero-Loiter Straight Cruise (37.36S)",
        description=(
            "Zero-loiter constant-true-track autopilot cruise consistent with real NCEP "
            "winds + B777 fuel envelope (37.36S, 89.30E at 00:19 UTC)."
        ),
        waypoints=(
            (rel_sec_from_hm(18, 25), 6.55, 96.35),
            (rel_sec_from_hm(18, 40), 5.20, 95.30),
            (rel_sec_from_hm(19, 41), -2.60, 94.10),
            (rel_sec_from_hm(20, 41), -10.40, 93.10),
            (rel_sec_from_hm(21, 41), -18.10, 92.10),
            (rel_sec_from_hm(22, 41), -25.60, 91.10),
            (rel_sec_from_hm(23, 14), -29.70, 90.50),
            (rel_sec_from_hm(0, 19), -37.36, 89.30),
        ),
    ),
    TrackSpec(
        track_id="track_C_godfrey_33_177S",
        name="Track C: Godfrey Claimed WSPR Track (29.1S-30.0S / 33.177S)",
        description=(
            "Richard Godfrey's published WSPR MH370 trajectory with Sumatra holding "
            "pattern (19:12-19:34 UTC), crossing 29.1S-30.0S near 23:45 UTC and ending "
            "at 33.177S, 95.300E at 00:19 UTC."
        ),
        waypoints=(
            (rel_sec_from_hm(18, 25), 5.90, 96.30),
            (rel_sec_from_hm(18, 40), 4.50, 96.00),
            (rel_sec_from_hm(19, 12), 1.60, 96.60),
            (rel_sec_from_hm(19, 34), 1.60, 96.60),
            (rel_sec_from_hm(20, 41), -6.20, 96.80),
            (rel_sec_from_hm(21, 41), -13.90, 96.90),
            (rel_sec_from_hm(22, 41), -21.60, 96.50),
            (rel_sec_from_hm(23, 14), -25.80, 96.20),
            (rel_sec_from_hm(23, 45), -29.50, 95.80),
            (rel_sec_from_hm(0, 19), -33.177, 95.300),
        ),
    ),
    TrackSpec(
        track_id="track_D_broken_ridge_32_0S",
        name="Track D: Broken Ridge (32.0S)",
        description=(
            "Delayed-FMT trajectory ending on Broken Ridge (32.00S, 96.20E at 00:19 UTC)."
        ),
        waypoints=(
            (rel_sec_from_hm(18, 25), 6.55, 96.35),
            (rel_sec_from_hm(19, 0), 5.00, 95.80),
            (rel_sec_from_hm(19, 41), -0.20, 96.10),
            (rel_sec_from_hm(20, 41), -7.80, 96.20),
            (rel_sec_from_hm(21, 41), -15.40, 96.20),
            (rel_sec_from_hm(22, 41), -22.80, 96.20),
            (rel_sec_from_hm(23, 14), -26.80, 96.20),
            (rel_sec_from_hm(0, 19), -32.00, 96.20),
        ),
    ),
]


def slerp_point(lat1: float, lon1: float, lat2: float, lon2: float, frac: float) -> Tuple[float, float]:
    """Spherical linear interpolation between two lat/lon points."""
    u1 = latlon_to_unit_xyz(np.array([lat1]), np.array([lon1]))[0]
    u2 = latlon_to_unit_xyz(np.array([lat2]), np.array([lon2]))[0]
    dot = float(np.clip(np.dot(u1, u2), -1.0, 1.0))
    omega = math.acos(dot)
    if omega < 1e-9:
        return lat1, lon1
    sin_om = math.sin(omega)
    p = (math.sin((1.0 - frac) * omega) * u1 + math.sin(frac * omega) * u2) / sin_om
    lat = math.degrees(math.asin(max(-1.0, min(1.0, float(p[2])))))
    lon = math.degrees(math.atan2(float(p[1]), float(p[0])))
    return lat, lon


def interpolate_track(track: TrackSpec, rel_times: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Interpolate a TrackSpec at an array of relative seconds (from 16:00 UTC)."""
    wps = track.waypoints
    wp_t = np.array([w[0] for w in wps], dtype=np.float64)
    lats = np.empty(len(rel_times), dtype=np.float64)
    lons = np.empty(len(rel_times), dtype=np.float64)

    for i, t in enumerate(rel_times):
        if t <= wp_t[0]:
            lats[i], lons[i] = wps[0][1], wps[0][2]
        elif t >= wp_t[-1]:
            lats[i], lons[i] = wps[-1][1], wps[-1][2]
        else:
            j = int(np.searchsorted(wp_t, t, side="right")) - 1
            t0, lat0, lon0 = wps[j]
            t1, lat1, lon1 = wps[j + 1]
            frac = (float(t) - t0) / max(1e-9, float(t1 - t0))
            lats[i], lons[i] = slerp_point(lat0, lon0, lat1, lon1, frac)
    return lats, lons


def point_to_great_circle_arc_km(
    p_xyz: np.ndarray,
    u1_xyz: np.ndarray,
    u2_xyz: np.ndarray,
) -> np.ndarray:
    """Exact spherical distance (km) from point(s) p_xyz to great-circle arc(s) u1->u2.

    Supports broadcasting: p_xyz (N, 3), u1_xyz (N, 3), u2_xyz (N, 3).
    """
    n_vec = np.cross(u1_xyz, u2_xyz)
    n_norm = np.linalg.norm(n_vec, axis=-1, keepdims=True)
    degen = n_norm[:, 0] < 1e-12

    safe_norm = np.where(n_norm < 1e-12, 1.0, n_norm)
    n_hat = n_vec / safe_norm

    # Signed dot with plane normal
    p_dot_n = np.sum(p_xyz * n_hat, axis=-1, keepdims=True)
    q_raw = p_xyz - p_dot_n * n_hat
    q_norm = np.linalg.norm(q_raw, axis=-1, keepdims=True)
    q_degen = q_norm[:, 0] < 1e-12
    q_hat = q_raw / np.where(q_norm < 1e-12, 1.0, q_norm)

    # Check if projected point q_hat lies on the shorter arc u1 -> u2
    c1 = np.sum(np.cross(u1_xyz, q_hat) * n_hat, axis=-1)
    c2 = np.sum(np.cross(q_hat, u2_xyz) * n_hat, axis=-1)
    on_arc = (~degen) & (~q_degen) & (c1 >= -1e-10) & (c2 >= -1e-10)

    # Cross-track angular distance
    d_ct = np.arcsin(np.clip(np.abs(p_dot_n[:, 0]), 0.0, 1.0))

    # Endpoint angular distances
    d1 = np.arccos(np.clip(np.sum(p_xyz * u1_xyz, axis=-1), -1.0, 1.0))
    d2 = np.arccos(np.clip(np.sum(p_xyz * u2_xyz, axis=-1), -1.0, 1.0))
    d_end = np.minimum(d1, d2)

    ang = np.where(on_arc, d_ct, d_end)
    return ang * R_EARTH_KM


def compute_link_anomalies(
    rel_time: np.ndarray,
    band: np.ndarray,
    tx_sign: np.ndarray,
    rx_sign: np.ndarray,
    snr: np.ndarray,
    drift: np.ndarray,
    window_sec: int = 3600,
    min_bg: int = 2,
) -> Dict[str, np.ndarray]:
    """Compute per-link (tx_sign, rx_sign, band) leave-one-out +/-1h SNR anomalies and drift flags."""
    n = len(rel_time)
    delta_snr = np.full(n, np.nan, dtype=np.float64)
    delta_snr_med = np.full(n, np.nan, dtype=np.float64)
    n_bg_arr = np.zeros(n, dtype=np.int32)

    # Group indices by (tx_sign, rx_sign, band)
    groups: Dict[Tuple[str, str, int], List[int]] = {}
    for i in range(n):
        key = (str(tx_sign[i]), str(rx_sign[i]), int(band[i]))
        groups.setdefault(key, []).append(i)

    for idxs in groups.values():
        m = len(idxs)
        if m <= min_bg:
            continue
        idx_arr = np.array(idxs, dtype=np.int64)
        t_g = rel_time[idx_arr]
        s_g = snr[idx_arr].astype(np.float64)

        # Ensure sorted by time within link
        order = np.argsort(t_g)
        t_s = t_g[order]
        s_s = s_g[order]
        i_s = idx_arr[order]

        left = np.searchsorted(t_s, t_s - window_sec, side="left")
        right = np.searchsorted(t_s, t_s + window_sec, side="right")

        for k in range(m):
            lo = int(left[k])
            hi = int(right[k])
            cnt = hi - lo - 1  # exclude self
            if cnt >= min_bg:
                n_bg_arr[i_s[k]] = cnt
                # Leave-one-out mean
                total = float(np.sum(s_s[lo:hi]) - s_s[k])
                mean_bg = total / cnt
                delta_snr[i_s[k]] = s_s[k] - mean_bg
                # Leave-one-out median
                if k == lo:
                    bg_vals = s_s[lo + 1 : hi]
                elif k == hi - 1:
                    bg_vals = s_s[lo : hi - 1]
                else:
                    bg_vals = np.concatenate([s_s[lo:k], s_s[k + 1 : hi]])
                delta_snr_med[i_s[k]] = s_s[k] - float(np.median(bg_vals))

    has_bg = n_bg_arr >= min_bg
    abs_dsnr = np.abs(delta_snr)
    abs_drift = np.abs(drift)

    return {
        "delta_snr": delta_snr,
        "delta_snr_med": delta_snr_med,
        "n_bg": n_bg_arr,
        "has_bg": has_bg,
        "snr_3db": has_bg & (abs_dsnr >= 3.0),
        "snr_6db": has_bg & (abs_dsnr >= 6.0),
        "drift_1hz": abs_drift >= 1,
        "drift_2hz": abs_drift >= 2,
        "godfrey_dual": has_bg & (abs_dsnr >= 3.0) & (abs_drift >= 1),
        "godfrey_strong": has_bg & ((abs_dsnr >= 6.0) | (abs_drift >= 2)),
        "godfrey_either": has_bg & ((abs_dsnr >= 3.0) | (abs_drift >= 1)),
    }


def load_night_data(night_label: str) -> Dict[str, np.ndarray]:
    """Load filtered SIO-box .npz and compute anomalies + unit vectors."""
    npz_path = DATA_DIR / f"box_{night_label}.npz"
    d = np.load(npz_path, allow_pickle=False)
    end_dt = datetime.strptime(night_label, "%Y-%m-%d").replace(
        hour=2, minute=0, second=0, tzinfo=timezone.utc
    )
    start_ts = int(end_dt.timestamp()) - 10 * 3600  # 16:00 UTC prev day

    rel_time = d["time"].astype(np.int64) - start_ts
    band = d["band"]
    tx_sign = d["tx_sign"]
    rx_sign = d["rx_sign"]
    tx_lat = d["tx_lat"].astype(np.float64)
    tx_lon = d["tx_lon"].astype(np.float64)
    rx_lat = d["rx_lat"].astype(np.float64)
    rx_lon = d["rx_lon"].astype(np.float64)
    snr = d["snr"]
    drift = d["drift"]
    distance = d["distance"]
    n_global = int(d["n_global"])

    anoms = compute_link_anomalies(rel_time, band, tx_sign, rx_sign, snr, drift)
    u1_xyz = latlon_to_unit_xyz(tx_lat, tx_lon)
    u2_xyz = latlon_to_unit_xyz(rx_lat, rx_lon)

    return {
        "night": night_label,
        "n_global": n_global,
        "n_box_10h": len(rel_time),
        "rel_time": rel_time,
        "band": band,
        "tx_sign": tx_sign,
        "rx_sign": rx_sign,
        "tx_lat": tx_lat,
        "tx_lon": tx_lon,
        "rx_lat": rx_lat,
        "rx_lon": rx_lon,
        "snr": snr,
        "drift": drift,
        "distance": distance,
        "u1_xyz": u1_xyz,
        "u2_xyz": u2_xyz,
        **anoms,
    }


def score_track_on_night(
    night_data: Dict[str, np.ndarray],
    track: TrackSpec,
    radius_km: float = 100.0,
    lat_shift: float = 0.0,
    lon_shift: float = 0.0,
    circular_time_shift_sec: int = 0,
    hf_only: bool = False,
) -> Dict[str, float]:
    """Score a track against all active WSPR spots in 18:25-00:19 UTC on a given night."""
    rel_t = night_data["rel_time"]
    in_flight = (rel_t >= FLIGHT_START_REL) & (rel_t <= FLIGHT_END_REL)
    if hf_only:
        in_hf = np.isin(night_data["band"], list(HF_BANDS))
        in_flight = in_flight & in_hf

    idx = np.where(in_flight)[0]
    if len(idx) == 0:
        return {
            "n_intersect": 0,
            "n_intersect_with_bg": 0,
            "snr_3db_n": 0,
            "snr_6db_n": 0,
            "drift_1hz_n": 0,
            "drift_2hz_n": 0,
            "godfrey_dual_n": 0,
            "godfrey_strong_n": 0,
            "snr_3db_rate": 0.0,
            "snr_6db_rate": 0.0,
            "drift_1hz_rate": 0.0,
            "drift_2hz_rate": 0.0,
            "godfrey_dual_rate": 0.0,
            "godfrey_strong_rate": 0.0,
            "mean_abs_dsnr": float("nan"),
            "mean_abs_drift": float("nan"),
        }

    t_spots = rel_t[idx]
    if circular_time_shift_sec != 0:
        span = FLIGHT_END_REL - FLIGHT_START_REL
        t_eval = FLIGHT_START_REL + ((t_spots - FLIGHT_START_REL + circular_time_shift_sec) % span)
    else:
        t_eval = t_spots

    # Deduplicate timestamps for fast interpolation (at most ~178 unique 2-min frames)
    uniq_t, inv_t = np.unique(t_eval, return_inverse=True)
    uniq_lat, uniq_lon = interpolate_track(track, uniq_t)
    if lat_shift != 0.0:
        uniq_lat = np.clip(uniq_lat + lat_shift, -85.0, 85.0)
    if lon_shift != 0.0:
        uniq_lon = uniq_lon + lon_shift

    uniq_xyz = latlon_to_unit_xyz(uniq_lat, uniq_lon)
    p_xyz = uniq_xyz[inv_t]

    dists_km = point_to_great_circle_arc_km(
        p_xyz,
        night_data["u1_xyz"][idx],
        night_data["u2_xyz"][idx],
    )
    hit_local = dists_km <= radius_km
    hit_idx = idx[hit_local]

    n_int = int(len(hit_idx))
    has_bg = night_data["has_bg"][hit_idx]
    n_bg = int(np.sum(has_bg))

    snr3 = int(np.sum(night_data["snr_3db"][hit_idx]))
    snr6 = int(np.sum(night_data["snr_6db"][hit_idx]))
    dr1 = int(np.sum(night_data["drift_1hz"][hit_idx]))
    dr2 = int(np.sum(night_data["drift_2hz"][hit_idx]))
    dual = int(np.sum(night_data["godfrey_dual"][hit_idx]))
    strong = int(np.sum(night_data["godfrey_strong"][hit_idx]))

    dsnr_vals = np.abs(night_data["delta_snr"][hit_idx][has_bg])
    drift_vals = np.abs(night_data["drift"][hit_idx]).astype(np.float64)

    return {
        "n_intersect": n_int,
        "n_intersect_with_bg": n_bg,
        "snr_3db_n": snr3,
        "snr_6db_n": snr6,
        "drift_1hz_n": dr1,
        "drift_2hz_n": dr2,
        "godfrey_dual_n": dual,
        "godfrey_strong_n": strong,
        "snr_3db_rate": snr3 / n_bg if n_bg > 0 else 0.0,
        "snr_6db_rate": snr6 / n_bg if n_bg > 0 else 0.0,
        "drift_1hz_rate": dr1 / n_int if n_int > 0 else 0.0,
        "drift_2hz_rate": dr2 / n_int if n_int > 0 else 0.0,
        "godfrey_dual_rate": dual / n_bg if n_bg > 0 else 0.0,
        "godfrey_strong_rate": strong / n_bg if n_bg > 0 else 0.0,
        "mean_abs_dsnr": float(np.mean(dsnr_vals)) if len(dsnr_vals) > 0 else float("nan"),
        "mean_abs_drift": float(np.mean(drift_vals)) if len(drift_vals) > 0 else float("nan"),
    }


def summarize_box_night(night_data: Dict[str, np.ndarray], hf_only: bool = False) -> Dict[str, float]:
    """Box-wide summary in 18:00-00:30 UTC (total spots, anomaly counts & rates)."""
    rel_t = night_data["rel_time"]
    mask = (rel_t >= BOX_WIN_START_REL) & (rel_t <= BOX_WIN_END_REL)
    if hf_only:
        mask = mask & np.isin(night_data["band"], list(HF_BANDS))

    n_tot = int(np.sum(mask))
    has_bg = night_data["has_bg"][mask]
    n_bg = int(np.sum(has_bg))

    snr3 = int(np.sum(night_data["snr_3db"][mask]))
    snr6 = int(np.sum(night_data["snr_6db"][mask]))
    dr1 = int(np.sum(night_data["drift_1hz"][mask]))
    dr2 = int(np.sum(night_data["drift_2hz"][mask]))
    dual = int(np.sum(night_data["godfrey_dual"][mask]))
    strong = int(np.sum(night_data["godfrey_strong"][mask]))

    return {
        "night": night_data["night"],
        "n_global_10h": night_data["n_global"],
        "n_box_10h": night_data["n_box_10h"],
        "n_box_1800_0030": n_tot,
        "n_box_with_bg": n_bg,
        "snr_3db_n": snr3,
        "snr_6db_n": snr6,
        "drift_1hz_n": dr1,
        "drift_2hz_n": dr2,
        "godfrey_dual_n": dual,
        "godfrey_strong_n": strong,
        "snr_3db_rate": snr3 / n_bg if n_bg > 0 else 0.0,
        "snr_6db_rate": snr6 / n_bg if n_bg > 0 else 0.0,
        "drift_1hz_rate": dr1 / n_tot if n_tot > 0 else 0.0,
        "drift_2hz_rate": dr2 / n_tot if n_tot > 0 else 0.0,
        "godfrey_dual_rate": dual / n_bg if n_bg > 0 else 0.0,
        "godfrey_strong_rate": strong / n_bg if n_bg > 0 else 0.0,
    }


def generate_null_shifts(n_spatial: int = 50, n_time: int = 50, seed: int = 20140308) -> List[Dict[str, float]]:
    """Deterministic 100 null shifts: 50 spatial shifts + 50 circular time shifts."""
    rng = np.random.default_rng(seed)
    nulls: List[Dict[str, float]] = []

    # 50 spatial shifts: dlat in [-6, 6], dlon in [-12, 12], radial >= 2.0 deg
    while len(nulls) < n_spatial:
        dlat = float(rng.uniform(-6.0, 6.0))
        dlon = float(rng.uniform(-12.0, 12.0))
        if math.hypot(dlat, dlon) >= 2.0:
            nulls.append({"kind": "spatial", "lat_shift": dlat, "lon_shift": dlon, "time_shift_sec": 0})

    # 50 circular time shifts in 2-min steps, excluding +/- 16 min around 0
    span_min = (FLIGHT_END_REL - FLIGHT_START_REL) // 60  # 354 min
    valid_shifts_min = [m for m in range(16, span_min - 16, 2)]
    chosen = rng.choice(valid_shifts_min, size=n_time, replace=False)
    for m in chosen:
        nulls.append({"kind": "time", "lat_shift": 0.0, "lon_shift": 0.0, "time_shift_sec": int(m) * 60})

    return nulls


def empirical_p_upper(target_val: float, null_vals: List[float]) -> float:
    """Standard exact one-sided empirical p-value: (1 + count(null >= target)) / (1 + N)."""
    n = len(null_vals)
    ge = sum(1 for v in null_vals if v >= target_val - 1e-12)
    return (1.0 + ge) / (1.0 + n)


def fisher_rate_p_upper(k_tgt: int, n_tgt: int, k_ctrl: int, n_ctrl: int) -> float:
    """One-sided Fisher exact test for whether target anomaly rate > pooled control rate."""
    if n_tgt <= 0 or n_ctrl <= 0:
        return 1.0
    table = [[k_tgt, max(0, n_tgt - k_tgt)], [k_ctrl, max(0, n_ctrl - k_ctrl)]]
    _, p = stats.fisher_exact(table, alternative="greater")
    return float(p)


def run_full_audit() -> Dict:
    """Execute the complete blind placebo-controlled WSPR audit and return results dict."""
    nights_data = {n: load_night_data(n) for n in NIGHT_LABELS}
    null_shifts = generate_null_shifts(n_spatial=50, n_time=50, seed=20140308)

    # 1. Box-wide summary across all 8 nights
    box_summary = [summarize_box_night(nights_data[n], hf_only=False) for n in NIGHT_LABELS]
    box_summary_hf = [summarize_box_night(nights_data[n], hf_only=True) for n in NIGHT_LABELS]

    tgt_box = next(b for b in box_summary if b["night"] == TARGET_NIGHT)
    ctrl_boxes = [b for b in box_summary if b["night"] != TARGET_NIGHT]

    box_tests = {}
    for metric, k_key, n_key in [
        ("snr_3db_rate", "snr_3db_n", "n_box_with_bg"),
        ("snr_6db_rate", "snr_6db_n", "n_box_with_bg"),
        ("drift_1hz_rate", "drift_1hz_n", "n_box_1800_0030"),
        ("drift_2hz_rate", "drift_2hz_n", "n_box_1800_0030"),
        ("godfrey_dual_rate", "godfrey_dual_n", "n_box_with_bg"),
        ("godfrey_strong_rate", "godfrey_strong_n", "n_box_with_bg"),
    ]:
        p_night = empirical_p_upper(tgt_box[metric], [b[metric] for b in ctrl_boxes])
        k_ctrl = sum(b[k_key] for b in ctrl_boxes)
        n_ctrl = sum(b[n_key] for b in ctrl_boxes)
        p_fisher = fisher_rate_p_upper(tgt_box[k_key], tgt_box[n_key], k_ctrl, n_ctrl)
        box_tests[metric] = {
            "target_rate": tgt_box[metric],
            "placebo_mean_rate": float(np.mean([b[metric] for b in ctrl_boxes])),
            "placebo_pooled_rate": k_ctrl / n_ctrl if n_ctrl > 0 else 0.0,
            "p_placebo_night": p_night,
            "p_fisher_pooled": p_fisher,
        }

    # 2. Track scoring across radii (primary = 100 km; sensitivity = 50 km, 200 km)
    radii_results = {}
    for radius_km in [50.0, 100.0, 200.0]:
        r_key = f"R_{int(radius_km)}km"
        tracks_out = {}
        for track in CANDIDATE_TRACKS:
            per_night = {
                n: score_track_on_night(nights_data[n], track, radius_km=radius_km, hf_only=False)
                for n in NIGHT_LABELS
            }
            tgt_score = per_night[TARGET_NIGHT]
            ctrl_scores = [per_night[n] for n in PLACEBO_NIGHTS]

            # 100 null tracks on 2014-03-08
            null_scores = [
                score_track_on_night(
                    nights_data[TARGET_NIGHT],
                    track,
                    radius_km=radius_km,
                    lat_shift=s["lat_shift"],
                    lon_shift=s["lon_shift"],
                    circular_time_shift_sec=int(s["time_shift_sec"]),
                    hf_only=False,
                )
                for s in null_shifts
            ]
            spatial_null_scores = null_scores[:50]
            time_null_scores = null_scores[50:]

            metrics_stats = {}
            for rate_key, count_key, denom_key in [
                ("snr_3db_rate", "snr_3db_n", "n_intersect_with_bg"),
                ("snr_6db_rate", "snr_6db_n", "n_intersect_with_bg"),
                ("drift_1hz_rate", "drift_1hz_n", "n_intersect"),
                ("drift_2hz_rate", "drift_2hz_n", "n_intersect"),
                ("godfrey_dual_rate", "godfrey_dual_n", "n_intersect_with_bg"),
                ("godfrey_strong_rate", "godfrey_strong_n", "n_intersect_with_bg"),
            ]:
                k_ctrl = sum(s[count_key] for s in ctrl_scores)
                n_ctrl = sum(s[denom_key] for s in ctrl_scores)

                metrics_stats[rate_key] = {
                    "target_count": tgt_score[count_key],
                    "target_denom": tgt_score[denom_key],
                    "target_rate": tgt_score[rate_key],
                    "placebo_counts": [s[count_key] for s in ctrl_scores],
                    "placebo_mean_count": float(np.mean([s[count_key] for s in ctrl_scores])),
                    "placebo_pooled_rate": k_ctrl / n_ctrl if n_ctrl > 0 else 0.0,
                    "p_placebo_night_rate": empirical_p_upper(
                        tgt_score[rate_key], [s[rate_key] for s in ctrl_scores]
                    ),
                    "p_placebo_night_count": empirical_p_upper(
                        tgt_score[count_key], [s[count_key] for s in ctrl_scores]
                    ),
                    "p_fisher_placebo_pooled": fisher_rate_p_upper(
                        tgt_score[count_key], tgt_score[denom_key], k_ctrl, n_ctrl
                    ),
                    "p_null_100_rate": empirical_p_upper(
                        tgt_score[rate_key], [s[rate_key] for s in null_scores]
                    ),
                    "p_null_100_count": empirical_p_upper(
                        tgt_score[count_key], [s[count_key] for s in null_scores]
                    ),
                    "p_spatial_50_rate": empirical_p_upper(
                        tgt_score[rate_key], [s[rate_key] for s in spatial_null_scores]
                    ),
                    "p_time_50_rate": empirical_p_upper(
                        tgt_score[rate_key], [s[rate_key] for s in time_null_scores]
                    ),
                    "null_100_mean_rate": float(np.mean([s[rate_key] for s in null_scores])),
                    "null_100_mean_count": float(np.mean([s[count_key] for s in null_scores])),
                }

            tracks_out[track.track_id] = {
                "name": track.name,
                "description": track.description,
                "per_night": per_night,
                "metrics": metrics_stats,
            }
        radii_results[r_key] = tracks_out

    # 3. HF-only sensitivity at primary radius R=100 km
    hf_100km = {}
    for track in CANDIDATE_TRACKS:
        per_night = {
            n: score_track_on_night(nights_data[n], track, radius_km=100.0, hf_only=True)
            for n in NIGHT_LABELS
        }
        tgt_s = per_night[TARGET_NIGHT]
        ctrl_s = [per_night[n] for n in PLACEBO_NIGHTS]
        null_s = [
            score_track_on_night(
                nights_data[TARGET_NIGHT],
                track,
                radius_km=100.0,
                lat_shift=s["lat_shift"],
                lon_shift=s["lon_shift"],
                circular_time_shift_sec=int(s["time_shift_sec"]),
                hf_only=True,
            )
            for s in null_shifts
        ]
        k_ctrl = sum(s["godfrey_dual_n"] for s in ctrl_s)
        n_ctrl = sum(s["n_intersect_with_bg"] for s in ctrl_s)
        hf_100km[track.track_id] = {
            "name": track.name,
            "target_n_intersect": tgt_s["n_intersect"],
            "target_n_with_bg": tgt_s["n_intersect_with_bg"],
            "target_godfrey_dual_n": tgt_s["godfrey_dual_n"],
            "target_godfrey_dual_rate": tgt_s["godfrey_dual_rate"],
            "placebo_pooled_dual_rate": k_ctrl / n_ctrl if n_ctrl > 0 else 0.0,
            "p_placebo_night_dual_rate": empirical_p_upper(
                tgt_s["godfrey_dual_rate"], [s["godfrey_dual_rate"] for s in ctrl_s]
            ),
            "p_fisher_placebo_dual": fisher_rate_p_upper(
                tgt_s["godfrey_dual_n"], tgt_s["n_intersect_with_bg"], k_ctrl, n_ctrl
            ),
            "p_null_100_dual_rate": empirical_p_upper(
                tgt_s["godfrey_dual_rate"], [s["godfrey_dual_rate"] for s in null_s]
            ),
            "target_snr_3db_rate": tgt_s["snr_3db_rate"],
            "p_null_100_snr_3db_rate": empirical_p_upper(
                tgt_s["snr_3db_rate"], [s["snr_3db_rate"] for s in null_s]
            ),
        }

    total_global_8n = sum(b["n_global_10h"] for b in box_summary)
    total_box_10h_8n = sum(b["n_box_10h"] for b in box_summary)
    total_box_win_8n = sum(b["n_box_1800_0030"] for b in box_summary)

    return {
        "metadata": {
            "source": "https://db1.wspr.live/ (ClickHouse public WSPRnet archive)",
            "target_night": TARGET_NIGHT,
            "placebo_nights": PLACEBO_NIGHTS,
            "search_box": {
                "lat_min": BOX_LAT_MIN,
                "lat_max": BOX_LAT_MAX,
                "lon_min": BOX_LON_MIN,
                "lon_max": BOX_LON_MAX,
            },
            "window_utc_download": "16:00-02:00 UTC",
            "window_utc_box_summary": "18:00-00:30 UTC",
            "window_utc_track_scoring": "18:25-00:19 UTC",
            "baseline_window_sec": 3600,
            "min_bg_spots": 2,
            "n_null_tracks": len(null_shifts),
            "total_global_spots_8_nights": total_global_8n,
            "total_box_spots_10h_8_nights": total_box_10h_8n,
            "total_box_spots_1800_0030_8_nights": total_box_win_8n,
        },
        "box_summary_all_bands": box_summary,
        "box_summary_hf_only": box_summary_hf,
        "box_placebo_tests": box_tests,
        "track_results_by_radius": radii_results,
        "hf_only_100km_sensitivity": hf_100km,
    }


def main() -> None:
    results = run_full_audit()
    out_path = Path(__file__).resolve().parent / "results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"Saved audit results -> {out_path}")

    meta = results["metadata"]
    print(
        f"\nTotal real wspr.live spots: {meta['total_global_spots_8_nights']:,} global (8 nights), "
        f"{meta['total_box_spots_10h_8_nights']:,} SIO-box (10h), "
        f"{meta['total_box_spots_1800_0030_8_nights']:,} SIO-box (18:00-00:30 UTC)"
    )

    print("\n--- Box-Wide 18:00-00:30 UTC (2014-03-08 vs 7 Placebo Nights) ---")
    for m, v in results["box_placebo_tests"].items():
        print(
            f"  {m:20s}: target={v['target_rate']:.4f} vs placebo_pooled={v['placebo_pooled_rate']:.4f} "
            f"(p_night={v['p_placebo_night']:.3f}, p_fisher={v['p_fisher_pooled']:.4f})"
        )

    print("\n--- Track Scoring at R=100 km (2014-03-08 vs 7 Placebo Nights & 100 Null Tracks) ---")
    for tid, tdata in results["track_results_by_radius"]["R_100km"].items():
        print(f"\n  {tdata['name']}")
        for m in ["snr_3db_rate", "snr_6db_rate", "drift_1hz_rate", "drift_2hz_rate", "godfrey_dual_rate"]:
            s = tdata["metrics"][m]
            print(
                f"    {m:18s}: {s['target_count']:3d}/{s['target_denom']:3d} ({s['target_rate']:.4f}) | "
                f"placebo={s['placebo_pooled_rate']:.4f} (p_night={s['p_placebo_night_rate']:.3f}, p_fish={s['p_fisher_placebo_pooled']:.4f}) | "
                f"null100={s['null_100_mean_rate']:.4f} (p_null100={s['p_null_100_rate']:.3f}, p_cnt={s['p_null_100_count']:.3f})"
            )


if __name__ == "__main__":
    main()
