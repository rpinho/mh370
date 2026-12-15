"""Verification tests for MH370 Wave 3 Worker 2: Phone-Call BFO Forensics."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from extract_calls import DATA_DIR, extract_phone_call_logs  # noqa: E402
from phone_call_forensics import run_full_audit  # noqa: E402


def test_official_pdf_extraction_counts() -> None:
    data = extract_phone_call_logs(DATA_DIR / "MH370_Data_Communication_Logs.pdf")
    assert data["call1"]["n_rx_bursts"] == 51
    assert data["call1"]["n_total_messages"] == 92
    assert data["call1"]["rx_start_utc"] == "18:39:55.354"
    assert data["call1"]["rx_end_utc"] == "18:40:56.354"
    assert abs(data["call1"]["rx_span_sec"] - 61.0) < 0.01

    assert data["call2"]["n_rx_bursts"] == 29
    assert data["call2"]["n_total_messages"] == 53
    assert data["call2"]["rx_start_utc"] == "23:14:00.904"
    assert data["call2"]["rx_end_utc"] == "23:15:02.032"
    assert abs(data["call2"]["rx_span_sec"] - 61.128) < 0.01

    # C-Channel telephony bursts carry no BTO
    assert all(r["bto_us"] is None for r in data["call1"]["rx_bursts"])
    assert all(r["bto_us"] is None for r in data["call2"]["rx_bursts"])


def test_call1_wings_level_and_turn_falsification() -> None:
    res = run_full_audit()
    c1 = res["call1_1839_1841"]

    # Sub-minute flatness
    assert 87.5 < c1["series_stats"]["unweighted_mean_hz"] < 88.1
    assert c1["series_stats"]["std_hz"] < 1.5
    assert c1["series_stats"]["range_hz"] == 4.0

    # Azimuth compass & SW track solution
    az = c1["azimuth_compass"]
    assert az["peak_to_peak_hz"] > 80.0
    assert 200.0 < az["solved_track_sw_deg"] < 212.0

    # Wings-level turn rate bound
    tr = c1["turn_rate_inversion"]
    assert abs(tr["offset_free_omega_deg_s"]) < 0.05
    assert abs(tr["joint_fit_bank_deg"]) < 2.0

    # Active turns and Late-FMT NW continuation decisively falsified
    hyps = c1["hypotheses"]
    assert hyps["H1c_ActiveLeftTurn_25deg_through_206T"]["shape_rejection_sigma"] > 30.0
    assert hyps["H1c_ActiveRightTurn_25deg_through_206T"]["shape_rejection_sigma"] > 30.0
    assert hyps["H1c_ActiveLeftTurn_15deg_through_206T"]["shape_rejection_sigma"] > 20.0
    assert hyps["H1c_SymmetricTurn_25deg_through_180T"]["shape_rejection_sigma"] > 4.0
    assert hyps["H1d_LateFMT_NW_300T"]["abs_offset_z_conservative"] > 12.0


def test_call2_internal_step_and_fork_a_vs_zero_loiter() -> None:
    res = run_full_audit()
    c2 = res["call2_2313_2315"]

    assert c2["bto_available"] is False
    # Internal +3.55 Hz jump between initial 0-3s handshake and 8-58s status reports
    step = c2["internal_step_analysis"]
    assert 3.0 < step["jump_init_to_status_hz"] < 4.0

    # Fork A 34.5S beats Zero-Loiter 37.36S by ~4.9 Hz, but honest correlated-epoch sep is < 2 sigma
    pw = c2["pairwise_fork_a_vs_zero_loiter"]["ZeroLoiter_vs_ForkA_34.5S_Hold"]
    assert 4.0 < pw["delta_bfo_hz"] < 6.0
    assert pw["favors"] == "ForkA_34.5S_Hold"
    assert pw["distinguishes_gt_2sigma_honest"] is False
    assert 1.0 < pw["sep_sigma_empirical_2.90Hz"] < 2.0
    assert 0.8 < pw["sep_sigma_conservative_4.30Hz"] < 1.5


def test_results_json_exists_and_embargoed() -> None:
    rpath = ROOT / "results.json"
    assert rpath.exists()
    data = json.loads(rpath.read_text())
    assert "social-media posts" in data["policy"]
    assert "call1_1839_1841" in data
    assert "call2_2313_2315" in data
