"""Pytest verification suite for MH370 Swarm Worker 8: Real Wind + B777-200ER Fuel-Endurance Audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from b777_fuel import (
    DEFAULT_B777,
    RealAtmosphere2014,
    compute_mrc_lrc_mach,
    fuel_flow_kg_s,
    isa_atmosphere,
    post_flameout_glide,
)
from trajectory_bto import (
    AES_KLIA_ECEF_KM,
    C_LIGHT_KM_S,
    GES_PERTH_ECEF_KM,
    NOMINAL_BTO_BIAS_US,
    SAT_EPHEM,
    IGRF2014Declination,
    arc_lon_for_lat,
    hms_to_sec,
    integrate_trajectory,
)

ROOT = Path(__file__).resolve().parent


def test_real_ncep_data_provenance_and_physics():
    npz_path = ROOT / "data" / "ncep_20140307_08.npz"
    prov_path = ROOT / "data" / "provenance.json"
    assert npz_path.exists()
    assert prov_path.exists()

    prov = json.loads(prov_path.read_text())
    assert prov["npz_sha256"] == hashlib.sha256(npz_path.read_bytes()).hexdigest()
    assert "2014-03-07T18:00:00+00:00" in prov["timestamps_utc"]
    assert "2014-03-08T00:00:00+00:00" in prov["timestamps_utc"]

    atm = RealAtmosphere2014(npz_path)
    assert not np.isnan(atm.uwnd).any()
    assert not np.isnan(atm.vwnd).any()
    assert not np.isnan(atm.air).any()

    # Subtropical westerly jet at 30S-40S, 90E, 250 hPa (~FL340) on 2014-03-08 00Z
    u, v, T, disa = atm.sample(hms_to_sec(0, 0, 0, True), 340.0, -35.0, 90.0)
    assert 15.0 < u < 50.0, f"Expected real subtropical westerly jet, got u={u:.1f} m/s"
    assert 215.0 < T < 240.0, f"Expected realistic 250 hPa temperature, got T={T:.1f} K"
    assert -10.0 < disa < 20.0


def test_b777_fppm_calibration():
    _, T350_isa, _, _ = isa_atmosphere(35000.0)
    st_212 = fuel_flow_kg_s(212400.0, 350.0, 0.84, T350_isa)
    st_195 = fuel_flow_kg_s(195000.0, 350.0, 0.84, T350_isa)
    st_180 = fuel_flow_kg_s(180000.0, 350.0, 0.84, T350_isa)

    # Boeing 777-200ER / Trent 892 +2% 9M-MRO calibration bounds
    assert 6300.0 <= st_212["ff_kg_hr"] <= 6700.0
    assert 5900.0 <= st_195["ff_kg_hr"] <= 6300.0
    assert 5600.0 <= st_180["ff_kg_hr"] <= 6000.0
    assert 17.0 <= st_195["l_over_d"] <= 19.3

    mrc, lrc = compute_mrc_lrc_mach(195000.0, 350.0, T350_isa)
    assert 0.79 <= mrc <= 0.83
    assert 0.83 <= lrc <= 0.85
    assert lrc > mrc

    # Lower altitude (FL300) burns strictly more fuel than FL350 at same Mach & mass
    _, T300_isa, _, _ = isa_atmosphere(30000.0)
    st_300 = fuel_flow_kg_s(195000.0, 300.0, 0.84, T300_isa)
    assert st_300["ff_kg_hr"] > st_195["ff_kg_hr"] * 1.10

    # Warmer air (+10 C dISA) increases TAS and fuel flow
    st_warm = fuel_flow_kg_s(195000.0, 350.0, 0.84, T350_isa + 10.0)
    assert st_warm["tas_kt"] > st_195["tas_kt"]
    assert st_warm["ff_kg_hr"] > st_195["ff_kg_hr"]


def test_inmarsat_bto_klia_and_arc7_geometry():
    # Verify KLIA tarmac BTO at 16:30:00Z matches Ashton (2015) Table 3 (~14920 us)
    sat_pos, _ = SAT_EPHEM.pos_vel_km(hms_to_sec(16, 30, 0))
    r_ges = float(np.linalg.norm(sat_pos - GES_PERTH_ECEF_KM))
    r_klia = float(np.linalg.norm(sat_pos - AES_KLIA_ECEF_KM))
    bto_klia = 2.0 * (r_ges + r_klia) / C_LIGHT_KM_S * 1e6 + NOMINAL_BTO_BIAS_US
    assert abs(bto_klia - 14920.0) < 40.0

    # Verify Arc 7 coordinates against ATSB/DSTG reference values
    lon_35 = arc_lon_for_lat(6, -35.0, 35000.0)
    lon_3736 = arc_lon_for_lat(6, -37.36, 35000.0)
    assert abs(lon_35 - 92.91) < 0.08
    assert abs(lon_3736 - 89.45) < 0.08


def test_post_flameout_glide_bounds():
    g17 = post_flameout_glide(350.0, 17.0, wind_along_kt=0.0)
    g19 = post_flameout_glide(350.0, 19.0, wind_along_kt=0.0)
    assert 95.0 <= g17["air_dist_nm"] <= 102.0
    assert 107.0 <= g19["air_dist_nm"] <= 114.0

    g_down = post_flameout_glide(350.0, 18.0, wind_along_kt=35.0)
    g_up = post_flameout_glide(350.0, 18.0, wind_along_kt=-35.0)
    assert g_down["ground_dist_nm"] > g_up["ground_dist_nm"] + 20.0


def test_results_json_integrity_and_monotonicity():
    res_path = ROOT / "results.json"
    assert res_path.exists()
    data = json.loads(res_path.read_text())

    # Reachable straight-autopilot band must be strictly south of 35.6S
    band = data["reachable_7th_arc_bands"]["bto_and_fuel_pm1500kg"]
    assert band[0] < -38.5 and band[1] < -36.0

    # FL350 target-latitude fuel margins decrease monotonically moving south (29S -> 37.36S)
    fl350 = {
        r["target_lat"]: r
        for r in data["target_latitude_audit"]
        if abs(r["fl"] - 350.0) < 1e-6
    }
    assert fl350[-29.0]["fuel_margin_kg"] > fl350[-32.0]["fuel_margin_kg"] > fl350[-34.5]["fuel_margin_kg"] > fl350[-37.36]["fuel_margin_kg"]
    assert fl350[-37.36]["bto_rms_us"] < 40.0
    assert fl350[-37.36]["bfo_rms_hz"] < 6.0
    assert not fl350[-29.0]["in_cruise_mach_078_086"]
    assert not fl350[-32.0]["in_cruise_mach_078_086"]
    assert fl350[-37.36]["in_cruise_mach_078_086"]
