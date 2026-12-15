#!/usr/bin/env python3
"""MH370 Wave 4 Worker 1: Cloud-Penetrating Ka/Ku-Band Radar Altimeter Oil-Slick Scan
(SARAL/AltiKa 35.75 GHz 1 Hz & Jason-2 13.575 GHz 1 Hz + 20 Hz, Mar 1-12, 2014).

Analyzes ONLY real downloaded NOAA STAR RADS (SARAL/AltiKa) and NOAA NCEI GDR-D (Jason-2)
NetCDF passes intersecting +-150 km of the Inmarsat-3F1 7th Arc (28S-40S, 85E-102E).
Compares event window (Mar 8 00:19 UTC - Mar 12 23:59 UTC) against placebo days
(Mar 1 00:00 UTC - Mar 8 00:19 UTC) with exact empirical permutation p-values.

No social-media posts about MH370 until the owner's go-ahead.
"""

from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path
from typing import Any

import netCDF4 as nc
import numpy as np
from scipy import stats

from download_altimetry import (
    DIAMANTINA_CENTER,
    EARTH_RADIUS_KM,
    EVENT_START,
    FORK_A_CENTER,
    LAT_MAX,
    LAT_MIN,
    LON_MAX,
    LON_MIN,
    MANIFEST_PATH,
    dist_to_7th_arc_km,
    haversine_km,
)

BASE_DIR = Path(__file__).resolve().parent
RESULTS_PATH = BASE_DIR / "results.json"

# Analysis parameters
ARC_CORRIDOR_KM = 150.0          # +-150 km from 7th Arc
BASELINE_HALF_WINDOW_KM = 25.0   # +-25 km local clean-ocean median
SLICK_THRESHOLD_DB = 2.0         # Delta sigma0 > +2.0 dB
MIN_BASELINE_PTS = 5             # Minimum clean-ocean neighbors for robust median
SWH_MIN_M = 0.2
SWH_MAX_M = 12.0

# SARAL RADS flag bitmasks (verified from NetCDF flags.flag_masks / flag_meanings)
SARAL_FLAG_CONT_ICE = 4
SARAL_FLAG_ALT_LAND = 16
SARAL_FLAG_ALT_NON_OCEAN = 32
SARAL_FLAG_RAD_LAND = 64
SARAL_FLAG_RAIN_OR_ICE = 128
SARAL_FLAG_SWH_SUSPECT = 4096
SARAL_FLAG_SIG0_SUSPECT = 8192


def compute_along_track_km(lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
    """Cumulative along-track great-circle distance in km."""
    n = len(lats)
    if n == 0:
        return np.array([], dtype=np.float64)
    if n == 1:
        return np.array([0.0], dtype=np.float64)
    phi1 = np.radians(lats[:-1])
    phi2 = np.radians(lats[1:])
    dphi = phi2 - phi1
    dlam = np.radians(lons[1:] - lons[:-1])
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlam / 2.0) ** 2
    step_km = 2.0 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return np.concatenate([[0.0], np.cumsum(step_km)])


def compute_local_median_baseline(
    s_km: np.ndarray,
    values: np.ndarray,
    clean_mask: np.ndarray,
    half_window_km: float = BASELINE_HALF_WINDOW_KM,
    min_pts: int = MIN_BASELINE_PTS,
) -> np.ndarray:
    """For each point i, compute median of `values[j]` over clean-ocean points j
    with |s_km[j] - s_km[i]| <= half_window_km. Returns NaN where fewer than
    `min_pts` clean neighbors exist."""
    n = len(s_km)
    baseline = np.full(n, np.nan, dtype=np.float64)
    if n == 0 or not np.any(clean_mask):
        return baseline

    clean_s = s_km[clean_mask]
    clean_v = values[clean_mask]
    # Because s_km is monotonically non-decreasing, use searchsorted for O(N log N)
    left = np.searchsorted(clean_s, s_km - half_window_km, side="left")
    right = np.searchsorted(clean_s, s_km + half_window_km, side="right")
    for i in range(n):
        l_idx, r_idx = int(left[i]), int(right[i])
        if r_idx - l_idx >= min_pts:
            baseline[i] = float(np.median(clean_v[l_idx:r_idx]))
    return baseline


def _to_float_array(var: Any) -> np.ndarray:
    """Read a NetCDF variable into float64 with masked/fill values as NaN."""
    arr = var[:]
    if np.ma.isMaskedArray(arr):
        return np.asarray(arr.astype(np.float64).filled(np.nan), dtype=np.float64)
    return np.asarray(arr, dtype=np.float64)


