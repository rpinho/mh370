"""Pytest suite for NOAA NCEI GridSat-B1 7th Arc analysis."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from analyze_gridsat import (
    CONTROL_DAYS,
    CORRIDORS,
    arc7_lon_for_lat,
    compare_against_placebo,
    load_gridsat_bbox,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_PATH = BASE_DIR / "results.json"


def test_manifest_and_real_netcdf_files():
    manifest_path = DATA_DIR / "manifest.json"
    assert manifest_path.exists(), "manifest.json missing"
    manifest = json.loads(manifest_path.read_text())
    assert len(manifest) == 17, f"Expected 17 NetCDF files, got {len(manifest)}"
    for rec in manifest:
        assert rec["http_status"] == 200
        assert rec["bytes"] > 25_000_000, f"Suspiciously small file: {rec['filename']}"
        fpath = DATA_DIR / rec["filename"]
        assert fpath.exists()
        assert fpath.stat().st_size == rec["bytes"]


def test_gridsat_unpacking_physical_bounds():
    d21 = load_gridsat_bbox(DATA_DIR / "GRIDSAT-B1.2014.03.07.21.v02r01.nc")
    d00 = load_gridsat_bbox(DATA_DIR / "GRIDSAT-B1.2014.03.08.00.v02r01.nc")
    d03 = load_gridsat_bbox(DATA_DIR / "GRIDSAT-B1.2014.03.08.03.v02r01.nc")

    for d in (d21, d00, d03):
        assert d["ir"].shape == (286, 314)
        assert np.isfinite(d["ir"]).mean() == pytest.approx(1.0)
        assert np.isfinite(d["wv"]).mean() == pytest.approx(1.0)
        assert 200.0 < float(np.nanmin(d["ir"])) < float(np.nanmax(d["ir"])) < 315.0
        assert 190.0 < float(np.nanmin(d["wv"])) < float(np.nanmax(d["wv"])) < 280.0

    # Diurnal visible illumination sanity: 21Z night, 00Z sunrise terminator, 03Z full day
    assert np.isfinite(d21["vs"]).mean() == 0.0
    assert 0.80 < np.isfinite(d00["vs"]).mean() < 0.95
    assert np.isfinite(d03["vs"]).mean() == pytest.approx(1.0)


def test_arc7_geometry_monotonic_and_anchored():
    lats = np.array([-25.0, -29.5, -32.0, -34.23, -35.6, -37.36, -40.0])
    lons = arc7_lon_for_lat(lats)
    # Longitude must strictly decrease going south along the 7th Arc
    assert np.all(np.diff(lons) < 0)
    # Check close agreement with canonical 7th Arc region
    assert 93.5 <= float(arc7_lon_for_lat(-34.23)) <= 94.3
    assert 91.8 <= float(arc7_lon_for_lat(-35.6)) <= 92.8
    assert 89.0 <= float(arc7_lon_for_lat(-37.36)) <= 90.3


def test_placebo_stats_helper():
    ctrl = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    res_hi = compare_against_placebo(10.0, ctrl, tail="upper")
    assert res_hi["n_ctrl"] == 7
    assert res_hi["z_score"] > 2.5
    assert res_hi["p_empirical"] == pytest.approx(1.0 / 8.0)
    assert 0.0 < res_hi["p_student_t"] < 0.05

    res_mid = compare_against_placebo(4.0, ctrl, tail="two_sided")
    assert res_mid["z_score"] == pytest.approx(0.0)
    assert res_mid["p_student_t"] == pytest.approx(1.0)
    assert res_mid["p_empirical"] == pytest.approx(1.0)


def test_results_json_completeness_and_causality_audit():
    assert RESULTS_PATH.exists(), "results.json missing; run analyze_gridsat.py"
    res = json.loads(RESULTS_PATH.read_text())

    meta = res["metadata"]
    assert meta["n_files_verified"] == 17
    assert meta["control_days"] == CONTROL_DAYS
    assert meta["any_post_00Z_emergence_anomaly_survives_bonferroni"] is False

    # All 5 corridors present
    assert set(res["corridor_cloud_state"].keys()) == set(CORRIDORS.keys())
    assert set(res["placebo_controlled_tests"].keys()) == set(CORRIDORS.keys())
    assert len(res["lat_profile_25S_40S"]) == 15

    # Pre-event 21Z causality check: 29S-30S gradient & contrail score were already stronger at 21Z
    p21 = res["pre_event_2014_03_07_21Z_audit"]["29S_30S"]
    t00 = res["placebo_controlled_tests"]["29S_30S"]
    assert p21["grad_ir21_p99_K_per_px"] > t00["grad_ir00_p99_K_per_px"]["event"]
    assert p21["linear_contrail_21Z_K"] < t00["linear_contrail_00Z_K"]["event"]
