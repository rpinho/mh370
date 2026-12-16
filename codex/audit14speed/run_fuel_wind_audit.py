"""MH370 Swarm Worker 8: Real 2014-03-07/08 Upper-Air Wind Field + B777-200ER Fuel-Endurance
& 7th-Arc Reachability Audit.

Runs:
  1. Global straight-autopilot sweep (FMT 18:25-18:40Z, no loiter) across:
     - 4 steering modes (const_true_track, const_mag_track, const_true_heading, const_mag_heading)
     - 7 flight levels (FL290..FL400) + step-climb (FL350->370->390)
     - Speed modes: M0.78..M0.86, MRC, LRC
     Enforcing exact Inmarsat 3F1 BTO rings (19:41-00:19Z) and evaluating BFO + fuel margin.
  2. Targeted 7th-Arc latitude audit at 29.0S, 31.8S, 32.0S, 32.2S, 34.5S, 35.0S, 35.6S, 37.36S, 38.5S:
     - Exact no-loiter required Mach, mean real tailwind/headwind, mean dISA, fuel burned,
       exact fuel margin (kg) at 00:19:29Z across FL290..FL400, and BTO/BFO residuals.
     - Book-new (age=1.00) vs 9M-MRO (+2% age) sensitivity.
     - Loiter / holding time required if flying nominal M0.84 to reach northern latitudes (29S-35.6S).
  3. Post-flameout glide radius (L/D = 15, 17, 18, 19) from FL300/FL350/FL390 with real 2014-03-08
     00:19Z NCEP wind vector at 32.0S, 35.0S, 37.36S.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from scipy.optimize import minimize

from b777_fuel import (
    DEFAULT_B777,
    MS_TO_KT,
    B777_200ER_Params,
    RealAtmosphere2014,
    post_flameout_glide,
)
from trajectory_bto import (
    BTO_ARC_OBS_US,
    BTO_ARC_SIGMAS_US,
    BTO_ARC_TIMES_SEC,
    IGRF2014Declination,
    arc_lon_for_lat,
    hms_to_sec,
    integrate_trajectory,
)

T_FMT_MIN = hms_to_sec(18, 25, 0)
T_FMT_MAX = hms_to_sec(18, 40, 0)


def sec_to_hms_str(t_sec: float | None) -> str | None:
    if t_sec is None:
        return None
    day = int(t_sec // 86400)
    rem = t_sec - day * 86400
    h = int(rem // 3600)
    m = int((rem % 3600) // 60)
    s = rem % 60
    prefix = "08T" if day >= 1 else "07T"
    return f"{prefix}{h:02d}:{m:02d}:{s:04.1f}Z"


def fit_straight_autopilot(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    mode: str,
    fl_cmd: float,
    speed_mode: str,
    mach_cmd: float,
    step_climb: bool = False,
    params: B777_200ER_Params = DEFAULT_B777,
) -> Dict[str, Any]:
    """Optimize (steer_deg, t_fmt_sec in [18:25, 18:40]) to best fit Arcs 2..7 BTO."""
    # Coarse grid seed for steer_deg (175..205 deg) and t_fmt (18:27, 18:34, 18:39)
    best_obj = 1e18
    best_x = (186.0, hms_to_sec(18, 32, 0))
    for steer in np.linspace(174.0, 206.0, 17):
        for tfmt in (hms_to_sec(18, 27, 0), hms_to_sec(18, 33, 0), hms_to_sec(18, 39, 0)):
            tr = integrate_trajectory(
                atm, igrf, mode, float(steer), fl_cmd, speed_mode, mach_cmd,
                float(tfmt), step_climb=step_climb, params=params, dt_sec=120.0,
            )
            if tr.bto_chi2 < best_obj:
                best_obj = tr.bto_chi2
                best_x = (float(steer), float(tfmt))

    def obj(x: np.ndarray) -> float:
        steer, tfmt_min = float(x[0]), float(x[1])
        tfmt = T_FMT_MIN + np.clip(tfmt_min, 0.0, 15.0) * 60.0
        penalty = 0.0
        if tfmt_min < 0.0:
            penalty += 1e4 * tfmt_min ** 2
        elif tfmt_min > 15.0:
            penalty += 1e4 * (tfmt_min - 15.0) ** 2
        tr = integrate_trajectory(
            atm, igrf, mode, steer, fl_cmd, speed_mode, mach_cmd,
            tfmt, step_climb=step_climb, params=params, dt_sec=60.0,
        )
        return tr.bto_chi2 + penalty

    x0 = np.array([best_x[0], (best_x[1] - T_FMT_MIN) / 60.0], dtype=np.float64)
    opt = minimize(obj, x0, method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-2, "maxiter": 160})
    steer_opt = float(opt.x[0])
    tfmt_opt = float(T_FMT_MIN + np.clip(opt.x[1], 0.0, 15.0) * 60.0)

    # Final high-precision integration (dt=30 s)
    tr = integrate_trajectory(
        atm, igrf, mode, steer_opt, fl_cmd, speed_mode, mach_cmd,
        tfmt_opt, step_climb=step_climb, params=params, dt_sec=30.0,
    )
    return {
        "mode": mode,
        "fl_cmd": fl_cmd if not step_climb else "step_350_370_390",
        "speed_mode": speed_mode,
        "mach_cmd": mach_cmd,
        "steer_deg": round(tr.steer_deg, 3),
        "t_fmt_utc": sec_to_hms_str(tr.t_fmt_sec),
        "lat_arc7": round(tr.lat_arc7, 3),
        "lon_arc7": round(tr.lon_arc7, 3),
        "fuel_burned_kg": round(tr.fuel_burned_kg, 1),
        "fuel_margin_kg": round(tr.fuel_margin_kg, 1),
        "exhaustion_utc": sec_to_hms_str(tr.fuel_exhaustion_t_sec),
        "mean_tas_kt": round(tr.mean_tas_kt, 1),
        "mean_gs_kt": round(tr.mean_gs_kt, 1),
        "mean_tailwind_kt": round(tr.mean_tailwind_kt, 1),
        "mean_disa_c": round(tr.mean_disa_c, 1),
        "air_dist_nm": round(tr.air_dist_nm, 1),
        "gnd_dist_nm": round(tr.gnd_dist_nm, 1),
        "bto_rms_us": round(tr.bto_rms_us, 1),
        "bto_chi2": round(tr.bto_chi2, 2),
        "bfo_rms_hz": round(tr.bfo_rms_hz, 2),
        "bfo_chi2": round(tr.bfo_chi2, 2),
    }


def fit_target_latitude(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat: float,
    fl_cmd: float,
    mode: str = "const_true_track",
    params: B777_200ER_Params = DEFAULT_B777,
) -> Dict[str, Any]:
    """Find the best no-loiter (FMT 18:25-18:40Z) trajectory hitting target_lat on Arc 7 at 00:19:29Z.

    Allows Mach to vary freely in [0.55, 0.90] so we can quantify the exact required Mach,
    whether it falls inside the B777-200ER cruise envelope (0.78-0.86), and exact fuel margin (kg).
    """
    target_lon = arc_lon_for_lat(6, target_lat, fl_cmd * 100.0)

    # Initial guess for track and Mach based on target latitude
    # More northern latitudes require lower Mach and more easterly track
    mach_init = float(np.clip(0.84 - 0.022 * (target_lat - (-37.36)), 0.60, 0.88))
    steer_init = float(187.0 - 1.8 * (target_lat - (-37.36)))

    def obj(x: np.ndarray) -> float:
        mach, steer, tfmt_min = float(x[0]), float(x[1]), float(x[2])
        pen = 0.0
        if mach < 0.55:
            pen += 1e5 * (0.55 - mach) ** 2
        elif mach > 0.90:
            pen += 1e5 * (mach - 0.90) ** 2
        if tfmt_min < 0.0:
            pen += 1e4 * tfmt_min ** 2
        elif tfmt_min > 15.0:
            pen += 1e4 * (tfmt_min - 15.0) ** 2
        tfmt = T_FMT_MIN + np.clip(tfmt_min, 0.0, 15.0) * 60.0
        tr = integrate_trajectory(
            atm, igrf, mode, steer, fl_cmd, "const_mach", np.clip(mach, 0.55, 0.90),
            tfmt, params=params, dt_sec=60.0,
        )
        # Hard constraint on hitting (target_lat, target_lon) at Arc 7 + fit intermediate BTO rings
        lat_err = (tr.lat_arc7 - target_lat) / 0.02
        lon_err = (tr.lon_arc7 - target_lon) / 0.02
        return tr.bto_chi2 + lat_err ** 2 + lon_err ** 2 + pen

    best_opt = None
    for tf0 in (3.0, 10.0):
        x0 = np.array([mach_init, steer_init, tf0], dtype=np.float64)
        opt = minimize(obj, x0, method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-2, "maxiter": 350})
        if best_opt is None or opt.fun < best_opt.fun:
            best_opt = opt

    assert best_opt is not None
    mach_opt = float(np.clip(best_opt.x[0], 0.55, 0.90))
    steer_opt = float(best_opt.x[1])
    tfmt_opt = float(T_FMT_MIN + np.clip(best_opt.x[2], 0.0, 15.0) * 60.0)

    tr = integrate_trajectory(
        atm, igrf, mode, steer_opt, fl_cmd, "const_mach", mach_opt,
        tfmt_opt, params=params, dt_sec=30.0,
    )
    # Also compute book-new (age_factor=1.00) fuel burn along same trajectory
    p_new = B777_200ER_Params(age_factor=1.000)
    tr_new = integrate_trajectory(
        atm, igrf, mode, steer_opt, fl_cmd, "const_mach", mach_opt,
        tfmt_opt, params=p_new, dt_sec=30.0,
    )

    # Estimate required holding/loiter time if flying nominal M0.84 at this FL instead of mach_opt
    # Ground distance difference at M0.84 (~485 kt TAS + wind) vs target gnd_dist_nm
    # Approximate: if mach_opt < 0.84, loiter_min = 60 * (t_cruise_hr * (0.84 / mach_opt - 1)) / (0.84 / mach_opt)
    t_cruise_hr = (float(BTO_ARC_TIMES_SEC[-1]) - tfmt_opt) / 3600.0
    if mach_opt < 0.84:
        # Extra time needed at M0.84 to cover same air distance: t_fly = t_cruise * (mach_opt / 0.84)
        loiter_at_m84_min = max(0.0, (t_cruise_hr * (1.0 - mach_opt / 0.84)) * 60.0)
    else:
        loiter_at_m84_min = 0.0

    return {
        "target_lat": target_lat,
        "target_lon": round(target_lon, 3),
        "achieved_lat": round(tr.lat_arc7, 3),
        "achieved_lon": round(tr.lon_arc7, 3),
        "fl": fl_cmd,
        "mode": mode,
        "required_mach": round(mach_opt, 4),
        "in_cruise_mach_078_086": bool(0.78 <= mach_opt <= 0.86),
        "steer_deg": round(tr.steer_deg, 2),
        "t_fmt_utc": sec_to_hms_str(tr.t_fmt_sec),
        "mean_tas_kt": round(tr.mean_tas_kt, 1),
        "mean_gs_kt": round(tr.mean_gs_kt, 1),
        "mean_tailwind_kt": round(tr.mean_tailwind_kt, 1),
        "mean_disa_c": round(tr.mean_disa_c, 1),
        "air_dist_nm": round(tr.air_dist_nm, 1),
        "gnd_dist_nm": round(tr.gnd_dist_nm, 1),
        "fuel_burned_kg": round(tr.fuel_burned_kg, 1),
        "fuel_margin_kg": round(tr.fuel_margin_kg, 1),
        "fuel_margin_book_new_kg": round(tr_new.fuel_margin_kg, 1),
        "exhaustion_utc": sec_to_hms_str(tr.fuel_exhaustion_t_sec),
        "bto_rms_us": round(tr.bto_rms_us, 1),
        "bto_chi2": round(tr.bto_chi2, 2),
        "bfo_rms_hz": round(tr.bfo_rms_hz, 2),
        "bfo_chi2": round(tr.bfo_chi2, 2),
        "est_loiter_min_if_m084": round(loiter_at_m84_min, 1),
    }


def compute_glide_envelope(atm: RealAtmosphere2014) -> List[Dict[str, Any]]:
    """Compute post-flameout glide envelope at key 7th-Arc latitudes using real 00:19Z winds."""
    t_arc7 = float(BTO_ARC_TIMES_SEC[-1])
    rows = []
    for lat7 in (-32.0, -35.0, -37.36):
        lon7 = arc_lon_for_lat(6, lat7, 35000.0)
        # Vertical average wind from FL350 down to FL240 (400 hPa lowest downloaded level,
        # and scale to surface using standard tropospheric shear factor ~0.65 of 250-400 hPa mean)
        us, vs = [], []
        for fl in (350.0, 300.0, 240.0):
            u, v, _, _ = atm.sample(t_arc7, fl, lat7, lon7)
            us.append(u * MS_TO_KT)
            vs.append(v * MS_TO_KT)
        u_mean_kt = float(np.mean(us)) * 0.75
        v_mean_kt = float(np.mean(vs)) * 0.75
        w_spd_kt = float(np.hypot(u_mean_kt, v_mean_kt))
        w_dir_to_deg = float(np.rad2deg(np.arctan2(u_mean_kt, v_mean_kt)) % 360.0)

        for start_fl in (300.0, 350.0, 390.0):
            for ld in (15.0, 17.0, 18.0, 19.0):
                still = post_flameout_glide(start_fl, ld, wind_along_kt=0.0)
                downwind = post_flameout_glide(start_fl, ld, wind_along_kt=+w_spd_kt)
                upwind = post_flameout_glide(start_fl, ld, wind_along_kt=-w_spd_kt)
                rows.append({
                    "lat_arc7": lat7,
                    "lon_arc7": round(lon7, 3),
                    "start_fl": start_fl,
                    "l_over_d": ld,
                    "mean_descent_wind_kt": round(w_spd_kt, 1),
                    "wind_blowing_toward_deg": round(w_dir_to_deg, 1),
                    "still_air_nm": round(still["air_dist_nm"], 1),
                    "downwind_max_nm": round(downwind["ground_dist_nm"], 1),
                    "upwind_min_nm": round(upwind["ground_dist_nm"], 1),
                    "glide_time_min": round(still["glide_time_min"], 1),
                    "sink_rate_fpm": round(still["sink_rate_fpm"], 0),
                })
    return rows


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()

    print("=== PART A: Straight-Autopilot BTO-Constrained Sweep (18:25-18:40Z FMT, no loiter) ===")
    sweep_rows: List[Dict[str, Any]] = []

    # 1. Core FL x Mach matrix under const_true_track
    for fl in (290.0, 300.0, 320.0, 350.0, 370.0, 390.0, 400.0):
        for mach in (0.78, 0.80, 0.82, 0.84, 0.86):
            row = fit_straight_autopilot(atm, igrf, "const_true_track", fl, "const_mach", mach)
            sweep_rows.append(row)

    # 2. LRC, MRC, and step-climb at FL350 across all 4 autopilot steering modes
    for mode in ("const_true_track", "const_mag_track", "const_true_heading", "const_mag_heading"):
        for sp_mode, mach in (("const_mach", 0.82), ("const_mach", 0.84), ("LRC", 0.84), ("MRC", 0.81)):
            row = fit_straight_autopilot(atm, igrf, mode, 350.0, sp_mode, mach)
            sweep_rows.append(row)
        row_step = fit_straight_autopilot(atm, igrf, mode, 350.0, "LRC", 0.84, step_climb=True)
        sweep_rows.append(row_step)

    # Filter physically reachable solutions: BTO_rms <= 60 us AND fuel_margin in [-1500, +1500] kg
    bto_valid = [r for r in sweep_rows if r["bto_rms_us"] <= 60.0]
    fuel_bto_valid = [r for r in bto_valid if -1500.0 <= r["fuel_margin_kg"] <= 1500.0]
    strict_valid = [r for r in bto_valid if -1000.0 <= r["fuel_margin_kg"] <= 1000.0 and r["bfo_rms_hz"] <= 12.0]

    lats_bto = [r["lat_arc7"] for r in bto_valid]
    lats_fuel_bto = [r["lat_arc7"] for r in fuel_bto_valid]
    lats_strict = [r["lat_arc7"] for r in strict_valid]

    print(f"Total sweep runs: {len(sweep_rows)}")
    print(f"BTO-valid (RMS <= 60 us): {len(bto_valid)}, lat band = [{min(lats_bto):.2f}S, {max(lats_bto):.2f}S]")
    print(f"BTO + Fuel-exhaustion (margin within +-1500 kg): {len(fuel_bto_valid)}, lat band = [{min(lats_fuel_bto):.2f}S, {max(lats_fuel_bto):.2f}S]")
    if lats_strict:
        print(f"Strict BTO + BFO (<=12 Hz) + Fuel (+-1000 kg): {len(strict_valid)}, lat band = [{min(lats_strict):.2f}S, {max(lats_strict):.2f}S]")

    print("\n=== PART B: Targeted 7th-Arc Latitude Audit (FL290, FL300, FL350, FL390, FL400) ===")
    target_lats = [-29.0, -31.8, -32.0, -32.2, -34.5, -35.0, -35.6, -37.36, -38.5]
    target_rows: List[Dict[str, Any]] = []
    for lat7 in target_lats:
        for fl in (290.0, 300.0, 350.0, 390.0, 400.0):
            r = fit_target_latitude(atm, igrf, lat7, fl, mode="const_true_track")
            target_rows.append(r)
            if fl == 350.0:
                print(
                    f"  lat={lat7:6.2f} FL350: req_M={r['required_mach']:.3f} "
                    f"(in_078_086={str(r['in_cruise_mach_078_086']):5s}), "
                    f"tw={r['mean_tailwind_kt']:+5.1f} kt, dISA={r['mean_disa_c']:+4.1f} C, "
                    f"burn={r['fuel_burned_kg']:7.0f} kg, margin={r['fuel_margin_kg']:+7.0f} kg "
                    f"(new:{r['fuel_margin_book_new_kg']:+6.0f}), "
                    f"BTO_rms={r['bto_rms_us']:5.1f} us, BFO_rms={r['bfo_rms_hz']:4.1f} Hz, "
                    f"loiter@M84={r['est_loiter_min_if_m084']:4.0f}m"
                )

    print("\n=== PART C: Post-Flameout Glide Envelope (Real 2014-03-08 00:19Z Winds) ===")
    glide_rows = compute_glide_envelope(atm)
    for g in glide_rows:
        if g["start_fl"] == 350.0 and g["l_over_d"] in (17.0, 18.0, 19.0):
            print(
                f"  lat={g['lat_arc7']:6.2f} FL350 L/D={g['l_over_d']:4.1f}: "
                f"still={g['still_air_nm']:5.1f} NM, downwind={g['downwind_max_nm']:5.1f} NM, "
                f"upwind={g['upwind_min_nm']:5.1f} NM (wind={g['mean_descent_wind_kt']:.1f} kt -> {g['wind_blowing_toward_deg']:.0f} deg)"
            )

    summary = {
        "baseline": {
            "takeoff_mass_kg": DEFAULT_B777.takeoff_mass_kg,
            "klia_fuel_kg": DEFAULT_B777.klia_fuel_kg,
            "zfw_kg": DEFAULT_B777.zfw_kg,
            "fuel_1825_total_kg": DEFAULT_B777.fuel_1825_total_kg,
            "unusable_fuel_kg": DEFAULT_B777.unusable_fuel_kg,
            "usable_fuel_1825_kg": DEFAULT_B777.usable_fuel_1825_kg,
            "age_factor_9m_mro": DEFAULT_B777.age_factor,
            "wind_source": "NOAA PSL NCEP/NCAR Reanalysis 1 (2014-03-07 12Z to 2014-03-08 12Z, 150-400 hPa)",
        },
        "reachable_7th_arc_bands": {
            "bto_only_rms_le_60us": [round(min(lats_bto), 2), round(max(lats_bto), 2)],
            "bto_and_fuel_pm1500kg": [round(min(lats_fuel_bto), 2), round(max(lats_fuel_bto), 2)],
            "strict_bto_bfo_fuel_pm1000kg": (
                [round(min(lats_strict), 2), round(max(lats_strict), 2)] if lats_strict else None
            ),
            "n_sweep_total": len(sweep_rows),
            "n_bto_valid": len(bto_valid),
            "n_fuel_bto_valid": len(fuel_bto_valid),
            "n_strict_valid": len(strict_valid),
        },
        "sweep_results": sweep_rows,
        "target_latitude_audit": target_rows,
        "glide_envelope": glide_rows,
    }

    res_path = out_dir / "results.json"
    res_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(f"\nWrote {res_path}")


if __name__ == "__main__":
    main()
