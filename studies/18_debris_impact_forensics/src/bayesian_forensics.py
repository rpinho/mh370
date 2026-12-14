"""Multi-Evidence Structural Bayes Factor Model calibrated on real jet water-impact accidents,
plus joint combination with Wave 1 Worker 5's 00:19 UTC Inmarsat BFO evidence (both with and
without the 00:19:37 UTC -2 Hz burst).
"""

from __future__ import annotations

import math
import numpy as np

from .debris_catalog import HISTORICAL_WATER_IMPACTS, HistoricalWaterImpactCase
from .impact_physics import KT_TO_M_S

# Worker 5 exact calibrated 00:19:29 UTC BFO surrogate constants (05_bfo_ocxo_bayesian)
WORKER5_LOG10_BF_FULL_H1B_VS_H2 = 428.44
WORKER5_LOG10_BF_FULL_H3_VS_H2 = 428.45
WORKER5_LOG10_BF_FULL_SIGMA30 = 147.61

Y1_OBS_HZ = 182.0  # 00:19:29 UTC Log-on Request
BFO1_STAT_HZ = 265.0167244051347
SENS1_HZ_PER_FPM = 0.0175179597926126
K1_E_HZ_PER_MS = -0.0005584472450243538
K1_N_HZ_PER_MS = 0.04296974691565424
SIGMA_MEAS_HZ = 4.3
SIGMA_DF0_HZ = 1.5202795795510773
OCXO_1825_MEAN_HZ = 160.79
OCXO_1825_STD_HZ = 11.2


def empirical_counts_by_regime(
    cases: tuple[HistoricalWaterImpactCase, ...] = HISTORICAL_WATER_IMPACTS,
) -> dict[str, dict[str, int]]:
    """Tabulate observed feature counts (k, n) for each structural impact regime."""
    regimes = ("H1_high_speed_impact", "H2a_controlled_ditching", "H2b_unconfigured_ditching")
    out: dict[str, dict[str, int]] = {}
    for reg in regimes:
        sub = [c for c in cases if c.regime == reg]
        n = len(sub)
        out[reg] = {
            "n": n,
            "k_E1_flaps_0deg": sum(int(c.flaps_retracted_0deg) for c in sub),
            "k_E2_cabin_frag": sum(int(c.cabin_interior_fragmentation) for c in sub),
            "k_E3_control_shear": sum(int(c.control_surface_high_energy_shear) for c in sub),
        }
    return out


def beta_predictive_prob(k: int, n: int, alpha0: float, beta0: float) -> float:
    """Posterior predictive probability P(E=1 | k, n, Beta(alpha0, beta0))."""
    return (k + alpha0) / (n + alpha0 + beta0)


