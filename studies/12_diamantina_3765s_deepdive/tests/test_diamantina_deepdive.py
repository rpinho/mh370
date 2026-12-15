"""
Reproducible forensic pytest suite for MH370 Wave 2 Worker 4:
Hypothesis B (37.18°S–37.75°S & #1 Diamantina Cluster -37.650, 88.529).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

RESULTS_PATH = ROOT / "results.json"


@pytest.fixture(scope="module")
def results() -> dict:
    assert RESULTS_PATH.exists(), "Run src/assemble_results.py first"
    return json.loads(RESULTS_PATH.read_text())


def test_embargo_and_schema(results: dict) -> None:
    assert "social-media posts" in results["embargo"]
    for k in (
        "executive_verdict",
        "pillar1_terrain_and_provenance",
        "pillar2_barnacle_sst_drift_lag",
        "pillar3_acoustic_check",
    ):
        assert k in results


def test_pillar1_bathy_crosscheck_and_geometry(results: dict) -> None:
    p1 = results["pillar1_terrain_and_provenance"]
    xc = p1["bathy_crosscheck"]
    assert xc["n_overlap_pixels"] > 2_000_000
    assert abs(xc["mean_bias_m"]) < 5.0
    assert xc["rmse_m"] < 20.0
    assert 80.0 < xc["gmrt_native_spacing_m"][0] < 120.0

    # #1 Diamantina cluster sits inside (west of) 7th Arc within +/-25 NM
    d1 = p1["key_points"]["diamantina_rank1_cluster"]
    assert d1["side"] == "inside_west"
    assert -20.0 < d1["signed_offset_nm"] < -15.0
    assert abs(d1["signed_offset_km"] - d1["signed_offset_nm"] * 1.852) < 0.05

    # On-arc reference points have 0.0 NM offset
    for k in ("zero_loiter_37p18S_0NM", "zero_loiter_37p36S_0NM", "zero_loiter_37p65S_0NM", "zero_loiter_37p75S_0NM"):
        assert p1["key_points"][k]["abs_offset_nm"] < 0.01


def test_pillar1_slope_monotonicity_and_pod_ordering(results: dict) -> None:
    p1 = results["pillar1_terrain_and_provenance"]
    for sec in (
        "cluster1_connected_steep",
        "cluster1_20km_box",
        "corridor_3718S_3775S_pm25NM",
        "corridor_3718S_3775S_pm10NM",
        "corridor_3718S_3775S_west_m25_m10NM",
        "corridor_3718S_3775S_east_p10_p25NM",
    ):
        s = p1[sec]
        sl = s["slope_deg"]
        # Strict monotonicity of exceedance areas
        assert sl["gt15_km2"] >= sl["gt25_km2"] >= sl["gt35_km2"] >= 0.0
        # HUGIN AUV POD >= Deep Tow SSS POD on rugged terrain
        assert s["koopman_pod_auv_hugin"]["mean"] >= s["koopman_pod_deeptow"]["mean"]
        # GO Phoenix never operated south of 35.3S
        assert s["coverage"]["phase2_gophoenix_sas"]["pct"] == 0.0

    # Connected #1 cluster is genuinely extreme (>50 deg max slope, POD_DT < 0.25)
    c1 = p1["cluster1_connected_steep"]
    assert c1["slope_deg"]["max"] > 50.0
    assert c1["koopman_pod_deeptow"]["mean"] < 0.25
    assert c1["koopman_pod_auv_hugin"]["mean"] < 0.50


def test_pillar2_barnacle_sst_lag_physics(results: dict) -> None:
    p2 = results["pillar2_barnacle_sst_drift_lag"]
    pens = p2["penalties_vs_34p5S"]

    # Check all requested lags exist
    for lag in ("0", "7", "14", "21", "30", "45"):
        assert lag in pens

    # Lag 0d: 34.5S is inside [18,22]C, while 37.36S & Diamantina #1 are <17C with strong penalty
    assert 18.5 < pens["0"]["ref_34.50S_adv_sst_c"] < 21.0
    assert pens["0"]["targets"]["37.36S_0NM"]["adv_sst_c"] < 17.0
    assert pens["0"]["targets"]["diamantina_rank1_37.65S_88.53E"]["adv_sst_c"] < 16.5
    assert pens["0"]["targets"]["37.36S_0NM"]["delta_lnL_sst_adv_int18_22_s1p0"] < -2.0
    assert pens["0"]["targets"]["diamantina_rank1_37.65S_88.53E"]["delta_lnL_sst_adv_int18_22_s1p0"] < -4.0

    # SODA northward drift warms 37.36S and Diamantina #1 by day 45, relaxing the SST penalty
    for tname in ("37.36S_0NM", "37.65S_0NM", "diamantina_rank1_37.65S_88.53E"):
        t0 = pens["0"]["targets"][tname]
        t45 = pens["45"]["targets"][tname]
        assert t45["northward_drift_deg"] > 1.0
        assert t45["adv_sst_c"] > t0["adv_sst_c"] + 1.5
        assert t45["delta_lnL_sst_adv_int18_22_s1p0"] > t0["delta_lnL_sst_adv_int18_22_s1p0"] + 2.0


def test_pillar3_acoustic_open_basin_and_positive_control(results: dict) -> None:
    p3 = results["pillar3_acoustic_check"]
    by_id = {r["id"]: r for r in p3["targets"]}

    # Positive control (32.2S 0 NM) reproduces Worker 2: HA01 open, HA08s shadowed > 20 dB
    ctrl = by_id["ctrl_32.2S_0NM"]["stations"]
    assert abs(ctrl["HA01"]["sofar_5hz"]["delta_tl_dB"]) < 3.0
    assert ctrl["HA08s"]["sofar_5hz"]["delta_tl_dB"] > 20.0
    assert ctrl["HA08s"]["surface_10m_5hz"]["delta_tl_dB"] > 20.0

    # Zero Hypothesis B targets achieve >= 20 dB shadow at HA01 or HA08s
    assert p3["hypothesis_b_summary"]["any_ge_20dB_shadow_ha01_or_ha08s"] is False
    # Diamantina #1 is completely open to both stations (< 1 dB SOFAR, < 10 dB surface)
    d1 = by_id["diamantina_rank1_centroid"]["stations"]
    assert abs(d1["HA01"]["sofar_5hz"]["delta_tl_dB"]) < 1.0
    assert abs(d1["HA08s"]["sofar_5hz"]["delta_tl_dB"]) < 1.0
    assert d1["HA01"]["surface_10m_5hz"]["delta_tl_dB"] < 10.0
    assert d1["HA08s"]["surface_10m_5hz"]["delta_tl_dB"] < 10.0

    # Verify zero GMRT southern-boundary extrapolation along all paths
    for r in p3["targets"]:
        for sk in ("HA01", "HA08s"):
            assert r["stations"][sk]["min_lat_along_path"] > -38.02
