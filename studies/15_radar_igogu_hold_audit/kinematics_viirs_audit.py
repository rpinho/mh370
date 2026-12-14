"""MH370 Wave 3 Worker 1: Military Radar Coverage, Kinematic Continuity,
Smooth <=25 deg-Bank Autopilot Hold, and 18:55:37Z VIIRS DNB Pixel Audit.

Reuses Worker 8 (b777_fuel, trajectory_bto) and Worker 10 (fork_a_kinematics)
verified physics without duplication.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.optimize import differential_evolution, minimize

AUDIT_DIR = Path(__file__).resolve().parent
SWARM_DIR = AUDIT_DIR.parent
WORKER8_DIR = SWARM_DIR / "08_fuel_wind_envelope"
WORKER10_DIR = SWARM_DIR / "10_fork_a_late_fmt_kinematics"

for p in (str(WORKER8_DIR), str(WORKER10_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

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
from radar_horizon import (  # noqa: E402
    NM_TO_KM,
    RADAR_SITES,
    evaluate_radar_point,
    great_circle_km_and_bearing,
)

# Ulich & Bodin VIIRS DNB bright-pixel candidate
VIIRS_T_SEC = hms_to_sec(18, 55, 37)
VIIRS_LAT_DEG = 5.357
VIIRS_LON_DEG = 94.208
VIIRS_PIXEL_RADIUS_NM = 0.405  # ~750 m VIIRS DNB nadir pixel width

# Alternative 18:22:12 UTC radar endpoints reported across MOT / ATSB / Ashton 2015
RADAR_ENDPOINTS: Dict[str, Tuple[float, float]] = {
    "Ashton2015_Worker8_6.50N_96.50E": (6.50, 96.50),
    "MOT_MEKAR_6.65N_96.34E": (6.65, 96.34),
    "ATSB_6.50N_96.35E": (6.50, 96.35),
}

# SDU reboot sequence timestamps (Ashton 2015 Table 3 / ATSB)
T_1825_27 = hms_to_sec(18, 25, 27)
T_1827_04 = hms_to_sec(18, 27, 4)
T_1828_15 = hms_to_sec(18, 28, 15)
T_1839_58 = hms_to_sec(18, 39, 58)
T_1941_03 = hms_to_sec(19, 41, 3)


def _ang_diff_deg(target_deg: float, current_deg: float) -> float:
    """Signed shortest angular difference target - current in (-180, 180]."""
    return float(((target_deg - current_deg + 180.0) % 360.0) - 180.0)


def replay_wave2_hold_trace(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    entry: Dict,
    init_lat: float = RADAR_LAT_DEG,
    init_lon: float = RADAR_LON_DEG,
    params: B777_200ER_Params = DEFAULT_B777,
) -> Dict:
    """Replay a Wave 2 Family 2 hold trajectory at 5-sec resolution from 18:22:12 to 19:41:03 UTC,
    returning full time-series positions, speeds, true bank angles, radar visibility, and VIIRS miss.
    """
    ext = entry["extra"]
    t_hold_start = float(ext["t_hold_start_sec"])
    hold_dur_min = float(ext["hold_dur_min"])
    t_hold_end = t_hold_start + hold_dur_min * 60.0
    pre_track = float(ext["pre_track_deg"])
    hold_axis = float(ext["hold_axis_deg"])
    h_fl = float(ext["hold_fl"])
    h_mach = float(ext["hold_mach"])
    cruise_fl = float(entry["cruise_fl"])
    cruise_mach = float(entry["cruise_mach"])
    steer_deg = float(entry["steer_deg"])
    steering_mode = str(entry["steering_mode"])
    hold_bank_nominal = float(ext.get("hold_bank_deg", 25.0))
    period_min = float(ext.get("circuit_period_min", 5.0))
    period_s = period_min * 60.0

    t_start = RADAR_T_SEC
    t_end_trace = T_1941_03
    base_times = np.arange(t_start, t_end_trace + 1e-6, 5.0, dtype=np.float64)
    key_times = np.array([
        t_start, T_1825_27, T_1827_04, T_1828_15, T_1839_58,
        VIIRS_T_SEC, t_hold_start, t_hold_end, T_1941_03,
    ])
    all_times = np.unique(np.concatenate([base_times, key_times]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end_trace)]

    lat = init_lat
    lon = init_lon
    mass_kg = params.mass_1825_kg + 352.0
    turn_lat, turn_lon = lat, lon
    turn_recorded = False

    trace_t: List[float] = []
    trace_lat: List[float] = []
    trace_lon: List[float] = []
    trace_fl: List[float] = []
    trace_tas_kt: List[float] = []
    trace_gs_kt: List[float] = []
    trace_trk: List[float] = []
    trace_phase: List[str] = []
    trace_true_bank: List[float] = []

    key_states: Dict[str, Dict] = {}

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        if (not turn_recorded) and (t_cur >= t_hold_end - 1e-6):
            turn_lat, turn_lon = lat, lon
            turn_recorded = True

        if t_cur < t_hold_start - 1e-6:
            fl_cur, m_cur, bank_nom = 350.0, 0.84, 0.0
            phase = "pre"
            trk_cmd = pre_track
            omega_deg_s = 0.0
        elif t_cur < t_hold_end - 1e-6:
            fl_cur, m_cur = h_fl, h_mach
            phase = "hold"
            frac = ((t_cur - t_hold_start) % period_s) / period_s
            if frac < 0.30:
                trk_cmd = hold_axis
                bank_nom = 0.0
                omega_deg_s = 0.0
            elif frac < 0.50:
                turn_frac = (frac - 0.30) / 0.20
                trk_cmd = (hold_axis + 180.0 * turn_frac) % 360.0
                bank_nom = hold_bank_nominal
                omega_deg_s = 180.0 / (0.20 * period_s)
            elif frac < 0.80:
                trk_cmd = (hold_axis + 180.0) % 360.0
                bank_nom = 0.0
                omega_deg_s = 0.0
            else:
                turn_frac = (frac - 0.80) / 0.20
                trk_cmd = (hold_axis + 180.0 + 180.0 * turn_frac) % 360.0
                bank_nom = hold_bank_nominal
                omega_deg_s = 180.0 / (0.20 * period_s)
        else:
            fl_cur, m_cur, bank_nom = cruise_fl, cruise_mach, 0.0
            phase = "cruise"
            omega_deg_s = 0.0
            if steering_mode == "great_circle":
                trk_cmd = great_circle_bearing_deg(lat, lon, turn_lat, turn_lon, steer_deg)
            else:
                trk_cmd = steer_deg

        u_ms, v_ms, T_k, _ = atm.sample(t_cur, fl_cur, lat, lon)
        aero = fuel_flow_with_bank(mass_kg, fl_cur, m_cur, T_k, bank_nom, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)
        ve_ms, vn_ms, _ = _ground_vel_from_steering(
            "const_true_track", trk_cmd, tas_ms, u_ms, v_ms, decl
        )
        gs_kt = float(np.hypot(ve_ms, vn_ms) * MS_TO_KT)
        tas_kt = float(tas_ms * MS_TO_KT)

        # True aerodynamic bank angle required for omega_deg_s at tas_ms
        omega_rad_s = np.deg2rad(omega_deg_s)
        true_bank_deg = float(np.rad2deg(np.arctan((tas_ms * omega_rad_s) / G0)))

        trace_t.append(t_cur)
        trace_lat.append(lat)
        trace_lon.append(lon)
        trace_fl.append(fl_cur)
        trace_tas_kt.append(tas_kt)
        trace_gs_kt.append(gs_kt)
        trace_trk.append(trk_cmd)
        trace_phase.append(phase)
        trace_true_bank.append(true_bank_deg)

        for kname, kt in [
            ("18:22:12_radar", t_start),
            ("18:25:27_arc1_bto", T_1825_27),
            ("18:27:04_sdu_logon", T_1827_04),
            ("18:28:15_sdu_ack", T_1828_15),
            ("18:39:58_bfo88", T_1839_58),
            ("18:55:37_viirs", VIIRS_T_SEC),
            ("hold_entry", t_hold_start),
            ("hold_exit", t_hold_end),
            ("19:41:03_arc2_bto", T_1941_03),
        ]:
            if abs(t_cur - kt) < 1e-4:
                bto_us = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
                bfo_hz = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)
                key_states[kname] = {
                    "utc": sec_to_hms_str(t_cur),
                    "lat_deg": round(lat, 4),
                    "lon_deg": round(lon, 4),
                    "fl": round(fl_cur, 1),
                    "tas_kt": round(tas_kt, 1),
                    "gs_kt": round(gs_kt, 1),
                    "track_deg": round(trk_cmd, 1),
                    "phase": phase,
                    "bto_us": round(bto_us, 1),
                    "bfo_hz": round(bfo_hz, 2),
                }

        if idx == len(all_times) - 1:
            break
        dt = float(all_times[idx + 1] - t_cur)
        dlat_rad = (vn_ms * dt) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_ms * dt) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))
        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - aero["ff_kg_s"] * dt)

    # Radar visibility audit across all 7 sites
    radar_summary: Dict[str, Dict] = {}
    for site in RADAR_SITES:
        ranges_nm = []
        vis_all = []
        vis_hold = []
        hold_ranges_nm = []
        hold_floors_ft = []
        blockers = set()
        for t_cur, la, lo, fl, ph in zip(trace_t, trace_lat, trace_lon, trace_fl, trace_phase):
            ev = evaluate_radar_point(site, la, lo, fl)
            ranges_nm.append(ev["range_nm"])
            vis_all.append(ev["geometrically_visible"])
            if ph == "hold":
                vis_hold.append(ev["geometrically_visible"])
                hold_ranges_nm.append(ev["range_nm"])
                hold_floors_ft.append(ev["radar_floor_ft"])
                if ev["terrain_blocker"] is not None:
                    blockers.add(ev["terrain_blocker"])

        # Evaluate at hold midpoint & at 18:22:12
        ev_1822 = evaluate_radar_point(site, trace_lat[0], trace_lon[0], trace_fl[0])
        hold_indices = [i for i, ph in enumerate(trace_phase) if ph == "hold"]
        mid_i = hold_indices[len(hold_indices) // 2]
        ev_hold_mid = evaluate_radar_point(site, trace_lat[mid_i], trace_lon[mid_i], trace_fl[mid_i])

        dt_vis_all_min = sum(vis_all) * 5.0 / 60.0
        dt_vis_hold_min = sum(vis_hold) * 5.0 / 60.0
        radar_summary[site.code] = {
            "radar_name": site.name,
            "country": site.country,
            "status_2014": site.status_2014_03_07,
            "max_range_nm": site.max_range_nm,
            "horizon_at_fl330_nm": ev_hold_mid["horizon_nm"],
            "range_1822_nm": ev_1822["range_nm"],
            "visible_1822": ev_1822["geometrically_visible"],
            "hold_min_range_nm": round(min(hold_ranges_nm), 1),
            "hold_max_range_nm": round(max(hold_ranges_nm), 1),
            "hold_mid_elev_deg": ev_hold_mid["target_elev_deg"],
            "hold_mid_mask_deg": ev_hold_mid["mask_elev_deg"],
            "hold_min_floor_ft": round(min(hold_floors_ft), 0),
            "hold_max_floor_ft": round(max(hold_floors_ft), 0),
            "terrain_blockers_during_hold": sorted(blockers),
            "visible_minutes_total_1822_1941": round(dt_vis_all_min, 2),
            "visible_minutes_during_hold": round(dt_vis_hold_min, 2),
            "hold_geometrically_visible": any(vis_hold),
        }

    # VIIRS 18:55:37Z distance check
    viirs_state = key_states["18:55:37_viirs"]
    viirs_dist_1855_nm = float(haversine_nm(
        viirs_state["lat_deg"], viirs_state["lon_deg"], VIIRS_LAT_DEG, VIIRS_LON_DEG
    ))
    all_viirs_dists = [
        haversine_nm(la, lo, VIIRS_LAT_DEG, VIIRS_LON_DEG)
        for la, lo, ph in zip(trace_lat, trace_lon, trace_phase)
        if ph == "hold"
    ]
    min_viirs_dist_hold_nm = float(min(all_viirs_dists))

    # Kinematic audit: true bank angle & heading discontinuities
    max_true_bank_deg = float(max(trace_true_bank))
    hold_tas_mean_kt = float(np.mean([
        tas for tas, ph in zip(trace_tas_kt, trace_phase) if ph == "hold"
    ]))
    hold_tas_ms = hold_tas_mean_kt / MS_TO_KT
    turn_180_sec_wave2 = 0.20 * period_s
    turn_radius_wave2_nm = (hold_tas_ms * (turn_180_sec_wave2 / np.pi)) / NM_TO_M
    turn_180_sec_25deg = (np.pi * hold_tas_ms) / (G0 * np.tan(np.deg2rad(25.0)))
    turn_radius_25deg_nm = (hold_tas_ms ** 2) / (G0 * np.tan(np.deg2rad(25.0)) * NM_TO_M)
    entry_heading_jump_deg = abs(_ang_diff_deg(hold_axis, pre_track))
    exit_trk_before = trace_trk[max(i for i, ph in enumerate(trace_phase) if ph == "hold")]
    exit_heading_jump_deg = abs(_ang_diff_deg(steer_deg, exit_trk_before))

    return {
        "label": entry["label"],
        "target_lat_deg": entry["target_lat_deg"],
        "period_min": period_min,
        "hold_dur_min": hold_dur_min,
        "key_states": key_states,
        "kinematic_audit": {
            "pre_gs_kt": key_states["18:25:27_arc1_bto"]["gs_kt"],
            "hold_mean_tas_kt": round(hold_tas_mean_kt, 1),
            "wave2_turn_180_sec": round(turn_180_sec_wave2, 1),
            "wave2_true_bank_deg": round(max_true_bank_deg, 1),
            "wave2_turn_radius_nm": round(turn_radius_wave2_nm, 2),
            "b777_25deg_min_turn_180_sec": round(turn_180_sec_25deg, 1),
            "b777_25deg_turn_radius_nm": round(turn_radius_25deg_nm, 2),
            "exceeds_b777_25deg_bank": bool(max_true_bank_deg > 25.5),
            "entry_heading_jump_deg": round(entry_heading_jump_deg, 1),
            "exit_heading_jump_deg": round(exit_heading_jump_deg, 1),
            "arc1_bto_1825_res_us": round(key_states["18:25:27_arc1_bto"]["bto_us"] - BTO_ARC_OBS_US[0], 1),
            "arc2_bto_1941_res_us": round(key_states["19:41:03_arc2_bto"]["bto_us"] - BTO_ARC_OBS_US[1], 1),
            "bfo_1839_res_hz": round(key_states["18:39:58_bfo88"]["bfo_hz"] - BFO_CRUISE_OBS_HZ[0], 2),
        },
        "viirs_1855_check": {
            "viirs_lat_deg": VIIRS_LAT_DEG,
            "viirs_lon_deg": VIIRS_LON_DEG,
            "aircraft_lat_185537": viirs_state["lat_deg"],
            "aircraft_lon_185537": viirs_state["lon_deg"],
            "miss_dist_at_185537_nm": round(viirs_dist_1855_nm, 2),
            "miss_dist_at_185537_km": round(viirs_dist_1855_nm * NM_TO_KM, 2),
            "min_dist_during_hold_nm": round(min_viirs_dist_hold_nm, 2),
            "passes_through_viirs_pixel": bool(viirs_dist_1855_nm <= VIIRS_PIXEL_RADIUS_NM),
        },
        "radar_visibility": radar_summary,
    }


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


def optimize_smooth_hold(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat_deg: float,
    enforce_viirs: bool = False,
    turn_dir: float = 1.0,
    seed: int = 42,
) -> Tuple[DetailedTrajectoryResult, Dict]:
    """Optimize a kinematically exact <=25 deg-bank hold targeting Fork A latitude,
    optionally constrained to pass DIRECTLY through (5.357N, 94.208E) at 18:55:37 UTC.
    """
    # Variables: [t_hold_start_sec, hold_dur_min, pre_track_deg, hold_axis_deg,
    #             straight_leg_min, cruise_fl, cruise_mach, steer_deg]
    bounds = [
        (hms_to_sec(18, 34, 0), hms_to_sec(18, 39, 50)),  # t_hold_start
        (22.0, 44.0),                                      # hold_dur_min
        (235.0, 290.0),                                    # pre_track_deg
        (150.0, 240.0),                                    # hold_axis_deg
        (1.0, 8.0),                                        # straight_leg_min
        (310.0, 350.0),                                    # cruise_fl
        (0.790, 0.845),                                    # cruise_mach
        (177.0, 186.0),                                    # steer_deg
    ]

    def make_loss(dt_e: float, dt_l: float):
        def loss(x: np.ndarray) -> float:
            res, _ = simulate_smooth_bank_hold(
                atm, igrf,
                t_hold_start_sec=float(x[0]),
                hold_dur_min=float(x[1]),
                pre_track_deg=float(x[2]),
                hold_axis_deg=float(x[3]),
                straight_leg_min=float(x[4]),
                turn_dir=turn_dir,
                cruise_fl=float(x[5]),
                cruise_mach=float(x[6]),
                steer_deg=float(x[7]),
                dt_early_sec=dt_e,
                dt_late_sec=dt_l,
            )
            lat_pen = ((res.lat_arc7 - target_lat_deg) / 0.05) ** 2
            bto_pen = (res.bto_rms_arcs2_7_us / 25.0) ** 2
            bfo_pen = (res.bfo_rms_all7_hz / 4.0) ** 2
            fuel_pen = (res.fuel_margin_kg / 200.0) ** 2
            viirs_pen = 0.0
            if enforce_viirs:
                viirs_pen = (res.extra["viirs_1855_miss_nm"] / 0.15) ** 2
            return float(lat_pen + 1.5 * bto_pen + 1.2 * bfo_pen + fuel_pen + 4.0 * viirs_pen)
        return loss

    de = differential_evolution(
        make_loss(20.0, 60.0), bounds, maxiter=40, popsize=10, tol=1e-3, seed=seed, polish=False
    )
    nm = minimize(
        make_loss(5.0, 30.0), de.x, method="Nelder-Mead",
        options={"maxiter": 250, "xatol": 1e-4, "fatol": 1e-4},
    )
    x_best = np.clip(nm.x, [b[0] for b in bounds], [b[1] for b in bounds])
    return simulate_smooth_bank_hold(
        atm, igrf,
        t_hold_start_sec=float(x_best[0]),
        hold_dur_min=float(x_best[1]),
        pre_track_deg=float(x_best[2]),
        hold_axis_deg=float(x_best[3]),
        straight_leg_min=float(x_best[4]),
        turn_dir=turn_dir,
        cruise_fl=float(x_best[5]),
        cruise_mach=float(x_best[6]),
        steer_deg=float(x_best[7]),
        return_trace=True,
    )


def summarize_radar_for_trace(trace_pts: List[Tuple[float, float, float, float, str]]) -> Dict[str, Dict]:
    """Summarize radar visibility for a smooth-hold trace."""
    summary: Dict[str, Dict] = {}
    hold_pts = [p for p in trace_pts if p[4] == "hold"]
    for site in RADAR_SITES:
        hold_ranges = []
        hold_vis = []
        hold_floors = []
        blockers = set()
        for _, la, lo, fl, _ in hold_pts:
            ev = evaluate_radar_point(site, la, lo, fl)
            hold_ranges.append(ev["range_nm"])
            hold_vis.append(ev["geometrically_visible"])
            hold_floors.append(ev["radar_floor_ft"])
            if ev["terrain_blocker"] is not None:
                blockers.add(ev["terrain_blocker"])
        summary[site.code] = {
            "radar_name": site.name,
            "hold_min_range_nm": round(min(hold_ranges), 1),
            "hold_max_range_nm": round(max(hold_ranges), 1),
            "hold_min_floor_ft": round(min(hold_floors), 0),
            "terrain_blockers": sorted(blockers),
            "visible_minutes_during_hold": round(sum(hold_vis) * 5.0 / 60.0, 2),
            "hold_geometrically_visible": any(hold_vis),
        }
    return summary


def run_full_audit() -> Dict:
    t0 = time.time()
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()

    with open(WORKER10_DIR / "results.json") as f:
        w10 = json.load(f)

    # 1. Audit all 4 strict-PASS Wave 2 Family 2 holds
    wave2_targets = [
        ("34.5S", "flex_period_const_track"),
        ("35.0S", "flex_period_const_track"),
        ("35.6S", "great_circle_free_fl"),
        ("35.6S", "flex_period_const_track"),
    ]
    wave2_audits: Dict[str, Dict] = {}
    for lat_key, variant in wave2_targets:
        entry = w10["family2_hold_loiter"][lat_key][variant]
        key = f"{lat_key}_{variant}"
        wave2_audits[key] = replay_wave2_hold_trace(atm, igrf, entry)

    # 2. Radar endpoint sensitivity (Ashton 6.50N,96.50E vs MEKAR 6.65N,96.34E vs ATSB 6.50N,96.35E)
    endpoint_sensitivity: Dict[str, Dict] = {}
    ref_entry = w10["family2_hold_loiter"]["35.0S"]["flex_period_const_track"]
    for ep_name, (ep_lat, ep_lon) in RADAR_ENDPOINTS.items():
        rep = replay_wave2_hold_trace(atm, igrf, ref_entry, init_lat=ep_lat, init_lon=ep_lon)
        ev_wh = evaluate_radar_point(RADAR_SITES[0], ep_lat, ep_lon, 350.0)
        ev_bw = evaluate_radar_point(RADAR_SITES[1], ep_lat, ep_lon, 350.0)
        endpoint_sensitivity[ep_name] = {
            "init_lat": ep_lat,
            "init_lon": ep_lon,
            "range_from_western_hill_nm": ev_wh["range_nm"],
            "visible_from_western_hill": ev_wh["geometrically_visible"],
            "range_from_butterworth_nm": ev_bw["range_nm"],
            "arc1_1825_bto_res_us": rep["kinematic_audit"]["arc1_bto_1825_res_us"],
            "arc2_1941_bto_res_us": rep["kinematic_audit"]["arc2_bto_1941_res_us"],
            "bfo_1839_res_hz": rep["kinematic_audit"]["bfo_1839_res_hz"],
            "viirs_miss_nm": rep["viirs_1855_check"]["miss_dist_at_185537_nm"],
        }

    # 3. Direct radar visibility check of the VIIRS pixel itself (5.357N, 94.208E at FL330)
    viirs_radar_check = {
        site.code: evaluate_radar_point(site, VIIRS_LAT_DEG, VIIRS_LON_DEG, 330.0)
        for site in RADAR_SITES
    }

    # 4. Optimize Smooth <=25 deg-bank holds (both unconstrained AND VIIRS-intercept!)
    smooth_holds: Dict[str, Dict] = {}
    viirs_holds: Dict[str, Dict] = {}

    for target_lat, key in [(-34.5, "34.5S"), (-35.0, "35.0S"), (-35.6, "35.6S")]:
        print(f"Optimizing smooth <=25deg hold for {key} (unconstrained)...", flush=True)
        res_s, meta_s = optimize_smooth_hold(atm, igrf, target_lat, enforce_viirs=False, turn_dir=1.0, seed=101)
        passes_s = bool(
            res_s.bto_rms_arcs2_7_us <= 30.0
            and res_s.bfo_rms_all7_hz <= 6.0
            and abs(res_s.fuel_margin_kg) <= 500.0
        )
        smooth_holds[key] = _pack_smooth_result(res_s, meta_s, target_lat, passes_s)

        print(f"Optimizing smooth <=25deg VIIRS-intercept hold for {key}...", flush=True)
        # Try both CW (+1) and CCW (-1) racetrack turns and keep the better solution
        best_res, best_meta = None, None
        best_score = 1e18
        for td, sd in [(1.0, 201), (-1.0, 202)]:
            r_v, m_v = optimize_smooth_hold(atm, igrf, target_lat, enforce_viirs=True, turn_dir=td, seed=sd)
            sc = (
                (r_v.bto_rms_arcs2_7_us / 30.0) ** 2
                + (r_v.bfo_rms_all7_hz / 6.0) ** 2
                + (r_v.fuel_margin_kg / 500.0) ** 2
                + (r_v.extra["viirs_1855_miss_nm"] / 0.25) ** 2
            )
            if sc < best_score:
                best_score = sc
                best_res, best_meta = r_v, m_v

        assert best_res is not None and best_meta is not None
        passes_v = bool(
            best_res.bto_rms_arcs2_7_us <= 30.0
            and best_res.bfo_rms_all7_hz <= 6.0
            and abs(best_res.fuel_margin_kg) <= 500.0
            and best_res.extra["viirs_1855_miss_nm"] <= 1.0
        )
        viirs_holds[key] = _pack_smooth_result(best_res, best_meta, target_lat, passes_v)

    output = {
        "meta": {
            "viirs_pixel": {
                "utc": "2014-03-07T18:55:37Z",
                "lat_deg": VIIRS_LAT_DEG,
                "lon_deg": VIIRS_LON_DEG,
                "pixel_radius_nm": VIIRS_PIXEL_RADIUS_NM,
            },
            "runtime_sec": round(time.time() - t0, 2),
        },
        "wave2_family2_audits": wave2_audits,
        "radar_endpoint_sensitivity": endpoint_sensitivity,
        "viirs_pixel_radar_visibility": viirs_radar_check,
        "smooth_25deg_holds": smooth_holds,
        "viirs_intercept_smooth_25deg_holds": viirs_holds,
    }

    out_path = AUDIT_DIR / "results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Done in {output['meta']['runtime_sec']}s -> {out_path}", flush=True)
    return output


def _pack_smooth_result(
    res: DetailedTrajectoryResult,
    meta: Dict,
    target_lat: float,
    passes: bool,
) -> Dict:
    return {
        "target_lat_deg": target_lat,
        "hold_start_utc": sec_to_hms_str(res.extra["t_hold_start_sec"]),
        "hold_exit_utc": sec_to_hms_str(res.turn_time_sec),
        "hold_dur_min": round(res.extra["hold_dur_min"], 2),
        "hold_entry_lat": round(res.extra["hold_entry_lat"], 3),
        "hold_entry_lon": round(res.extra["hold_entry_lon"], 3),
        "hold_exit_lat": round(res.turn_lat, 3),
        "hold_exit_lon": round(res.turn_lon, 3),
        "pre_track_deg": round(res.extra["pre_track_deg"], 2),
        "hold_axis_deg": round(res.extra["hold_axis_deg"], 2),
        "straight_leg_min": round(res.extra["straight_leg_min"], 2),
        "turn_dir": "CW_right" if res.extra["turn_dir"] > 0 else "CCW_left",
        "max_bank_used_deg": round(res.extra["max_bank_used_deg"], 2),
        "cruise_fl": round(res.cruise_fl, 1),
        "cruise_mach": round(res.cruise_mach, 4),
        "steer_deg": round(res.steer_deg, 3),
        "arc2_lat_deg": round(res.lat_arc2, 3),
        "arc2_lon_deg": round(res.lon_arc2, 3),
        "arc7_lat_deg": round(res.lat_arc7, 3),
        "arc7_lon_deg": round(res.lon_arc7, 3),
        "bto_rms_arcs2_7_us": round(res.bto_rms_arcs2_7_us, 2),
        "bto_rms_all7_us": round(res.bto_rms_all7_us, 2),
        "bto_res_us": {n: round(float(v), 1) for n, v in zip(BTO_ARC_NAMES, res.bto_res_us)},
        "bfo_rms_all7_hz": round(res.bfo_rms_all7_hz, 2),
        "bfo_1839_res_hz": round(res.bfo_1839_res_hz, 2),
        "bfo_res_hz": [round(float(v), 2) for v in res.bfo_res_hz],
        "fuel_burned_kg": round(res.fuel_burned_kg, 1),
        "fuel_margin_kg": round(res.fuel_margin_kg, 1),
        "viirs_1855_lat": round(res.extra["viirs_1855_lat"], 4),
        "viirs_1855_lon": round(res.extra["viirs_1855_lon"], 4),
        "viirs_1855_miss_nm": round(res.extra["viirs_1855_miss_nm"], 3),
        "viirs_1855_miss_km": round(res.extra["viirs_1855_miss_nm"] * NM_TO_KM, 3),
        "viirs_min_hold_nm": round(res.extra["viirs_min_hold_nm"], 3),
        "passes_all_strict": passes,
        "radar_visibility": summarize_radar_for_trace(meta["trace"]),
    }


if __name__ == "__main__":
    run_full_audit()
