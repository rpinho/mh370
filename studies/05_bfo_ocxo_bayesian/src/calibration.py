"""Independent calibration of AES common frequency bias (Δf_0) and 18:25 UTC OCXO transient."""

from __future__ import annotations

import numpy as np
from scipy.optimize import least_squares

from .data_log import (
    BFO_NOISE_SIGMA_HZ,
    CRUISE_SEGMENT,
    FPM_TO_M_S,
    KNOWN_EARLY_SEGMENT,
    KPH_TO_M_S,
    LOGON_1825_SEQUENCE,
    hms_to_sec,
)
from .physics import (
    predict_bfo_components,
    vertical_doppler_sensitivity_hz_per_100fpm,
)


def calibrate_delta_f0() -> dict:
    """Independently calibrate Δf_0 from (A) 16:00-17:07 known-position segment and
    (B) 19:41-00:11 steady southern cruise segment, then verify consistency.
    """
    # --- Segment A: 16:00-17:07 UTC known-position flight segment ---
    early_rows = []
    early_level_estimates = []
    for rec in KNOWN_EARLY_SEGMENT:
        comp0 = predict_bfo_components(
            rec["t"],
            rec["lat"],
            rec["lon"],
            rec["alt_km"],
            rec["gs_kph"] * KPH_TO_M_S,
            rec["track_deg"],
            vz_m_s=0.0,
            bfo_bias_hz=0.0,
            ocxo_hz=0.0,
        )
        implied_df0 = float(rec["bfo_obs"] - comp0.bfo_total)
        sens = vertical_doppler_sensitivity_hz_per_100fpm(
            rec["t"], rec["lat"], rec["lon"], rec["alt_km"]
        )
        # Excess over nominal 150 Hz expressed as climb rate (fpm)
        excess_at_150 = float(rec["bfo_obs"] - (comp0.bfo_total + 150.0))
        implied_climb_fpm = (excess_at_150 / sens) * 100.0
        row = {
            "label": rec["label"],
            "phase": rec["phase"],
            "level_flight": rec["level_flight"],
            "bfo_obs_hz": rec["bfo_obs"],
            "pred_zero_bias_hz": float(comp0.bfo_total),
            "implied_df0_hz": implied_df0,
            "excess_over_150_hz": excess_at_150,
            "implied_vz_fpm_at_150": implied_climb_fpm,
            "elevation_deg": float(comp0.elevation_deg),
        }
        early_rows.append(row)
        if rec["level_flight"]:
            early_level_estimates.append(implied_df0)

    df0_early_mean = float(np.mean(early_level_estimates))
    df0_early_se = float(BFO_NOISE_SIGMA_HZ / np.sqrt(len(early_level_estimates)))

    # --- Segment B: 19:41-00:11 UTC steady southern cruise segment ---
    cruise_rows = []
    cruise_estimates = []
    cruise_weights = []
    for rec in CRUISE_SEGMENT:
        comp0 = predict_bfo_components(
            rec["t"],
            rec["lat"],
            rec["lon"],
            rec["alt_km"],
            rec["gs_kph"] * KPH_TO_M_S,
            rec["track_deg"],
            vz_m_s=0.0,
            bfo_bias_hz=0.0,
            ocxo_hz=0.0,
        )
        implied_df0 = float(rec["bfo_obs"] - comp0.bfo_total)
        # Note: voice call averages (23:14, 29 bursts) still have correlated systematic error,
        # so we conservatively use equal sigma = BFO_NOISE_SIGMA_HZ per epoch.
        row = {
            "label": rec["label"],
            "in_1941_0011_cruise": rec["in_1941_0011_cruise"],
            "bfo_obs_hz": rec["bfo_obs"],
            "pred_zero_bias_hz": float(comp0.bfo_total),
            "implied_df0_hz": implied_df0,
            "resid_at_150_hz": float(rec["bfo_obs"] - (comp0.bfo_total + 150.0)),
            "elevation_deg": float(comp0.elevation_deg),
        }
        cruise_rows.append(row)
        if rec["in_1941_0011_cruise"]:
            cruise_estimates.append(implied_df0)
            cruise_weights.append(1.0 / (BFO_NOISE_SIGMA_HZ ** 2))

    df0_cruise_mean = float(np.mean(cruise_estimates))
    df0_cruise_std_emp = float(np.std(cruise_estimates, ddof=1))
    df0_cruise_se = float(BFO_NOISE_SIGMA_HZ / np.sqrt(len(cruise_estimates)))

    # Joint precision-weighted combination
    w_early = 1.0 / (df0_early_se ** 2)
    w_cruise = 1.0 / (df0_cruise_se ** 2)
    df0_joint_mean = float((w_early * df0_early_mean + w_cruise * df0_cruise_mean) / (w_early + w_cruise))
    df0_joint_se = float(np.sqrt(1.0 / (w_early + w_cruise)))

    diff_early_cruise = df0_early_mean - df0_cruise_mean
    diff_se = float(np.hypot(df0_early_se, df0_cruise_se))
    z_consistency = float(diff_early_cruise / diff_se)

    return {
        "early_1600_1707": {
            "mean_hz": df0_early_mean,
            "se_hz": df0_early_se,
            "n_level_points": len(early_level_estimates),
            "points": early_rows,
        },
        "cruise_1941_0011": {
            "mean_hz": df0_cruise_mean,
            "se_hz": df0_cruise_se,
            "empirical_std_hz": df0_cruise_std_emp,
            "n_points": len(cruise_estimates),
            "points": cruise_rows,
        },
        "joint": {
            "mean_hz": df0_joint_mean,
            "se_hz": df0_joint_se,
            "early_minus_cruise_hz": diff_early_cruise,
            "consistency_z": z_consistency,
        },
    }


