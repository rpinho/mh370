"""MH370 Wave 2 Worker 2: Fork A (34.5S-35.6S) Late-FMT & Loiter Joint Trajectory,
BTO/BFO, and Fuel-Exhaustion Reconciliation Engine.

Reuses Worker 8's exact real 2014-03-07/08 NOAA/NCEP Reanalysis 1 atmosphere,
Boeing 777-200ER / Trent 892B-17 aerodynamics & TSFC, IGRF-2014 declination,
and Inmarsat 3F1 Hermite ephemeris BTO/BFO forward model.

Implements:
  - Family 0: Zero-loiter straight autopilot baseline (37.36S and Fork A reference)
  - Family 1: Late Final Major Turn (FMT 18:45-19:25 UTC along NW airway N571/MEKAR/NILAM/BEDAX)
  - Family 2: Holding / Loiter Loop (18:25-19:35 UTC racetrack/orbit with 25-deg bank load factor)
  - Family 3: Mid-Flight Speed/Altitude Change (no 18:25-19:41 loiter; single-FL & two-segment)
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import numpy as np

# Reuse Worker 8's verified physics modules without duplication
WORKER8_DIR = Path(__file__).resolve().parent.parent / "08_fuel_wind_envelope"
if str(WORKER8_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER8_DIR))

from b777_fuel import (  # noqa: E402
    DEFAULT_B777,
    GAMMA_AIR,
    G0,
    MS_TO_KT,
    NM_TO_M,
    R_AIR,
    B777_200ER_Params,
    RealAtmosphere2014,
    drag_polar,
    fuel_flow_kg_s,
    isa_atmosphere,
)
from trajectory_bto import (  # noqa: E402
    BFO_CRUISE_OBS_HZ,
    BFO_CRUISE_SIGMAS_HZ,
    BFO_CRUISE_TIMES_SEC,
    BTO_ARC_NAMES,
    BTO_ARC_OBS_US,
    BTO_ARC_SIGMAS_US,
    BTO_ARC_TIMES_SEC,
    R_EARTH_MEAN_KM,
    RADAR_INIT_TRACK_DEG,
    RADAR_LAT_DEG,
    RADAR_LON_DEG,
    RADAR_T_SEC,
    IGRF2014Declination,
    _ground_vel_from_steering,
    arc_lon_for_lat,
    haversine_nm,
    hms_to_sec,
    predict_bfo_hz,
    predict_bto_us,
)


def sec_to_hms_str(t_sec: Optional[float]) -> Optional[str]:
    if t_sec is None:
        return None
    day = int(t_sec // 86400)
    rem = t_sec - day * 86400
    h = int(rem // 3600)
    m = int((rem % 3600) // 60)
    s = rem % 60
    prefix = "08T" if day >= 1 else "07T"
    return f"{prefix}{h:02d}:{m:02d}:{s:04.1f}Z"


def fuel_flow_with_bank(
    mass_kg: float,
    fl: float,
    mach: float,
    T_amb_k: float,
    bank_deg: float = 0.0,
    p: B777_200ER_Params = DEFAULT_B777,
) -> Dict[str, float]:
    """Level-flight or banked-turn B777-200ER fuel flow (load factor n = 1/cos(bank))."""
    if abs(bank_deg) < 1e-6:
        return fuel_flow_kg_s(mass_kg, fl, mach, T_amb_k, p)

    P_pa, T_isa_k, _, _ = isa_atmosphere(fl * 100.0)
    rho = P_pa / (R_AIR * T_amb_k)
    a_ms = np.sqrt(GAMMA_AIR * R_AIR * T_amb_k)
    tas_ms = mach * a_ms
    q_pa = 0.5 * rho * tas_ms * tas_ms

    load_factor = 1.0 / max(np.cos(np.deg2rad(bank_deg)), 0.5)
    weight_n = mass_kg * G0 * load_factor
    cl = weight_n / (q_pa * p.wing_area_m2)
    cd, l_over_d = drag_polar(cl, mach, p)
    thrust_n = q_pa * p.wing_area_m2 * cd

    sfc = (
        p.sfc_ref_kg_ns
        * (1.0 + p.sfc_mach_slope * (mach - 0.84))
        * np.sqrt(T_amb_k / p.t_ref_k)
        * p.age_factor
    )
    ff_kg_s = thrust_n * sfc
    return {
        "tas_ms": float(tas_ms),
        "tas_kt": float(tas_ms * MS_TO_KT),
        "cl": float(cl),
        "cd": float(cd),
        "l_over_d": float(l_over_d),
        "ff_kg_s": float(ff_kg_s),
        "ff_kg_hr": float(ff_kg_s * 3600.0),
        "delta_isa_c": float(T_amb_k - T_isa_k),
    }


def great_circle_bearing_deg(
    lat_cur_deg: float,
    lon_cur_deg: float,
    lat_ref_deg: float,
    lon_ref_deg: float,
    init_bearing_deg: float,
) -> float:
    """Instantaneous true track along the great circle defined by (lat_ref, lon_ref, init_bearing).

    Uses Clairaut's relation: cos(lat) * sin(azimuth) = cos(lat_ref) * sin(init_bearing).
    """
    lat_r = np.deg2rad(lat_ref_deg)
    lat_c = np.deg2rad(lat_cur_deg)
    az0 = np.deg2rad(init_bearing_deg)
    sin_az = np.clip((np.cos(lat_r) * np.sin(az0)) / max(np.cos(lat_c), 1e-6), -1.0, 1.0)
    # Preserve north/south hemisphere of bearing (southbound: cos(az) <= 0)
    if np.cos(az0) <= 0.0:
        az = np.pi - np.arcsin(sin_az)
    else:
        az = np.arcsin(sin_az)
    return float(np.rad2deg(az) % 360.0)


@dataclass
class DetailedTrajectoryResult:
    family: str
    steering_mode: str
    turn_time_sec: float
    turn_lat: float
    turn_lon: float
    lat_arc2: float
    lon_arc2: float
    lat_arc7: float
    lon_arc7: float
    cruise_fl: float
    cruise_mach: float
    steer_deg: float
    fuel_burned_kg: float
    fuel_margin_kg: float
    fuel_exhaustion_t_sec: Optional[float]
    bto_pred_us: np.ndarray
    bto_res_us: np.ndarray
    bto_rms_arcs2_7_us: float
    bto_rms_all7_us: float
    bto_chi2_arcs2_7: float
    bfo_pred_hz: np.ndarray
    bfo_res_hz: np.ndarray
    bfo_rms_all7_hz: float
    bfo_rms_cruise6_hz: float
    bfo_1839_res_hz: float
    bfo_chi2_all7: float
    bfo_chi2_cruise6: float
    mean_tas_kt: float
    mean_gs_kt: float
    mean_tailwind_kt: float
    mean_disa_c: float
    air_dist_nm: float
    gnd_dist_nm: float
    extra: Dict[str, float]


def _assemble_result(
    family: str,
    steering_mode: str,
    turn_time_sec: float,
    turn_lat: float,
    turn_lon: float,
    lat_arc2: float,
    lon_arc2: float,
    lat_arc7: float,
    lon_arc7: float,
    cruise_fl: float,
    cruise_mach: float,
    steer_deg: float,
    fuel_burned_since_1825: float,
    usable_fuel: float,
    exhaustion_t: Optional[float],
    bto_pred: np.ndarray,
    bfo_pred: np.ndarray,
    sum_tas: float,
    sum_gs: float,
    sum_tw: float,
    sum_disa: float,
    sum_dt_cruise: float,
    air_dist_nm: float,
    gnd_dist_nm: float,
    extra: Dict[str, float],
) -> DetailedTrajectoryResult:
    bto_res = bto_pred - BTO_ARC_OBS_US
    bfo_res = bfo_pred - BFO_CRUISE_OBS_HZ

    bto_rms_2_7 = float(np.sqrt(np.mean(bto_res[1:] ** 2)))
    bto_rms_all7 = float(np.sqrt(np.mean(bto_res ** 2)))
    bto_chi2_2_7 = float(np.sum((bto_res[1:] / BTO_ARC_SIGMAS_US[1:]) ** 2))

    bfo_rms_all7 = float(np.sqrt(np.mean(bfo_res ** 2)))
    bfo_rms_cruise6 = float(np.sqrt(np.mean(bfo_res[1:] ** 2)))
    bfo_chi2_all7 = float(np.sum((bfo_res / BFO_CRUISE_SIGMAS_HZ) ** 2))
    bfo_chi2_cruise6 = float(np.sum((bfo_res[1:] / BFO_CRUISE_SIGMAS_HZ[1:]) ** 2))

    return DetailedTrajectoryResult(
        family=family,
        steering_mode=steering_mode,
        turn_time_sec=float(turn_time_sec),
        turn_lat=float(turn_lat),
        turn_lon=float(turn_lon),
        lat_arc2=float(lat_arc2),
        lon_arc2=float(lon_arc2),
        lat_arc7=float(lat_arc7),
        lon_arc7=float(lon_arc7),
        cruise_fl=float(cruise_fl),
        cruise_mach=float(cruise_mach),
        steer_deg=float(steer_deg),
        fuel_burned_kg=float(fuel_burned_since_1825),
        fuel_margin_kg=float(usable_fuel - fuel_burned_since_1825),
        fuel_exhaustion_t_sec=exhaustion_t,
        bto_pred_us=bto_pred,
        bto_res_us=bto_res,
        bto_rms_arcs2_7_us=bto_rms_2_7,
        bto_rms_all7_us=bto_rms_all7,
        bto_chi2_arcs2_7=bto_chi2_2_7,
        bfo_pred_hz=bfo_pred,
        bfo_res_hz=bfo_res,
        bfo_rms_all7_hz=bfo_rms_all7,
        bfo_rms_cruise6_hz=bfo_rms_cruise6,
        bfo_1839_res_hz=float(bfo_res[0]),
        bfo_chi2_all7=bfo_chi2_all7,
        bfo_chi2_cruise6=bfo_chi2_cruise6,
        mean_tas_kt=float((sum_tas / sum_dt_cruise) * MS_TO_KT),
        mean_gs_kt=float((sum_gs / sum_dt_cruise) * MS_TO_KT),
        mean_tailwind_kt=float((sum_tw / sum_dt_cruise) * MS_TO_KT),
        mean_disa_c=float(sum_disa / sum_dt_cruise),
        air_dist_nm=float(air_dist_nm),
        gnd_dist_nm=float(gnd_dist_nm),
        extra=extra,
    )


def simulate_late_fmt(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    t_fmt_sec: float,
    pre_track_deg: float,
    cruise_fl: float,
    cruise_mach: float,
    steer_deg: float,
    steering_mode: str = "const_true_track",
    pre_fl: float = 350.0,
    pre_mach: float = 0.84,
    params: B777_200ER_Params = DEFAULT_B777,
    dt_sec: float = 30.0,
    family_name: str = "Family1_LateFMT",
) -> DetailedTrajectoryResult:
    """Integrate Family 0 (early FMT) or Family 1 (Late FMT 18:45-19:25 UTC along NW airway)."""
    t_start = RADAR_T_SEC
    t_arc1 = float(BTO_ARC_TIMES_SEC[0])
    t_arc2 = float(BTO_ARC_TIMES_SEC[1])
    t_end = float(BTO_ARC_TIMES_SEC[-1])

    base_times = np.arange(t_start, t_end, dt_sec, dtype=np.float64)
    all_times = np.unique(np.concatenate([
        base_times,
        np.array([t_fmt_sec, t_end]),
        BTO_ARC_TIMES_SEC,
        BFO_CRUISE_TIMES_SEC,
    ]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end)]

    lat = RADAR_LAT_DEG
    lon = RADAR_LON_DEG
    mass_kg = params.mass_1825_kg + 352.0
    fuel_burned_since_1825 = 0.0
    usable_fuel = params.usable_fuel_1825_kg
    exhaustion_t: Optional[float] = None

    turn_lat, turn_lon = lat, lon
    turn_recorded = False
    lat_arc2, lon_arc2 = 0.0, 0.0

    bto_pred = np.zeros(len(BTO_ARC_TIMES_SEC), dtype=np.float64)
    bfo_pred = np.zeros(len(BFO_CRUISE_TIMES_SEC), dtype=np.float64)
    bto_map = {float(t): i for i, t in enumerate(BTO_ARC_TIMES_SEC)}
    bfo_map = {float(t): i for i, t in enumerate(BFO_CRUISE_TIMES_SEC)}

    sum_tas = sum_gs = sum_tw = sum_disa = sum_dt_cruise = 0.0
    air_dist_nm = gnd_dist_nm = 0.0

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        if (not turn_recorded) and (t_cur >= t_fmt_sec - 1e-6):
            turn_lat, turn_lon = lat, lon
            turn_recorded = True

        in_pre = t_cur < t_fmt_sec - 1e-6
        fl_cur = pre_fl if in_pre else cruise_fl
        m_cur = pre_mach if in_pre else cruise_mach

        u_ms, v_ms, T_k, disa_c = atm.sample(t_cur, fl_cur, lat, lon)
        aero = fuel_flow_kg_s(mass_kg, fl_cur, m_cur, T_k, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)

        if in_pre:
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", pre_track_deg, tas_ms, u_ms, v_ms, decl
            )
        elif steering_mode == "great_circle":
            gc_trk = great_circle_bearing_deg(lat, lon, turn_lat, turn_lon, steer_deg)
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", gc_trk, tas_ms, u_ms, v_ms, decl
            )
        else:
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                steering_mode, steer_deg, tas_ms, u_ms, v_ms, decl
            )

        if abs(t_cur - t_arc2) < 1e-6:
            lat_arc2, lon_arc2 = lat, lon
        if t_cur in bto_map:
            bto_pred[bto_map[t_cur]] = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
        if t_cur in bfo_map:
            bfo_pred[bfo_map[t_cur]] = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)

        if idx == len(all_times) - 1:
            break

        dt = float(all_times[idx + 1] - t_cur)
        dlat_rad = (vn_ms * dt) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_ms * dt) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))

        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)

        dfuel = aero["ff_kg_s"] * dt
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - dfuel)

        if t_cur >= t_arc1 - 1e-6:
            fuel_burned_since_1825 += dfuel
            if exhaustion_t is None and fuel_burned_since_1825 >= usable_fuel:
                overshoot = fuel_burned_since_1825 - usable_fuel
                exhaustion_t = t_cur + dt - overshoot / max(aero["ff_kg_s"], 1e-9)
            gs_ms = float(np.hypot(ve_ms, vn_ms))
            sum_tas += tas_ms * dt
            sum_gs += gs_ms * dt
            sum_tw += tw_ms * dt
            sum_disa += disa_c * dt
            sum_dt_cruise += dt
            air_dist_nm += (tas_ms * dt) / NM_TO_M
            gnd_dist_nm += (gs_ms * dt) / NM_TO_M

    return _assemble_result(
        family=family_name,
        steering_mode=steering_mode,
        turn_time_sec=t_fmt_sec,
        turn_lat=turn_lat,
        turn_lon=turn_lon,
        lat_arc2=lat_arc2,
        lon_arc2=lon_arc2,
        lat_arc7=lat,
        lon_arc7=lon,
        cruise_fl=cruise_fl,
        cruise_mach=cruise_mach,
        steer_deg=steer_deg,
        fuel_burned_since_1825=fuel_burned_since_1825,
        usable_fuel=usable_fuel,
        exhaustion_t=exhaustion_t,
        bto_pred=bto_pred,
        bfo_pred=bfo_pred,
        sum_tas=sum_tas,
        sum_gs=sum_gs,
        sum_tw=sum_tw,
        sum_disa=sum_disa,
        sum_dt_cruise=sum_dt_cruise,
        air_dist_nm=air_dist_nm,
        gnd_dist_nm=gnd_dist_nm,
        extra={
            "pre_track_deg": float(pre_track_deg),
            "pre_fl": float(pre_fl),
            "pre_mach": float(pre_mach),
        },
    )


def simulate_holding_loiter(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    t_hold_start_sec: float,
    hold_dur_min: float,
    pre_track_deg: float,
    hold_axis_deg: float,
    cruise_fl: float,
    cruise_mach: float,
    steer_deg: float,
    steering_mode: str = "const_true_track",
    hold_fl: Optional[float] = None,
    hold_mach: Optional[float] = None,
    hold_bank_deg: float = 25.0,
    circuit_period_min: float = 5.0,
    params: B777_200ER_Params = DEFAULT_B777,
    dt_sec: float = 20.0,
) -> DetailedTrajectoryResult:
    """Integrate Family 2: Racetrack holding / loiter loop near Banda Aceh / NILAM / BEDAX.

    Racetrack circuit (default 5.0 min period):
      - 0.0 to 1.5 min: straight leg along `hold_axis_deg` (southbound if ~180 deg)
      - 1.5 to 2.5 min: 180-deg banked turn (bank_deg=25 deg, load factor n=1/cos(25))
      - 2.5 to 4.0 min: opposite straight leg along `hold_axis_deg + 180 deg`
      - 4.0 to 5.0 min: 180-deg banked turn back to `hold_axis_deg`
    """
    t_start = RADAR_T_SEC
    t_arc1 = float(BTO_ARC_TIMES_SEC[0])
    t_arc2 = float(BTO_ARC_TIMES_SEC[1])
    t_end = float(BTO_ARC_TIMES_SEC[-1])
    t_hold_end_sec = t_hold_start_sec + hold_dur_min * 60.0

    h_fl = cruise_fl if hold_fl is None else hold_fl
    h_mach = cruise_mach if hold_mach is None else hold_mach
    period_s = circuit_period_min * 60.0

    # Use finer dt during the hold so racetrack turns are integrated smoothly
    hold_times = np.arange(t_hold_start_sec, t_hold_end_sec, 10.0, dtype=np.float64)
    base_times = np.arange(t_start, t_end, dt_sec, dtype=np.float64)
    all_times = np.unique(np.concatenate([
        base_times,
        hold_times,
        np.array([t_hold_start_sec, t_hold_end_sec, t_end]),
        BTO_ARC_TIMES_SEC,
        BFO_CRUISE_TIMES_SEC,
    ]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end)]

    lat = RADAR_LAT_DEG
    lon = RADAR_LON_DEG
    mass_kg = params.mass_1825_kg + 352.0
    fuel_burned_since_1825 = 0.0
    usable_fuel = params.usable_fuel_1825_kg
    exhaustion_t: Optional[float] = None

    hold_entry_lat, hold_entry_lon = lat, lon
    hold_entry_recorded = False
    turn_lat, turn_lon = lat, lon
    turn_recorded = False
    lat_arc2, lon_arc2 = 0.0, 0.0

    bto_pred = np.zeros(len(BTO_ARC_TIMES_SEC), dtype=np.float64)
    bfo_pred = np.zeros(len(BFO_CRUISE_TIMES_SEC), dtype=np.float64)
    bto_map = {float(t): i for i, t in enumerate(BTO_ARC_TIMES_SEC)}
    bfo_map = {float(t): i for i, t in enumerate(BFO_CRUISE_TIMES_SEC)}

    sum_tas = sum_gs = sum_tw = sum_disa = sum_dt_cruise = 0.0
    air_dist_nm = gnd_dist_nm = 0.0

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        if (not hold_entry_recorded) and (t_cur >= t_hold_start_sec - 1e-6):
            hold_entry_lat, hold_entry_lon = lat, lon
            hold_entry_recorded = True
        if (not turn_recorded) and (t_cur >= t_hold_end_sec - 1e-6):
            turn_lat, turn_lon = lat, lon
            turn_recorded = True

        if t_cur < t_hold_start_sec - 1e-6:
            fl_cur, m_cur, bank_cur = 350.0, 0.84, 0.0
            phase = "pre"
        elif t_cur < t_hold_end_sec - 1e-6:
            fl_cur, m_cur = h_fl, h_mach
            phase = "hold"
            frac = ((t_cur - t_hold_start_sec) % period_s) / period_s
            if frac < 0.30:
                trk_hold = hold_axis_deg
                bank_cur = 0.0
            elif frac < 0.50:
                turn_frac = (frac - 0.30) / 0.20
                trk_hold = (hold_axis_deg + 180.0 * turn_frac) % 360.0
                bank_cur = hold_bank_deg
            elif frac < 0.80:
                trk_hold = (hold_axis_deg + 180.0) % 360.0
                bank_cur = 0.0
            else:
                turn_frac = (frac - 0.80) / 0.20
                trk_hold = (hold_axis_deg + 180.0 + 180.0 * turn_frac) % 360.0
                bank_cur = hold_bank_deg
        else:
            fl_cur, m_cur, bank_cur = cruise_fl, cruise_mach, 0.0
            phase = "cruise"

        u_ms, v_ms, T_k, disa_c = atm.sample(t_cur, fl_cur, lat, lon)
        aero = fuel_flow_with_bank(mass_kg, fl_cur, m_cur, T_k, bank_cur, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)

        if phase == "pre":
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", pre_track_deg, tas_ms, u_ms, v_ms, decl
            )
        elif phase == "hold":
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", trk_hold, tas_ms, u_ms, v_ms, decl
            )
        elif steering_mode == "great_circle":
            gc_trk = great_circle_bearing_deg(lat, lon, turn_lat, turn_lon, steer_deg)
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", gc_trk, tas_ms, u_ms, v_ms, decl
            )
        else:
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                steering_mode, steer_deg, tas_ms, u_ms, v_ms, decl
            )

        if abs(t_cur - t_arc2) < 1e-6:
            lat_arc2, lon_arc2 = lat, lon
        if t_cur in bto_map:
            bto_pred[bto_map[t_cur]] = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
        if t_cur in bfo_map:
            bfo_pred[bfo_map[t_cur]] = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)

        if idx == len(all_times) - 1:
            break

        dt = float(all_times[idx + 1] - t_cur)
        dlat_rad = (vn_ms * dt) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_ms * dt) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))

        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)

        dfuel = aero["ff_kg_s"] * dt
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - dfuel)

        if t_cur >= t_arc1 - 1e-6:
            fuel_burned_since_1825 += dfuel
            if exhaustion_t is None and fuel_burned_since_1825 >= usable_fuel:
                overshoot = fuel_burned_since_1825 - usable_fuel
                exhaustion_t = t_cur + dt - overshoot / max(aero["ff_kg_s"], 1e-9)
            gs_ms = float(np.hypot(ve_ms, vn_ms))
            sum_tas += tas_ms * dt
            sum_gs += gs_ms * dt
            sum_tw += tw_ms * dt
            sum_disa += disa_c * dt
            sum_dt_cruise += dt
            air_dist_nm += (tas_ms * dt) / NM_TO_M
            gnd_dist_nm += (gs_ms * dt) / NM_TO_M

    return _assemble_result(
        family="Family2_HoldLoiter",
        steering_mode=steering_mode,
        turn_time_sec=t_hold_end_sec,
        turn_lat=turn_lat,
        turn_lon=turn_lon,
        lat_arc2=lat_arc2,
        lon_arc2=lon_arc2,
        lat_arc7=lat,
        lon_arc7=lon,
        cruise_fl=cruise_fl,
        cruise_mach=cruise_mach,
        steer_deg=steer_deg,
        fuel_burned_since_1825=fuel_burned_since_1825,
        usable_fuel=usable_fuel,
        exhaustion_t=exhaustion_t,
        bto_pred=bto_pred,
        bfo_pred=bfo_pred,
        sum_tas=sum_tas,
        sum_gs=sum_gs,
        sum_tw=sum_tw,
        sum_disa=sum_disa,
        sum_dt_cruise=sum_dt_cruise,
        air_dist_nm=air_dist_nm,
        gnd_dist_nm=gnd_dist_nm,
        extra={
            "t_hold_start_sec": float(t_hold_start_sec),
            "hold_dur_min": float(hold_dur_min),
            "hold_entry_lat": float(hold_entry_lat),
            "hold_entry_lon": float(hold_entry_lon),
            "pre_track_deg": float(pre_track_deg),
            "hold_axis_deg": float(hold_axis_deg),
            "hold_fl": float(h_fl),
            "hold_mach": float(h_mach),
            "hold_bank_deg": float(hold_bank_deg),
        },
    )


def simulate_midflight_change(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    t_fmt_sec: float,
    fl1: float,
    mach1: float,
    steer1_deg: float,
    t_change_sec: float,
    fl2: float,
    mach2: float,
    steer2_deg: Optional[float] = None,
    steering_mode: str = "const_true_track",
    params: B777_200ER_Params = DEFAULT_B777,
    dt_sec: float = 30.0,
    family_name: str = "Family3_MidFlightChange",
) -> DetailedTrajectoryResult:
    """Integrate Family 3: Early FMT (18:25-18:40 UTC, NO loiter) + mid-flight (FL, Mach[, track]) change."""
    t_start = RADAR_T_SEC
    t_arc1 = float(BTO_ARC_TIMES_SEC[0])
    t_arc2 = float(BTO_ARC_TIMES_SEC[1])
    t_end = float(BTO_ARC_TIMES_SEC[-1])
    s2 = steer1_deg if steer2_deg is None else steer2_deg

    base_times = np.arange(t_start, t_end, dt_sec, dtype=np.float64)
    all_times = np.unique(np.concatenate([
        base_times,
        np.array([t_fmt_sec, t_change_sec, t_end]),
        BTO_ARC_TIMES_SEC,
        BFO_CRUISE_TIMES_SEC,
    ]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end)]

    lat = RADAR_LAT_DEG
    lon = RADAR_LON_DEG
    mass_kg = params.mass_1825_kg + 352.0
    fuel_burned_since_1825 = 0.0
    usable_fuel = params.usable_fuel_1825_kg
    exhaustion_t: Optional[float] = None

    turn_lat, turn_lon = lat, lon
    turn_recorded = False
    chg_lat, chg_lon = lat, lon
    chg_recorded = False
    lat_arc2, lon_arc2 = 0.0, 0.0

    bto_pred = np.zeros(len(BTO_ARC_TIMES_SEC), dtype=np.float64)
    bfo_pred = np.zeros(len(BFO_CRUISE_TIMES_SEC), dtype=np.float64)
    bto_map = {float(t): i for i, t in enumerate(BTO_ARC_TIMES_SEC)}
    bfo_map = {float(t): i for i, t in enumerate(BFO_CRUISE_TIMES_SEC)}

    sum_tas = sum_gs = sum_tw = sum_disa = sum_dt_cruise = 0.0
    air_dist_nm = gnd_dist_nm = 0.0

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        if (not turn_recorded) and (t_cur >= t_fmt_sec - 1e-6):
            turn_lat, turn_lon = lat, lon
            turn_recorded = True
        if (not chg_recorded) and (t_cur >= t_change_sec - 1e-6):
            chg_lat, chg_lon = lat, lon
            chg_recorded = True

        if t_cur < t_fmt_sec - 1e-6:
            fl_cur, m_cur = 350.0, 0.84
            trk_mode = "pre"
        elif t_cur < t_change_sec - 1e-6:
            fl_cur, m_cur = fl1, mach1
            trk_mode = "leg1"
        else:
            fl_cur, m_cur = fl2, mach2
            trk_mode = "leg2"

        u_ms, v_ms, T_k, disa_c = atm.sample(t_cur, fl_cur, lat, lon)
        aero = fuel_flow_kg_s(mass_kg, fl_cur, m_cur, T_k, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)

        if trk_mode == "pre":
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", RADAR_INIT_TRACK_DEG, tas_ms, u_ms, v_ms, decl
            )
        else:
            s_cur = steer1_deg if trk_mode == "leg1" else s2
            if steering_mode == "great_circle":
                ref_la, ref_lo = (turn_lat, turn_lon) if trk_mode == "leg1" else (chg_lat, chg_lon)
                gc_trk = great_circle_bearing_deg(lat, lon, ref_la, ref_lo, s_cur)
                ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                    "const_true_track", gc_trk, tas_ms, u_ms, v_ms, decl
                )
            else:
                ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                    steering_mode, s_cur, tas_ms, u_ms, v_ms, decl
                )

        if abs(t_cur - t_arc2) < 1e-6:
            lat_arc2, lon_arc2 = lat, lon
        if t_cur in bto_map:
            bto_pred[bto_map[t_cur]] = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
        if t_cur in bfo_map:
            bfo_pred[bfo_map[t_cur]] = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)

        if idx == len(all_times) - 1:
            break

        dt = float(all_times[idx + 1] - t_cur)
        dlat_rad = (vn_ms * dt) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_ms * dt) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))

        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)

        dfuel = aero["ff_kg_s"] * dt
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - dfuel)

        if t_cur >= t_arc1 - 1e-6:
            fuel_burned_since_1825 += dfuel
            if exhaustion_t is None and fuel_burned_since_1825 >= usable_fuel:
                overshoot = fuel_burned_since_1825 - usable_fuel
                exhaustion_t = t_cur + dt - overshoot / max(aero["ff_kg_s"], 1e-9)
            gs_ms = float(np.hypot(ve_ms, vn_ms))
            sum_tas += tas_ms * dt
            sum_gs += gs_ms * dt
            sum_tw += tw_ms * dt
            sum_disa += disa_c * dt
            sum_dt_cruise += dt
            air_dist_nm += (tas_ms * dt) / NM_TO_M
            gnd_dist_nm += (gs_ms * dt) / NM_TO_M

    return _assemble_result(
        family=family_name,
        steering_mode=steering_mode,
        turn_time_sec=t_fmt_sec,
        turn_lat=turn_lat,
        turn_lon=turn_lon,
        lat_arc2=lat_arc2,
        lon_arc2=lon_arc2,
        lat_arc7=lat,
        lon_arc7=lon,
        cruise_fl=fl2,
        cruise_mach=mach2,
        steer_deg=steer1_deg,
        fuel_burned_since_1825=fuel_burned_since_1825,
        usable_fuel=usable_fuel,
        exhaustion_t=exhaustion_t,
        bto_pred=bto_pred,
        bfo_pred=bfo_pred,
        sum_tas=sum_tas,
        sum_gs=sum_gs,
        sum_tw=sum_tw,
        sum_disa=sum_disa,
        sum_dt_cruise=sum_dt_cruise,
        air_dist_nm=air_dist_nm,
        gnd_dist_nm=gnd_dist_nm,
        extra={
            "fl1": float(fl1),
            "mach1": float(mach1),
            "t_change_sec": float(t_change_sec),
            "fl2": float(fl2),
            "mach2": float(mach2),
            "steer1_deg": float(steer1_deg),
            "steer2_deg": float(s2),
            "chg_lat": float(chg_lat),
            "chg_lon": float(chg_lon),
        },
    )