def _to_int_array(var: Any, fill: int = -1) -> np.ndarray:
    arr = var[:]
    if np.ma.isMaskedArray(arr):
        return np.asarray(arr.filled(fill), dtype=np.int64)
    return np.asarray(arr, dtype=np.int64)


def extract_saral_pass(fpath: Path) -> dict[str, np.ndarray | str]:
    """Extract 1 Hz Ka-band arrays from a SARAL/AltiKa RADS NetCDF file."""
    with nc.Dataset(fpath, "r") as ds:
        lats = _to_float_array(ds.variables["lat"])
        lons = _to_float_array(ds.variables["lon"]) % 360.0
        t_raw = _to_float_array(ds.variables["time"])
        t_units = ds.variables["time"].units
        sig0 = _to_float_array(ds.variables["sig0_ka"])
        swh = _to_float_array(ds.variables["swh_ka"])
        wind = _to_float_array(ds.variables["wind_speed_alt"])
        peak = _to_float_array(ds.variables["peakiness_ka"])
        lwc = _to_float_array(ds.variables["liquid_water_rad"])
        flags = _to_int_array(ds.variables["flags"], fill=0)
        surf = _to_int_array(ds.variables["surface_type"], fill=-1)
        seaice = _to_float_array(ds.variables["seaice_conc"])

    # Filter to slightly padded latitude band so +-25 km baseline works at box edges
    pad = np.isfinite(lats) & np.isfinite(lons) & (lats >= LAT_MIN - 1.0) & (lats <= LAT_MAX + 1.0)
    lats, lons, t_raw = lats[pad], lons[pad], t_raw[pad]
    sig0, swh, wind, peak, lwc = sig0[pad], swh[pad], wind[pad], peak[pad], lwc[pad]
    flags, surf, seaice = flags[pad], surf[pad], seaice[pad]

    # Ocean, ice, rain flags
    is_ocean = (surf == 0) & ((flags & (SARAL_FLAG_ALT_LAND | SARAL_FLAG_ALT_NON_OCEAN | SARAL_FLAG_RAD_LAND)) == 0)
    ice_flag = ((flags & SARAL_FLAG_CONT_ICE) != 0) | (np.isfinite(seaice) & (seaice > 0.01))
    rain_flag = (flags & SARAL_FLAG_RAIN_OR_ICE) != 0
    swh_ok = np.isfinite(swh) & (swh >= SWH_MIN_M) & (swh <= SWH_MAX_M) & ((flags & SARAL_FLAG_SWH_SUSPECT) == 0)
    sig0_ok = np.isfinite(sig0) & ((flags & SARAL_FLAG_SIG0_SUSPECT) == 0)

    clean = is_ocean & (~ice_flag) & (~rain_flag) & swh_ok & sig0_ok
    # Diagnostic loose mask: valid ocean & no ice & finite sig0 (even if rain/sig0_suspect flagged)
    loose = is_ocean & (~ice_flag) & np.isfinite(sig0)

    return {
        "lats": lats,
        "lons": lons,
        "t_raw": t_raw,
        "t_units": t_units,
        "sig0": sig0,
        "swh": swh,
        "wind": wind,
        "peakiness": peak,
        "lwc": lwc,
        "rain_flag": rain_flag.astype(np.int64),
        "ice_flag": ice_flag.astype(np.int64),
        "clean": clean,
        "loose": loose,
    }


