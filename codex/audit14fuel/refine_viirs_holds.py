"""Targeted refinement of smooth <=25 deg-bank holds and VIIRS 18:55:37Z intercept
using a clean SW-oriented hold with west-side exit near 93.75E.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution, minimize

AUDIT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AUDIT_DIR))

from kinematics_viirs_audit import (
    BTO_ARC_NAMES,
    RealAtmosphere2014,
    IGRF2014Declination,
    _pack_smooth_result,
    hms_to_sec,
    simulate_smooth_bank_hold,
)


def refine_hold(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    target_lat_deg: float,
    enforce_viirs: bool,
    turn_dir: float,
    seed: int,
):
    bounds = [
        (hms_to_sec(18, 36, 0), hms_to_sec(18, 40, 20)),  # t_hold_start
        (24.0, 44.0),                                      # hold_dur_min
        (245.0, 285.0),                                    # pre_track_deg
        (185.0, 255.0),                                    # hold_axis_deg (S to WSW!)
        (1.0, 7.5),                                        # straight_leg_min
        (320.0, 338.0),                                    # cruise_fl
        (0.805, 0.835),                                    # cruise_mach
        (178.0, 185.0),                                    # steer_deg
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
            lat_pen = ((res.lat_arc7 - target_lat_deg) / 0.04) ** 2
            bto_pen = (res.bto_rms_arcs2_7_us / 22.0) ** 2
            bfo_pen = (res.bfo_rms_all7_hz / 4.0) ** 2
            fuel_pen = (res.fuel_margin_kg / 150.0) ** 2
            viirs_pen = 0.0
            if enforce_viirs:
                viirs_pen = (res.extra["viirs_1855_miss_nm"] / 0.25) ** 2
            return float(lat_pen + 2.5 * bto_pen + 1.2 * bfo_pen + fuel_pen + 3.0 * viirs_pen)
        return loss

    de = differential_evolution(
        make_loss(20.0, 60.0), bounds, maxiter=35, popsize=10, tol=1e-3, seed=seed, polish=False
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


def main():
    t0 = time.time()
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()
    res_path = AUDIT_DIR / "results.json"
    with open(res_path) as f:
        data = json.load(f)

    # 1. Refine unconstrained smooth <=25 deg holds for 34.5S and 35.0S
    for target_lat, key in [(-34.5, "34.5S"), (-35.0, "35.0S")]:
        print(f"Refining smooth <=25deg hold for {key}...", flush=True)
        r, m = refine_hold(atm, igrf, target_lat, enforce_viirs=False, turn_dir=1.0, seed=301)
        passes = bool(
            r.bto_rms_arcs2_7_us <= 30.0
            and r.bfo_rms_all7_hz <= 6.0
            and abs(r.fuel_margin_kg) <= 500.0
        )
        print(f"  {key} smooth: BTO={r.bto_rms_arcs2_7_us:.2f} us, BFO7={r.bfo_rms_all7_hz:.2f} Hz, "
              f"Fuel={r.fuel_margin_kg:+.1f} kg, PASS={passes}", flush=True)
        if r.bto_rms_arcs2_7_us < data["smooth_25deg_holds"][key]["bto_rms_arcs2_7_us"]:
            data["smooth_25deg_holds"][key] = _pack_smooth_result(r, m, target_lat, passes)

    # 2. Refine VIIRS-intercept smooth <=25 deg holds with SW-oriented CW_right racetrack!
    for target_lat, key in [(-34.5, "34.5S"), (-35.0, "35.0S"), (-35.6, "35.6S")]:
        print(f"Refining VIIRS-intercept SW hold for {key}...", flush=True)
        r, m = refine_hold(atm, igrf, target_lat, enforce_viirs=True, turn_dir=1.0, seed=401)
        passes = bool(
            r.bto_rms_arcs2_7_us <= 30.0
            and r.bfo_rms_all7_hz <= 6.0
            and abs(r.fuel_margin_kg) <= 500.0
            and r.extra["viirs_1855_miss_nm"] <= 1.0
        )
        print(f"  {key} VIIRS(CW): BTO={r.bto_rms_arcs2_7_us:.2f} us, BFO7={r.bfo_rms_all7_hz:.2f} Hz, "
              f"Fuel={r.fuel_margin_kg:+.1f} kg, miss={r.extra['viirs_1855_miss_nm']:.3f} NM, PASS={passes}", flush=True)
        if r.bto_rms_arcs2_7_us < data["viirs_intercept_smooth_25deg_holds"][key]["bto_rms_arcs2_7_us"]:
            data["viirs_intercept_smooth_25deg_holds"][key] = _pack_smooth_result(r, m, target_lat, passes)

    data["meta"]["refinement_runtime_sec"] = round(time.time() - t0, 2)
    with open(res_path, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Updated {res_path} in {data['meta']['refinement_runtime_sec']}s", flush=True)


if __name__ == "__main__":
    main()