def compute_structural_bayes_factors(
    alpha0: float = 0.5,
    beta0: float = 0.5,
    n_mc: int = 20_000,
    seed: int = 20261214,
) -> dict:
    """Compute exact posterior-predictive and Monte Carlo structural Bayes factors.

    Evaluates:
      - H1 (High-Speed Steep Impact) vs H2a (Controlled Intact Ditching, Vance-style)
      - H1 (High-Speed Steep Impact) vs H2b (Unconfigured/Failed Ditching Attempt, ET961-style)

    Includes:
      1. Exact empirical Beta-Binomial predictive Bayes factors (Jeffreys & Laplace).
      2. Monte Carlo uncertainty propagation (median & 95% CI on log10 BF).
      3. Flaperon-neutralized ablation (E3 BF = 1.0) to prove immunity to flaperon dispute.
      4. Conservative expert-bounded & correlated-(E1, E2) sensitivity tests.
    """
    counts = empirical_counts_by_regime()
    rng = np.random.default_rng(seed)

    def _channel_probs(a0: float, b0: float) -> dict[str, dict[str, float]]:
        probs: dict[str, dict[str, float]] = {}
        for reg, c in counts.items():
            n = c["n"]
            probs[reg] = {
                "E1_flaps_0deg": beta_predictive_prob(c["k_E1_flaps_0deg"], n, a0, b0),
                "E2_cabin_frag": beta_predictive_prob(c["k_E2_cabin_frag"], n, a0, b0),
                "E3_flaperon_shear": beta_predictive_prob(c["k_E3_control_shear"], n, a0, b0),
            }
        return probs

    def _summarize_model(probs: dict[str, dict[str, float]], e3_weight: float = 1.0) -> dict:
        def _bf(num_reg: str, den_reg: str) -> dict:
            bf_e1 = probs[num_reg]["E1_flaps_0deg"] / probs[den_reg]["E1_flaps_0deg"]
            bf_e2 = probs[num_reg]["E2_cabin_frag"] / probs[den_reg]["E2_cabin_frag"]
            bf_e3_raw = probs[num_reg]["E3_flaperon_shear"] / probs[den_reg]["E3_flaperon_shear"]
            bf_e3 = bf_e3_raw ** e3_weight
            bf_tot = bf_e1 * bf_e2 * bf_e3
            return {
                "bf_E1_flaps_0deg": round(bf_e1, 3),
                "bf_E2_cabin_frag": round(bf_e2, 3),
                "bf_E3_flaperon_shear": round(bf_e3, 3),
                "bf_total": round(bf_tot, 2),
                "log10_bf_E1": round(math.log10(bf_e1), 3),
                "log10_bf_E2": round(math.log10(bf_e2), 3),
                "log10_bf_E3": round(math.log10(bf_e3), 3),
                "log10_bf_total": round(math.log10(bf_tot), 3),
                "posterior_H1_equal_priors": round(bf_tot / (1.0 + bf_tot), 6),
            }

        return {
            "channel_probabilities": {
                reg: {k: round(v, 4) for k, v in d.items()} for reg, d in probs.items()
            },
            "H1_vs_H2a_controlled_ditching": _bf("H1_high_speed_impact", "H2a_controlled_ditching"),
            "H1_vs_H2b_unconfigured_ditching": _bf("H1_high_speed_impact", "H2b_unconfigured_ditching"),
        }

    # 1. Primary Jeffreys Beta(0.5, 0.5) empirical calibration
    #    Note: For E3 (flaperon), DGA-TA acknowledged FEM limitations, so we ALSO report
    #    a dampened E3 (weight 0.5) and completely neutralized E3 (weight 0.0)!
    jeffreys_probs = _channel_probs(alpha0, beta0)
    jeffreys_full = _summarize_model(jeffreys_probs, e3_weight=1.0)
    jeffreys_e3_dampened = _summarize_model(jeffreys_probs, e3_weight=0.5)
    jeffreys_no_flaperon = _summarize_model(jeffreys_probs, e3_weight=0.0)

    # 2. Laplace Beta(1.0, 1.0) uniform-prior empirical calibration
    laplace_probs = _channel_probs(1.0, 1.0)
    laplace_full = _summarize_model(laplace_probs, e3_weight=1.0)
    laplace_no_flaperon = _summarize_model(laplace_probs, e3_weight=0.0)

    # 3. Monte Carlo posterior draws over Beta parameters (Jeffreys prior, E3 dampened 0.5 & full 1.0)
    mc_samples: dict[str, dict[str, np.ndarray]] = {}
    for reg, c in counts.items():
        n = c["n"]
        mc_samples[reg] = {
            "E1": rng.beta(c["k_E1_flaps_0deg"] + alpha0, n - c["k_E1_flaps_0deg"] + beta0, size=n_mc),
            "E2": rng.beta(c["k_E2_cabin_frag"] + alpha0, n - c["k_E2_cabin_frag"] + beta0, size=n_mc),
            "E3": rng.beta(c["k_E3_control_shear"] + alpha0, n - c["k_E3_control_shear"] + beta0, size=n_mc),
        }

    def _mc_log10_bf(den_reg: str, e3_weight: float) -> dict[str, float]:
        r1 = mc_samples["H1_high_speed_impact"]["E1"] / mc_samples[den_reg]["E1"]
        r2 = mc_samples["H1_high_speed_impact"]["E2"] / mc_samples[den_reg]["E2"]
        r3 = (mc_samples["H1_high_speed_impact"]["E3"] / mc_samples[den_reg]["E3"]) ** e3_weight
        lbf = np.log10(r1 * r2 * r3)
        return {
            "median_log10_bf": round(float(np.median(lbf)), 3),
            "ci95_log10_bf": [round(float(np.percentile(lbf, 2.5)), 3), round(float(np.percentile(lbf, 97.5)), 3)],
            "p_gt_1_strong": round(float(np.mean(lbf > 1.0)), 4),
            "p_gt_2_decisive": round(float(np.mean(lbf > 2.0)), 4),
        }

    mc_uncertainty = {
        "H1_vs_H2a_full_E1_E2_E3": _mc_log10_bf("H2a_controlled_ditching", e3_weight=1.0),
        "H1_vs_H2a_dampened_E3_0p5": _mc_log10_bf("H2a_controlled_ditching", e3_weight=0.5),
        "H1_vs_H2a_no_flaperon_E1_E2_only": _mc_log10_bf("H2a_controlled_ditching", e3_weight=0.0),
        "H1_vs_H2b_full_E1_E2_E3": _mc_log10_bf("H2b_unconfigured_ditching", e3_weight=1.0),
        "H1_vs_H2b_no_flaperon_E1_E2_only": _mc_log10_bf("H2b_unconfigured_ditching", e3_weight=0.0),
    }

    # 4. Correlated (E1, E2) & Conservative Expert-Bounded Sensitivity
    #    Suppose under H2a (intended controlled ditching), if flaps somehow stayed at 0 deg (p=0.05),
    #    conditional breakup probability P(E2=1 | E1=1, H2a) jumps to 0.40 (instead of 0.05 independent),
    #    and flaperon E3 is discounted to BF=2.0 (or 1.0).
    p_e1_e2_h1 = 0.96 * 0.95  # 0.912
    p_e1_e2_h2a_corr = 0.05 * 0.40  # 0.020 (generous 5% no-flap rate x 40% breakup given no flaps)
    p_e1_e2_h2b_corr = 0.60 * 0.60  # 0.360 (ET961-style failed-flap ditching attempt)
    bf_e3_conservative = 2.0  # modest 2:1 for upper-surface crack / hinge shear / no lower-skin crush

    bf_h1_h2a_corr_no_e3 = p_e1_e2_h1 / p_e1_e2_h2a_corr
    bf_h1_h2a_corr_with_e3 = bf_h1_h2a_corr_no_e3 * bf_e3_conservative
    bf_h1_h2b_corr_no_e3 = p_e1_e2_h1 / p_e1_e2_h2b_corr
    bf_h1_h2b_corr_with_e3 = bf_h1_h2b_corr_no_e3 * bf_e3_conservative

    correlated_conservative = {
        "assumptions": {
            "P_E1_E2_given_H1": round(p_e1_e2_h1, 4),
            "P_E1_given_H2a": 0.05,
            "P_E2_given_E1_H2a": 0.40,
            "P_E1_E2_given_H2a": round(p_e1_e2_h2a_corr, 4),
            "P_E1_given_H2b": 0.60,
            "P_E2_given_E1_H2b": 0.60,
            "P_E1_E2_given_H2b": round(p_e1_e2_h2b_corr, 4),
            "BF_E3_flaperon_conservative": bf_e3_conservative,
        },
        "H1_vs_H2a_correlated_no_E3": {
            "bf": round(bf_h1_h2a_corr_no_e3, 2),
            "log10_bf": round(math.log10(bf_h1_h2a_corr_no_e3), 3),
            "posterior_H1_equal_priors": round(bf_h1_h2a_corr_no_e3 / (1.0 + bf_h1_h2a_corr_no_e3), 5),
        },
        "H1_vs_H2a_correlated_with_conservative_E3": {
            "bf": round(bf_h1_h2a_corr_with_e3, 2),
            "log10_bf": round(math.log10(bf_h1_h2a_corr_with_e3), 3),
            "posterior_H1_equal_priors": round(bf_h1_h2a_corr_with_e3 / (1.0 + bf_h1_h2a_corr_with_e3), 5),
        },
        "H1_vs_H2b_correlated_no_E3": {
            "bf": round(bf_h1_h2b_corr_no_e3, 2),
            "log10_bf": round(math.log10(bf_h1_h2b_corr_no_e3), 3),
            "posterior_H1_equal_priors": round(bf_h1_h2b_corr_no_e3 / (1.0 + bf_h1_h2b_corr_no_e3), 5),
        },
        "H1_vs_H2b_correlated_with_conservative_E3": {
            "bf": round(bf_h1_h2b_corr_with_e3, 2),
            "log10_bf": round(math.log10(bf_h1_h2b_corr_with_e3), 3),
            "posterior_H1_equal_priors": round(bf_h1_h2b_corr_with_e3 / (1.0 + bf_h1_h2b_corr_with_e3), 5),
        },
    }

    return {
        "empirical_counts": counts,
        "jeffreys_full_E1_E2_E3": jeffreys_full,
        "jeffreys_dampened_E3_0p5": jeffreys_e3_dampened,
        "jeffreys_no_flaperon_E1_E2_only": jeffreys_no_flaperon,
        "laplace_full_E1_E2_E3": laplace_full,
        "laplace_no_flaperon_E1_E2_only": laplace_no_flaperon,
        "mc_uncertainty": mc_uncertainty,
        "correlated_conservative_sensitivity": correlated_conservative,
    }


