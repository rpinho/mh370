"""Pytest verification suite for MH370 Wave 2 Worker 2: Fork A Late-FMT & Loiter Kinematics."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from fork_a_kinematics import (
    DEFAULT_B777,
    IGRF2014Declination,
    RealAtmosphere2014,
    fuel_flow_with_bank,
    great_circle_bearing_deg,
    hms_to_sec,
    simulate_holding_loiter,
    simulate_late_fmt,
)

DIR = Path(__file__).resolve().parent
RESULTS_PATH = DIR / "results.json"


@pytest.fixture(scope="module")
def env():
    return RealAtmosphere2014(), IGRF2014Declination()


@pytest.fixture(scope="module")
def results():
    assert RESULTS_PATH.exists(), "results.json missing; run run_fork_a_analysis.py first"
    return json.loads(RESULTS_PATH.read_text())


def test_bank_angle_increases_induced_drag_and_fuel_flow():
    level = fuel_flow_with_bank(205000.0, 350.0, 0.82, 228.0, bank_deg=0.0, p=DEFAULT_B777)
    banked = fuel_flow_with_bank(205000.0, 350.0, 0.82, 228.0, bank_deg=25.0, p=DEFAULT_B777)
    assert banked["cl"] == pytest.approx(level["cl"] / np.cos(np.deg2rad(25.0)), rel=1e-6)
    assert banked["ff_kg_hr"] > level["ff_kg_hr"] * 1.05
    assert banked["ff_kg_hr"] < level["ff_kg_hr"] * 1.25


def test_great_circle_bearing_due_south_invariant():
    az = great_circle_bearing_deg(-20.0, 93.7, 6.0, 93.7, 180.0)
    assert az == pytest.approx(180.0, abs=1e-6)


def test_zero_loiter_baseline_3736s_passes(results):
    b = results["baselines"]["37.36S_free_fl"]
    assert b["passes_all_strict"] is True
    assert b["bto_rms_arcs2_7_us"] <= 30.0
    assert b["bfo_rms_all7_hz"] <= 6.0
    assert abs(b["fuel_margin_kg"]) <= 500.0
    assert abs(b["arc7_0019_lat_deg"] - (-37.36)) <= 0.1


def test_family1_late_fmt_violates_1839_bfo_at_all_fork_a_lats(results):
    for latk in ("34.5S", "35.0S", "35.6S"):
        r_c6 = results["family1_late_fmt"][latk]["const_track_cruise6_bfo"]
        r_all7 = results["family1_late_fmt"][latk]["const_track_all7_bfo"]
        # Fits cruise-6 BFO and fuel, and BTO ~27-30 us
        assert r_c6["bfo_rms_cruise6_hz"] <= 5.0
        assert abs(r_c6["fuel_margin_kg"]) <= 100.0
        assert r_c6["bto_rms_arcs2_7_us"] <= 31.0
        # Unavoidable >= +60 Hz BFO violation at 18:39:58Z because aircraft is still NW-bound
        assert r_c6["bfo_1839_res_hz"] >= 60.0
        assert r_all7["bfo_1839_res_hz"] >= 58.0
        assert r_all7["bfo_rms_all7_hz"] >= 20.0
        assert r_all7["passes_all_strict"] is False


def test_family2_holding_loiter_reconciles_all_fork_a_latitudes(results):
    # 34.5S and 35.0S via flex-period racetrack, 35.6S via both standard 5-min GC and flex-period
    winners = [
        results["family2_hold_loiter"]["34.5S"]["flex_period_const_track"],
        results["family2_hold_loiter"]["35.0S"]["flex_period_const_track"],
        results["family2_hold_loiter"]["35.6S"]["great_circle_free_fl"],
    ]
    for w in winners:
        assert w["passes_all_strict"] is True
        assert w["bto_rms_arcs2_7_us"] <= 30.0
        assert w["bfo_rms_all7_hz"] <= 6.0
        assert abs(w["fuel_margin_kg"]) <= 500.0
        assert 290.0 <= w["cruise_fl"] <= 400.0
        assert 0.78 <= w["cruise_mach"] <= 0.86


def test_family3_midflight_fails_in_cruise_envelope(results):
    for latk in ("34.5S", "35.0S", "35.6S"):
        r3a = results["family3_midflight"][latk]["single_fl_mach_env"]
        r3b = results["family3_midflight"][latk]["midflight_step_env"]
        assert r3a["passes_all_strict"] is False
        assert r3b["passes_all_strict"] is False
        assert r3a["bto_rms_arcs2_7_us"] > 100.0
        assert r3b["bto_rms_arcs2_7_us"] > 80.0
        # Relaxed 3c only passes by dropping below M0.78
        r3c = results["family3_midflight"][latk]["relaxed_step_and_track"]
        assert r3c["passes_all_strict"] is True
        assert r3c["extra"]["mach2"] < 0.78


def test_exact_reproducibility_of_winning_fork_a_trajectory(env, results):
    atm, igrf = env
    w = results["family2_hold_loiter"]["35.6S"]["great_circle_free_fl"]
    ex = w["extra"]
    tr = simulate_holding_loiter(
        atm,
        igrf,
        t_hold_start_sec=ex["t_hold_start_sec"],
        hold_dur_min=ex["hold_dur_min"],
        pre_track_deg=ex["pre_track_deg"],
        hold_axis_deg=ex["hold_axis_deg"],
        cruise_fl=w["cruise_fl"],
        cruise_mach=w["cruise_mach"],
        steer_deg=w["steer_deg"],
        steering_mode="great_circle",
        hold_fl=ex["hold_fl"],
        hold_mach=ex["hold_mach"],
        hold_bank_deg=ex["hold_bank_deg"],
        circuit_period_min=5.0,
        dt_sec=15.0,
    )
    assert tr.lat_arc7 == pytest.approx(w["arc7_0019_lat_deg"], abs=0.02)
    assert tr.bto_rms_arcs2_7_us == pytest.approx(w["bto_rms_arcs2_7_us"], abs=1.0)
    assert tr.bfo_rms_all7_hz == pytest.approx(w["bfo_rms_all7_hz"], abs=0.2)
    assert tr.fuel_margin_kg == pytest.approx(w["fuel_margin_kg"], abs=25.0)