def extract_jason2_1hz_pass(fpath: Path) -> dict[str, np.ndarray | str]:
    """Extract 1 Hz Ku-band arrays from a Jason-2 GDR-D NetCDF file."""
    with nc.Dataset(fpath, "r") as ds:
        lats = _to_float_array(ds.variables["lat"])
        lons = _to_float_array(ds.variables["lon"]) % 360.0
        t_raw = _to_float_array(ds.variables["time"])
        t_units = ds.variables["time"].units
        sig0 = _to_float_array(ds.variables["sig0_ku"])
        swh = _to_float_array(ds.variables["swh_ku"])
        wind = _to_float_array(ds.variables["wind_speed_alt"])
        lwc = _to_float_array(ds.variables["rad_liquid_water"])
        # Median 20Hz peakiness per 1Hz frame (avoid All-NaN slice warning)
        p20 = _to_float_array(ds.variables["peakiness_20hz_ku"])
        peak = np.full(p20.shape[0], np.nan, dtype=np.float64)
        valid_rows = np.any(np.isfinite(p20), axis=1)
        if np.any(valid_rows):
            peak[valid_rows] = np.nanmedian(p20[valid_rows], axis=1)
        surf = _to_int_array(ds.variables["surface_type"], fill=-1)
        rain_alt = _to_int_array(ds.variables["rain_flag"], fill=-1)
        rain_rad = _to_int_array(ds.variables["rad_rain_flag"], fill=-1)
        ice_alt = _to_int_array(ds.variables["ice_flag"], fill=-1)
        qual_sig0 = _to_int_array(ds.variables["qual_alt_1hz_sig0_ku"], fill=-1)
        qual_swh = _to_int_array(ds.variables["qual_alt_1hz_swh_ku"], fill=-1)

    pad = np.isfinite(lats) & np.isfinite(lons) & (lats >= LAT_MIN - 1.0) & (lats <= LAT_MAX + 1.0)
    lats, lons, t_raw = lats[pad], lons[pad], t_raw[pad]
    sig0, swh, wind, peak, lwc = sig0[pad], swh[pad], wind[pad], peak[pad], lwc[pad]
    surf, rain_alt, rain_rad, ice_alt = surf[pad], rain_alt[pad], rain_rad[pad], ice_alt[pad]
    qual_sig0, qual_swh = qual_sig0[pad], qual_swh[pad]

    is_ocean = surf == 0
    rain_flag = (rain_alt != 0) | (rain_rad != 0)
    ice_flag = ice_alt != 0
    swh_ok = np.isfinite(swh) & (swh >= SWH_MIN_M) & (swh <= SWH_MAX_M) & (qual_swh == 0)
    sig0_ok = np.isfinite(sig0) & (qual_sig0 == 0)

    clean = is_ocean & (~ice_flag) & (~rain_flag) & swh_ok & sig0_ok
    loose = is_ocean & (~ice_flag) & np.isfinite(sig0)

    return {
        "lats": lats,
        "lons": lons,
        "t_raw": t_raw,
        "t_units": t_units,
        "sig0": sig0,
        "swh": swh,
        "wind": wind,
        "peakiness": peak,
        "lwc": lwc,
        "rain_flag": rain_flag.astype(np.int64),
        "ice_flag": ice_flag.astype(np.int64),
        "clean": clean,
        "loose": loose,
    }


