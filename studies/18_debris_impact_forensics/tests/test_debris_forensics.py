"""Pytest regression suite for MH370 Wave 3 Worker 4: Structural Impact-Energy Forensics."""

from __future__ import annotations

import json
import math
from pathlib import Path

from src.bayesian_forensics import (
    compute_001929_only_bfo_bayes_factor,
    compute_joint_evidence_synthesis,
    compute_structural_bayes_factors,
    empirical_counts_by_regime,
)
from src.debris_catalog import HISTORICAL_WATER_IMPACTS, OFFICIAL_MH370_DEBRIS
from src.impact_physics import build_b777_impact_regime_table, compute_impact_metrics
from src.run_analysis import run_all


def test_official_debris_catalog_has_all_three_channels() -> None:
    channels = {item.forensic_channel for item in OFFICIAL_MH370_DEBRIS}
    assert "E1_flap_position" in channels
    assert "E2_cabin_fragmentation" in channels
    assert "E3_flaperon_failure" in channels
    # Confirm Pemba right outboard flap & Réunion flaperon are marked confirmed
    confirmed_ids = {item.item_id for item in OFFICIAL_MH370_DEBRIS if item.certainty == "confirmed"}
    assert "Item 1" in confirmed_ids
    assert "Item 20 (ATSB Part 5)" in confirmed_ids


def test_historical_comparator_counts_exact() -> None:
    counts = empirical_counts_by_regime(HISTORICAL_WATER_IMPACTS)
    assert counts["H2a_controlled_ditching"]["n"] == 5
    assert counts["H2a_controlled_ditching"]["k_E1_flaps_0deg"] == 0
    assert counts["H2a_controlled_ditching"]["k_E2_cabin_frag"] == 0
    assert counts["H1_high_speed_impact"]["n"] == 6
    assert counts["H1_high_speed_impact"]["k_E1_flaps_0deg"] == 6
    assert counts["H1_high_speed_impact"]["k_E2_cabin_frag"] == 6
    assert counts["H2b_unconfigured_ditching"]["n"] == 3


def test_impact_physics_energy_and_pressure_scaling() -> None:
    table = build_b777_impact_regime_table()
    by_name = {r["name"]: r for r in table["regimes"]}
    us1549 = by_name["H2a_controlled_ditching_flaps20_30"]
    w5_low = by_name["H1_steep_dive_worker5_low"]
    w5_high = by_name["H1_steep_dive_worker5_high"]

    # Vertical stagnation pressure must scale as (v_vert_2 / v_vert_1)^2
    expected_ratio = (14916.0 / 780.0) ** 2
    assert math.isclose(w5_low["vertical_q_ratio_vs_us1549"], expected_ratio, rel_tol=0.02)
    assert w5_low["vertical_q_ratio_vs_us1549"] > 350.0
    assert w5_high["vertical_q_ratio_vs_us1549"] > 550.0
    assert us1549["exceeds_hull_rupture_factor"] < 0.1
    assert w5_low["exceeds_hull_rupture_factor"] > 9.0

    # Flap deployment reduces kinetic energy by >40% (180 kt -> 135 kt)
    assert 40.0 < table["flap_deployment_ke_reduction_180_to_135_pct"] < 50.0

    # Consistency guard when vertical speed > nominal total speed
    clipped = compute_impact_metrics("test", "test", total_speed_kt=50.0, vertical_speed_fpm=-15000.0)
    assert math.isclose(clipped.flight_path_angle_deg, 90.0, abs_tol=1e-6)


def test_structural_bayes_factor_ablation_monotonicity() -> None:
    s = compute_structural_bayes_factors()
    lbf_full = s["jeffreys_full_E1_E2_E3"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    lbf_damp = s["jeffreys_dampened_E3_0p5"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    lbf_no_e3 = s["jeffreys_no_flaperon_E1_E2_only"]["H1_vs_H2a_controlled_ditching"]["log10_bf_total"]
    lbf_corr = s["correlated_conservative_sensitivity"]["H1_vs_H2a_correlated_with_conservative_E3"]["log10_bf"]

    # Monotonic ordering as E3 weight drops from 1.0 -> 0.5 -> 0.0
    assert lbf_full > lbf_damp > lbf_no_e3 > 2.0
    # Even correlated conservative sensitivity remains near/above ~100:1 (~1.96)
    assert lbf_corr > 1.9
    # Monte Carlo 95% CI lower bound stays > 1.0 (strong evidence) even without flaperon
    assert s["mc_uncertainty"]["H1_vs_H2a_no_flaperon_E1_E2_only"]["ci95_log10_bf"][0] > 1.0


def test_001929_only_bfo_rejects_controlled_glide_without_001937() -> None:
    bfo29 = compute_001929_only_bfo_bayes_factor()
    # 00:19:29 (+182 Hz) is >5 sigma below -3000 fpm glide even with ZERO OCXO overshoot
    assert bfo29["z_deficit_vs_2000fpm_zero_ocxo"] < -9.0
    assert bfo29["z_deficit_vs_3000fpm_zero_ocxo"] < -5.0
    lbf_zero = bfo29["log10_bf_001929_only"]["H1b_vs_H2_zero_ocxo_charitable"]
    lbf_min = bfo29["log10_bf_001929_only"]["H1b_vs_H2_minimal_ocxo"]
    lbf_cal = bfo29["log10_bf_001929_only"]["H3_vs_H2_calibrated_ocxo"]
    assert lbf_zero > 6.0
    assert lbf_min > lbf_zero
    assert lbf_cal > 150.0


def test_joint_synthesis_and_results_json_reproducible(tmp_path: Path) -> None:
    out_file = tmp_path / "results.json"
    res = run_all(out_file)
    loaded = json.loads(out_file.read_text(encoding="utf-8"))
    assert loaded["policy"].startswith("HARD MH370 SOCIAL EMBARGO")

    joint = loaded["joint_evidence_synthesis"]
    # Scenario B (00:19:37 completely discarded) must exceed log10 BF = +8.5 vs H2a and +7.0 vs H2b
    assert joint["scenario_B_debris_plus_001929_only_001937_discarded"]["joint_H1_vs_H2a_correlated_conservative_charitable_bfo"] > 8.5
    assert joint["scenario_B_debris_plus_001929_only_001937_discarded"]["joint_H1_vs_H2b_correlated_conservative_charitable_bfo"] > 7.0
    # Scenario C (full Worker 5 + debris) must exceed +430
    assert joint["scenario_C_debris_plus_full_worker5_0019_bfo"]["joint_H1_vs_H2a_correlated_conservative"] > 430.0
    assert res["joint_evidence_synthesis"] == joint
