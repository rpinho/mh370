"""
Unit and physics-consistency tests for MH370 Wave 4 Worker 2:
OHASISBIO & AAD/IWC Kerguelen Autonomous Hydrophone Audit (Lead #53).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pytest

PROJECT_DIR = Path("../24_ohasisbio_kerguelen_hydro")
SRC_DIR = PROJECT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ohasisbio_kerguelen_audit import get_stations, get_targets, initial_bearing_deg  # noqa: E402


@pytest.fixture(scope="module")
def results() -> dict:
    p = PROJECT_DIR / "results.json"
    assert p.exists(), f"Missing {p}; run ohasisbio_kerguelen_audit.py first."
    return json.loads(p.read_text())


def test_station_inventory_and_active_2014_flags(results: dict) -> None:
    stations = results["stations"]
    expected_active = {"HA01", "SWAMS_T", "SSEIR", "MAD", "WKER2", "NCRO3", "AAD_KERG", "AAD_CAS"}
    for st_id in expected_active:
        assert stations[st_id]["active_2014_03_08"] is True, f"{st_id} should be active on 2014-03-08"
    assert stations["NEAMS"]["active_2014_03_08"] is False, "NEAMS had no 2014 data (Leroy et al. 2016 Table 1)"

    # Triad gain checks
    for triad in ("HA01", "SWAMS_T"):
        assert stations[triad]["n_elements"] == 3
        assert math.isclose(stations[triad]["array_gain_dB"], 10.0 * math.log10(3.0), abs_tol=1e-3)
    for single in ("SSEIR", "MAD", "WKER2", "NCRO3", "NEAMS", "AAD_KERG", "AAD_CAS"):
        assert stations[single]["n_elements"] == 1
        assert stations[single]["array_gain_dB"] == 0.0


def test_geodesic_range_and_arrival_windows(results: dict) -> None:
    prop = results["propagation"]
    assert set(prop.keys()) == {t["id"] for t in get_targets()}

    h02 = prop["MH370-H02"]["stations"]
    # NEAMS is closest (~940 km), SWAMS_T (~1760 km) is closer than HA01 (~1970 km)
    assert h02["NEAMS"]["range_km"] < h02["SWAMS_T"]["range_km"] < h02["HA01"]["range_km"]
    assert h02["HA01"]["range_km"] < h02["SSEIR"]["range_km"] < h02["AAD_KERG"]["range_km"] < h02["MAD"]["range_km"]

    for tid, tdata in prop.items():
        for st_id, sdata in tdata["stations"].items():
            assert 1450.0 <= sdata["c_sofar_mean_ms"] <= 1515.0, f"Unphysical c_sofar for {tid}->{st_id}"
            expected_t = (sdata["range_km"] * 1000.0) / sdata["c_sofar_mean_ms"]
            assert abs(sdata["travel_time_s"] - expected_t) < 2.0
            assert sdata["arrival_utc_nominal"].startswith("2014-03-08T00:") or sdata["arrival_utc_nominal"].startswith("2014-03-08T01:")
            assert 0.0 <= sdata["azimuth_src_to_sta_deg"] < 360.0
            assert 0.0 <= sdata["back_azimuth_sta_to_src_deg"] < 360.0


def test_lloyds_mirror_and_surface_penalty(results: dict) -> None:
    for tid, tdata in results["propagation"].items():
        for st_id, sdata in tdata["stations"].items():
            # Surface 10 m impact must suffer positive Lloyd's mirror dipole loss, larger at 10 Hz than 20 Hz
            dip10 = sdata["frequencies"]["10Hz"]["depths"]["10m"]["lloyds_mirror_dipole_loss_dB"]
            dip20 = sdata["frequencies"]["20Hz"]["depths"]["10m"]["lloyds_mirror_dipole_loss_dB"]
            assert dip10 > dip20 > 0.5, f"Expected dip10 > dip20 > 0.5 dB for {tid}->{st_id}, got {dip10}, {dip20}"
            for fkey in ("10Hz", "20Hz"):
                fdata = sdata["frequencies"][fkey]
                # TL must be physically reasonable (70 to 220 dB)
                for zkey in ("10m", "1000m"):
                    tl = fdata["depths"][zkey]["tl_calibrated_dB"]
                    assert 70.0 <= tl <= 220.0, f"Out-of-range TL {tl} dB for {tid}->{st_id} {fkey} {zkey}"


def test_era5_weather_and_noise_floors(results: dict) -> None:
    w = results["weather_20140308"]
    assert w["SWAMS_T"]["era5_mean_wind_ms"] < w["HA01"]["era5_mean_wind_ms"]
    for st_id, wdata in w.items():
        assert 0.5 <= wdata["era5_mean_wind_ms"] <= 35.0
        for fkey in ("10Hz", "20Hz"):
            nl = wdata["noise_by_freq"][fkey]["nl_adopted_dB"]
            assert 65.0 <= nl <= 88.0, f"Unphysical NL {nl} dB at {st_id} {fkey}"


def test_delta_snr_vs_ha01_self_consistency(results: dict) -> None:
    for tid, tdata in results["propagation"].items():
        ha01 = tdata["stations"]["HA01"]
        for fkey in ("10Hz", "20Hz"):
            assert ha01["delta_snr_vs_HA01"][fkey]["delta_snr_surface_10m_dB"] == 0.0
            assert ha01["delta_snr_vs_HA01"][fkey]["delta_snr_implosion_1000m_dB"] == 0.0
            ha01_10m = ha01["frequencies"][fkey]["snr_scenarios"]["high_speed_steep_1p5t"]["eta_1e-03"]["snr_effective_dB"]
            ha01_1k = ha01["frequencies"][fkey]["snr_scenarios"]["implosion_1000m_10m3"]["eta_1e-02"]["snr_effective_dB"]
            for st_id, sdata in tdata["stations"].items():
                st_10m = sdata["frequencies"][fkey]["snr_scenarios"]["high_speed_steep_1p5t"]["eta_1e-03"]["snr_effective_dB"]
                st_1k = sdata["frequencies"][fkey]["snr_scenarios"]["implosion_1000m_10m3"]["eta_1e-02"]["snr_effective_dB"]
                assert abs(sdata["delta_snr_vs_HA01"][fkey]["delta_snr_surface_10m_dB"] - (st_10m - ha01_10m)) < 0.02
                assert abs(sdata["delta_snr_vs_HA01"][fkey]["delta_snr_implosion_1000m_dB"] - (st_1k - ha01_1k)) < 0.02


def test_initial_bearing_sanity() -> None:
    # Due East from equator
    assert abs(initial_bearing_deg(0.0, 0.0, 0.0, 10.0) - 90.0) < 0.1
    # Due South
    assert abs(initial_bearing_deg(-30.0, 90.0, -40.0, 90.0) - 180.0) < 0.1
