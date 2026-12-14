"""MH370 Wave 2 Worker 2: Global Joint Optimization for Fork A (34.5S, 35.0S, 35.6S)
vs Zero-Loiter 37.36S Baseline across Families 1, 2, and 3.

Produces `results.json` with full BTO/BFO/fuel residuals, exact 19:41Z Arc-2 and
00:19Z Arc-7 crossing coordinates, and named airway waypoint proximity.
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy.optimize import differential_evolution, minimize

from fork_a_kinematics import (
    BFO_CRUISE_OBS_HZ,
    BFO_CRUISE_TIMES_SEC,
    BTO_ARC_NAMES,
    BTO_ARC_OBS_US,
    BTO_ARC_TIMES_SEC,
    DEFAULT_B777,
    DetailedTrajectoryResult,
    IGRF2014Declination,
    RealAtmosphere2014,
    arc_lon_for_lat,
    haversine_nm,
    hms_to_sec,
    sec_to_hms_str,
    simulate_holding_loiter,
    simulate_late_fmt,
    simulate_midflight_change,
)

OUT_DIR = Path(__file__).resolve().parent

# Named Malacca Strait / Andaman / N571 airway waypoints (AIP Malaysia / Indonesia / India)
WAYPOINTS: Dict[str, Tuple[float, float]] = {
    "MEKAR": (6.483, 96.650),
    "NILAM": (6.700, 96.017),
    "BANDA_ACEH": (5.524, 95.420),
    "IGOGU": (7.517, 94.667),
    "BEDAX": (9.267, 92.817),
    "ANOKO": (8.633, 93.450),
}


def nearest_waypoint(lat: float, lon: float) -> Tuple[str, float]:
    best_name = ""
    best_nm = 1e9
    for name, (wlat, wlon) in WAYPOINTS.items():
        d = haversine_nm(lat, lon, wlat, wlon)
        if d < best_nm:
            best_nm = d
            best_name = name
    return best_name, round(best_nm, 1)


def result_to_dict(
    tr: DetailedTrajectoryResult,
    target_lat: float,
    label: str,
) -> Dict[str, Any]:
    wpt_name, wpt_nm = nearest_waypoint(tr.turn_lat, tr.turn_lon)
    arc2_exact_lon = arc_lon_for_lat(1, tr.lat_arc2, tr.cruise_fl * 100.0)
    arc7_exact_lon = arc_lon_for_lat(6, target_lat, tr.cruise_fl * 100.0)
    passes_strict = (
        tr.bto_rms_arcs2_7_us <= 30.0
        and tr.bfo_rms_all7_hz <= 6.0
        and abs(tr.fuel_margin_kg) <= 500.0
        and abs(tr.lat_arc7 - target_lat) <= 0.15
    )
    passes_cruise6_bfo = (
        tr.bto_rms_arcs2_7_us <= 30.0
        and tr.bfo_rms_cruise6_hz <= 6.0
        and abs(tr.fuel_margin_kg) <= 500.0
        and abs(tr.lat_arc7 - target_lat) <= 0.15
    )
    return {
        "label": label,
        "family": tr.family,
        "steering_mode": tr.steering_mode,
        "target_lat_deg": round(target_lat, 2),
        "turn_time_utc": sec_to_hms_str(tr.turn_time_sec),
        "turn_lat_deg": round(tr.turn_lat, 3),
        "turn_lon_deg": round(tr.turn_lon, 3),
        "nearest_waypoint": wpt_name,
        "nearest_waypoint_nm": wpt_nm,
        "cruise_fl": round(tr.cruise_fl, 1),
        "cruise_mach": round(tr.cruise_mach, 4),
        "steer_deg": round(tr.steer_deg, 3),
        "arc2_1941_lat_deg": round(tr.lat_arc2, 3),
        "arc2_1941_lon_deg": round(tr.lon_arc2, 3),
        "arc2_exact_lon_at_lat": round(arc2_exact_lon, 3),
        "arc7_0019_lat_deg": round(tr.lat_arc7, 3),
        "arc7_0019_lon_deg": round(tr.lon_arc7, 3),
        "arc7_exact_lon_at_target_lat": round(arc7_exact_lon, 3),
        "bto_rms_arcs2_7_us": round(tr.bto_rms_arcs2_7_us, 2),
        "bto_rms_all7_us": round(tr.bto_rms_all7_us, 2),
        "bto_chi2_arcs2_7": round(tr.bto_chi2_arcs2_7, 2),
        "bto_res_us": {BTO_ARC_NAMES[i]: round(float(tr.bto_res_us[i]), 1) for i in range(len(BTO_ARC_NAMES))},
        "bfo_rms_all7_hz": round(tr.bfo_rms_all7_hz, 2),
        "bfo_rms_cruise6_hz": round(tr.bfo_rms_cruise6_hz, 2),
        "bfo_1839_res_hz": round(tr.bfo_1839_res_hz, 2),
        "bfo_chi2_all7": round(tr.bfo_chi2_all7, 2),
        "bfo_chi2_cruise6": round(tr.bfo_chi2_cruise6, 2),
        "bfo_res_hz": [round(float(x), 2) for x in tr.bfo_res_hz],
        "fuel_burned_kg": round(tr.fuel_burned_kg, 1),
        "fuel_margin_kg": round(tr.fuel_margin_kg, 1),
        "fuel_exhaustion_utc": sec_to_hms_str(tr.fuel_exhaustion_t_sec),
        "mean_tas_kt": round(tr.mean_tas_kt, 1),
        "mean_gs_kt": round(tr.mean_gs_kt, 1),
        "mean_tailwind_kt": round(tr.mean_tailwind_kt, 1),
        "mean_disa_c": round(tr.mean_disa_c, 1),
        "air_dist_nm": round(tr.air_dist_nm, 1),
        "gnd_dist_nm": round(tr.gnd_dist_nm, 1),
        "passes_all_strict": bool(passes_strict),
        "passes_cruise6_bfo_only": bool(passes_cruise6_bfo),
        "extra": {k: round(float(v), 4) for k, v in tr.extra.items()},
    }


def _joint_loss(
    tr: DetailedTrajectoryResult,
    target_lat: float,
    include_1839_bfo: bool = True,
    fuel_weight: float = 1.0,
) -> float:
    """Dimensionless joint loss: BTO (Arcs 2-7) + BFO + Fuel exhaustion + Target 7th-Arc lat."""
    bto_term = (tr.bto_rms_arcs2_7_us / 15.0) ** 2
    bfo_rms = tr.bfo_rms_all7_hz if include_1839_bfo else tr.bfo_rms_cruise6_hz
    bfo_term = (bfo_rms / 3.0) ** 2
    fuel_term = fuel_weight * (tr.fuel_margin_kg / 250.0) ** 2
    lat_term = ((tr.lat_arc7 - target_lat) / 0.05) ** 2
    return float(bto_term + bfo_term + fuel_term + lat_term)


def _de_plus_nm(obj_fn, bounds: List[Tuple[float, float]], seed: int = 42, maxiter: int = 55) -> np.ndarray:
    res_de = differential_evolution(
        obj_fn,
        bounds=bounds,
        seed=seed,
        maxiter=maxiter,
        popsize=12,
        tol=1e-3,
        polish=False,
    )
    lo = np.array([b[0] for b in bounds], dtype=np.float64)
    hi = np.array([b[1] for b in bounds], dtype=np.float64)

    def bounded_obj(x: np.ndarray) -> float:
        xc = np.clip(x, lo, hi)
        pen = 1e6 * float(np.sum((x - xc) ** 2))
        return obj_fn(xc) + pen

    res_nm = minimize(
        bounded_obj,
        res_de.x,
        method="Nelder-Mead",
        options={"xatol": 1e-4, "fatol": 1e-3, "maxiter": 300},
    )
    return np.clip(res_nm.x, lo, hi)


def optimize_zero_loiter_baseline(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat: float,
    fl_bounds: Tuple[float, float] = (290.0, 400.0),
    mach_bounds: Tuple[float, float] = (0.78, 0.86),
    label: str = "Baseline_37.36S",
) -> Dict[str, Any]:
    t0 = hms_to_sec(18, 25, 0)
    bounds = [
        (0.0, 15.0),         # t_fmt minutes after 18:25Z
        fl_bounds,           # cruise FL
        mach_bounds,         # cruise Mach
        (175.0, 200.0),      # steer_deg
    ]

    def obj(x: np.ndarray) -> float:
        tr = simulate_late_fmt(
            atm, igrf,
            t_fmt_sec=t0 + x[0] * 60.0,
            pre_track_deg=300.0,
            cruise_fl=x[1],
            cruise_mach=x[2],
            steer_deg=x[3],
            steering_mode="const_true_track",
            dt_sec=90.0,
            family_name="Family0_ZeroLoiter",
        )
        return _joint_loss(tr, target_lat, include_1839_bfo=True, fuel_weight=1.0)

    xopt = _de_plus_nm(obj, bounds, seed=101, maxiter=50)
    tr = simulate_late_fmt(
        atm, igrf,
        t_fmt_sec=t0 + xopt[0] * 60.0,
        pre_track_deg=300.0,
        cruise_fl=xopt[1],
        cruise_mach=xopt[2],
        steer_deg=xopt[3],
        steering_mode="const_true_track",
        dt_sec=20.0,
        family_name="Family0_ZeroLoiter",
    )
    return result_to_dict(tr, target_lat, label)


def optimize_family1_late_fmt(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat: float,
    steering_mode: str = "const_true_track",
    include_1839_bfo: bool = False,
    pre_track_bounds: Tuple[float, float] = (285.0, 315.0),
    fl_bounds: Tuple[float, float] = (290.0, 400.0),
    label: str = "Family1",
) -> Dict[str, Any]:
    t0 = hms_to_sec(18, 45, 0)
    bounds = [
        (0.0, 40.0),         # t_fmt minutes after 18:45Z (18:45 - 19:25Z)
        pre_track_bounds,    # pre-FMT NW airway track (deg)
        fl_bounds,           # cruise FL
        (0.78, 0.86),        # cruise Mach
        (170.0, 195.0),      # post-FMT steer_deg
    ]

    def obj(x: np.ndarray) -> float:
        tr = simulate_late_fmt(
            atm, igrf,
            t_fmt_sec=t0 + x[0] * 60.0,
            pre_track_deg=x[1],
            cruise_fl=x[2],
            cruise_mach=x[3],
            steer_deg=x[4],
            steering_mode=steering_mode,
            dt_sec=90.0,
            family_name="Family1_LateFMT",
        )
        return _joint_loss(tr, target_lat, include_1839_bfo=include_1839_bfo, fuel_weight=1.0)

    xopt = _de_plus_nm(obj, bounds, seed=202, maxiter=60)
    tr = simulate_late_fmt(
        atm, igrf,
        t_fmt_sec=t0 + xopt[0] * 60.0,
        pre_track_deg=xopt[1],
        cruise_fl=xopt[2],
        cruise_mach=xopt[3],
        steer_deg=xopt[4],
        steering_mode=steering_mode,
        dt_sec=20.0,
        family_name="Family1_LateFMT",
    )
    return result_to_dict(tr, target_lat, label)


def optimize_family2_hold_loiter(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat: float,
    steering_mode: str = "const_true_track",
    fl_bounds: Tuple[float, float] = (290.0, 400.0),
    hold_mach_fixed: float | None = None,
    label: str = "Family2",
) -> Dict[str, Any]:
    t0 = hms_to_sec(18, 25, 0)
    bounds = [
        (0.0, 14.5),         # t_hold_start minutes after 18:25Z (18:25 - 18:39:30Z)
        (15.0, 45.0),        # hold duration (min)
        (250.0, 315.0),      # pre-hold track from radar to hold fix (deg)
        (155.0, 205.0),      # hold axis (deg, southbound leg)
        fl_bounds,           # cruise FL
        (0.78, 0.86),        # cruise Mach
        (170.0, 195.0),      # post-hold steer_deg
    ]

    def obj(x: np.ndarray) -> float:
        t_hs = t0 + x[0] * 60.0
        # Ensure hold ends before 19:35Z (leave >= 6 min to cross Arc 2 smoothly)
        if t_hs + x[1] * 60.0 > hms_to_sec(19, 35, 0):
            return 1e6 + (t_hs + x[1] * 60.0 - hms_to_sec(19, 35, 0))
        tr = simulate_holding_loiter(
            atm, igrf,
            t_hold_start_sec=t_hs,
            hold_dur_min=x[1],
            pre_track_deg=x[2],
            hold_axis_deg=x[3],
            cruise_fl=x[4],
            cruise_mach=x[5],
            steer_deg=x[6],
            steering_mode=steering_mode,
            hold_fl=x[4],
            hold_mach=hold_mach_fixed if hold_mach_fixed is not None else x[5],
            hold_bank_deg=25.0,
            circuit_period_min=5.0,
            dt_sec=60.0,
        )
        return _joint_loss(tr, target_lat, include_1839_bfo=True, fuel_weight=1.0)

    xopt = _de_plus_nm(obj, bounds, seed=303, maxiter=70)
    tr = simulate_holding_loiter(
        atm, igrf,
        t_hold_start_sec=t0 + xopt[0] * 60.0,
        hold_dur_min=xopt[1],
        pre_track_deg=xopt[2],
        hold_axis_deg=xopt[3],
        cruise_fl=xopt[4],
        cruise_mach=xopt[5],
        steer_deg=xopt[6],
        steering_mode=steering_mode,
        hold_fl=xopt[4],
        hold_mach=hold_mach_fixed if hold_mach_fixed is not None else xopt[5],
        hold_bank_deg=25.0,
        circuit_period_min=5.0,
        dt_sec=15.0,
    )
    return result_to_dict(tr, target_lat, label)


def optimize_family3_midflight(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat: float,
    allow_step_change: bool = True,
    allow_track_change: bool = False,
    fl_bounds: Tuple[float, float] = (290.0, 400.0),
    mach_bounds: Tuple[float, float] = (0.78, 0.86),
    label: str = "Family3",
) -> Dict[str, Any]:
    t0 = hms_to_sec(18, 25, 0)
    t_chg0 = hms_to_sec(19, 0, 0)

    if not allow_step_change:
        bounds = [
            (0.0, 15.0),     # t_fmt min after 18:25Z
            fl_bounds,       # FL
            mach_bounds,     # Mach
            (170.0, 195.0),  # steer_deg
        ]

        def obj(x: np.ndarray) -> float:
            tr = simulate_midflight_change(
                atm, igrf,
                t_fmt_sec=t0 + x[0] * 60.0,
                fl1=x[1], mach1=x[2], steer1_deg=x[3],
                t_change_sec=hms_to_sec(21, 0, 0),
                fl2=x[1], mach2=x[2], steer2_deg=x[3],
                dt_sec=90.0,
                family_name="Family3a_SingleFLMach",
            )
            return _joint_loss(tr, target_lat, include_1839_bfo=True, fuel_weight=1.0)

        xopt = _de_plus_nm(obj, bounds, seed=404, maxiter=55)
        tr = simulate_midflight_change(
            atm, igrf,
            t_fmt_sec=t0 + xopt[0] * 60.0,
            fl1=xopt[1], mach1=xopt[2], steer1_deg=xopt[3],
            t_change_sec=hms_to_sec(21, 0, 0),
            fl2=xopt[1], mach2=xopt[2], steer2_deg=xopt[3],
            dt_sec=20.0,
            family_name="Family3a_SingleFLMach",
        )
        return result_to_dict(tr, target_lat, label)

    bounds = [
        (0.0, 15.0),         # t_fmt min after 18:25Z
        fl_bounds,           # FL1
        mach_bounds,         # M1
        (170.0, 195.0),      # steer1_deg
        (0.0, 270.0),        # t_change min after 19:00Z (19:00 - 23:30Z)
        fl_bounds,           # FL2
        mach_bounds,         # M2
    ]
    if allow_track_change:
        bounds.append((165.0, 200.0))  # steer2_deg

    fname = "Family3c_StepWithTrackChange" if allow_track_change else "Family3b_MidFlightStep"

    def obj2(x: np.ndarray) -> float:
        s2 = x[7] if allow_track_change else x[3]
        tr = simulate_midflight_change(
            atm, igrf,
            t_fmt_sec=t0 + x[0] * 60.0,
            fl1=x[1], mach1=x[2], steer1_deg=x[3],
            t_change_sec=t_chg0 + x[4] * 60.0,
            fl2=x[5], mach2=x[6], steer2_deg=s2,
            dt_sec=90.0,
            family_name=fname,
        )
        return _joint_loss(tr, target_lat, include_1839_bfo=True, fuel_weight=1.0)

    xopt = _de_plus_nm(obj2, bounds, seed=405, maxiter=65)
    s2_opt = xopt[7] if allow_track_change else xopt[3]
    tr = simulate_midflight_change(
        atm, igrf,
        t_fmt_sec=t0 + xopt[0] * 60.0,
        fl1=xopt[1], mach1=xopt[2], steer1_deg=xopt[3],
        t_change_sec=t_chg0 + xopt[4] * 60.0,
        fl2=xopt[5], mach2=xopt[6], steer2_deg=s2_opt,
        dt_sec=20.0,
        family_name=fname,
    )
    return result_to_dict(tr, target_lat, label)


def main() -> None:
    t_wall0 = time.time()
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()

    fork_a_lats = [-34.5, -35.0, -35.6]
    results: Dict[str, Any] = {
        "meta": {
            "usable_fuel_1825_kg": DEFAULT_B777.usable_fuel_1825_kg,
            "age_factor": DEFAULT_B777.age_factor,
            "bto_target_rms_us": 30.0,
            "bfo_target_rms_hz": 6.0,
            "fuel_target_margin_kg": 500.0,
            "fork_a_latitudes": fork_a_lats,
            "baseline_latitude": -37.36,
        },
        "baselines": {},
        "family1_late_fmt": {},
        "family2_hold_loiter": {},
        "family3_midflight": {},
    }

    print("=== 0. Zero-Loiter Baselines (37.36S + Fork A no-loiter reference) ===")
    b37_free = optimize_zero_loiter_baseline(
        atm, igrf, -37.36, fl_bounds=(290.0, 400.0), mach_bounds=(0.78, 0.86), label="ZeroLoiter_37.36S_FreeFL"
    )
    b37_fl350 = optimize_zero_loiter_baseline(
        atm, igrf, -37.36, fl_bounds=(350.0, 350.0), mach_bounds=(0.78, 0.86), label="ZeroLoiter_37.36S_FL350"
    )
    results["baselines"]["37.36S_free_fl"] = b37_free
    results["baselines"]["37.36S_fl350"] = b37_fl350
    for r in (b37_free, b37_fl350):
        print(
            f"  {r['label']:26s}: FMT={r['turn_time_utc']} FL{r['cruise_fl']:.0f} M{r['cruise_mach']:.3f} "
            f"trk={r['steer_deg']:.1f} | Arc2=({r['arc2_1941_lat_deg']:+.2f},{r['arc2_1941_lon_deg']:.2f}) "
            f"Arc7=({r['arc7_0019_lat_deg']:.2f},{r['arc7_0019_lon_deg']:.2f}) | "
            f"BTO={r['bto_rms_arcs2_7_us']:.1f}us BFO7={r['bfo_rms_all7_hz']:.1f}Hz "
            f"Fuel={r['fuel_margin_kg']:+.0f}kg"
        )

    print("\n=== 1. Family 1: Late FMT (18:45-19:25 UTC along NW Airway N571) ===")
    for lat in fork_a_lats:
        k = f"{abs(lat):.1f}S"
        # 1A: Constant true track, optimizing Arc2-7 BTO + Cruise-6 BFO + Fuel
        r_c6 = optimize_family1_late_fmt(
            atm, igrf, lat, steering_mode="const_true_track", include_1839_bfo=False,
            label=f"Fam1_LateFMT_{k}_ConstTrack_Cruise6BFO",
        )
        # 1B: Great circle, optimizing Arc2-7 BTO + Cruise-6 BFO + Fuel
        r_gc = optimize_family1_late_fmt(
            atm, igrf, lat, steering_mode="great_circle", include_1839_bfo=False,
            label=f"Fam1_LateFMT_{k}_GreatCircle_Cruise6BFO",
        )
        # 1C: Constant true track, strict FL350, pre-track 300T (N571)
        r_fl350 = optimize_family1_late_fmt(
            atm, igrf, lat, steering_mode="const_true_track", include_1839_bfo=False,
            pre_track_bounds=(300.0, 300.0), fl_bounds=(350.0, 350.0),
            label=f"Fam1_LateFMT_{k}_FL350_N571",
        )
        # 1D: Constant true track, optimizing ALL 7 BFOs including 18:39:58Z
        r_all7 = optimize_family1_late_fmt(
            atm, igrf, lat, steering_mode="const_true_track", include_1839_bfo=True,
            label=f"Fam1_LateFMT_{k}_All7BFO",
        )
        results["family1_late_fmt"][k] = {
            "const_track_cruise6_bfo": r_c6,
            "great_circle_cruise6_bfo": r_gc,
            "fl350_n571_cruise6_bfo": r_fl350,
            "const_track_all7_bfo": r_all7,
        }
        for r in (r_c6, r_gc, r_fl350, r_all7):
            print(
                f"  {r['label']:40s}: FMT={r['turn_time_utc']} ({r['turn_lat_deg']:+.2f},{r['turn_lon_deg']:.2f} {r['nearest_waypoint']}) "
                f"FL{r['cruise_fl']:.0f} M{r['cruise_mach']:.3f} | BTO={r['bto_rms_arcs2_7_us']:.1f}us "
                f"BFO6={r['bfo_rms_cruise6_hz']:.1f}Hz BFO7={r['bfo_rms_all7_hz']:.1f}Hz (1839:{r['bfo_1839_res_hz']:+.1f}) "
                f"Fuel={r['fuel_margin_kg']:+.0f}kg"
            )

    print("\n=== 2. Family 2: Holding / Loiter Loop (18:25-19:35 UTC, 15-45 min) ===")
    for lat in fork_a_lats:
        k = f"{abs(lat):.1f}S"
        r_free = optimize_family2_hold_loiter(
            atm, igrf, lat, steering_mode="const_true_track", fl_bounds=(290.0, 400.0),
            label=f"Fam2_Hold_{k}_ConstTrack_FreeFL",
        )
        r_fl350 = optimize_family2_hold_loiter(
            atm, igrf, lat, steering_mode="const_true_track", fl_bounds=(350.0, 350.0),
            hold_mach_fixed=0.80,
            label=f"Fam2_Hold_{k}_FL350_HoldM080",
        )
        r_gc = optimize_family2_hold_loiter(
            atm, igrf, lat, steering_mode="great_circle", fl_bounds=(290.0, 400.0),
            label=f"Fam2_Hold_{k}_GreatCircle_FreeFL",
        )
        results["family2_hold_loiter"][k] = {
            "const_track_free_fl": r_free,
            "fl350_hold_m080": r_fl350,
            "great_circle_free_fl": r_gc,
        }
        for r in (r_free, r_fl350, r_gc):
            print(
                f"  {r['label']:34s}: exit={r['turn_time_utc']} dur={r['extra']['hold_dur_min']:.1f}m "
                f"({r['turn_lat_deg']:+.2f},{r['turn_lon_deg']:.2f} {r['nearest_waypoint']}) "
                f"FL{r['cruise_fl']:.0f} M{r['cruise_mach']:.3f} | BTO={r['bto_rms_arcs2_7_us']:.1f}us "
                f"BFO7={r['bfo_rms_all7_hz']:.1f}Hz (1839:{r['bfo_1839_res_hz']:+.1f}) "
                f"Fuel={r['fuel_margin_kg']:+.0f}kg PASS={r['passes_all_strict']}"
            )

    print("\n=== 3. Family 3: Mid-Flight Speed/Altitude Change (NO 18:25-19:41 Loiter) ===")
    for lat in fork_a_lats:
        k = f"{abs(lat):.1f}S"
        r_3a = optimize_family3_midflight(
            atm, igrf, lat, allow_step_change=False, allow_track_change=False,
            fl_bounds=(290.0, 400.0), mach_bounds=(0.78, 0.86),
            label=f"Fam3a_SingleFLMach_{k}_Env",
        )
        r_3b = optimize_family3_midflight(
            atm, igrf, lat, allow_step_change=True, allow_track_change=False,
            fl_bounds=(290.0, 400.0), mach_bounds=(0.78, 0.86),
            label=f"Fam3b_MidStep_{k}_Env",
        )
        r_3c = optimize_family3_midflight(
            atm, igrf, lat, allow_step_change=True, allow_track_change=True,
            fl_bounds=(250.0, 400.0), mach_bounds=(0.72, 0.86),
            label=f"Fam3c_RelaxedStepTrack_{k}",
        )
        results["family3_midflight"][k] = {
            "single_fl_mach_env": r_3a,
            "midflight_step_env": r_3b,
            "relaxed_step_and_track": r_3c,
        }
        for r in (r_3a, r_3b, r_3c):
            print(
                f"  {r['label']:30s}: FMT={r['turn_time_utc']} FL1={r['extra']['fl1']:.0f}/M{r['extra']['mach1']:.3f} "
                f"-> FL2={r['extra']['fl2']:.0f}/M{r['extra']['mach2']:.3f} | Arc7={r['arc7_0019_lat_deg']:.2f} "
                f"BTO={r['bto_rms_arcs2_7_us']:.1f}us BFO7={r['bfo_rms_all7_hz']:.1f}Hz "
                f"Fuel={r['fuel_margin_kg']:+.0f}kg PASS={r['passes_all_strict']}"
            )

    results["meta"]["runtime_sec"] = round(time.time() - t_wall0, 2)
    out_path = OUT_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\nWrote {out_path} in {results['meta']['runtime_sec']}s")


if __name__ == "__main__":
    main()