def extract_jason2_20hz_pass(fpath: Path) -> dict[str, np.ndarray | str]:
    """Extract 20 Hz (~290 m) Ku-band arrays from a Jason-2 GDR-D NetCDF file."""
    with nc.Dataset(fpath, "r") as ds:
        lats_1hz = _to_float_array(ds.variables["lat"])
        lons_1hz = _to_float_array(ds.variables["lon"]) % 360.0
        pad = np.isfinite(lats_1hz) & np.isfinite(lons_1hz) & (lats_1hz >= LAT_MIN - 1.0) & (lats_1hz <= LAT_MAX + 1.0)
        idx = np.where(pad)[0]
        if len(idx) == 0:
            empty = np.array([], dtype=np.float64)
            return {
                "lats": empty, "lons": empty, "t_raw": empty, "t_units": ds.variables["time_20hz"].units,
                "sig0": empty, "swh": empty, "wind": empty, "peakiness": empty, "lwc": empty,
                "rain_flag": np.array([], dtype=np.int64), "ice_flag": np.array([], dtype=np.int64),
                "clean": np.array([], dtype=bool), "loose": np.array([], dtype=bool),
            }

        lats = _to_float_array(ds.variables["lat_20hz"])[idx].ravel()
        lons = (_to_float_array(ds.variables["lon_20hz"])[idx] % 360.0).ravel()
        t_raw = _to_float_array(ds.variables["time_20hz"])[idx].ravel()
        t_units = ds.variables["time_20hz"].units
        sig0 = _to_float_array(ds.variables["sig0_20hz_ku"])[idx].ravel()
        swh = _to_float_array(ds.variables["swh_20hz_ku"])[idx].ravel()
        peak = _to_float_array(ds.variables["peakiness_20hz_ku"])[idx].ravel()
        # Broadcast 1 Hz flags/wind/lwc to 20 Hz
        wind = np.repeat(_to_float_array(ds.variables["wind_speed_alt"])[idx], 20)
        lwc = np.repeat(_to_float_array(ds.variables["rad_liquid_water"])[idx], 20)
        surf = np.repeat(_to_int_array(ds.variables["surface_type"], fill=-1)[idx], 20)
        rain_alt = np.repeat(_to_int_array(ds.variables["rain_flag"], fill=-1)[idx], 20)
        rain_rad = np.repeat(_to_int_array(ds.variables["rad_rain_flag"], fill=-1)[idx], 20)
        ice_alt = np.repeat(_to_int_array(ds.variables["ice_flag"], fill=-1)[idx], 20)
        swh_1hz = np.repeat(_to_float_array(ds.variables["swh_ku"])[idx], 20)
        qual_swh_1hz = np.repeat(_to_int_array(ds.variables["qual_alt_1hz_swh_ku"], fill=-1)[idx], 20)

    valid_geo = np.isfinite(lats) & np.isfinite(lons) & np.isfinite(t_raw)
    lats, lons, t_raw = lats[valid_geo], lons[valid_geo], t_raw[valid_geo]
    sig0, swh, peak, wind, lwc = sig0[valid_geo], swh[valid_geo], peak[valid_geo], wind[valid_geo], lwc[valid_geo]
    surf, rain_alt, rain_rad, ice_alt = surf[valid_geo], rain_alt[valid_geo], rain_rad[valid_geo], ice_alt[valid_geo]
    swh_1hz, qual_swh_1hz = swh_1hz[valid_geo], qual_swh_1hz[valid_geo]

    is_ocean = surf == 0
    rain_flag = (rain_alt != 0) | (rain_rad != 0)
    ice_flag = ice_alt != 0
    # Use 1 Hz SWH for sea-state sanity (20 Hz SWH has high single-shot speckle) + finite 20 Hz sig0
    swh_ok = np.isfinite(swh_1hz) & (swh_1hz >= SWH_MIN_M) & (swh_1hz <= SWH_MAX_M) & (qual_swh_1hz == 0)
    # Require physically valid Ku-band backscatter (exclude corrupted telemetry < 0 or > 40 dB)
    sig0_ok = np.isfinite(sig0) & (sig0 > 0.0) & (sig0 < 40.0)

    clean = is_ocean & (~ice_flag) & (~rain_flag) & swh_ok & sig0_ok
    loose = is_ocean & (~ice_flag) & sig0_ok

    return {
        "lats": lats,
        "lons": lons,
        "t_raw": t_raw,
        "t_units": t_units,
        "sig0": sig0,
        "swh": swh_1hz,
        "wind": wind,
        "peakiness": peak,
        "lwc": lwc,
        "rain_flag": rain_flag.astype(np.int64),
        "ice_flag": ice_flag.astype(np.int64),
        "clean": clean,
        "loose": loose,
    }


def _iso_time(t_val: float, t_units: str) -> str:
    d = nc.num2date(float(t_val), t_units)
    return dt.datetime(d.year, d.month, d.day, d.hour, d.minute, d.second, tzinfo=dt.timezone.utc).isoformat()


