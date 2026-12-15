"""Sub-minute forensic BFO kinematics audit of MH370's two unanswered satcom phone calls:
  - Call 1: 18:39:55.354 - 18:40:56.354 UTC (51 C-Channel RX bursts, 61.000 s)
  - Call 2: 23:14:00.904 - 23:15:02.032 UTC (29 C-Channel RX bursts, 61.128 s)

Uses:
  - Official ATSB / Malaysia DCA Inmarsat Data Communication Logs PDF (Appendices 1 & 2)
  - Wave 1 Worker 5 independently calibrated Δf_0 = 149.17 +/- 1.52 Hz (plus non-circular check)
  - Exact 3D WGS84 + Inmarsat-3F1 Hermite ephemeris (Ashton et al. 2015 Tables 2 & 4)
  - Real 2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind & temperature fields
  - Wave 2 Worker 2 (10_fork_a_late_fmt_kinematics) Fork A vs Zero-Loiter trajectories
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.stats import t as student_t

SWARM_ROOT = Path(__file__).resolve().parent.parent.parent
W5_DIR = SWARM_ROOT / "05_bfo_ocxo_bayesian"
W8_DIR = SWARM_ROOT / "08_fuel_wind_envelope"
W10_DIR = SWARM_ROOT / "10_fork_a_late_fmt_kinematics"
LOCAL_ROOT = Path(__file__).resolve().parent.parent

for p in (str(W5_DIR), str(W8_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from b777_fuel import RealAtmosphere2014  # noqa: E402
from src.data_log import (  # noqa: E402
    BFO_NOISE_SIGMA_HZ,
    G_ACCEL_M_S2,
    hms_to_sec,
)
from src.physics import (  # noqa: E402
    A_WGS84_KM,
    elevation_angle_deg,
    predict_bfo_components,
    vertical_doppler_sensitivity_hz_per_100fpm,
)

# Independently calibrated Δf_0 from Wave 1 Worker 5
DF0_JOINT_HZ = 149.17176454541558
DF0_JOINT_SE_HZ = 1.5202795795510773
SIGMA_CRUISE_EMPIRICAL_HZ = 2.8966682724915978  # Worker 5 empirical 9M-MRO cruise std
SIGMA_HOLLAND_HZ = BFO_NOISE_SIGMA_HZ            # 4.3 Hz (Holland 2018, 20 flights)
KT_PER_MS = 3600.0 / 1852.0


def load_noncircular_df0() -> dict[str, float]:
    """Recompute Δf_0 from Worker 5's level-flight points EXCLUDING 23:14:03 to avoid circularity."""
    r5 = json.loads((W5_DIR / "results.json").read_text())
    early = [
        p["implied_df0_hz"]
        for p in r5["delta_f0_calibration"]["early_1600_1707"]["points"]
        if p["level_flight"]
    ]
    cruise_no_2314 = [
        p["implied_df0_hz"]
        for p in r5["delta_f0_calibration"]["cruise_1941_0011"]["points"]
        if p["in_1941_0011_cruise"] and p["label"] != "23:14:03"
    ]
    all_pts = np.array(early + cruise_no_2314, dtype=float)
    mean_hz = float(np.mean(all_pts))
    std_hz = float(np.std(all_pts, ddof=1))
    # Propagate Holland 4.3 Hz single-point error over N=7 independent epochs
    se_holland_hz = float(SIGMA_HOLLAND_HZ / math.sqrt(len(all_pts)))
    se_empirical_hz = float(std_hz / math.sqrt(len(all_pts)))
    return {
        "n_points": int(len(all_pts)),
        "mean_hz": mean_hz,
        "empirical_std_hz": std_hz,
        "se_holland_hz": se_holland_hz,
        "se_empirical_hz": se_empirical_hz,
        "shift_vs_joint_hz": mean_hz - DF0_JOINT_HZ,
    }


def ground_speed_for_track(
    tas_ms: float, track_deg: float, u_ms: float, v_ms: float
) -> float:
    """Exact ground speed (m/s) along true track_deg given TAS and wind (u east, v north)."""
    trk = math.radians(track_deg)
    et_e, et_n = math.sin(trk), math.cos(trk)
    w_along = u_ms * et_e + v_ms * et_n
    w_cross = u_ms * et_n - v_ms * et_e
    rad = max(tas_ms * tas_ms - w_cross * w_cross, 1.0)
    return float(w_along + math.sqrt(rad))


def time_weighted_mean(t: np.ndarray, y: np.ndarray) -> float:
    """Trapezoidal time-weighted mean over [t[0], t[-1]] so burst clusters don't dominate."""
    if len(t) < 2 or t[-1] <= t[0]:
        return float(np.mean(y))
    # Merge identical timestamps by averaging their values first
    uniq_t, inv = np.unique(t, return_inverse=True)
    uniq_y = np.array([np.mean(y[inv == i]) for i in range(len(uniq_t))], dtype=float)
    area = float(np.trapezoid(uniq_y, uniq_t))
    return area / float(uniq_t[-1] - uniq_t[0])


