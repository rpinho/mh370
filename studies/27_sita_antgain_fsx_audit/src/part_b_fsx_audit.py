"""Part B: Captain Zaharie's Deleted FSX 6-Waypoint Track (Feb 2, 2014) Kinematic & Fuel Audit.

Reuses Worker 8's exact 2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind/temperature fields
(`08_fuel_wind_envelope/data/ncep_20140307_08.npz`), calibrated B777-200ER / Trent 892B-17
aerodynamics & fuel burn (`b777_fuel.py`), and Ashton (2015) Hermite-ephemeris Inmarsat 3F1
BTO/BFO forward model (`trajectory_bto.py`).

Primary FSX coordinates: RMP / FBI / ATSB / Guillaume & Iannello (Nov 29, 2016) Tables 1–3.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy.optimize import minimize

W8_DIR = Path("../08_fuel_wind_envelope")
if str(W8_DIR) not in sys.path:
    sys.path.insert(0, str(W8_DIR))

from b777_fuel import (  # noqa: E402
    DEFAULT_B777,
    FT_TO_M,
    MS_TO_KT,
    NM_TO_M,
    RealAtmosphere2014,
    compute_mrc_lrc_mach,
    fuel_flow_kg_s,
)
from trajectory_bto import (  # noqa: E402
    BFO_CRUISE_OBS_HZ,
    BFO_CRUISE_TIMES_SEC,
    BTO_ARC_OBS_US,
    BTO_ARC_TIMES_SEC,
    NM_TO_KM,
    R_EARTH_MEAN_KM,
    RADAR_LAT_DEG,
    RADAR_LON_DEG,
    RADAR_T_SEC,
    arc_lon_for_lat,
    haversine_nm,
    hms_to_sec,
    predict_bfo_hz,
    predict_bto_us,
)

# Exact 6 recovered FSX/FS9 data points from RMP / Guillaume & Iannello (2016) Tables 1, 2, 3
FSX_WAYPOINTS: List[Dict[str, Any]] = [
    {
        "id": "2N",
        "coord_num": 6,
        "lat": 2.7480,
        "lon": 101.7223,
        "alt_ft": 70,
        "agl_ft": 70,
        "hdg_deg": 326.2,
        "bank_deg": 0.0,
        "pitch_deg": -0.10,
        "gs_kt": 0.0,
        "vs_fpm": 0,
        "fuel_rem_kg": 68424,
        "note": "KLIA Runway 32R (WMKK)",
    },
    {
        "id": "3N",
        "coord_num": 1,
        "lat": 3.4151,
        "lon": 100.8856,
        "alt_ft": 23247,
        "agl_ft": 23244,
        "hdg_deg": 305.3,
        "bank_deg": 0.034,
        "pitch_deg": -4.91,
        "gs_kt": 403.1,
        "vs_fpm": 3507,
        "fuel_rem_kg": 65129,
        "note": "Malacca Strait airway R467 (AGOSA–GUNIP)",
    },
    {
        "id": "5N",
        "coord_num": 2,
        "lat": 5.1116,
        "lon": 98.5879,
        "alt_ft": 32246,
        "agl_ft": 32245,
        "hdg_deg": 314.8,
        "bank_deg": 0.014,
        "pitch_deg": -3.46,
        "gs_kt": 433.6,
        "vs_fpm": 1456,
        "fuel_rem_kg": 64440,
        "note": "Malacca Strait near B466/N571 toward VAMPI",
    },
    {
        "id": "10N",
        "coord_num": 3,
        "lat": 10.1831,
        "lon": 90.2245,
        "alt_ft": 40003,
        "agl_ft": 40003,
        "hdg_deg": 255.5,
        "bank_deg": 20.09,
        "pitch_deg": -4.29,
        "gs_kt": 469.5,
        "vs_fpm": 3570,
        "fuel_rem_kg": 62700,
        "note": "West of Andaman Islands (N877 LAGOG–DOTEN), 20 deg left bank turning south",
    },
    {
        "id": "45S1",
        "coord_num": 4,
        "lat": -45.0852,
        "lon": 104.1455,
        "alt_ft": 37651,
        "agl_ft": 37653,
        "hdg_deg": 178.2,
        "bank_deg": -10.92,
        "pitch_deg": -1.03,
        "gs_kt": 363.8,
        "vs_fpm": 663,
        "fuel_rem_kg": 0,
        "note": "SIO fuel exhaustion (0% all tanks, engines flameout)",
    },
    {
        "id": "45S2",
        "coord_num": 5,
        "lat": -45.1277,
        "lon": 104.1408,
        "alt_ft": 4000,
        "agl_ft": 37654,
        "hdg_deg": 193.0,
        "bank_deg": -2.87,
        "pitch_deg": -5.86,
        "gs_kt": 195.1,
        "vs_fpm": 2029,
        "fuel_rem_kg": 0,
        "note": "2.5 NM south of 45S1; manual Map-window altitude edit 37,654 -> 4,000 ft",
    },
]

# Key Antarctic & reference waypoints
NZPG_LAT, NZPG_LON = -77.9633, 166.5250  # McMurdo Station / Pegasus Field
NZSP_LAT, NZSP_LON = -89.9999, 0.0       # South Pole
IGOGU_TURN_T_SEC = hms_to_sec(18, 39, 27)
IGOGU_TURN_LAT, IGOGU_TURN_LON = 7.69, 94.42

# Reference usable fuel at 18:25 UTC (Worker 8 / Worker 10 exact standard)
USABLE_FUEL_1825_KG = DEFAULT_B777.usable_fuel_1825_kg  # 37,500 kg
TOW_1825_KG = DEFAULT_B777.mass_1825_kg


def initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def cross_track_nm(
    lat1: float, lon1: float, lat2: float, lon2: float, lat3: float, lon3: float
) -> float:
    """Signed cross-track distance (NM) of point 3 from great circle 1 -> 2."""
    d13 = haversine_nm(lat1, lon1, lat3, lon3) * NM_TO_KM / R_EARTH_MEAN_KM
    brg13 = math.radians(initial_bearing_deg(lat1, lon1, lat3, lon3))
    brg12 = math.radians(initial_bearing_deg(lat1, lon1, lat2, lon2))
    xt = math.asin(np.clip(math.sin(d13) * math.sin(brg13 - brg12), -1.0, 1.0))
    return float(xt * R_EARTH_MEAN_KM / NM_TO_KM)


def audit_fsx_geometry() -> Dict[str, Any]:
    """Verify exact 6-waypoint great-circle geometry and McMurdo (NZPG) Monte Carlo p-value."""
    p10 = FSX_WAYPOINTS[3]
    p45 = FSX_WAYPOINTS[4]
    p45_2 = FSX_WAYPOINTS[5]

    dist_10n_45s1_nm = haversine_nm(p10["lat"], p10["lon"], p45["lat"], p45["lon"])
    brg_10n_45s1 = initial_bearing_deg(p10["lat"], p10["lon"], p45["lat"], p45["lon"])
    brg_10n_nzpg = initial_bearing_deg(p10["lat"], p10["lon"], NZPG_LAT, NZPG_LON)
    dist_45s1_45s2_nm = haversine_nm(p45["lat"], p45["lon"], p45_2["lat"], p45_2["lon"])
    dist_10n_nzpg_nm = haversine_nm(p10["lat"], p10["lon"], NZPG_LAT, NZPG_LON)

    # Cross-track miss of 45S1 from the 10N -> NZPG great circle, and of NZPG from 10N -> 45S1
    xt_45s1_from_10n_nzpg_nm = cross_track_nm(
        p10["lat"], p10["lon"], NZPG_LAT, NZPG_LON, p45["lat"], p45["lon"]
    )
    xt_nzpg_from_10n_45s1_nm = cross_track_nm(
        p10["lat"], p10["lon"], p45["lat"], p45["lon"], NZPG_LAT, NZPG_LON
    )

    # Monte Carlo control: 10,000 random southern-hemisphere bearings [120, 240] deg from 10N
    # Fraction that pass within |xt_nzpg_from_10n_45s1_nm| of NZPG
    rng = np.random.default_rng(42)
    rand_brgs = rng.uniform(120.0, 240.0, size=10000)
    d13_rad = dist_10n_nzpg_nm * NM_TO_KM / R_EARTH_MEAN_KM
    brg13_rad = math.radians(brg_10n_nzpg)
    xt_rand_nm = (
        np.arcsin(np.clip(np.sin(d13_rad) * np.sin(brg13_rad - np.deg2rad(rand_brgs)), -1.0, 1.0))
        * R_EARTH_MEAN_KM
        / NM_TO_KM
    )
    tol_nm = abs(xt_nzpg_from_10n_45s1_nm)
    p_val_mc = float(np.mean(np.abs(xt_rand_nm) <= tol_nm))

    # Total FSX route distance KLIA -> 3N -> 5N -> 10N -> 45S1
    leg_dists_nm = {}
    total_dist_nm = 0.0
    for i in range(4):
        a, b = FSX_WAYPOINTS[i], FSX_WAYPOINTS[i + 1]
        d = haversine_nm(a["lat"], a["lon"], b["lat"], b["lon"])
        leg_dists_nm[f"{a['id']}_to_{b['id']}"] = round(d, 1)
        total_dist_nm += d

    return {
        "leg_distances_nm": leg_dists_nm,
        "total_klia_to_45s1_nm": round(total_dist_nm, 1),
        "dist_45s1_to_45s2_nm": round(dist_45s1_45s2_nm, 2),
        "bearing_10n_to_45s1_deg": round(brg_10n_45s1, 3),
        "bearing_10n_to_nzpg_deg": round(brg_10n_nzpg, 3),
        "bearing_diff_deg": round(brg_10n_45s1 - brg_10n_nzpg, 3),
        "xt_45s1_from_10n_nzpg_nm": round(xt_45s1_from_10n_nzpg_nm, 2),
        "xt_nzpg_from_10n_45s1_nm": round(xt_nzpg_from_10n_45s1_nm, 2),
        "mc_random_south_bearing_p_value": round(p_val_mc, 4),
        "fsx_fuel_load_klia_kg": 68424,
        "fsx_fuel_at_10n_kg": 62700,
        "real_mh370_usable_fuel_1825_kg": USABLE_FUEL_1825_KG,
        "fsx_minus_real_fuel_excess_kg": 62700 - USABLE_FUEL_1825_KG,
    }


def _step_position(lat_deg: float, lon_deg: float, ve_ms: float, vn_ms: float, dt: float) -> Tuple[float, float]:
    """Advance (lat, lon) on mean-radius sphere by (ve_ms, vn_ms) over dt seconds."""
    r_m = R_EARTH_MEAN_KM * 1000.0
    dlat = (vn_ms * dt) / r_m
    cos_lat = max(math.cos(math.radians(lat_deg)), 1e-6)
    dlon = (ve_ms * dt) / (r_m * cos_lat)
    return lat_deg + math.degrees(dlat), lon_deg + math.degrees(dlon)


def _wind_triangle_track(track_deg: float, tas_ms: float, u_ms: float, v_ms: float) -> Tuple[float, float, float]:
    """Given desired true ground track (deg), TAS (m/s), and NCEP wind (u, v), return (ve, vn, gs)."""
    tr = math.radians(track_deg)
    tx, ty = math.sin(tr), math.cos(tr)  # unit vector along desired track (East, North)
    # Wind component along track and cross-track
    w_along = u_ms * tx + v_ms * ty
    w_cross = u_ms * ty - v_ms * tx
    # Aircraft must crab so airspeed cross-track cancels wind cross-track
    tas_along_sq = max(tas_ms * tas_ms - w_cross * w_cross, 1.0)
    gs_ms = math.sqrt(tas_along_sq) + w_along
    return gs_ms * tx, gs_ms * ty, gs_ms


def propagate_lnav_track(
    atm: RealAtmosphere2014,
    t_start: float,
    lat_start: float,
    lon_start: float,
    dest_lat: float,
    dest_lon: float,
    fl_cmd: float,
    mach_cmd: Optional[float],
    speed_mode: str = "const_mach",
    t_end: float = float(BTO_ARC_TIMES_SEC[-1]),
    mass_start_kg: float = TOW_1825_KG,
    fuel_burned_before_start_kg: float = 0.0,
    dt: float = 15.0,
    const_true_track_deg: Optional[float] = None,
) -> Dict[str, Any]:
    """Propagate B777-200ER along LNAV great circle to (dest_lat, dest_lon) or constant true track
    under real March 8, 2014 NCEP upper-air winds and B777 fuel burn.
    """
    t = t_start
    lat, lon = lat_start, lon_start
    mass = mass_start_kg
    fuel_burned = fuel_burned_before_start_kg
    alt_ft = fl_cmd * 100.0

    # Sample targets: Arcs 2..7 (indices 1..6) and Cruise BFOs (indices 1..6; plus index 0 if t_start <= 18:39:58)
    arc_samples: Dict[int, Tuple[float, float, float]] = {}
    bfo_samples: Dict[int, Tuple[float, float, float, float]] = {}
    call2_pos: Optional[Tuple[float, float, float]] = None

    gnd_dist_nm = 0.0
    n_steps = 0
    sum_gs_kt = 0.0
    sum_tw_kt = 0.0

    while t < t_end + 1e-6:
        step = min(dt, t_end - t) if t < t_end else 0.0
        u_ms, v_ms, temp_k, disa_c = atm.sample(t, fl_cmd, lat, lon)
        a_ms = math.sqrt(1.4 * 287.05287 * temp_k)
        if speed_mode == "lrc":
            _, mach = compute_mrc_lrc_mach(mass, fl_cmd, temp_k, DEFAULT_B777)
        else:
            mach = float(mach_cmd)
        tas_ms = mach * a_ms

        if const_true_track_deg is not None:
            trk = const_true_track_deg
        else:
            trk = initial_bearing_deg(lat, lon, dest_lat, dest_lon)

        ve_ms, vn_ms, gs_ms = _wind_triangle_track(trk, tas_ms, u_ms, v_ms)

        # Check arc and BFO crossings within [t, t + step]
        for idx, t_arc in enumerate(BTO_ARC_TIMES_SEC):
            if idx not in arc_samples and t <= t_arc <= t + max(step, 1e-6):
                frac = (t_arc - t) / step if step > 0 else 0.0
                la_i, lo_i = _step_position(lat, lon, ve_ms, vn_ms, frac * step)
                arc_samples[idx] = (la_i, lo_i, trk)

        for idx, t_bfo in enumerate(BFO_CRUISE_TIMES_SEC):
            if idx not in bfo_samples and t <= t_bfo <= t + max(step, 1e-6):
                frac = (t_bfo - t) / step if step > 0 else 0.0
                la_i, lo_i = _step_position(lat, lon, ve_ms, vn_ms, frac * step)
                bfo_samples[idx] = (la_i, lo_i, ve_ms, vn_ms)
                if idx == 5:  # 23:14:03Z Call 2
                    call2_pos = (la_i, lo_i, trk)

        if step <= 0.0:
            break

        ff_kg_s = fuel_flow_kg_s(mass, fl_cmd, mach, temp_k, DEFAULT_B777)["ff_kg_s"]
        dfuel = ff_kg_s * step
        fuel_burned += dfuel
        mass -= dfuel

        lat, lon = _step_position(lat, lon, ve_ms, vn_ms, step)
        gnd_dist_nm += (gs_ms * step) / NM_TO_M
        sum_gs_kt += gs_ms * MS_TO_KT
        sum_tw_kt += (gs_ms - tas_ms) * MS_TO_KT
        n_steps += 1
        t += step

    # Compute BTO residuals for Arcs 2..7 (indices 1..6)
    bto_res_2_7 = []
    for idx in range(1, 7):
        if idx in arc_samples:
            la, lo, _ = arc_samples[idx]
            pred = predict_bto_us(float(BTO_ARC_TIMES_SEC[idx]), la, lo, alt_ft)
            bto_res_2_7.append(pred - float(BTO_ARC_OBS_US[idx]))
    bto_rms_2_7 = float(np.sqrt(np.mean(np.square(bto_res_2_7)))) if bto_res_2_7 else float("nan")

    # Compute BFO residuals for Cruise-6 (indices 1..6: 19:41..00:11) and All-7 (0..6)
    bfo_res_6 = []
    bfo_res_7 = []
    for idx in range(0, 7):
        if idx in bfo_samples:
            la, lo, ve, vn = bfo_samples[idx]
            pred = predict_bfo_hz(float(BFO_CRUISE_TIMES_SEC[idx]), la, lo, alt_ft, ve, vn, 0.0)
            res = pred - float(BFO_CRUISE_OBS_HZ[idx])
            bfo_res_7.append(res)
            if idx >= 1:
                bfo_res_6.append(res)
    bfo_rms_6 = float(np.sqrt(np.mean(np.square(bfo_res_6)))) if bfo_res_6 else float("nan")
    bfo_rms_7 = float(np.sqrt(np.mean(np.square(bfo_res_7)))) if len(bfo_res_7) == 7 else None

    # Exact Arc-7 crossing
    la7, lo7, trk7 = arc_samples.get(6, (lat, lon, 180.0))
    bto_arc7_res_us = predict_bto_us(float(BTO_ARC_TIMES_SEC[6]), la7, lo7, alt_ft) - float(BTO_ARC_OBS_US[6])

    return {
        "lat_arc2": round(arc_samples[1][0], 4) if 1 in arc_samples else None,
        "lon_arc2": round(arc_samples[1][1], 4) if 1 in arc_samples else None,
        "trk_arc2_deg": round(arc_samples[1][2], 2) if 1 in arc_samples else None,
        "lat_arc7": round(la7, 4),
        "lon_arc7": round(lo7, 4),
        "trk_arc7_deg": round(trk7, 2),
        "bto_arc7_res_us": round(bto_arc7_res_us, 1),
        "bto_rms_2_7_us": round(bto_rms_2_7, 1),
        "bfo_rms_6_hz": round(bfo_rms_6, 2),
        "bfo_rms_7_hz": round(bfo_rms_7, 2) if bfo_rms_7 is not None else None,
        "fuel_burned_kg": round(fuel_burned, 0),
        "fuel_margin_kg": round(USABLE_FUEL_1825_KG - fuel_burned, 0),
        "mean_gs_kt": round(sum_gs_kt / max(n_steps, 1), 1),
        "mean_tailwind_kt": round(sum_tw_kt / max(n_steps, 1), 1),
        "gnd_dist_nm": round(gnd_dist_nm, 1),
        "call2_pos": [round(x, 3) for x in call2_pos] if call2_pos else None,
    }


def optimize_1941_to_destination(
    atm: RealAtmosphere2014,
    dest_lat: float,
    dest_lon: float,
    fl_fixed: Optional[float] = 350.0,
    speed_mode: str = "lrc",
    fuel_burned_pre_1941_kg: float = 8200.0,
) -> Dict[str, Any]:
    """Find optimal 19:41 UTC Arc-2 latitude (and Mach/FL if free) for LNAV to (dest_lat, dest_lon)."""
    t_arc2 = float(BTO_ARC_TIMES_SEC[1])
    mass_1941 = TOW_1825_KG - fuel_burned_pre_1941_kg

    if fl_fixed is not None and speed_mode == "lrc":
        def obj_1d(x: np.ndarray) -> float:
            lat2 = float(x[0])
            lon2 = arc_lon_for_lat(1, lat2, fl_fixed * 100.0)
            r = propagate_lnav_track(
                atm, t_arc2, lat2, lon2, dest_lat, dest_lon,
                fl_cmd=fl_fixed, mach_cmd=None, speed_mode="lrc",
                mass_start_kg=mass_1941, fuel_burned_before_start_kg=fuel_burned_pre_1941_kg,
                dt=30.0,
            )
            return r["bto_rms_2_7_us"]

        res = minimize(obj_1d, x0=[6.0], method="Nelder-Mead", options={"xatol": 0.02, "maxiter": 60})
        lat2_opt = float(res.x[0])
        lon2_opt = arc_lon_for_lat(1, lat2_opt, fl_fixed * 100.0)
        out = propagate_lnav_track(
            atm, t_arc2, lat2_opt, lon2_opt, dest_lat, dest_lon,
            fl_cmd=fl_fixed, mach_cmd=None, speed_mode="lrc",
            mass_start_kg=mass_1941, fuel_burned_before_start_kg=fuel_burned_pre_1941_kg,
            dt=15.0,
        )
        out["fl_cmd"] = fl_fixed
        out["speed_mode"] = "LRC"
        return out
    else:
        def obj_3d(x: np.ndarray) -> float:
            lat2, fl, mach = float(x[0]), float(x[1]), float(x[2])
            if not (-5.0 <= lat2 <= 14.0 and 290.0 <= fl <= 400.0 and 0.78 <= mach <= 0.86):
                return 1e6
            lon2 = arc_lon_for_lat(1, lat2, fl * 100.0)
            r = propagate_lnav_track(
                atm, t_arc2, lat2, lon2, dest_lat, dest_lon,
                fl_cmd=fl, mach_cmd=mach, speed_mode="const_mach",
                mass_start_kg=mass_1941, fuel_burned_before_start_kg=fuel_burned_pre_1941_kg,
                dt=30.0,
            )
            # Jointly penalize BTO RMS and fuel exhaustion mismatch
            return r["bto_rms_2_7_us"] + 0.02 * abs(r["fuel_margin_kg"])

        res = minimize(obj_3d, x0=[7.5, 330.0, 0.81], method="Nelder-Mead", options={"maxiter": 120})
        lat2_opt, fl_opt, mach_opt = float(res.x[0]), float(res.x[1]), float(res.x[2])
        lon2_opt = arc_lon_for_lat(1, lat2_opt, fl_opt * 100.0)
        out = propagate_lnav_track(
            atm, t_arc2, lat2_opt, lon2_opt, dest_lat, dest_lon,
            fl_cmd=fl_opt, mach_cmd=mach_opt, speed_mode="const_mach",
            mass_start_kg=mass_1941, fuel_burned_before_start_kg=fuel_burned_pre_1941_kg,
            dt=15.0,
        )
        out["fl_cmd"] = round(fl_opt, 1)
        out["mach_cmd"] = round(mach_opt, 3)
        out["speed_mode"] = "const_mach"
        return out


def audit_terminal_descent_bfo() -> Dict[str, Any]:
    """Compare FSX terminal fuel-exhaustion state (45S1 -> 45S2) vs real 00:19:29Z / 00:19:37Z BFOs."""
    # Real MH370 00:19 UTC BFOs (Ashton 2015 Table 6):
    # - 00:19:29Z (R600 Log-on Request): BFO = 182 Hz
    # - 00:19:37Z (R1200 Log-on Ack):    BFO = -2 Hz
    # Evaluate vertical-speed sensitivity d(BFO)/d(VS_fpm) at Fork A (35.0S, 92.95E, 181T, GS=470 kt)
    t_0019 = hms_to_sec(0, 19, 29, next_day=True)
    lat_ref, lon_ref = -35.0, 92.95
    gs_ms = 470.0 / MS_TO_KT
    ve = gs_ms * math.sin(math.radians(181.0))
    vn = gs_ms * math.cos(math.radians(181.0))

    bfo_level = predict_bfo_hz(t_0019, lat_ref, lon_ref, 35000.0, ve, vn, 0.0)
    bfo_dn_1000 = predict_bfo_hz(t_0019, lat_ref, lon_ref, 35000.0, ve, vn, -1000.0 * FT_TO_M / 60.0)
    hz_per_1000fpm = bfo_dn_1000 - bfo_level  # negative Hz per 1000 fpm descent

    vs_001929_fpm = (182.0 - bfo_level) / hz_per_1000fpm * (-1000.0)
    vs_001937_fpm = (-2.0 - bfo_level) / hz_per_1000fpm * (-1000.0)

    # What BFO would FSX 45S1 (+663 fpm) and 45S2 (+2,029 fpm) produce at 00:19:29Z?
    bfo_fsx_45s1 = predict_bfo_hz(t_0019, lat_ref, lon_ref, 37651.0, ve, vn, 663.0 * FT_TO_M / 60.0)
    bfo_fsx_45s2 = predict_bfo_hz(t_0019, lat_ref, lon_ref, 4000.0, ve, vn, 2029.0 * FT_TO_M / 60.0)

    return {
        "bfo_level_0019_hz": round(bfo_level, 1),
        "bfo_sensitivity_hz_per_1000fpm_descent": round(hz_per_1000fpm, 2),
        "real_001929_bfo_hz": 182.0,
        "real_001929_implied_vs_fpm": round(vs_001929_fpm, 0),
        "real_001937_bfo_hz": -2.0,
        "real_001937_implied_vs_fpm": round(vs_001937_fpm, 0),
        "fsx_45s1_vs_fpm": 663,
        "fsx_45s1_predicted_bfo_hz": round(bfo_fsx_45s1, 1),
        "fsx_45s2_vs_fpm": 2029,
        "fsx_45s2_predicted_bfo_hz": round(bfo_fsx_45s2, 1),
        "fsx_45s2_manual_alt_edit": "37,654 ft AGL -> 4,000 ft MSL (manual FS9 Map-window edit, not a flown descent)",
    }


def run_part_b() -> Dict[str, Any]:
    """Execute complete Part B FSX 6-waypoint kinematic & fuel audit under March 8 NCEP winds."""
    atm = RealAtmosphere2014()
    geom = audit_fsx_geometry()

    p10 = FSX_WAYPOINTS[3]
    p45 = FSX_WAYPOINTS[4]

    # Scenario FSX-1: Literal 18:22:12Z radar fix -> 10N -> LNAV to 45S1 (FL350, M0.82)
    # Leg 1: 18:22:12Z (6.50N, 96.50E) -> 10N (10.1831N, 90.2245E)
    dist_radar_to_10n_nm = haversine_nm(RADAR_LAT_DEG, RADAR_LON_DEG, p10["lat"], p10["lon"])
    # Approximate flight time to 10N at ~470 kt GS: ~55.5 min -> arrives 10N around 19:17:45 UTC!
    t_arr_10n = RADAR_T_SEC + (dist_radar_to_10n_nm / 470.0) * 3600.0
    # Burn ~1.88 kg/s from 18:25 to t_arr_10n
    fuel_pre_10n = (t_arr_10n - hms_to_sec(18, 25, 27)) * 1.88
    fsx1_literal = propagate_lnav_track(
        atm,
        t_start=t_arr_10n,
        lat_start=p10["lat"],
        lon_start=p10["lon"],
        dest_lat=p45["lat"],
        dest_lon=p45["lon"],
        fl_cmd=350.0,
        mach_cmd=0.82,
        speed_mode="const_mach",
        mass_start_kg=TOW_1825_KG - fuel_pre_10n,
        fuel_burned_before_start_kg=fuel_pre_10n,
        dt=15.0,
    )
    fsx1_literal["leg1_radar_to_10n_nm"] = round(dist_radar_to_10n_nm, 1)
    fsx1_literal["t_arrive_10n_utc_min_after_1822"] = round((t_arr_10n - RADAR_T_SEC) / 60.0, 1)
    # 18:39:58Z BFO if flying NW toward 10N (track ~300T)
    brg_to_10n = initial_bearing_deg(RADAR_LAT_DEG, RADAR_LON_DEG, p10["lat"], p10["lon"])
    ve_nw = (470.0 / MS_TO_KT) * math.sin(math.radians(brg_to_10n))
    vn_nw = (470.0 / MS_TO_KT) * math.cos(math.radians(brg_to_10n))
    bfo_1839_nw = predict_bfo_hz(float(BFO_CRUISE_TIMES_SEC[0]), 7.72, 94.36, 35000.0, ve_nw, vn_nw, 0.0)
    fsx1_literal["bfo_1839_res_hz"] = round(bfo_1839_nw - float(BFO_CRUISE_OBS_HZ[0]), 1)

    # Scenario FSX-2: LNAV to 45S1 (-45.0852, 104.1455) from optimal 19:41Z Arc-2 crossing
    fsx2_45s1_lrc = optimize_1941_to_destination(atm, p45["lat"], p45["lon"], fl_fixed=350.0, speed_mode="lrc")
    fsx2_45s1_free = optimize_1941_to_destination(atm, p45["lat"], p45["lon"], fl_fixed=None, speed_mode="const_mach")

    # Scenario FSX-3: LNAV to McMurdo NZPG (-77.9633, 166.5250) from optimal 19:41Z Arc-2 crossing
    fsx3_nzpg_lrc = optimize_1941_to_destination(atm, NZPG_LAT, NZPG_LON, fl_fixed=350.0, speed_mode="lrc")

    # Scenario FSX-4: Zero-loiter turn at IGOGU (18:39:27Z, 7.69N, 94.42E) -> LNAV directly to 45S1
    fuel_to_1839 = (IGOGU_TURN_T_SEC - hms_to_sec(18, 25, 27)) * 1.92
    fsx4_igogu_to_45s1 = propagate_lnav_track(
        atm,
        t_start=IGOGU_TURN_T_SEC,
        lat_start=IGOGU_TURN_LAT,
        lon_start=IGOGU_TURN_LON,
        dest_lat=p45["lat"],
        dest_lon=p45["lon"],
        fl_cmd=325.0,
        mach_cmd=0.815,
        speed_mode="const_mach",
        mass_start_kg=TOW_1825_KG - fuel_to_1839,
        fuel_burned_before_start_kg=fuel_to_1839,
        dt=15.0,
    )

    # Scenario FSX-5: FSX terminal heading rule (178.2T / 180.0T South Pole NZSP) from optimal 19:41Z Arc-2
    fsx5_nzsp_lrc = optimize_1941_to_destination(atm, NZSP_LAT, NZSP_LON, fl_fixed=350.0, speed_mode="lrc")
    fsx5_nzsp_free = optimize_1941_to_destination(atm, NZSP_LAT, NZSP_LON, fl_fixed=None, speed_mode="const_mach")

    # Compare against verified Fork A (34.5S–35.6S) & Zero-Loiter (37.36S) benchmarks from Worker 10
    benchmarks = {
        "fork_a_345s_igogu_hold": {
            "lat_arc7": -34.50, "lon_arc7": 93.622, "bto_rms_2_7_us": 29.3,
            "bfo_rms_7_hz": 4.4, "fuel_margin_kg": -30, "track_deg": 180.1,
        },
        "fork_a_356s_igogu_hold": {
            "lat_arc7": -35.60, "lon_arc7": 92.164, "bto_rms_2_7_us": 27.0,
            "bfo_rms_7_hz": 3.7, "fuel_margin_kg": 11, "track_deg": 182.1,
        },
        "zero_loiter_3736s": {
            "lat_arc7": -37.36, "lon_arc7": 89.459, "bto_rms_2_7_us": 27.5,
            "bfo_rms_7_hz": 4.6, "fuel_margin_kg": 11, "track_deg": 185.9,
        },
    }

    # Distance from each FSX Arc-7 crossing to Fork A (34.5S, 93.62E) and Zero-Loiter (37.36S, 89.46E)
    for label, scen in [
        ("fsx1_literal_10n_to_45s1", fsx1_literal),
        ("fsx2_arc2_to_45s1_lrc", fsx2_45s1_lrc),
        ("fsx2_arc2_to_45s1_free", fsx2_45s1_free),
        ("fsx3_arc2_to_nzpg_lrc", fsx3_nzpg_lrc),
        ("fsx4_igogu_direct_to_45s1", fsx4_igogu_to_45s1),
        ("fsx5_arc2_to_nzsp_lrc", fsx5_nzsp_lrc),
        ("fsx5_arc2_to_nzsp_free", fsx5_nzsp_free),
    ]:
        scen["dist_to_fork_a_345s_nm"] = round(
            haversine_nm(scen["lat_arc7"], scen["lon_arc7"], -34.50, 93.622), 1
        )
        scen["dist_to_zero_loiter_3736s_nm"] = round(
            haversine_nm(scen["lat_arc7"], scen["lon_arc7"], -37.36, 89.459), 1
        )

    terminal = audit_terminal_descent_bfo()

    return {
        "fsx_waypoints": FSX_WAYPOINTS,
        "geometry_audit": geom,
        "propagated_tracks_ncep_20140308": {
            "fsx1_literal_10n_to_45s1": fsx1_literal,
            "fsx2_arc2_to_45s1_lrc": fsx2_45s1_lrc,
            "fsx2_arc2_to_45s1_free": fsx2_45s1_free,
            "fsx3_arc2_to_nzpg_lrc": fsx3_nzpg_lrc,
            "fsx4_igogu_direct_to_45s1": fsx4_igogu_to_45s1,
            "fsx5_arc2_to_nzsp_lrc": fsx5_nzsp_lrc,
            "fsx5_arc2_to_nzsp_free": fsx5_nzsp_free,
        },
        "swarm_benchmarks": benchmarks,
        "terminal_descent_audit": terminal,
    }


if __name__ == "__main__":
    import json

    out = run_part_b()
    print(json.dumps(out, indent=2))
