"""Pytest verification suite for MH370 Inmarsat OCXO Calibration & 00:19 UTC Bayesian Audit."""

from __future__ import annotations

import numpy as np
import pytest

from src.bayesian_audit import (
    exact_2pt_marginal_loglik,
    run_df0_sensitivity_sweep,
    run_hypothesis_comparison,
)
from src.calibration import calibrate_1825_ocxo, calibrate_delta_f0
from src.data_log import (
    AES_KLIA_ECEF_KM,
    C_LIGHT_KM_S,
    GES_PERTH_ECEF_KM,
    KLIA_BTO_CALIB,
    KPH_TO_M_S,
    SAT_TABLE4_T,
    SAT_TABLE4_VEL_KM_S,
    hms_to_sec,
)
from src.physics import (
    EPHEMERIS,
    predict_bfo_components,
    vertical_doppler_sensitivity_hz_per_100fpm,
)


def test_ephemeris_and_ashton_table_calibration():
    """Verify 3D WGS84 physics reproduces Ashton et al. (2015) Tables 3, 4, 5, 7, 8."""
    _, v_interp = EPHEMERIS.pos_vel(SAT_TABLE4_T)
    assert np.max(np.linalg.norm(v_interp - SAT_TABLE4_VEL_KM_S, axis=-1)) < 1e-12

    # Ashton Table 3: KLIA tarmac BTO bias
    biases = []
    for t_s, bto_meas in KLIA_BTO_CALIB:
        p_s, _ = EPHEMERIS.pos_vel(t_s)
        path_km = 2.0 * (
            np.linalg.norm(p_s - GES_PERTH_ECEF_KM) + np.linalg.norm(p_s - AES_KLIA_ECEF_KM)
        )
        biases.append(bto_meas - (path_km / C_LIGHT_KM_S) * 1e6)
    assert abs(float(np.mean(biases)) - (-495679.0)) < 1.0

    # Ashton Table 5: KLIA tarmac BFO = 88 Hz
    c5 = predict_bfo_components(hms_to_sec(16, 30, 0), 2.75, 101.71, 0.02, 0.0, 0.0, 0.0)
    assert abs(float(c5.bfo_total) - 88.0) < 0.5

    # Ashton Table 7: 17:07 UTC track sensitivity
    t1707 = hms_to_sec(17, 7, 19)
    for trk, ref in [(0.0, 132.6), (25.0, 129.7), (50.0, 121.1)]:
        c = predict_bfo_components(t1707, 5.27, 102.79, 10.668, 867.0 * KPH_TO_M_S, trk, 0.0)
        assert abs(float(c.bfo_total) - ref) < 1.5

    # Ashton Table 8: 17:07 UTC latitude sensitivity
    for lat, ref in [(0.27, 125.7), (5.27, 129.7), (10.27, 133.4)]:
        c = predict_bfo_components(t1707, lat, 102.79, 10.668, 867.0 * KPH_TO_M_S, 25.0, 0.0)
        assert abs(float(c.bfo_total) - ref) < 1.5


def test_dual_segment_delta_f0_consistency():
    """Early known-position (16:00-17:07) and cruise (19:41-00:11) Δf_0 calibrations must agree."""
    cal = calibrate_delta_f0()
    assert 147.0 < cal["early_1600_1707"]["mean_hz"] < 154.0
    assert 146.0 < cal["cruise_1941_0011"]["mean_hz"] < 152.0
    assert abs(cal["joint"]["consistency_z"]) < 1.5
    assert 147.5 < cal["joint"]["mean_hz"] < 151.5


def test_1825_ocxo_positive_overshoot_and_decay():
    """18:25 UTC SDU reboot must show strong positive overshoot and ~10-18 Hz 8-second drop."""
    oc = calibrate_1825_ocxo(seed=1234, n_mcmc=8000, burn=2000)
    assert oc["mle_free"]["A_hz"] > 140.0
    assert 70.0 < oc["mle_free"]["tau_s"] < 130.0
    assert oc["mle_free"]["rms_hz"] < 1.5
    assert oc["null_constant_bfo"]["delta_chi2_vs_free"] > 500.0
    assert 8.0 < oc["mcmc_posterior"]["drop_8s_hz"]["median"] < 20.0
    assert oc["mcmc_posterior"]["initial_slope_hz_per_s"]["median"] < -1.0


def test_exact_2pt_marginal_loglik_matches_2d_gaussian():
    """Verify sum/difference analytic marginalization matches exact 2x2 multivariate normal."""
    from scipy.stats import multivariate_normal

    sigma_m = 4.3
    for sigma_b in (1.5, 5.0, 15.0, 30.0):
        cov = np.array([
            [sigma_m**2 + sigma_b**2, sigma_b**2],
            [sigma_b**2, sigma_m**2 + sigma_b**2],
        ])
        p1, p2 = 175.0, -10.0
        ll_fast = float(exact_2pt_marginal_loglik(p1, p2, sigma_m, sigma_b))
        ll_ref = float(multivariate_normal.logpdf([182.0, -2.0], mean=[p1, p2], cov=cov))
        assert abs(ll_fast - ll_ref) < 1e-11


def test_bayes_factors_and_bank_bounds():
    """Accelerating descent decisively beats H2 glide and H1a steady dive; bank-only is < 7 Hz."""
    res = run_hypothesis_comparison(mu_df0=149.17, sigma_df0=1.52, seed=20261214)
    assert res["config"]["surrogate_max_err_hz"] < 0.25
    bf = res["bayes_factors"]
    assert bf["log10_BF_H1b_vs_H2"] > 300.0
    assert bf["log10_BF_H3_vs_H2"] > 300.0
    assert bf["log10_BF_H1b_vs_H1a"] > 200.0
    assert bf["log10_BF_H3_vs_H3_bank_only"] > 100.0
    assert abs(bf["log10_BF_H1b_vs_H3"]) < 1.0

    # Exact bank-only upper bounds
    assert res["bank_only_bounds"]["max_abs_dBFO_8s_bank_45deg_500kt_hz"] < 4.0
    assert res["bank_only_bounds"]["max_abs_dBFO_8s_bank_60deg_500kt_hz"] < 7.0

    # Adversarial H2 OCXO requirement must be strongly negative
    adv = res["adversarial_h2_ocxo_requirement"]
    assert adv["required_ocxo_t1_hz"] < -30.0
    assert adv["required_ocxo_t2_hz"] < -200.0
    assert adv["required_ocxo_slope_hz_per_s"] < -20.0


def test_df0_sensitivity_az_invariance():
    """Downward acceleration a_z must remain invariant across σ(Δf_0) from 1.5 to 30 Hz."""
    sweep = run_df0_sensitivity_sweep(mu_df0=149.17, sigmas_df0=(1.5, 15.0, 30.0), seed=20261214)
    az_h1b = [sweep[k]["H1b_az_g"]["median"] for k in sweep]
    az_h3 = [sweep[k]["H3_az_g"]["median"] for k in sweep]
    assert max(az_h1b) - min(az_h1b) < 0.01
    assert max(az_h3) - min(az_h3) < 0.02
    # Even at ±30 Hz Δf_0 uncertainty, accelerating dive still decisively beats H2 glide
    assert sweep["sigma_df0_30Hz"]["log10_BF_H1b_vs_H2"] > 100.0