def summarize_call_series(bursts: list[dict[str, Any]]) -> dict[str, Any]:
    """Sub-minute statistical & channel/SU-type audit of a phone-call RX burst sequence."""
    t = np.array([b["t_sec"] for b in bursts], dtype=float)
    dt = t - t[0]
    y = np.array([b["bfo_hz"] for b in bursts], dtype=float)
    n = len(y)
    span = float(dt[-1])

    # OLS linear fit: y = a + b * dt
    slope, intercept = np.polyfit(dt, y, 1)
    yhat = slope * dt + intercept
    res = y - yhat
    s2 = float(np.sum(res**2) / max(n - 2, 1))
    sxx = float(np.sum((dt - dt.mean()) ** 2))
    se_slope = math.sqrt(s2 / sxx)
    t_stat_slope = float(slope / se_slope)
    p_slope = float(2.0 * student_t.sf(abs(t_stat_slope), df=n - 2))

    # Quadratic fit centered at midpoint t_mid = span / 2
    tc = dt - 0.5 * span
    X_q = np.column_stack([np.ones(n), tc, tc**2])
    beta_q, *_ = np.linalg.lstsq(X_q, y, rcond=None)
    res_q = y - X_q @ beta_q
    s2_q = float(np.sum(res_q**2) / max(n - 3, 1))
    cov_q = s2_q * np.linalg.inv(X_q.T @ X_q)
    se_q2 = float(math.sqrt(cov_q[2, 2]))
    q2 = float(beta_q[2])
    sag_61s = float(q2 * (0.5 * span) ** 2)
    sag_61s_se = float(se_q2 * (0.5 * span) ** 2)

    # Channel breakdown
    channels = {}
    for ch in sorted({b["channel"] for b in bursts}):
        vals = np.array([b["bfo_hz"] for b in bursts if b["channel"] == ch], dtype=float)
        dts = np.array([b["t_sec"] - t[0] for b in bursts if b["channel"] == ch], dtype=float)
        channels[ch] = {
            "n": int(len(vals)),
            "dt_min_s": round(float(dts.min()), 3),
            "dt_max_s": round(float(dts.max()), 3),
            "mean_hz": round(float(vals.mean()), 3),
            "std_hz": round(float(vals.std(ddof=1)) if len(vals) > 1 else 0.0, 3),
        }

    # SU-type breakdown
    su_types = {}
    for su in sorted({b["su_type"] for b in bursts}):
        vals = np.array([b["bfo_hz"] for b in bursts if b["su_type"] == su], dtype=float)
        dts = np.array([b["t_sec"] - t[0] for b in bursts if b["su_type"] == su], dtype=float)
        su_types[su] = {
            "n": int(len(vals)),
            "dt_min_s": round(float(dts.min()), 3),
            "dt_max_s": round(float(dts.max()), 3),
            "mean_hz": round(float(vals.mean()), 3),
            "std_hz": round(float(vals.std(ddof=1)) if len(vals) > 1 else 0.0, 3),
        }

    # Temporal phase blocks: initial handshake (<5s), status reports (5-59s), channel release (>=59s)
    blocks = {}
    for bname, mask in [
        ("initial_handshake_0_5s", dt < 5.0),
        ("status_reports_5_59s", (dt >= 5.0) & (dt < 59.0)),
        ("channel_release_59_62s", dt >= 59.0),
    ]:
        vals = y[mask]
        dts = dt[mask]
        if len(vals) > 0:
            blocks[bname] = {
                "n": int(len(vals)),
                "dt_min_s": round(float(dts.min()), 3),
                "dt_max_s": round(float(dts.max()), 3),
                "mean_hz": round(float(vals.mean()), 3),
                "std_hz": round(float(vals.std(ddof=1)) if len(vals) > 1 else 0.0, 3),
                "se_hz": round(float(vals.std(ddof=1) / math.sqrt(len(vals))) if len(vals) > 1 else 0.0, 3),
            }

    return {
        "n_bursts": int(n),
        "span_sec": round(span, 3),
        "t_start_sec": float(t[0]),
        "t_end_sec": float(t[-1]),
        "unweighted_mean_hz": round(float(y.mean()), 3),
        "time_weighted_mean_hz": round(time_weighted_mean(dt, y), 3),
        "linear_midpoint_hz": round(float(intercept + slope * 0.5 * span), 3),
        "median_hz": round(float(np.median(y)), 3),
        "std_hz": round(float(y.std(ddof=1)), 3),
        "min_hz": float(y.min()),
        "max_hz": float(y.max()),
        "range_hz": float(y.max() - y.min()),
        "linear_slope_hz_per_s": round(float(slope), 5),
        "linear_slope_se_hz_per_s": round(float(se_slope), 5),
        "linear_slope_hz_per_min": round(float(slope * 60.0), 3),
        "linear_slope_se_hz_per_min": round(float(se_slope * 60.0), 3),
        "linear_slope_t_stat": round(t_stat_slope, 2),
        "linear_slope_p_value": round(p_slope, 5),
        "quadratic_q2_hz_per_s2": round(q2, 6),
        "quadratic_q2_se_hz_per_s2": round(se_q2, 6),
        "parabolic_sag_hz": round(sag_61s, 3),
        "parabolic_sag_se_hz": round(sag_61s_se, 3),
        "channels": channels,
        "su_types": su_types,
        "temporal_blocks": blocks,
    }