def compute_001929_only_bfo_bayes_factor(n_samples: int = 100_000, seed: int = 20261215) -> dict:
    """Compute exact single-point BFO marginal likelihoods using ONLY 00:19:29 UTC (+182 Hz),
    completely discarding the 00:19:37 UTC (-2 Hz) burst (testing the BER/C/N0 escape hatch).
    """
    rng = np.random.default_rng(seed)
    sigma_tot = math.sqrt(SIGMA_MEAS_HZ**2 + SIGMA_DF0_HZ**2)

    def _log_z_from_samples(vz1_fpm: np.ndarray, gs_kt: np.ndarray, track_deg: np.ndarray, a_ocxo: np.ndarray) -> float:
        rad = np.deg2rad(track_deg)
        v_ms = gs_kt * KT_TO_M_S
        v_e = v_ms * np.sin(rad)
        v_n = v_ms * np.cos(rad)
        bfo_pred = BFO1_STAT_HZ + K1_E_HZ_PER_MS * v_e + K1_N_HZ_PER_MS * v_n + SENS1_HZ_PER_FPM * vz1_fpm + a_ocxo
        ll = -0.5 * ((Y1_OBS_HZ - bfo_pred) / sigma_tot) ** 2 - math.log(sigma_tot * math.sqrt(2.0 * math.pi))
        m = float(np.max(ll))
        return m + math.log(float(np.mean(np.exp(ll - m))))

    # H1b: Steep descent underway at 00:19:29, minimal OCXO A in [0, 25] Hz (same prior as Worker 5)
    log_z_h1b = _log_z_from_samples(
        vz1_fpm=rng.uniform(-15000.0, -1000.0, size=n_samples),
        gs_kt=rng.uniform(250.0, 500.0, size=n_samples),
        track_deg=rng.uniform(150.0, 210.0, size=n_samples),
        a_ocxo=rng.uniform(0.0, 25.0, size=n_samples),
    )

    # H3: Steep descent underway at 00:19:29, calibrated positive 18:25 OCXO
    a_cal = np.clip(rng.normal(OCXO_1825_MEAN_HZ, OCXO_1825_STD_HZ, size=n_samples), 0.0, 300.0)
    log_z_h3 = _log_z_from_samples(
        vz1_fpm=rng.uniform(-20000.0, -2000.0, size=n_samples),
        gs_kt=rng.uniform(250.0, 500.0, size=n_samples),
        track_deg=rng.uniform(150.0, 210.0, size=n_samples),
        a_ocxo=a_cal,
    )

    # H2_zero_ocxo: Controlled glide (-3000 to -500 fpm), ZERO OCXO (most charitable possible to H2!)
    log_z_h2_zero_ocxo = _log_z_from_samples(
        vz1_fpm=rng.uniform(-3000.0, -500.0, size=n_samples),
        gs_kt=rng.uniform(200.0, 320.0, size=n_samples),
        track_deg=rng.uniform(150.0, 210.0, size=n_samples),
        a_ocxo=np.zeros(n_samples),
    )

    # H2_minimal_ocxo: Controlled glide (-3000 to -500 fpm), minimal OCXO A in [0, 25] Hz
    log_z_h2_min_ocxo = _log_z_from_samples(
        vz1_fpm=rng.uniform(-3000.0, -500.0, size=n_samples),
        gs_kt=rng.uniform(200.0, 320.0, size=n_samples),
        track_deg=rng.uniform(150.0, 210.0, size=n_samples),
        a_ocxo=rng.uniform(0.0, 25.0, size=n_samples),
    )

    # H2_calibrated_ocxo: Controlled glide (-3000 to -500 fpm), calibrated positive 18:25 OCXO
    log_z_h2_cal_ocxo = _log_z_from_samples(
        vz1_fpm=rng.uniform(-3000.0, -500.0, size=n_samples),
        gs_kt=rng.uniform(200.0, 320.0, size=n_samples),
        track_deg=rng.uniform(150.0, 210.0, size=n_samples),
        a_ocxo=a_cal,
    )

    # Reference z-score of 00:19:29 (+182 Hz) relative to -2000 fpm and -3000 fpm southbound 260 kt glide (zero OCXO)
    bfo_glide_2000 = BFO1_STAT_HZ + K1_N_HZ_PER_MS * (-260.0 * KT_TO_M_S) + SENS1_HZ_PER_FPM * (-2000.0)
    bfo_glide_3000 = BFO1_STAT_HZ + K1_N_HZ_PER_MS * (-260.0 * KT_TO_M_S) + SENS1_HZ_PER_FPM * (-3000.0)

    ln10 = math.log(10.0)
    return {
        "y1_obs_hz": Y1_OBS_HZ,
        "sigma_total_hz": round(sigma_tot, 4),
        "bfo_pred_glide_2000fpm_zero_ocxo_hz": round(bfo_glide_2000, 2),
        "bfo_pred_glide_3000fpm_zero_ocxo_hz": round(bfo_glide_3000, 2),
        "z_deficit_vs_2000fpm_zero_ocxo": round((Y1_OBS_HZ - bfo_glide_2000) / sigma_tot, 2),
        "z_deficit_vs_3000fpm_zero_ocxo": round((Y1_OBS_HZ - bfo_glide_3000) / sigma_tot, 2),
        "log_z": {
            "H1b_minimal_ocxo": round(log_z_h1b, 3),
            "H3_calibrated_ocxo": round(log_z_h3, 3),
            "H2_zero_ocxo_charitable": round(log_z_h2_zero_ocxo, 3),
            "H2_minimal_ocxo": round(log_z_h2_min_ocxo, 3),
            "H2_calibrated_ocxo": round(log_z_h2_cal_ocxo, 3),
        },
        "log10_bf_001929_only": {
            "H1b_vs_H2_zero_ocxo_charitable": round((log_z_h1b - log_z_h2_zero_ocxo) / ln10, 3),
            "H1b_vs_H2_minimal_ocxo": round((log_z_h1b - log_z_h2_min_ocxo) / ln10, 3),
            "H3_vs_H2_calibrated_ocxo": round((log_z_h3 - log_z_h2_cal_ocxo) / ln10, 3),
        },
    }


