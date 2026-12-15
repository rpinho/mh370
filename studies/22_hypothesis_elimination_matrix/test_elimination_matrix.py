"""Pytest verification suite for MH370 Wave 3 Worker 8: Hypothesis Elimination Matrix."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import build_elimination_matrix as bem

OUT_DIR = bem.OUT_DIR


@pytest.fixture(scope="module")
def matrix_data():
    d = bem.load_all_sources()
    res = bem.build_matrix(d)
    return d, res


def test_all_15_upstream_sources_loaded(matrix_data):
    d, res = matrix_data
    expected = {f"{i:02d}" for i in range(1, 15)} | {"ulich"}
    assert set(d.keys()) == expected
    assert set(res["upstream_sources_loaded"]) == expected


def test_matrix_dimensions_9x9(matrix_data):
    _, res = matrix_data
    assert len(res["constraints"]) == 9
    assert len(res["hypotheses"]) == 9
    c_keys = [c["key"] for c in res["constraints"]]
    for h in res["hypotheses"]:
        assert set(h["scores"].keys()) == set(c_keys)
        total = h["tally"]["PASS"] + h["tally"]["CONDITIONAL"] + h["tally"]["FALSIFIED"]
        assert total == 9
        for ck in c_keys:
            sc = h["scores"][ck]
            assert sc["status"] in ("PASS", "CONDITIONAL", "FALSIFIED")
            assert len(sc["metric"].strip()) > 0
            assert len(sc["detail"].strip()) > 0
            assert len(sc["sources"]) >= 1


def test_survivors_h_a_and_h_b(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-A"]["verdict"] == "SURVIVOR #1"
    assert by_id["H-A"]["tally"]["FALSIFIED"] == 0
    assert by_id["H-A"]["tally"]["PASS"] == 9

    assert by_id["H-B"]["verdict"] == "SURVIVOR #2"
    assert by_id["H-B"]["tally"]["FALSIFIED"] == 0
    assert by_id["H-B"]["scores"]["C6_barnacle_sst"]["status"] == "CONDITIONAL"


def test_ulich_viirs_h_c_overlap_and_lee(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    hc = by_id["H-C"]
    assert "OVERLAPS H-B" in hc["verdict"]
    assert "LEE" in hc["verdict"]
    assert hc["scores"]["C1_bto"]["status"] == "PASS"
    assert hc["scores"]["C4_fuel_wind"]["status"] == "PASS"
    assert "12.6%" in hc["bayesian_posterior"] or "12.6" in hc["scores"]["C6_barnacle_sst"]["detail"]


def test_all_other_hypotheses_falsified(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    for hid in ["H-D", "H-E", "H-F", "H-G", "H-H", "H-I"]:
        assert by_id[hid]["verdict"] == "FALSIFIED"
        assert by_id[hid]["tally"]["FALSIFIED"] >= 1


def test_northern_route_bfo_sign_reversal(matrix_data):
    _, res = matrix_data
    nh = res["live_physics_verifications"]["northern_route_H_H"]
    # Observed BFO rises strongly (+141 Hz); Northern route predicts negative/falling delta-BFO
    assert nh["obs_delta_bfo_1941_0011_hz"] > 100.0
    assert nh["pred_north_delta_bfo_1941_0011_hz"] < 0.0
    assert nh["bfo_chi2_cruise6_freebias"] > 500.0
    assert nh["sigma_equiv_cruise6_freebias"] > 20.0
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-H"]["scores"]["C2_bfo_cruise"]["status"] == "FALSIFIED"
    assert by_id["H-H"]["scores"]["C5_debris_drift"]["status"] == "FALSIFIED"


def test_lyne_penang_hole_geometry_and_bto_falsification(matrix_data):
    _, res = matrix_data
    ly = res["live_physics_verifications"]["lyne_penang_hole_H_I"]
    assert ly["east_west_dist_nm"] > 250.0
    assert ly["min_dist_to_arc7_nm"] > 200.0
    assert ly["bto_res_sigma"] > 40.0
    assert ly["min_dist_over_fl350_downwind_ratio"] > 1.7
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-I"]["scores"]["C1_bto"]["status"] == "FALSIFIED"
    assert by_id["H-I"]["scores"]["C3_bfo_0019_dive"]["status"] == "FALSIFIED"
    assert by_id["H-I"]["scores"]["C4_fuel_wind"]["status"] == "FALSIFIED"


def test_piloted_glide_falsified_by_0019_bfo(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-G"]["scores"]["C3_bfo_0019_dive"]["status"] == "FALSIFIED"
    assert "-428" in by_id["H-G"]["scores"]["C3_bfo_0019_dive"]["metric"]


def test_wspr_godfrey_falsified_by_placebo(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-D"]["scores"]["C7_wspr_placebo"]["status"] == "FALSIFIED"


def test_broken_ridge_sofar_self_falsified(matrix_data):
    _, res = matrix_data
    by_id = {h["id"]: h for h in res["hypotheses"]}
    assert by_id["H-E"]["scores"]["C8_seismic_sofar"]["status"] == "FALSIFIED"
    assert "0/9" in by_id["H-E"]["scores"]["C8_seismic_sofar"]["metric"]


def test_outputs_and_embargo_banner():
    json_path = OUT_DIR / "results.json"
    report_path = OUT_DIR / "REPORT.md"
    assert json_path.exists()
    assert report_path.exists()
    data = json.loads(json_path.read_text(encoding="utf-8"))
    assert "social-media posts" in data["embargo"]
    report_txt = report_path.read_text(encoding="utf-8")
    assert "No social-media posts about MH370" in report_txt
    assert "H-A" in report_txt and "H-I" in report_txt
