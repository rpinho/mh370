"""Pytest verification suite for MH370 Wave 4 Worker 5: SITA Ant Gain (Lead #59) + FSX 6-Waypoint Audit."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path("../27_sita_antgain_fsx_audit")
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from part_a_sita_antgain import run_part_a, sat_look_angles_and_hga_gain  # noqa: E402
from part_b_fsx_audit import FSX_WAYPOINTS, audit_fsx_geometry, run_part_b  # noqa: E402


def test_results_json_exists_and_embargoed() -> None:
    p = ROOT / "results.json"
    assert p.exists(), "results.json must be generated"
    data = json.loads(p.read_text(encoding="utf-8"))
    assert "social-media posts" in data["embargo"]
    assert "part_a_sita_antgain" in data
    assert "part_b_fsx_audit" in data


def test_part_a_lead59_telephony_blank_and_burst_counts() -> None:
    pa = run_part_a()
    audit = pa["lead59_audit"]
    assert audit["telephony_row_count"] == 4
    assert audit["all_current_and_initial_ant_gain_dbi_blank"] is True
    assert audit["all_current_and_initial_aes_eirp_dbw_blank"] is True
    assert audit["unique_initial_c_channel_aes_eirp_dbw"] == [21.5]
    assert audit["atsb_47p_pdf_has_ant_gain_dbi"] is False
    assert audit["atsb_47p_pdf_has_call_rx_power_values"] is False

    bursts = pa["c_channel_bursts"]
    assert bursts["call1_total_bursts"] == 51
    assert bursts["call2_total_bursts"] == 29
    # Closed-loop ramp-down ~10 dB in Call 1, ~11 dB in Call 2
    assert -10.5 < bursts["call1_phases"]["total_ramp_drop_db"] < -9.5
    assert -11.6 < bursts["call2_phases"]["total_ramp_drop_db"] < -10.8
    # Ultra-flat Call 2 plateau confirms wings-level flight
    assert bursts["call2_phases"]["init_plateau_2"]["rx_sd_db"] < 0.06
    assert bursts["call2_phases"]["final_steady_state"]["rx_sd_db"] < 0.20


def test_part_a_fork_a_vs_zero_loiter_unresolvable() -> None:
    pa = run_part_a()
    delta_db = abs(pa["link_geometry"]["delta_link_fork_a_345s_minus_zero_loiter_db"])
    assert delta_db < 0.15, f"Expected Fork A vs Zero-Loiter delta < 0.15 dB, got {delta_db}"
    # Bank angle degrades gain by > 0.8 dB at +25 deg right bank
    assert pa["call2_bank_angle_sensitivity"]["+25deg"]["delta_gain_vs_level_db"] < -0.8


def test_part_b_fsx_waypoints_and_mcmurdo_alignment() -> None:
    assert len(FSX_WAYPOINTS) == 6
    assert FSX_WAYPOINTS[3]["id"] == "10N"
    assert FSX_WAYPOINTS[4]["id"] == "45S1"
    assert FSX_WAYPOINTS[5]["alt_ft"] == 4000

    geom = audit_fsx_geometry()
    # 10N -> 45S1 aligns with McMurdo NZPG within < 5 NM cross-track and p < 0.01
    assert abs(geom["xt_45s1_from_10n_nzpg_nm"]) < 5.0
    assert geom["mc_random_south_bearing_p_value"] < 0.01
    assert geom["fsx_minus_real_fuel_excess_kg"] > 20000


def test_part_b_fsx_tracks_vs_fork_a_and_terminal_descent() -> None:
    pb = run_part_b()
    tracks = pb["propagated_tracks_ncep_20140308"]

    # Literal 10N->45S1, Arc2->45S1, Arc2->NZPG, and IGOGU->45S1 all fail BTO/BFO vs Fork A
    assert tracks["fsx1_literal_10n_to_45s1"]["bto_rms_2_7_us"] > 500.0
    assert tracks["fsx2_arc2_to_45s1_free"]["bto_rms_2_7_us"] > 40.0
    assert tracks["fsx2_arc2_to_45s1_free"]["bfo_rms_6_hz"] > 6.5
    assert tracks["fsx3_arc2_to_nzpg_lrc"]["bto_rms_2_7_us"] > 100.0
    assert tracks["fsx4_igogu_direct_to_45s1"]["bto_rms_2_7_us"] > 1000.0

    # Near-meridional South Pole (NZSP / 180T) lands within 15 NM of Fork A MAP (34.5S)
    nzsp = tracks["fsx5_arc2_to_nzsp_free"]
    assert nzsp["dist_to_fork_a_345s_nm"] < 15.0
    assert nzsp["bto_rms_2_7_us"] < 32.0
    assert nzsp["bfo_rms_6_hz"] < 4.5
    assert abs(nzsp["fuel_margin_kg"]) < 100.0

    # Terminal descent audit: real 00:19Z BFOs imply steep dive, opposite to FSX positive VS
    term = pb["terminal_descent_audit"]
    assert term["real_001929_implied_vs_fpm"] < -3500.0
    assert term["real_001937_implied_vs_fpm"] < -12000.0
    assert term["fsx_45s1_vs_fpm"] > 0 and term["fsx_45s2_vs_fpm"] > 0