def compute_joint_evidence_synthesis(structural: dict, bfo_001929: dict) -> dict:
    """Combine independent physical debris Bayes factors with Worker 5's 00:19 UTC BFO evidence
    under 3 explicit scenarios:
      A. Pure Structural Debris Only (ZERO BFO bursts used)
      B. Structural Debris + 00:19:29-Only BFO (00:19:37 -2 Hz burst 100% discarded!)
      C. Structural Debris + Full 00:19:29 & 00:19:37 BFO (Worker 5 baseline)
    """
    s_jeff_full_h2a = structural["jeffreys_full_E1_E2_E3"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    s_jeff_damp_h2a = structural["jeffreys_dampened_E3_0p5"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    s_jeff_no_e3_h2a = structural["jeffreys_no_flaperon_E1_E2_only"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    s_corr_cons_h2a = structural["correlated_conservative_sensitivity"]["H1_vs_H2a_correlated_with_conservative_E3"]["log10_bf"]

    s_jeff_full_h2b = structural["jeffreys_full_E1_E2_E3"]["H1_vs_H2b_unconfigured_ditching"]["log10_bf_total"]
    s_corr_cons_h2b = structural["correlated_conservative_sensitivity"]["H1_vs_H2b_correlated_with_conservative_E3"]["log10_bf"]

    bfo_29_charitable = bfo_001929["log10_bf_001929_only"]["H1b_vs_H2_zero_ocxo_charitable"]
    bfo_29_min_ocxo = bfo_001929["log10_bf_001929_only"]["H1b_vs_H2_minimal_ocxo"]

    return {
        "scenario_A_pure_debris_zero_bfo": {
            "H1_vs_H2a_jeffreys_full": round(s_jeff_full_h2a, 3),
            "H1_vs_H2a_jeffreys_dampened_E3": round(s_jeff_damp_h2a, 3),
            "H1_vs_H2a_jeffreys_no_flaperon": round(s_jeff_no_e3_h2a, 3),
            "H1_vs_H2a_correlated_conservative": round(s_corr_cons_h2a, 3),
            "H1_vs_H2b_jeffreys_full": round(s_jeff_full_h2b, 3),
            "H1_vs_H2b_correlated_conservative": round(s_corr_cons_h2b, 3),
        },
        "scenario_B_debris_plus_001929_only_001937_discarded": {
            "bfo_001929_only_charitable_zero_ocxo": round(bfo_29_charitable, 3),
            "bfo_001929_only_minimal_ocxo": round(bfo_29_min_ocxo, 3),
            "joint_H1_vs_H2a_jeffreys_dampened_E3_charitable_bfo": round(s_jeff_damp_h2a + bfo_29_charitable, 3),
            "joint_H1_vs_H2a_correlated_conservative_charitable_bfo": round(s_corr_cons_h2a + bfo_29_charitable, 3),
            "joint_H1_vs_H2a_jeffreys_full_min_ocxo_bfo": round(s_jeff_full_h2a + bfo_29_min_ocxo, 3),
            "joint_H1_vs_H2b_correlated_conservative_charitable_bfo": round(s_corr_cons_h2b + bfo_29_charitable, 3),
        },
        "scenario_C_debris_plus_full_worker5_0019_bfo": {
            "worker5_full_bfo_log10_bf": WORKER5_LOG10_BF_FULL_H1B_VS_H2,
            "joint_H1_vs_H2a_jeffreys_dampened_E3": round(s_jeff_damp_h2a + WORKER5_LOG10_BF_FULL_H1B_VS_H2, 3),
            "joint_H1_vs_H2a_correlated_conservative": round(s_corr_cons_h2a + WORKER5_LOG10_BF_FULL_H1B_VS_H2, 3),
            "joint_H1_vs_H2a_sigma30_df0": round(s_corr_cons_h2a + WORKER5_LOG10_BF_FULL_SIGMA30, 3),
        },
    }