def analyze_pass(
    rec: dict[str, Any],
    extracted: dict[str, np.ndarray | str],
    min_baseline_pts: int = MIN_BASELINE_PTS,
) -> dict[str, Any]:
    """Run high-pass sigma0 capillary-damping detector on one pass within +-150 km of 7th Arc."""
    lats = extracted["lats"]
    lons = extracted["lons"]
    t_raw = extracted["t_raw"]
    t_units = str(extracted["t_units"])
    sig0 = extracted["sig0"]
    swh = extracted["swh"]
    wind = extracted["wind"]
    peak = extracted["peakiness"]
    lwc = extracted["lwc"]
    rain_flag = extracted["rain_flag"]
    clean = extracted["clean"]
    loose = extracted["loose"]

    s_km = compute_along_track_km(lats, lons)
    baseline = compute_local_median_baseline(s_km, sig0, clean, BASELINE_HALF_WINDOW_KM, min_baseline_pts)
    delta_sig0 = sig0 - baseline

    arc_dist = dist_to_7th_arc_km(lats, lons)
    in_corridor = (
        (lats >= LAT_MIN) & (lats <= LAT_MAX)
        & (lons >= LON_MIN) & (lons <= LON_MAX)
        & (np.abs(arc_dist) <= ARC_CORRIDOR_KM)
    )

    eval_clean = in_corridor & clean & np.isfinite(delta_sig0)
    eval_loose = in_corridor & loose & np.isfinite(delta_sig0)

    n_corridor = int(np.sum(in_corridor))
    n_clean = int(np.sum(eval_clean))
    n_rain_flagged = int(np.sum(in_corridor & (rain_flag != 0)))

    anomalies_clean: list[dict[str, Any]] = []
    if n_clean > 0:
        d_clean = delta_sig0[eval_clean]
        peak_delta_db = float(np.max(d_clean))
        p99_delta_db = float(np.percentile(d_clean, 99))
        median_sig0 = float(np.median(sig0[eval_clean]))
        median_swh = float(np.median(swh[eval_clean]))
        median_wind = float(np.nanmedian(wind[eval_clean])) if np.any(np.isfinite(wind[eval_clean])) else float("nan")
        anom_idx = np.where(eval_clean & (delta_sig0 > SLICK_THRESHOLD_DB))[0]
        for i in anom_idx:
            anomalies_clean.append({
                "time_utc": _iso_time(t_raw[i], t_units),
                "lat": round(float(lats[i]), 4),
                "lon": round(float(lons[i]), 4),
                "dist_7th_arc_km": round(float(arc_dist[i]), 2),
                "dist_fork_a_km": round(float(haversine_km(lats[i], lons[i], FORK_A_CENTER[0], FORK_A_CENTER[1])), 1),
                "dist_diamantina_km": round(float(haversine_km(lats[i], lons[i], DIAMANTINA_CENTER[0], DIAMANTINA_CENTER[1])), 1),
                "sig0_db": round(float(sig0[i]), 3),
                "baseline_db": round(float(baseline[i]), 3),
                "delta_sig0_db": round(float(delta_sig0[i]), 3),
                "swh_m": round(float(swh[i]), 2) if np.isfinite(swh[i]) else None,
                "wind_ms": round(float(wind[i]), 2) if np.isfinite(wind[i]) else None,
                "peakiness": round(float(peak[i]), 2) if np.isfinite(peak[i]) else None,
                "lwc": round(float(lwc[i]), 4) if np.isfinite(lwc[i]) else None,
            })
        # Count contiguous clusters (points separated by <= 2.5 km in s_km)
        n_clusters = 0
        if len(anom_idx) > 0:
            n_clusters = 1
            for k in range(1, len(anom_idx)):
                if (s_km[anom_idx[k]] - s_km[anom_idx[k - 1]]) > 2.5:
                    n_clusters += 1
    else:
        peak_delta_db = None
        p99_delta_db = None
        median_sig0 = None
        median_swh = None
        median_wind = None
        n_clusters = 0

    # Diagnostic check: any positive spike > +2.0 dB that was excluded ONLY by rain/qual flags?
    flagged_pos_idx = np.where(eval_loose & (~eval_clean) & (delta_sig0 > SLICK_THRESHOLD_DB))[0]
    flagged_pos_max = float(np.max(delta_sig0[flagged_pos_idx])) if len(flagged_pos_idx) > 0 else None

    # Bloom-free (wind >= 3.0 m/s) anomaly count
    n_anomalies_wind_ge3 = sum(
        1 for a in anomalies_clean if (a["wind_ms"] is not None and a["wind_ms"] >= 3.0)
    )

    return {
        "mission": rec["mission"],
        "cycle": rec["cycle"],
        "pass": rec["pass"],
        "direction": rec["direction"],
        "filename": rec["filename"],
        "window": rec["window"],
        "t_closest_arc_utc": rec["t_closest_arc_utc"],
        "hours_since_arc7": rec["hours_since_arc7"],
        "min_dist_7th_arc_km": rec["min_dist_7th_arc_km"],
        "min_dist_fork_a_km": rec["min_dist_fork_a_km"],
        "min_dist_diamantina_km": rec["min_dist_diamantina_km"],
        "n_corridor_pts": n_corridor,
        "n_clean_pts": n_clean,
        "n_rain_flagged_pts": n_rain_flagged,
        "median_sig0_db": round(median_sig0, 3) if median_sig0 is not None else None,
        "median_swh_m": round(median_swh, 2) if median_swh is not None else None,
        "median_wind_ms": round(median_wind, 2) if (median_wind is not None and np.isfinite(median_wind)) else None,
        "peak_delta_sig0_db": round(peak_delta_db, 3) if peak_delta_db is not None else None,
        "p99_delta_sig0_db": round(p99_delta_db, 3) if p99_delta_db is not None else None,
        "n_anomalies_gt2db": len(anomalies_clean),
        "n_anomalies_gt2db_wind_ge3ms": n_anomalies_wind_ge3,
        "n_anomaly_clusters": n_clusters,
        "anomaly_rate": round(len(anomalies_clean) / n_clean, 6) if n_clean > 0 else None,
        "n_flagged_pos_spikes": int(len(flagged_pos_idx)),
        "max_flagged_pos_spike_db": round(flagged_pos_max, 3) if flagged_pos_max is not None else None,
        "top_anomalies": sorted(anomalies_clean, key=lambda x: -x["delta_sig0_db"])[:10],
    }