def calibrate_1825_ocxo(seed: int = 20261214, n_mcmc: int = 24000, burn: int = 4000) -> dict:
    """Calibrate the 9M-MRO MCS-6000 OCXO warm-up transient from the 18:25 UTC SDU power-up.

    Model for the 6 valid post-reboot bursts (18:25:34 - 18:28:15 UTC):
      BFO(t) = bfo_inf + A * exp(-(t - t0) / tau)
    where t0 = 18:25:34 UTC (the Log-on Ack; 18:25:27 had non-zero BER & low C/N0).
    """
    valid = [r for r in LOGON_1825_SEQUENCE if not r["flagged_ber"]]
    flagged = [r for r in LOGON_1825_SEQUENCE if r["flagged_ber"]][0]

    t0 = valid[0]["t"]  # 18:25:34 UTC
    dt = np.array([r["t"] - t0 for r in valid], dtype=float)
    y = np.array([r["bfo_obs"] for r in valid], dtype=float)
    sigma = BFO_NOISE_SIGMA_HZ

    # 1. Free-asymptote MLE (bfo_inf, A, tau)
    def resid_free(theta: np.ndarray) -> np.ndarray:
        bfo_inf, A, tau = theta
        return (bfo_inf + A * np.exp(-dt / tau) - y) / sigma

    res_free = least_squares(
        resid_free,
        x0=np.array([115.0, 158.0, 95.0]),
        bounds=([50.0, 10.0, 10.0], [200.0, 350.0, 400.0]),
    )
    bfo_inf_mle, A_mle, tau_mle = [float(v) for v in res_free.x]
    pred_free = bfo_inf_mle + A_mle * np.exp(-dt / tau_mle)
    rms_free = float(np.sqrt(np.mean((pred_free - y) ** 2)))
    chi2_free = float(np.sum(((pred_free - y) / sigma) ** 2))

    # 2. Radar-constrained MLE (bfo_inf fixed to NW 300-deg level-flight BFO = 141.52 Hz)
    comp_nw = predict_bfo_components(
        hms_to_sec(18, 25, 27), 6.9, 95.8, 10.668, 800.0 * KPH_TO_M_S, 300.0, 0.0, bfo_bias_hz=150.0
    )
    bfo_nw_level = float(comp_nw.bfo_total)

    def resid_fixed(theta: np.ndarray) -> np.ndarray:
        A, tau = theta
        return (bfo_nw_level + A * np.exp(-dt / tau) - y) / sigma

    res_fixed = least_squares(
        resid_fixed,
        x0=np.array([132.0, 61.0]),
        bounds=([10.0, 10.0], [350.0, 400.0]),
    )
    A_fix, tau_fix = [float(v) for v in res_fixed.x]
    pred_fix = bfo_nw_level + A_fix * np.exp(-dt / tau_fix)
    rms_fix = float(np.sqrt(np.mean((pred_fix - y) ** 2)))
    chi2_fix = float(np.sum(((pred_fix - y) / sigma) ** 2))

    # 3. Null constant-BFO model (no OCXO transient)
    y_mean = float(np.mean(y))
    chi2_null = float(np.sum(((y - y_mean) / sigma) ** 2))

    # 4. Metropolis-Hastings MCMC posterior for (bfo_inf, A, tau)
    # Weakly informative physical priors:
    #   bfo_inf ~ N(125, 25^2) truncated [60, 175] (covers NW 300 deg ~141 Hz to turning south ~91 Hz)
    #   A ~ Uniform(10, 300) Hz
    #   tau ~ Uniform(15, 300) s
    rng = np.random.default_rng(seed)

    def log_post(theta: np.ndarray) -> float:
        b_inf, A, tau = theta
        if not (60.0 <= b_inf <= 175.0 and 10.0 <= A <= 300.0 and 15.0 <= tau <= 300.0):
            return -np.inf
        lp = -0.5 * ((b_inf - 125.0) / 25.0) ** 2
        pred = b_inf + A * np.exp(-dt / tau)
        ll = -0.5 * np.sum(((y - pred) / sigma) ** 2)
        return float(lp + ll)

    cur = np.array([bfo_inf_mle, A_mle, tau_mle], dtype=float)
    cur_lp = log_post(cur)
    step = np.array([4.5, 5.5, 8.0], dtype=float)
    chain = np.empty((n_mcmc, 3), dtype=float)
    accepts = 0
    for i in range(n_mcmc):
        prop = cur + rng.normal(0.0, step)
        prop_lp = log_post(prop)
        if np.isfinite(prop_lp) and np.log(rng.random()) < (prop_lp - cur_lp):
            cur = prop
            cur_lp = prop_lp
            accepts += 1
        chain[i] = cur

    post = chain[burn:]
    b_inf_s, A_s, tau_s = post[:, 0], post[:, 1], post[:, 2]
    # Predicted 8-second drop (t=0 to t=8s) and 7-second extrapolation back to 18:25:27
    drop_8s_s = A_s * (1.0 - np.exp(-8.0 / tau_s))
    extrap_182527_s = b_inf_s + A_s * np.exp(+7.0 / tau_s)
    # Initial decay rate d(df_ocxo)/dt at t=0 (Hz/s, negative because decaying down toward 0)
    rate0_s = -A_s / tau_s

    def qstats(arr: np.ndarray) -> dict:
        return {
            "median": float(np.median(arr)),
            "mean": float(np.mean(arr)),
            "std": float(np.std(arr)),
            "ci95": [float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5))],
        }

    return {
        "n_valid_bursts": len(valid),
        "flagged_burst": {
            "label": flagged["label"],
            "bfo_obs_hz": flagged["bfo_obs"],
            "jump_to_182534_hz": float(valid[0]["bfo_obs"] - flagged["bfo_obs"]),
            "extrapolated_from_decay_hz": qstats(extrap_182527_s),
            "reason_flagged": "Non-zero BER and low C/N0 per Holland (2018) Sec V-A",
        },
        "mle_free": {
            "bfo_inf_hz": bfo_inf_mle,
            "A_hz": A_mle,
            "tau_s": tau_mle,
            "rms_hz": rms_free,
            "chi2": chi2_free,
            "drop_8s_hz": float(A_mle * (1.0 - np.exp(-8.0 / tau_mle))),
        },
        "mle_radar_constrained": {
            "bfo_inf_fixed_hz": bfo_nw_level,
            "A_hz": A_fix,
            "tau_s": tau_fix,
            "rms_hz": rms_fix,
            "chi2": chi2_fix,
            "drop_8s_hz": float(A_fix * (1.0 - np.exp(-8.0 / tau_fix))),
        },
        "null_constant_bfo": {
            "mean_hz": y_mean,
            "chi2": chi2_null,
            "delta_chi2_vs_free": float(chi2_null - chi2_free),
        },
        "mcmc_posterior": {
            "accept_rate": float(accepts / n_mcmc),
            "bfo_inf_hz": qstats(b_inf_s),
            "A_hz": qstats(A_s),
            "tau_s": qstats(tau_s),
            "drop_8s_hz": qstats(drop_8s_s),
            "initial_slope_hz_per_s": qstats(rate0_s),
        },
        "sign_diagnostic": (
            "All 7 observed 9M-MRO SDU power-up events (Holland 2018 Table II & Fig. 8), "
            "including 18:25 UTC on the accident night, exhibit a STRICTLY POSITIVE initial "
            "OCXO frequency overshoot (+17 to +161 Hz above settled BFO) that decays downward "
            "at ~-1.6 to -2.2 Hz/s (~12-17 Hz over 8 s). Because Δf_ocxo > 0, subtracting "
            "the 9M-MRO OCXO warm-up transient at 00:19 UTC makes the inferred descent rate "
            "EVEN STEEPER (masks descent), rather than mimicking a steep dive."
        ),
    }
