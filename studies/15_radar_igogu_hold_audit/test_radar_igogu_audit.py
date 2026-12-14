"""Pytest verification suite for MH370 Wave 3 Worker 1:
Military Radar Coverage, Kinematic Continuity, Smooth <=25 deg-Bank Hold,
and 18:55:37Z VIIRS DNB Pixel Intercept Audit.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

AUDIT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AUDIT_DIR))

from radar_horizon import (
    NM_TO_KM,
    RADAR_SITES,
    evaluate_radar_point,
    radar_horizon_km,
)
from kinematics_viirs_audit import (
    VIIRS_LAT_DEG,
    VIIRS_LON_DEG,
    VIIRS_PIXEL_RADIUS_NM,
    RealAtmosphere2014,
    IGRF2014Declination,
    hms_to_sec,
    simulate_smooth_bank_hold,
)


def test_radar_horizon_43re_physics():
    # Sea-level radar to FL330 (10,058.4 m) over 4/3 R_e should be ~223 NM
    d_nm = radar_horizon_km(0.0, 33000.0 * 0.3048) / NM_TO_KM
    assert 220.0 < d_nm < 226.0

    # Western Hill (830 m) to FL330 should be ~287 NM
    d_wh_nm = radar_horizon_km(830.0, 33000.0 * 0.3048) / NM_TO_KM
    assert 284.0 < d_wh_nm < 290.0


def test_rmaf_western_hill_sees_1822_not_igogu_hold():
    wh = next(s for s in RADAR_SITES if s.code == "RMAF_WESTERN_HILL")
    ev_1822 = evaluate_radar_point(wh, 6.50, 96.50, 350.0)
    assert ev_1822["geometrically_visible"] is True
    assert 230.0 < ev_1822["range_nm"] < 236.0

    ev_hold = evaluate_radar_point(wh, 6.08, 93.70, 326.5)
    assert ev_hold["geometrically_visible"] is False
    assert ev_hold["in_horizon"] is False
    assert ev_hold["radar_floor_ft"] > 60000.0


def test_aceh_barisan_terrain_screening_lhokseumawe():
    lhok = next(s for s in RADAR_SITES if s.code == "TNIAU_LHOKSEUMAWE")
    ev_viirs = evaluate_radar_point(lhok, VIIRS_LAT_DEG, VIIRS_LON_DEG, 330.0)
    assert ev_viirs["terrain_blocker"] is not None
    assert ev_viirs["mask_elev_deg"] > 0.0  # Positive terrain mask above horizontal
    assert ev_viirs["radar_floor_ft"] > 20000.0


def test_results_json_wave2_bank_audit_catches_overbank():
    with open(AUDIT_DIR / "results.json") as f:
        data = json.load(f)
    w2 = data["wave2_family2_audits"]
    # 5-min period in Wave 2 requires >50 deg bank
    assert w2["35.6S_great_circle_free_fl"]["kinematic_audit"]["wave2_true_bank_deg"] > 50.0
    # Flex-period in Wave 2 still exceeds 25 deg autopilot limit (>30 deg)
    assert w2["34.5S_flex_period_const_track"]["kinematic_audit"]["wave2_true_bank_deg"] > 30.0
    assert w2["35.0S_flex_period_const_track"]["kinematic_audit"]["wave2_true_bank_deg"] > 30.0


def test_smooth_25deg_hold_reconciles_fork_a():
    with open(AUDIT_DIR / "results.json") as f:
        data = json.load(f)
    for key in ("35.0S", "35.6S"):
        entry = data["smooth_25deg_holds"][key]
        assert entry["passes_all_strict"] is True
        assert entry["max_bank_used_deg"] <= 25.01
        assert entry["bto_rms_arcs2_7_us"] <= 30.0
        assert entry["bfo_rms_all7_hz"] <= 6.0
        assert abs(entry["fuel_margin_kg"]) <= 500.0
        # Active radars (Malaysia, Thailand) must have 0 min visibility
        assert entry["radar_visibility"]["RMAF_WESTERN_HILL"]["visible_minutes_during_hold"] == 0.0
        assert entry["radar_visibility"]["RTAF_PHUKET"]["visible_minutes_during_hold"] == 0.0


def test_viirs_185537_intercept_356S_live_replay():
    with open(AUDIT_DIR / "results.json") as f:
        data = json.load(f)
    v = data["viirs_intercept_smooth_25deg_holds"]["35.6S"]
    assert v["passes_all_strict"] is True
    assert v["viirs_1855_miss_nm"] < VIIRS_PIXEL_RADIUS_NM
    assert v["bto_rms_arcs2_7_us"] <= 30.0
    assert v["bfo_rms_all7_hz"] <= 6.0
    assert abs(v["fuel_margin_kg"]) <= 500.0
    assert v["max_bank_used_deg"] <= 25.01
    # Must be invisible to Malaysia, Thailand, AND both Indian radars (including Car Nicobar!)
    for code in (
        "RMAF_WESTERN_HILL",
        "RMAF_BUTTERWORTH",
        "RTAF_PHUKET",
        "IAF_PORT_BLAIR",
        "IAF_CAR_NICOBAR",
    ):
        assert v["radar_visibility"][code]["visible_minutes_during_hold"] == 0.0

    # Live physics replay verification
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()
    h, m, s = 18, 39, 2.7
    res, _ = simulate_smooth_bank_hold(
        atm, igrf,
        t_hold_start_sec=hms_to_sec(h, m, s),
        hold_dur_min=v["hold_dur_min"],
        pre_track_deg=v["pre_track_deg"],
        hold_axis_deg=v["hold_axis_deg"],
        straight_leg_min=v["straight_leg_min"],
        turn_dir=1.0,
        cruise_fl=v["cruise_fl"],
        cruise_mach=v["cruise_mach"],
        steer_deg=v["steer_deg"],
    )
    # Rounded-parameter replay preserves dead-center VIIRS intercept (<0.05 NM) and BTO/BFO/fuel
    assert res.extra["viirs_1855_miss_nm"] < 0.05
    assert res.bto_rms_arcs2_7_us < 33.0
    assert res.bfo_rms_all7_hz < 4.5
    assert abs(res.fuel_margin_kg) < 100.0