def exact_permutation_pvalue(event_vals: list[float], placebo_vals: list[float], n_perm: int = 20000) -> dict[str, Any]:
    """Compute exact or Monte Carlo one-sided (event > placebo) permutation p-value
    for difference in means AND Mann-Whitney U one-sided p-value."""
    ev = np.asarray(event_vals, dtype=np.float64)
    pl = np.asarray(placebo_vals, dtype=np.float64)
    if len(ev) == 0 or len(pl) == 0:
        return {"n_event": len(ev), "n_placebo": len(pl), "p_perm_mean": None, "p_mwu": None, "p_empirical_max": None}

    obs_diff = float(np.mean(ev) - np.mean(pl))
    pooled = np.concatenate([ev, pl])
    n_ev = len(ev)
    n_tot = len(pooled)

    # Exact enumeration if C(n_tot, n_ev) <= 20000
    n_comb = math.comb(n_tot, n_ev)
    if n_comb <= 20000:
        from itertools import combinations
        ge_count = 0
        total_sum = float(np.sum(pooled))
        for comb in combinations(range(n_tot), n_ev):
            s_ev = float(np.sum(pooled[list(comb)]))
            diff = (s_ev / n_ev) - ((total_sum - s_ev) / (n_tot - n_ev))
            if diff >= obs_diff - 1e-12:
                ge_count += 1
        p_perm = ge_count / n_comb
        method = f"exact ({n_comb} combinations)"
    else:
        rng = np.random.default_rng(20140308)
        ge_count = 0
        for _ in range(n_perm):
            perm = rng.permutation(pooled)
            diff = float(np.mean(perm[:n_ev]) - np.mean(perm[n_ev:]))
            if diff >= obs_diff - 1e-12:
                ge_count += 1
        p_perm = (ge_count + 1) / (n_perm + 1)
        method = f"monte_carlo ({n_perm} perms)"

    u_stat, p_mwu = stats.mannwhitneyu(ev, pl, alternative="greater")
    ev_max = float(np.max(ev))
    p_emp_max = float((1 + np.sum(pl >= ev_max)) / (1 + len(pl)))

    return {
        "n_event": int(n_ev),
        "n_placebo": int(len(pl)),
        "event_mean": round(float(np.mean(ev)), 4),
        "placebo_mean": round(float(np.mean(pl)), 4),
        "event_max": round(ev_max, 4),
        "placebo_max": round(float(np.max(pl)), 4),
        "diff_mean": round(obs_diff, 4),
        "p_perm_mean": round(float(p_perm), 5),
        "perm_method": method,
        "p_mwu_greater": round(float(p_mwu), 5),
        "p_empirical_max": round(p_emp_max, 5),
    }