def simulate_call_bfo_trajectory(
    t_arr: np.ndarray,
    lat0_deg: float,
    lon0_deg: float,
    fl: float,
    mach: float,
    track0_deg: float,
    omega_deg_s: float,
    vz_fpm: float,
    atm: RealAtmosphere2014,
    df0_hz: float = DF0_JOINT_HZ,
) -> tuple[np.ndarray, dict[str, float]]:
    """Propagate a 3D aircraft trajectory over a ~61 s phone call with constant turn rate omega
    and constant vertical rate vz_fpm in real NCEP winds, returning exact predicted BFO at every burst.
    """
    t = np.asarray(t_arr, dtype=float)
    alt0_km = fl * 100.0 * 0.0003048
    vz_ms = vz_fpm * 0.00508
    u0, v0, T0, disa0 = atm.sample(float(t[0]), fl, lat0_deg, lon0_deg)
    tas0 = mach * math.sqrt(1.4 * 287.05 * T0)

    # Fine 0.25 s RK2/midpoint integration grid covering [t[0], t[-1]]
    dt_span = float(t[-1] - t[0])
    n_grid = max(int(math.ceil(dt_span / 0.25)) + 1, 20)
    tg = np.linspace(t[0], t[-1], n_grid)
    lat_g = np.empty(n_grid, dtype=float)
    lon_g = np.empty(n_grid, dtype=float)
    alt_g = np.empty(n_grid, dtype=float)
    trk_g = (track0_deg + omega_deg_s * (tg - tg[0])) % 360.0
    gs_g = np.empty(n_grid, dtype=float)

    lat_g[0], lon_g[0], alt_g[0] = lat0_deg, lon0_deg, alt0_km
    gs_g[0] = ground_speed_for_track(tas0, trk_g[0], u0, v0)

    for i in range(1, n_grid):
        h = tg[i] - tg[i - 1]
        trk_mid = (track0_deg + omega_deg_s * (0.5 * (tg[i] + tg[i - 1]) - tg[0])) % 360.0
        gs_mid = ground_speed_for_track(tas0, trk_mid, u0, v0)
        ve = gs_mid * math.sin(math.radians(trk_mid))
        vn = gs_mid * math.cos(math.radians(trk_mid))
        lat_g[i] = lat_g[i - 1] + math.degrees((vn * h * 1e-3) / A_WGS84_KM)
        cos_l = max(math.cos(math.radians(0.5 * (lat_g[i] + lat_g[i - 1]))), 1e-4)
        lon_g[i] = lon_g[i - 1] + math.degrees((ve * h * 1e-3) / (A_WGS84_KM * cos_l))
        alt_g[i] = max(0.0, alt_g[i - 1] + vz_ms * h * 1e-3)
        gs_g[i] = ground_speed_for_track(tas0, trk_g[i], u0, v0)

    # Interpolate state onto exact burst timestamps
    lat_b = np.interp(t, tg, lat_g)
    lon_b = np.interp(t, tg, lon_g)
    alt_b = np.interp(t, tg, alt_g)
    gs_b = np.interp(t, tg, gs_g)
    # Unwrapped track interpolation
    trk_b = (track0_deg + omega_deg_s * (t - t[0])) % 360.0

    bfo_pred = predict_bfo_components(
        t, lat_b, lon_b, alt_b, gs_b, trk_b, vz_ms, bfo_bias_hz=df0_hz
    ).bfo_total

    # Implied bank angle for coordinated turn: tan(phi) = omega_rad * tas / g
    bank_deg = math.degrees(math.atan(math.radians(omega_deg_s) * tas0 / G_ACCEL_M_S2))
    meta = {
        "u_ms": round(u0, 3),
        "v_ms": round(v0, 3),
        "T_K": round(T0, 2),
        "delta_isa_C": round(disa0, 2),
        "tas_kt": round(tas0 * KT_PER_MS, 2),
        "gs0_kt": round(gs_g[0] * KT_PER_MS, 2),
        "implied_bank_deg": round(bank_deg, 2),
        "total_turn_deg": round(omega_deg_s * dt_span, 2),
    }
    return np.asarray(bfo_pred, dtype=float), meta


