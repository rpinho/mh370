"""Unit and integration tests for MH370 Wave 4 Worker 4 (Infrasound & GPS-TEC Audit)."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

BASE_DIR = Path("../26_infrasound_gpstec_audit")
sys.path.insert(0, str(BASE_DIR / "src"))

import channel_a_infrasound as ch_a
import channel_b_gpstec as ch_b


def test_haversine_distance_and_azimuth():
    # 34.4S, 93.8E -> IU.NWAO (-32.9277, 117.2390) should be ~2170 km due East (~92 deg)
    d, az = ch_a.haversine_km_and_azimuth(-34.4, 93.8, -32.9277, 117.2390)
    assert 2150.0 < d < 2200.0
    assert 85.0 < az < 100.0


def test_k_tec_physical_constant():
    # Exact GPS L1/L2 geometry-free TEC conversion constant is ~9.515-9.520 TECU / meter
    assert 9.50 < ch_b.K_TEC < 9.53


def test_ecef_to_geodetic_and_ipp_geometry():
    # Receiver on equator at 0 lon: (a, 0, 0)
    rx = np.array([6378137.0, 0.0, 0.0])
    lat, lon, alt = ch_b.ecef_to_geodetic(*rx)
    assert abs(lat) < 1e-6
    assert abs(lon) < 1e-6
    assert abs(alt) < 1.0

    # Satellite directly overhead at 26,560 km radius -> el = 90 deg, IPP = (0, 0), cos_chi = 1.0
    sat = np.array([26560000.0, 0.0, 0.0])
    az, el, ipp_lat, ipp_lon, cos_chi = ch_b.compute_az_el_ipp(rx, sat)
    assert abs(el - 90.0) < 1e-4
    assert abs(ipp_lat) < 1e-4
    assert abs(ipp_lon) < 1e-4
    assert abs(cos_chi - 1.0) < 1e-6


def test_gps_sow_2014_03_08():
    # 2014-03-08 (DOY 67) was Saturday = GPS day 6 -> 00:00:00Z is 6 * 86400 = 518400 s
    assert ch_b.gps_sow_from_doy_sec(67, 0.0) == 6 * 86400.0
    assert ch_b.gps_sow_from_doy_sec(67, 1500.0) == 6 * 86400.0 + 1500.0


def test_energy_upper_limit_scaling():
    lim = ch_b.estimate_impact_energy_upper_limit_t_tnt(0.10, 500.0)
    assert abs(lim["empirical_agw_yield_upper_limit_t_tnt"] - 1000.0) < 1e-6
    assert lim["b777_impact_ke_t_tnt"] < 0.01


def test_results_json_integrity_and_null_verdicts():
    res_path = BASE_DIR / "results.json"
    assert res_path.exists(), "results.json must be generated"
    res = json.loads(res_path.read_text())

    assert res["embargo"] == "no social-media posts about MH370 until the owner's go-ahead"
    assert res["verdict"]["channel_a_infrasound"] == "CLEAN_NULL_AND_EASTWARD_STRATOSPHERIC_SHADOW"
    assert res["verdict"]["channel_b_gpstec"] == "CLEAN_NULL_VS_3_PLACEBO_DAYS"

    # Channel A checks: 9 public channels retrieved, 4 restricted IMS arrays documented
    assert res["channel_a_summary"]["public_channels_retrieved"] == 9
    assert res["channel_a_summary"]["restricted_ims_arrays_verified_http204"] == 4
    # NCEP 10 hPa wind at 25S-40S was easterly (u < -5 m/s -> westward ducting)
    strat = res["channel_a_summary"]["stratosphere_10hpa"]
    assert strat["u_10hpa_regional_25S_40S_ms"] < -5.0
    assert "WESTWARD" in strat["ducting_verdict"]
    # Median same-UTC event/placebo RMS ratio <= 1.2 (no excess energy)
    assert res["channel_a_summary"]["median_event_to_placebo_strat_rms_ratio"] < 1.2

    # Channel B checks: 8 stations with IPPs within 1500 km, closest < 400 km, event/placebo ~ 1.0
    ch_b_sum = res["channel_b_summary"]
    assert ch_b_sum["stations_with_ipps_within_1500km"] == 8
    assert ch_b_sum["closest_ipp_to_7th_arc_km"] < 400.0
    ratio = ch_b_sum["median_event_rms_dvtec_tecu"] / ch_b_sum["median_placebo_rms_dvtec_tecu"]
    assert 0.8 < ratio < 1.25
    assert 100.0 < ch_b_sum["energy_upper_limit"]["empirical_agw_yield_upper_limit_t_tnt"] < 500.0