def summarize_dataset(name: str, pass_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate pass-level and point-level event vs placebo statistics."""
    valid = [p for p in pass_results if p["n_clean_pts"] > 0]
    ev = [p for p in valid if p["window"] == "event"]
    pl = [p for p in valid if p["window"] == "placebo"]

    ev_pts = sum(p["n_clean_pts"] for p in ev)
    pl_pts = sum(p["n_clean_pts"] for p in pl)
    ev_anom = sum(p["n_anomalies_gt2db"] for p in ev)
    pl_anom = sum(p["n_anomalies_gt2db"] for p in pl)
    ev_anom_w3 = sum(p["n_anomalies_gt2db_wind_ge3ms"] for p in ev)
    pl_anom_w3 = sum(p["n_anomalies_gt2db_wind_ge3ms"] for p in pl)
    ev_clust = sum(p["n_anomaly_clusters"] for p in ev)
    pl_clust = sum(p["n_anomaly_clusters"] for p in pl)

    # Fisher's exact test on point-level anomaly rate (one-sided: event > placebo)
    if ev_pts > 0 and pl_pts > 0:
        table = [[ev_anom, ev_pts - ev_anom], [pl_anom, pl_pts - pl_anom]]
        odds_ratio, p_fisher = stats.fisher_exact(table, alternative="greater")
    else:
        odds_ratio, p_fisher = float("nan"), float("nan")

    peak_stats = exact_permutation_pvalue(
        [p["peak_delta_sig0_db"] for p in ev if p["peak_delta_sig0_db"] is not None],
        [p["peak_delta_sig0_db"] for p in pl if p["peak_delta_sig0_db"] is not None],
    )
    rate_stats = exact_permutation_pvalue(
        [p["anomaly_rate"] for p in ev if p["anomaly_rate"] is not None],
        [p["anomaly_rate"] for p in pl if p["anomaly_rate"] is not None],
    )

    return {
        "dataset": name,
        "n_event_passes": len(ev),
        "n_placebo_passes": len(pl),
        "event_clean_pts": ev_pts,
        "placebo_clean_pts": pl_pts,
        "event_anomalies_gt2db": ev_anom,
        "placebo_anomalies_gt2db": pl_anom,
        "event_anomalies_gt2db_wind_ge3ms": ev_anom_w3,
        "placebo_anomalies_gt2db_wind_ge3ms": pl_anom_w3,
        "event_anomaly_clusters": ev_clust,
        "placebo_anomaly_clusters": pl_clust,
        "event_anomaly_rate": round(ev_anom / ev_pts, 6) if ev_pts > 0 else None,
        "placebo_anomaly_rate": round(pl_anom / pl_pts, 6) if pl_pts > 0 else None,
        "fisher_exact_greater_p": round(float(p_fisher), 6) if np.isfinite(p_fisher) else None,
        "fisher_odds_ratio": round(float(odds_ratio), 4) if np.isfinite(odds_ratio) else None,
        "peak_delta_sig0_test": peak_stats,
        "pass_rate_test": rate_stats,
        "passes": valid,
    }


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text())
    corridor_manifest = [r for r in manifest if r["min_dist_7th_arc_km"] <= ARC_CORRIDOR_KM]

    saral_results = []
    j2_1hz_results = []
    j2_20hz_results = []

    for rec in corridor_manifest:
        fpath = Path(rec["local_path"])
        if rec["mission"] == "SARAL/AltiKa":
            ext = extract_saral_pass(fpath)
            saral_results.append(analyze_pass(rec, ext, min_baseline_pts=5))
        elif rec["mission"] == "Jason-2":
            ext1 = extract_jason2_1hz_pass(fpath)
            j2_1hz_results.append(analyze_pass(rec, ext1, min_baseline_pts=5))
            ext20 = extract_jason2_20hz_pass(fpath)
            j2_20hz_results.append(analyze_pass(rec, ext20, min_baseline_pts=40))

    summary_saral = summarize_dataset("SARAL/AltiKa Ka-band 35.75 GHz (1 Hz)", saral_results)
    summary_j2_1hz = summarize_dataset("Jason-2 Ku-band 13.575 GHz (1 Hz)", j2_1hz_results)
    summary_j2_20hz = summarize_dataset("Jason-2 Ku-band 13.575 GHz (20 Hz)", j2_20hz_results)

    # Matched repeat-track comparison for Jason-2 (cycle 208 placebo vs cycle 209 event)
    j2_208_1hz = {p["pass"]: p for p in j2_1hz_results if p["cycle"] == 208}
    j2_209_1hz = {p["pass"]: p for p in j2_1hz_results if p["cycle"] == 209}
    j2_208_20hz = {p["pass"]: p for p in j2_20hz_results if p["cycle"] == 208}
    j2_209_20hz = {p["pass"]: p for p in j2_20hz_results if p["cycle"] == 209}
    matched_repeats = []
    for pnum in sorted(set(j2_208_1hz) & set(j2_209_1hz)):
        if j2_208_1hz[pnum]["window"] == "placebo" and j2_209_1hz[pnum]["window"] == "event":
            matched_repeats.append({
                "pass": pnum,
                "t_placebo_utc": j2_208_1hz[pnum]["t_closest_arc_utc"],
                "t_event_utc": j2_209_1hz[pnum]["t_closest_arc_utc"],
                "hours_since_arc7": j2_209_1hz[pnum]["hours_since_arc7"],
                "min_dist_fork_a_km": j2_209_1hz[pnum]["min_dist_fork_a_km"],
                "min_dist_diamantina_km": j2_209_1hz[pnum]["min_dist_diamantina_km"],
                "peak_1hz_placebo_db": j2_208_1hz[pnum]["peak_delta_sig0_db"],
                "peak_1hz_event_db": j2_209_1hz[pnum]["peak_delta_sig0_db"],
                "peak_20hz_placebo_db": j2_208_20hz[pnum]["peak_delta_sig0_db"],
                "peak_20hz_event_db": j2_209_20hz[pnum]["peak_delta_sig0_db"],
                "anom_20hz_placebo": j2_208_20hz[pnum]["n_anomalies_gt2db"],
                "anom_20hz_event": j2_209_20hz[pnum]["n_anomalies_gt2db"],
            })

    out = {
        "lead_id": "Lead #56",
        "title": "Cloud-Penetrating Ka/Ku-Band Radar Altimeter Oil-Slick Scan (SARAL/AltiKa & Jason-2)",
        "embargo": "no social-media posts about MH370 until the owner's go-ahead",
        "corridor": {
            "lat_min": LAT_MIN, "lat_max": LAT_MAX,
            "lon_min": LON_MIN, "lon_max": LON_MAX,
            "arc_corridor_km": ARC_CORRIDOR_KM,
            "baseline_half_window_km": BASELINE_HALF_WINDOW_KM,
            "slick_threshold_db": SLICK_THRESHOLD_DB,
        },
        "provenance": {
            "saral_source": "NOAA STAR RADS v4 (https://www.star.nesdis.noaa.gov/pub/sod/lsa/rads/data/sa/a/c011/)",
            "jason2_source": "NOAA NCEI OSTM/Jason-2 GDR-D (https://www.ncei.noaa.gov/data/oceans/jason2/gdr_d/gdr/)",
            "total_files_downloaded": len(manifest),
            "corridor_passes_analyzed": len(corridor_manifest),
            "synthetic_data_used": False,
        },
        "datasets": {
            "saral_ka_1hz": summary_saral,
            "jason2_ku_1hz": summary_j2_1hz,
            "jason2_ku_20hz": summary_j2_20hz,
        },
        "jason2_matched_repeat_tracks": matched_repeats,
    }
    RESULTS_PATH.write_text(json.dumps(out, indent=2))

    # Print concise terminal summary
    for key, s in out["datasets"].items():
        pk = s["peak_delta_sig0_test"]
        print(f"\n=== {s['dataset']} ===")
        print(
            f"Passes (ev/pl): {s['n_event_passes']}/{s['n_placebo_passes']} | "
            f"Clean pts (ev/pl): {s['event_clean_pts']}/{s['placebo_clean_pts']}"
        )
        print(
            f"Anomalies >+2 dB (ev/pl): {s['event_anomalies_gt2db']} ({s['event_anomaly_clusters']} clusters, rate={s['event_anomaly_rate']}) "
            f"vs {s['placebo_anomalies_gt2db']} ({s['placebo_anomaly_clusters']} clusters, rate={s['placebo_anomaly_rate']}) "
            f"| Fisher p={s['fisher_exact_greater_p']}"
        )
        print(
            f"Pass Peak Δσ0 (ev/pl): mean={pk['event_mean']} vs {pk['placebo_mean']} dB, "
            f"max={pk['event_max']} vs {pk['placebo_max']} dB | "
            f"perm p={pk['p_perm_mean']} ({pk['perm_method']}), MWU p={pk['p_mwu_greater']}, emp_max p={pk['p_empirical_max']}"
        )

    print("\n=== Jason-2 Matched Repeat Tracks (Cycle 208 Placebo vs Cycle 209 Event) ===")
    for mr in matched_repeats:
        print(
            f"Pass {mr['pass']:03d} (+{mr['hours_since_arc7']:5.1f}h, ForkA={mr['min_dist_fork_a_km']:5.1f}km, Diam={mr['min_dist_diamantina_km']:5.1f}km): "
            f"1Hz peak {mr['peak_1hz_placebo_db']}->{mr['peak_1hz_event_db']} dB | "
            f"20Hz peak {mr['peak_20hz_placebo_db']}->{mr['peak_20hz_event_db']} dB (anom {mr['anom_20hz_placebo']}->{mr['anom_20hz_event']})"
        )


if __name__ == "__main__":
    main()