def analyze_call1(
    call1_bursts: list[dict[str, Any]], atm: RealAtmosphere2014
) -> dict[str, Any]:
    """Forensic kinematic inversion & hypothesis tests for Call 1 (18:39:55 - 18:40:56 UTC)."""
    stats = summarize_call_series(call1_bursts)
    t = np.array([b["t_sec"] for b in call1_bursts], dtype=float)
    y = np.array([b["bfo_hz"] for b in call1_bursts], dtype=float)
    dt = t - t[0]
    t_mid = float(0.5 * (t[0] + t[-1]))

    # Nominal Call 1 position near IGOGU (+7.5N, 94.4E, FL328, M0.815 — Worker 10)
    lat0, lon0, fl0, mach0 = 7.50, 94.40, 328.0, 0.815
    alt0_km = fl0 * 100.0 * 0.0003048
    u0, v0, T0, disa0 = atm.sample(t_mid, fl0, lat0, lon0)
    tas0 = mach0 * math.sqrt(1.4 * 287.05 * T0)

    def bfo_of_track(trk: float, df0: float = DF0_JOINT_HZ) -> float:
        gs = ground_speed_for_track(tas0, trk, u0, v0)
        return float(predict_bfo_components(t_mid, lat0, lon0, alt0_km, gs, trk, 0.0, df0).bfo_total)

    # Exact minimum BFO track (~180 deg) and maximum (~0 deg)
    trk_grid = np.linspace(0.0, 360.0, 3601)
    bfo_grid = np.array([bfo_of_track(tr) for tr in trk_grid])
    min_idx = int(np.argmin(bfo_grid))
    max_idx = int(np.argmax(bfo_grid))
    trk_min_bfo = float(trk_grid[min_idx])
    bfo_min = float(bfo_grid[min_idx])
    bfo_max = float(bfo_grid[max_idx])

    # Solve both southern branches matching observed mean (87.824 Hz)
    y_target = float(y.mean())
    trk_sw = float(brentq(lambda tr: bfo_of_track(tr) - y_target, trk_min_bfo, 270.0))
    trk_se = float(brentq(lambda tr: bfo_of_track(tr) - y_target, 90.0, trk_min_bfo))

    # ±1σ Δf_0 bounds on SW track (DF0 +/- 1.52 Hz)
    trk_sw_lo = float(brentq(lambda tr: bfo_of_track(tr, DF0_JOINT_HZ + DF0_JOINT_SE_HZ) - y_target, trk_min_bfo, 270.0))
    trk_sw_hi = float(brentq(lambda tr: bfo_of_track(tr, DF0_JOINT_HZ - DF0_JOINT_SE_HZ) - y_target, trk_min_bfo, 270.0))

    # Local derivative dBFO/dtrack at SW solution
    dbfo_dtrk_sw = 0.5 * (bfo_of_track(trk_sw + 1.0) - bfo_of_track(trk_sw - 1.0))
    vz_sens = vertical_doppler_sensitivity_hz_per_100fpm(t_mid, lat0, lon0, alt0_km)
    el_deg = float(elevation_angle_deg(t_mid, lat0, lon0, alt0_km))

    # Joint nonlinear least-squares fit of (track0, omega) on the SW branch (and free global)
    def resid_fn(params: np.ndarray) -> np.ndarray:
        trk0, om = float(params[0]), float(params[1])
        pred, _ = simulate_call_bfo_trajectory(t, lat0, lon0, fl0, mach0, trk0, om, 0.0, atm, DF0_JOINT_HZ)
        return pred - y

    fit_sw = least_squares(resid_fn, x0=[trk_sw, 0.0], bounds=([175.0, -3.0], [260.0, 3.0]))
    J = fit_sw.jac
    dof = len(y) - 2
    s2 = float(np.sum(fit_sw.fun**2) / dof)
    cov = s2 * np.linalg.inv(J.T @ J)
    se_trk0, se_omega = float(math.sqrt(cov[0, 0])), float(math.sqrt(cov[1, 1]))
    omega_best = float(fit_sw.x[1])
    bank_best = math.degrees(math.atan(math.radians(omega_best) * tas0 / G_ACCEL_M_S2))
    bank_se = math.degrees(math.atan(math.radians(se_omega) * tas0 / G_ACCEL_M_S2))

    # Also fit omega WITH a free nuisance offset delta_bfo (so Δf_0 systematic offset can't bias turn rate!)
    def resid_free_offset(params: np.ndarray) -> np.ndarray:
        om, off = float(params[0]), float(params[1])
        pred, _ = simulate_call_bfo_trajectory(t, lat0, lon0, fl0, mach0, trk_sw, om, 0.0, atm, DF0_JOINT_HZ + off)
        return pred - y

    fit_om_free = least_squares(resid_free_offset, x0=[0.0, 0.0], bounds=([-3.0, -15.0], [3.0, 15.0]))
    J_f = fit_om_free.jac
    s2_f = float(np.sum(fit_om_free.fun**2) / (len(y) - 2))
    cov_f = s2_f * np.linalg.inv(J_f.T @ J_f)
    om_free = float(fit_om_free.x[0])
    om_free_se = float(math.sqrt(cov_f[0, 0]))

    # Standard 25-deg bank turn rate at tas0
    omega_25 = math.degrees(G_ACCEL_M_S2 * math.tan(math.radians(25.0)) / tas0)
    omega_15 = math.degrees(G_ACCEL_M_S2 * math.tan(math.radians(15.0)) / tas0)

    # Evaluate explicit physical hypotheses against all 51 bursts
    # Note: we report BOTH raw RMS (at calibrated Δf_0) AND shape-only RMS (removing any constant offset,
    # which is completely immune to Δf_0 systematic error!).
    hypotheses_spec = [
        ("H1a_Steady_SW_HoldLeg_206T", trk_sw, 0.0, 0.0, "Straight SW leg of Fork A IGOGU hold (~206°T, level)"),
        ("H1b_Steady_ZeroLoiter_185.9T", 185.9, 0.0, 0.0, "Zero-Loiter steady southbound toward 37.36°S (185.9°T, level)"),
        ("H1b_ZeroLoiter_GentleClimb", 185.9, 0.0, 185.0, "Zero-Loiter 185.9°T with gentle +185 fpm climb"),
        ("H1c_ActiveLeftTurn_25deg_through_206T", trk_sw + 0.5 * omega_25 * 61.0, -omega_25, 0.0, "Active 25°-bank left turn finishing FMT through 206°T"),
        ("H1c_ActiveRightTurn_25deg_through_206T", trk_sw - 0.5 * omega_25 * 61.0, +omega_25, 0.0, "Active 25°-bank right turn entering hold through 206°T"),
        ("H1c_SymmetricTurn_25deg_through_180T", 180.0 + 0.5 * omega_25 * 61.0, -omega_25, 0.0, "Worst-case fine-tuned 25°-bank turn symmetric about 180°T"),
        ("H1c_ActiveLeftTurn_15deg_through_206T", trk_sw + 0.5 * omega_15 * 61.0, -omega_15, 0.0, "Gentle 15°-bank left turn through 206°T"),
        ("H1d_LateFMT_NW_300T", 300.0, 0.0, 0.0, "Family 1 Late-FMT continuing NW along N571 (300°T)"),
        ("H1e_Steady_206T_Climb500fpm", trk_sw, 0.0, 500.0, "Steady 206°T climbing +500 fpm"),
        ("H1e_Steady_206T_Descent500fpm", trk_sw, 0.0, -500.0, "Steady 206°T descending -500 fpm"),
    ]

    sigma_within = float(stats["std_hz"])
    hypotheses: dict[str, Any] = {}
    for hname, trk0, om, vz, desc in hypotheses_spec:
        pred, meta = simulate_call_bfo_trajectory(t, lat0, lon0, fl0, mach0, trk0, om, vz, atm, DF0_JOINT_HZ)
        diff = pred - y
        mean_bias = float(diff.mean())
        rms_total = float(np.sqrt(np.mean(diff**2)))
        shape_res = diff - mean_bias
        rms_shape = float(np.sqrt(np.mean(shape_res**2)))
        # Slope of predicted BFO over the 61 s window
        pred_slope = float(np.polyfit(dt, pred, 1)[0])
        # Delta chi2 relative to steady level flight (shape-only, immune to Δf_0!)
        # Using sigma_within = 1.26 Hz (empirical burst-to-burst scatter of Call 1)
        chi2_shape = float(np.sum((shape_res / sigma_within) ** 2))
        chi2_steady_shape = float(np.sum(((y - y.mean()) / sigma_within) ** 2))
        dchi2_shape = chi2_shape - chi2_steady_shape
        sigma_shape_rej = math.sqrt(max(dchi2_shape, 0.0))
        # Absolute mean offset z-score against conservative Holland 4.3 Hz + DF0 1.52 Hz
        z_abs_cons = abs(mean_bias) / math.hypot(SIGMA_HOLLAND_HZ, DF0_JOINT_SE_HZ)
        z_abs_emp = abs(mean_bias) / math.hypot(SIGMA_CRUISE_EMPIRICAL_HZ, DF0_JOINT_SE_HZ)
        hypotheses[hname] = {
            "description": desc,
            "track0_deg": round(trk0 % 360.0, 2),
            "omega_deg_s": round(om, 4),
            "implied_bank_deg": meta["implied_bank_deg"],
            "total_turn_deg": meta["total_turn_deg"],
            "vz_fpm": vz,
            "pred_mean_hz": round(float(pred.mean()), 2),
            "pred_min_hz": round(float(pred.min()), 2),
            "pred_max_hz": round(float(pred.max()), 2),
            "pred_slope_hz_per_s": round(pred_slope, 5),
            "mean_residual_hz": round(mean_bias, 2),
            "rms_total_hz": round(rms_total, 2),
            "rms_shape_only_hz": round(rms_shape, 2),
            "delta_chi2_shape": round(dchi2_shape, 1),
            "shape_rejection_sigma": round(sigma_shape_rej, 2),
            "abs_offset_z_empirical": round(z_abs_emp, 2),
            "abs_offset_z_conservative": round(z_abs_cons, 2),
        }

    # Secular drift for steady 186 deg & 206 deg
    pred_206, _ = simulate_call_bfo_trajectory(t, lat0, lon0, fl0, mach0, trk_sw, 0.0, 0.0, atm, DF0_JOINT_HZ)
    secular_slope_hz_s = float(np.polyfit(dt, pred_206, 1)[0])

    # Implied vertical speed if truly on 185.9 deg (Zero-Loiter) vs 206.1 deg
    bfo_185_9 = bfo_of_track(185.9)
    vz_if_185_9_fpm = (y_target - bfo_185_9) / (vz_sens / 100.0)
    vz_se_from_df0_fpm = DF0_JOINT_SE_HZ / (vz_sens / 100.0)

    return {
        "series_stats": stats,
        "atmosphere_ncep": {
            "lat_deg": lat0,
            "lon_deg": lon0,
            "fl": fl0,
            "mach": mach0,
            "u_ms": round(u0, 3),
            "v_ms": round(v0, 3),
            "T_K": round(T0, 2),
            "delta_isa_C": round(disa0, 2),
            "tas_kt": round(tas0 * KT_PER_MS, 2),
            "elevation_deg": round(el_deg, 2),
            "vz_sensitivity_hz_per_100fpm": round(vz_sens, 4),
        },
        "azimuth_compass": {
            "bfo_min_hz": round(bfo_min, 2),
            "track_at_min_deg": round(trk_min_bfo, 2),
            "bfo_max_hz": round(bfo_max, 2),
            "peak_to_peak_hz": round(bfo_max - bfo_min, 2),
            "solved_track_sw_deg": round(trk_sw, 2),
            "solved_track_sw_1sigma_range_deg": [round(trk_sw_lo, 2), round(trk_sw_hi, 2)],
            "solved_track_se_deg": round(trk_se, 2),
            "dbfo_dtrack_at_sw_hz_per_deg": round(dbfo_dtrk_sw, 4),
        },
        "turn_rate_inversion": {
            "secular_drift_hz_per_s": round(secular_slope_hz_s, 5),
            "observed_minus_secular_slope_hz_per_s": round(stats["linear_slope_hz_per_s"] - secular_slope_hz_s, 5),
            "joint_fit_track0_deg": round(float(fit_sw.x[0]), 2),
            "joint_fit_track0_se_deg": round(se_trk0, 2),
            "joint_fit_omega_deg_s": round(omega_best, 4),
            "joint_fit_omega_se_deg_s": round(se_omega, 4),
            "joint_fit_bank_deg": round(bank_best, 2),
            "joint_fit_bank_se_deg": round(bank_se, 2),
            "offset_free_omega_deg_s": round(om_free, 4),
            "offset_free_omega_se_deg_s": round(om_free_se, 4),
            "omega_95ci_deg_s": [
                round(om_free - 1.96 * om_free_se, 4),
                round(om_free + 1.96 * om_free_se, 4),
            ],
            "standard_25deg_bank_omega_deg_s": round(omega_25, 4),
            "standard_15deg_bank_omega_deg_s": round(omega_15, 4),
        },
        "vertical_rate_check": {
            "vz_if_steady_185_9T_fpm": round(vz_if_185_9_fpm, 1),
            "vz_se_from_df0_fpm": round(vz_se_from_df0_fpm, 1),
            "vz_2sigma_band_at_206T_fpm": [
                round(-2.0 * vz_se_from_df0_fpm, 1),
                round(+2.0 * vz_se_from_df0_fpm, 1),
            ],
        },
        "hypotheses": hypotheses,
    }


