from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from b777_fuel import (  # noqa: E402
    DEFAULT_B777,
    G0,
    MS_TO_KT,
    NM_TO_M,
    B777_200ER_Params,
    RealAtmosphere2014,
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

from fork_a_kinematics import (  # noqa: E402
    DetailedTrajectoryResult,
    _assemble_result,
    fuel_flow_with_bank,
    great_circle_bearing_deg,
    sec_to_hms_str,
)

VIIRS_T_SEC = hms_to_sec(18, 55, 37)

VIIRS_LAT_DEG = 5.357

VIIRS_LON_DEG = 94.208

VIIRS_PIXEL_RADIUS_NM = 0.405  # ~750 m VIIRS DNB nadir pixel width

def _ang_diff_deg(target_deg: float, current_deg: float) -> float:
    """Signed shortest angular difference target - current in (-180, 180]."""
    return float(((target_deg - current_deg + 180.0) % 360.0) - 180.0)

def simulate_smooth_bank_hold(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    t_hold_start_sec: float,
    hold_dur_min: float,
    pre_track_deg: float,
    hold_axis_deg: float,
    straight_leg_min: float,
    turn_dir: float,
    cruise_fl: float,
    cruise_mach: float,
    steer_deg: float,
    steering_mode: str = "const_true_track",
    max_bank_deg: float = 25.0,
    init_lat: float = RADAR_LAT_DEG,
    init_lon: float = RADAR_LON_DEG,
    params: B777_200ER_Params = DEFAULT_B777,
    return_trace: bool = False,
    dt_early_sec: float = 5.0,
    dt_late_sec: float = 30.0,
) -> Tuple[DetailedTrajectoryResult, Dict]:
    """Kinematically EXACT smooth <=25 deg-bank B777 autopilot hold integrator.

    ZERO instantaneous heading jumps:
      - Pre-hold: straight on `pre_track_deg` at FL350, M0.84.
      - Entry transition: smooth <=max_bank_deg turn from `pre_track_deg` to `hold_axis_deg`.
      - Racetrack hold: alternating straight legs (`straight_leg_min`) and smooth 180 deg turns
        at exact bank-limited turn rate omega = g * tan(max_bank_deg) / TAS (~1.05 deg/s, R ~7.4 NM),
        with turn direction `turn_dir` (+1 = right/CW, -1 = left/CCW).
      - Exit transition: at `t_hold_end_sec`, smooth <=max_bank_deg turn onto `steer_deg`.
      - Cruise: steady `cruise_fl, cruise_mach` to 00:19:29 UTC.
    """
    t_start = RADAR_T_SEC
    t_arc1 = float(BTO_ARC_TIMES_SEC[0])
    t_arc2 = float(BTO_ARC_TIMES_SEC[1])
    t_end = float(BTO_ARC_TIMES_SEC[-1])
    t_hold_end_sec = t_hold_start_sec + hold_dur_min * 60.0

    # Fine step through 19:41:03Z (including all turns), coarser step during steady cruise
    early_times = np.arange(t_start, t_arc2, dt_early_sec, dtype=np.float64)
    late_times = np.arange(t_arc2, t_end, dt_late_sec, dtype=np.float64)
    all_times = np.unique(np.concatenate([
        early_times,
        late_times,
        np.array([t_hold_start_sec, t_hold_end_sec, VIIRS_T_SEC, t_end]),
        BTO_ARC_TIMES_SEC,
        BFO_CRUISE_TIMES_SEC,
    ]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end)]

    lat = init_lat
    lon = init_lon
    trk_cur = pre_track_deg % 360.0
    mass_kg = params.mass_1825_kg + 352.0
    fuel_burned_since_1825 = 0.0
    usable_fuel = params.usable_fuel_1825_kg
    exhaustion_t: Optional[float] = None

    hold_entry_lat, hold_entry_lon = lat, lon
    hold_entry_recorded = False
    turn_lat, turn_lon = lat, lon
    turn_recorded = False
    lat_arc2, lon_arc2 = 0.0, 0.0
    viirs_lat, viirs_lon = 0.0, 0.0

    # Racetrack sub-state machine inside hold
    # states: "entry_turn" -> "leg1" -> "turn1" -> "leg2" -> "turn2" -> "leg1" ...
    hold_substate = "entry_turn"
    leg_timer = 0.0
    turn_accum_deg = 0.0
    straight_leg_s = max(straight_leg_min, 0.5) * 60.0

    bto_pred = np.zeros(len(BTO_ARC_TIMES_SEC), dtype=np.float64)
    bfo_pred = np.zeros(len(BFO_CRUISE_TIMES_SEC), dtype=np.float64)
    bto_map = {float(t): i for i, t in enumerate(BTO_ARC_TIMES_SEC)}
    bfo_map = {float(t): i for i, t in enumerate(BFO_CRUISE_TIMES_SEC)}

    sum_tas = sum_gs = sum_tw = sum_disa = sum_dt_cruise = 0.0
    air_dist_nm = gnd_dist_nm = 0.0
    max_bank_used = 0.0
    min_viirs_hold_nm = 1e9

    trace_pts: List[Tuple[float, float, float, float, str]] = []

    tan_bank_max = np.tan(np.deg2rad(max_bank_deg))
    sign_dir = 1.0 if turn_dir >= 0.0 else -1.0

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        if (not hold_entry_recorded) and (t_cur >= t_hold_start_sec - 1e-6):
            hold_entry_lat, hold_entry_lon = lat, lon
            hold_entry_recorded = True
        if (not turn_recorded) and (t_cur >= t_hold_end_sec - 1e-6):
            turn_lat, turn_lon = lat, lon
            turn_recorded = True

        if t_cur < t_hold_start_sec - 1e-6:
            fl_cur, m_cur = 350.0, 0.84
            phase = "pre"
        elif t_cur < t_hold_end_sec - 1e-6:
            fl_cur, m_cur = cruise_fl, cruise_mach
            phase = "hold"
        else:
            fl_cur, m_cur = cruise_fl, cruise_mach
            phase = "cruise"

        u_ms, v_ms, T_k, disa_c = atm.sample(t_cur, fl_cur, lat, lon)
        # First estimate TAS at level flight to get bank-limited turn rate
        aero0 = fuel_flow_with_bank(mass_kg, fl_cur, m_cur, T_k, 0.0, params)
        tas_ms = aero0["tas_ms"]
        omega_max_deg_s = float(np.rad2deg((G0 * tan_bank_max) / max(tas_ms, 50.0)))

        # Determine bank angle for current step
        dt_next = float(all_times[idx + 1] - t_cur) if idx < len(all_times) - 1 else 0.0
        dtrk_step = 0.0
        bank_cur = 0.0

        if phase == "pre":
            bank_cur = 0.0
        elif phase == "hold":
            if hold_substate == "entry_turn":
                diff = _ang_diff_deg(hold_axis_deg, trk_cur)
                max_step = omega_max_deg_s * dt_next
                if abs(diff) <= max_step + 1e-6:
                    dtrk_step = diff
                    if dt_next > 1e-6 and abs(diff) > 1e-4:
                        omega_req = np.deg2rad(abs(diff) / dt_next)
                        bank_cur = float(np.rad2deg(np.arctan((tas_ms * omega_req) / G0)))
                    hold_substate = "leg1"
                    leg_timer = 0.0
                else:
                    dtrk_step = np.sign(diff) * max_step
                    bank_cur = max_bank_deg
            elif hold_substate in ("leg1", "leg2"):
                bank_cur = 0.0
                leg_timer += dt_next
                if leg_timer >= straight_leg_s - 1e-6:
                    hold_substate = "turn1" if hold_substate == "leg1" else "turn2"
                    turn_accum_deg = 0.0
            elif hold_substate in ("turn1", "turn2"):
                rem = 180.0 - turn_accum_deg
                max_step = omega_max_deg_s * dt_next
                if rem <= max_step + 1e-6:
                    dtrk_step = sign_dir * rem
                    if dt_next > 1e-6 and rem > 1e-4:
                        omega_req = np.deg2rad(rem / dt_next)
                        bank_cur = float(np.rad2deg(np.arctan((tas_ms * omega_req) / G0)))
                    hold_substate = "leg2" if hold_substate == "turn1" else "leg1"
                    leg_timer = 0.0
                else:
                    dtrk_step = sign_dir * max_step
                    bank_cur = max_bank_deg
                    turn_accum_deg += max_step
        else:
            # Smooth exit turn onto cruise track
            if steering_mode == "great_circle":
                target_trk = great_circle_bearing_deg(lat, lon, turn_lat, turn_lon, steer_deg)
            else:
                target_trk = steer_deg
            diff = _ang_diff_deg(target_trk, trk_cur)
            max_step = omega_max_deg_s * dt_next
            if abs(diff) <= max_step + 1e-6:
                dtrk_step = diff
                if dt_next > 1e-6 and abs(diff) > 0.2:
                    omega_req = np.deg2rad(abs(diff) / dt_next)
                    bank_cur = float(np.rad2deg(np.arctan((tas_ms * omega_req) / G0)))
            else:
                dtrk_step = np.sign(diff) * max_step
                bank_cur = max_bank_deg

        max_bank_used = max(max_bank_used, bank_cur)
        aero = fuel_flow_with_bank(mass_kg, fl_cur, m_cur, T_k, bank_cur, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)
        ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
            "const_true_track", trk_cur, tas_ms, u_ms, v_ms, decl
        )

        if abs(t_cur - t_arc2) < 1e-6:
            lat_arc2, lon_arc2 = lat, lon
        if abs(t_cur - VIIRS_T_SEC) < 1e-6:
            viirs_lat, viirs_lon = lat, lon
        if phase == "hold":
            d_v = haversine_nm(lat, lon, VIIRS_LAT_DEG, VIIRS_LON_DEG)
            if d_v < min_viirs_hold_nm:
                min_viirs_hold_nm = d_v
        if return_trace and t_cur <= t_arc2 + 1e-6:
            trace_pts.append((t_cur, lat, lon, fl_cur, phase))

        if t_cur in bto_map:
            bto_pred[bto_map[t_cur]] = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
        if t_cur in bfo_map:
            bfo_pred[bfo_map[t_cur]] = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)

        if idx == len(all_times) - 1:
            break

        # Advance midpoint heading and position
        trk_mid = (trk_cur + 0.5 * dtrk_step) % 360.0
        ve_m, vn_m, _ = _ground_vel_from_steering(
            "const_true_track", trk_mid, tas_ms, u_ms, v_ms, decl
        )
        dlat_rad = (vn_m * dt_next) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_m * dt_next) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))

        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)
        trk_cur = (trk_cur + dtrk_step) % 360.0

        dfuel = aero["ff_kg_s"] * dt_next
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - dfuel)

        if t_cur >= t_arc1 - 1e-6:
            fuel_burned_since_1825 += dfuel
            if exhaustion_t is None and fuel_burned_since_1825 >= usable_fuel:
                overshoot = fuel_burned_since_1825 - usable_fuel
                exhaustion_t = t_cur + dt_next - overshoot / max(aero["ff_kg_s"], 1e-9)
            gs_ms = float(np.hypot(ve_m, vn_m))
            sum_tas += tas_ms * dt_next
            sum_gs += gs_ms * dt_next
            sum_tw += tw_ms * dt_next
            sum_disa += disa_c * dt_next
            sum_dt_cruise += dt_next
            air_dist_nm += (tas_ms * dt_next) / NM_TO_M
            gnd_dist_nm += (gs_ms * dt_next) / NM_TO_M

    viirs_miss_nm = float(haversine_nm(viirs_lat, viirs_lon, VIIRS_LAT_DEG, VIIRS_LON_DEG))
    res = _assemble_result(
        family="Smooth25deg_Hold",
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
            "straight_leg_min": float(straight_leg_min),
            "turn_dir": float(sign_dir),
            "max_bank_deg": float(max_bank_deg),
            "max_bank_used_deg": float(max_bank_used),
            "viirs_1855_lat": float(viirs_lat),
            "viirs_1855_lon": float(viirs_lon),
            "viirs_1855_miss_nm": float(viirs_miss_nm),
            "viirs_min_hold_nm": float(min_viirs_hold_nm),
        },
    )
    meta = {"trace": trace_pts, "viirs_miss_nm": viirs_miss_nm}
    return res, meta


import numpy as np