def analyze_call2(
    call2_bursts: list[dict[str, Any]],
    atm: RealAtmosphere2014,
    noncirc_df0: dict[str, float],
) -> dict[str, Any]:
    """Forensic kinematic audit & Fork A vs Zero-Loiter test for Call 2 (23:14:01 - 23:15:02 UTC)."""
    stats = summarize_call_series(call2_bursts)
    t = np.array([b["t_sec"] for b in call2_bursts], dtype=float)
    y = np.array([b["bfo_hz"] for b in call2_bursts], dtype=float)
    dt = t - t[0]
    t_mid = float(0.5 * (t[0] + t[-1]))

    # Load exact Worker 10 trajectories (Zero-Loiter 37.36S & Fork A 34.5S, 35.0S, 35.6S)
    r10 = json.loads((W10_DIR / "results.json").read_text())
    t_arc2 = hms_to_sec(19, 41, 3)
    t_arc7 = hms_to_sec(0, 19, 29, next_day=True)

    scenario_defs = [
        ("ZeroLoiter_37.36S", r10["baselines"]["37.36S_free_fl"]),
        ("ForkA_34.5S_Hold", r10["family2_hold_loiter"]["34.5S"]["const_track_free_fl"]),
        ("ForkA_35.0S_Hold", r10["family2_hold_loiter"]["35.0S"]["const_track_free_fl"]),
        ("ForkA_35.6S_Hold", r10["family2_hold_loiter"]["35.6S"]["const_track_free_fl"]),
    ]

    # Uncertainty regimes for Call 2 absolute & differential comparison
    # 1. Naive within-call + DF0 (treats 29 bursts as independent, ignores correlated epoch systematics)
    sigma_naive = math.hypot(DF0_JOINT_SE_HZ, stats["std_hz"] / math.sqrt(stats["n_bursts"]))
    # 2. Intermediate: Worker 5 empirical 9M-MRO cruise std (2.90 Hz) + DF0 SE (1.52 Hz)
    sigma_emp = math.hypot(SIGMA_CRUISE_EMPIRICAL_HZ, DF0_JOINT_SE_HZ)
    # 3. Conservative: Holland (2018) 20-flight std (4.30 Hz) + DF0 SE (1.52 Hz)
    sigma_cons = math.hypot(SIGMA_HOLLAND_HZ, DF0_JOINT_SE_HZ)

    y_unw = stats["unweighted_mean_hz"]
    y_tw = stats["time_weighted_mean_hz"]
    y_sr = stats["temporal_blocks"]["status_reports_5_59s"]["mean_hz"]
    y_init = stats["temporal_blocks"]["initial_handshake_0_5s"]["mean_hz"]
    y_rel = stats["temporal_blocks"]["channel_release_59_62s"]["mean_hz"]

    # Step jump inside Call 2 itself (t=0..2.8s -> t=7.8..57.8s)
    step_init_to_sr = y_sr - y_init
    step_init_to_rel = y_rel - y_init

    # Integrate exact trajectories along constant true track from Arc 2 to Call 2 in real NCEP winds
    scenarios_out: dict[str, Any] = {}
    for name, sc in scenario_defs:
        fl = float(sc["cruise_fl"])
        mach = float(sc["cruise_mach"])
        trk = float(sc["steer_deg"])
        # Integrate forward from Arc 2 (19:41:03Z) to t[0] (23:14:00.904Z) in 60s steps using real NCEP winds
        lat = float(sc["arc2_1941_lat_deg"])
        lon = float(sc["arc2_1941_lon_deg"])
        t_cur = t_arc2
        step_s = 60.0
        while t_cur < t[0] - 1e-6:
            h = min(step_s, t[0] - t_cur)
            u_c, v_c, T_c, _ = atm.sample(t_cur + 0.5 * h, fl, lat, lon)
            tas_c = mach * math.sqrt(1.4 * 287.05 * T_c)
            gs_c = ground_speed_for_track(tas_c, trk, u_c, v_c)
            ve = gs_c * math.sin(math.radians(trk))
            vn = gs_c * math.cos(math.radians(trk))
            lat_new = lat + math.degrees((vn * h * 1e-3) / A_WGS84_KM)
            cos_l = max(math.cos(math.radians(0.5 * (lat + lat_new))), 1e-4)
            lon = lon + math.degrees((ve * h * 1e-3) / (A_WGS84_KM * cos_l))
            lat = lat_new
            t_cur += h

        pred_joint, meta = simulate_call_bfo_trajectory(
            t, lat, lon, fl, mach, trk, 0.0, 0.0, atm, DF0_JOINT_HZ
        )
        pred_noncirc = pred_joint + noncirc_df0["shift_vs_joint_hz"]
        pred_tw = time_weighted_mean(dt, pred_joint)
        pred_unw = float(pred_joint.mean())
        pred_sr = float(pred_joint[(dt >= 5.0) & (dt < 59.0)].mean())
        pred_slope = float(np.polyfit(dt, pred_joint, 1)[0])

        # Local sensitivities at Call 2 midpoint
        alt_km = fl * 100.0 * 0.0003048
        el_deg = float(elevation_angle_deg(t_mid, lat, lon, alt_km))
        vz_sens = vertical_doppler_sensitivity_hz_per_100fpm(t_mid, lat, lon, alt_km)
        p_plus, _ = simulate_call_bfo_trajectory(
            np.array([t_mid]), lat, lon, fl, mach, trk + 1.0, 0.0, 0.0, atm, DF0_JOINT_HZ
        )
        p_minus, _ = simulate_call_bfo_trajectory(
            np.array([t_mid]), lat, lon, fl, mach, trk - 1.0, 0.0, 0.0, atm, DF0_JOINT_HZ
        )
        dbfo_dtrk = 0.5 * float(p_plus[0] - p_minus[0])

        res_unw = pred_unw - y_unw
        res_tw = pred_tw - y_tw
        res_sr = pred_sr - y_sr
        res_unw_noncirc = float(pred_noncirc.mean()) - y_unw
        res_tw_noncirc = time_weighted_mean(dt, pred_noncirc) - y_tw

        scenarios_out[name] = {
            "target_arc7_lat_deg": float(sc["target_lat_deg"]),
            "call2_lat_deg": round(lat, 3),
            "call2_lon_deg": round(lon, 3),
            "cruise_fl": round(fl, 1),
            "cruise_mach": round(mach, 4),
            "track_deg": round(trk, 2),
            "atmosphere": meta,
            "elevation_deg": round(el_deg, 2),
            "vz_sensitivity_hz_per_100fpm": round(vz_sens, 4),
            "dbfo_dtrack_hz_per_deg": round(dbfo_dtrk, 4),
            "pred_bfo_start_hz": round(float(pred_joint[0]), 2),
            "pred_bfo_end_hz": round(float(pred_joint[-1]), 2),
            "pred_secular_drift_61s_hz": round(float(pred_joint[-1] - pred_joint[0]), 3),
            "pred_slope_hz_per_min": round(pred_slope * 60.0, 3),
            "pred_unweighted_mean_hz": round(pred_unw, 2),
            "pred_time_weighted_mean_hz": round(pred_tw, 2),
            "pred_status_report_mean_hz": round(pred_sr, 2),
            "resid_unweighted_hz": round(res_unw, 2),
            "resid_time_weighted_hz": round(res_tw, 2),
            "resid_status_report_hz": round(res_sr, 2),
            "resid_unweighted_noncirc_df0_hz": round(res_unw_noncirc, 2),
            "resid_time_weighted_noncirc_df0_hz": round(res_tw_noncirc, 2),
            "rms_29bursts_hz": round(float(np.sqrt(np.mean((pred_joint - y) ** 2))), 2),
            "z_unweighted": {
                "naive_1.55Hz": round(res_unw / sigma_naive, 2),
                "empirical_3.27Hz": round(res_unw / sigma_emp, 2),
                "conservative_4.56Hz": round(res_unw / sigma_cons, 2),
            },
            "z_time_weighted": {
                "naive_1.55Hz": round(res_tw / sigma_naive, 2),
                "empirical_3.27Hz": round(res_tw / sigma_emp, 2),
                "conservative_4.56Hz": round(res_tw / sigma_cons, 2),
            },
        }

    # Direct pairwise separation: ZeroLoiter_37.36S minus each Fork A scenario
    zl = scenarios_out["ZeroLoiter_37.36S"]
    pairwise = {}
    for fk_name in ("ForkA_34.5S_Hold", "ForkA_35.0S_Hold", "ForkA_35.6S_Hold"):
        fk = scenarios_out[fk_name]
        delta_bfo = zl["pred_time_weighted_mean_hz"] - fk["pred_time_weighted_mean_hz"]
        # Relative model separation is immune to Δf_0 uncertainty, so compare against
        # (a) naive within-call SE (std/sqrt(29)), (b) empirical cruise std (2.90 Hz), (c) Holland 4.30 Hz
        se_within = stats["std_hz"] / math.sqrt(stats["n_bursts"])
        pairwise[f"ZeroLoiter_vs_{fk_name}"] = {
            "delta_bfo_hz": round(delta_bfo, 2),
            "delta_lat_deg": round(zl["call2_lat_deg"] - fk["call2_lat_deg"], 2),
            "sep_sigma_naive_within_0.31Hz": round(delta_bfo / se_within, 2),
            "sep_sigma_empirical_2.90Hz": round(delta_bfo / SIGMA_CRUISE_EMPIRICAL_HZ, 2),
            "sep_sigma_conservative_4.30Hz": round(delta_bfo / SIGMA_HOLLAND_HZ, 2),
            "distinguishes_gt_2sigma_honest": bool(delta_bfo / SIGMA_CRUISE_EMPIRICAL_HZ > 2.0),
            "favors": fk_name if abs(fk["resid_time_weighted_hz"]) < abs(zl["resid_time_weighted_hz"]) else "ZeroLoiter_37.36S",
        }

    # Vertical rate equivalent of the internal +3.55 Hz step in Call 2
    vz_sens_mid = scenarios_out["ForkA_35.0S_Hold"]["vz_sensitivity_hz_per_100fpm"]
    step_equiv_vz_fpm = step_init_to_sr / (vz_sens_mid / 100.0)

    return {
        "series_stats": stats,
        "bto_available": False,
        "bto_note": "All 29 Call 2 bursts are C-Channel telephony (no BTO recorded by Inmarsat Classic Aero).",
        "internal_step_analysis": {
            "initial_0_3s_mean_hz": y_init,
            "status_reports_8_58s_mean_hz": y_sr,
            "channel_release_60_61s_mean_hz": y_rel,
            "jump_init_to_status_hz": round(step_init_to_sr, 3),
            "jump_init_to_release_hz": round(step_init_to_rel, 3),
            "expected_secular_drift_61s_hz": zl["pred_secular_drift_61s_hz"],
            "equivalent_vertical_draft_fpm": round(step_equiv_vz_fpm, 1),
            "forensic_implication": (
                "The +3.56 Hz jump between t=0-3s (216.12 Hz) and t=8-58s (219.67 Hz) "
                "inside Call 2 itself proves ~2-3.5 Hz correlated fluctuations occur within a single "
                "61 s call (consistent with ~+180 fpm vertical turbulence or C-channel AFC settling), "
                "forbidding naive 1/sqrt(29) error reduction."
            ),
        },
        "uncertainty_regimes_hz": {
            "naive_within_plus_df0": round(sigma_naive, 3),
            "empirical_cruise_plus_df0": round(sigma_emp, 3),
            "conservative_holland_plus_df0": round(sigma_cons, 3),
        },
        "scenarios": scenarios_out,
        "pairwise_fork_a_vs_zero_loiter": pairwise,
    }


def run_full_audit() -> dict[str, Any]:
    bursts_path = LOCAL_ROOT / "data" / "phone_calls_bursts.json"
    raw = json.loads(bursts_path.read_text())
    atm = RealAtmosphere2014(str(W8_DIR / "data" / "ncep_20140307_08.npz"))
    noncirc = load_noncircular_df0()

    call1_res = analyze_call1(raw["call1"]["rx_bursts"], atm)
    call2_res = analyze_call2(raw["call2"]["rx_bursts"], atm, noncirc)

    return {
        "policy": "no social-media posts about MH370 until the owner's go-ahead",
        "calibration": {
            "df0_joint_w5_hz": round(DF0_JOINT_HZ, 3),
            "df0_joint_w5_se_hz": round(DF0_JOINT_SE_HZ, 3),
            "df0_noncircular_excl_2314": noncirc,
        },
        "call1_1839_1841": call1_res,
        "call2_2313_2315": call2_res,
    }
