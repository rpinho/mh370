"""Pytest suite for Joint Debris-Drift + Lepas Barnacle SST/Isotope Calibration (NOAA OISST v2.1)."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import numpy as np
import pytest
import xarray as xr

WORK_DIR = Path(__file__).resolve().parent.parent
if str(WORK_DIR) not in sys.path:
    sys.path.insert(0, str(WORK_DIR))

from barnacle_sst_analysis import (  # noqa: E402
    ARC_LATS,
    CANDIDATE_BANDS,
    DAILY_NC,
    MONTHLY_NC,
    normalize_log_posterior,
    sst_floor_log_likelihood,
    sst_gaussian_log_likelihood,
    sst_interval_log_likelihood,
    summarize_posterior,
)

RESULTS_JSON = WORK_DIR / "results.json"
PROVENANCE_JSON = WORK_DIR / "data" / "oisst_provenance.json"


def test_real_oisst_files_and_provenance_exist():
    assert MONTHLY_NC.exists() and MONTHLY_NC.stat().st_size > 1_000_000
    assert DAILY_NC.exists() and DAILY_NC.stat().st_size > 20_000_000
    assert PROVENANCE_JSON.exists()
    prov = json.loads(PROVENANCE_JSON.read_text())
    assert "OISST" in prov["source"]
    assert len(prov["files"][MONTHLY_NC.name]["sha256"]) == 64
    assert len(prov["files"][DAILY_NC.name]["sha256"]) == 64


def test_oisst_dimensions_and_physical_bounds():
    with xr.open_dataset(MONTHLY_NC) as ds_m:
        assert ds_m.sizes["time"] == 17  # 2014-03 through 2015-07 inclusive
        sst_vals = ds_m["sst"].values
        finite = sst_vals[np.isfinite(sst_vals)]
        assert finite.min() > 2.0 and finite.max() < 33.0
    with xr.open_dataset(DAILY_NC) as ds_d:
        assert ds_d.sizes["time"] == 518  # 2014-03-01 through 2015-07-31 inclusive
        assert str(ds_d["time"].values[7])[:10] == "2014-03-08"


def test_results_json_schema_and_arc7_profile_integrity():
    assert RESULTS_JSON.exists()
    r = json.loads(RESULTS_JSON.read_text())
    assert "social-media posts" in r["metadata"]["privacy"]
    prof = r["arc7_sst_profile"]
    assert len(prof) == 31
    assert prof[0]["lat"] == -25.0 and prof[-1]["lat"] == -40.0

    # All 7th-Arc SSTs must be finite and show strong meridional cooling from 25S to 40S
    mar_ssts = np.array([row["sst_2014_03"] for row in prof])
    assert np.all(np.isfinite(mar_ssts))
    assert mar_ssts[0] - mar_ssts[-1] > 7.0  # >7 C warmer at 25S than 40S
    # 39S-40S must be strictly colder than 18 C in March 2014
    lat_map = {row["lat"]: row for row in prof}
    assert lat_map[-39.0]["sst_2014_03"] < 17.0
    assert lat_map[-40.0]["sst_2014_03"] < 16.0
    assert 18.0 <= lat_map[-34.5]["sst_2014_03"] <= 22.0
    assert 18.0 <= lat_map[-32.0]["sst_2014_03"] <= 22.0


def test_reunion_approach_sst_matches_tropical_range():
    r = json.loads(RESULTS_JSON.read_text())
    lo, hi = r["reunion_approach_sst"]["feb_jul_2015_reunion_range_c"]
    assert np.isfinite(lo) and np.isfinite(hi)
    assert 23.0 <= lo <= 25.5
    assert 26.5 <= hi <= 29.5


def test_likelihood_math_properties():
    t_grid = np.linspace(14.0, 26.0, 25)
    ll_int = sst_interval_log_likelihood(t_grid, 18.0, 22.0, 1.0)
    # Peak must be at 20.0 C (midpoint of [18, 22])
    assert t_grid[int(np.argmax(ll_int))] == pytest.approx(20.0)
    # Symmetry around 20.0 C
    assert ll_int[0] == pytest.approx(ll_int[-1], rel=1e-6)

    ll_g = sst_gaussian_log_likelihood(t_grid, 20.0, 1.5)
    assert t_grid[int(np.argmax(ll_g))] == pytest.approx(20.0)

    ll_fl = sst_floor_log_likelihood(t_grid, 18.0, 1.0)
    assert np.all(np.diff(ll_fl) >= 0.0)  # monotonically increasing with temperature


def test_posterior_normalization_and_band_bounds():
    r = json.loads(RESULTS_JSON.read_text())
    for mode in ("static_arc7", "advected_soda"):
        for key, entry in r["sensitivity_grid"][mode].items():
            p_sst = np.array(entry["sst_only"]["posterior"])
            assert np.isclose(np.sum(p_sst), 1.0, atol=1e-4)
            for mname, j in entry["joint"].items():
                p = np.array(j["posterior"])
                assert np.isclose(np.sum(p), 1.0, atol=1e-4)
                assert j["ci90_low"] < j["ci90_high"]
                assert j["ci90_width"] == pytest.approx(j["ci90_high"] - j["ci90_low"], abs=1e-2)
                for bname in CANDIDATE_BANDS:
                    assert 0.0 <= j["band_probs"][bname] <= 1.0


def test_barnacle_sst_suppresses_39S_at_short_lag_and_attenuates_at_60d_advection():
    r = json.loads(RESULTS_JSON.read_text())
    p39_drift = r["drift_only"]["A_soda_synoptic"]["band_probs"]["39S"]
    p39_lag0 = r["sensitivity_grid"]["advected_soda"]["lag0d_sig1.0C"]["joint"]["A_soda_synoptic"]["band_probs"]["39S"]
    p39_lag14 = r["sensitivity_grid"]["advected_soda"]["lag14d_sig1.0C"]["joint"]["A_soda_synoptic"]["band_probs"]["39S"]
    p39_lag60 = r["sensitivity_grid"]["advected_soda"]["lag60d_sig1.0C"]["joint"]["A_soda_synoptic"]["band_probs"]["39S"]

    # Immediate/short-lag colonization must strongly suppress 39S compared to drift-only
    assert p39_lag0 < 0.25 * p39_drift
    assert p39_lag14 < 0.50 * p39_drift
    # Advection over 60d northward into warmer waters weakens the 39S penalty
    assert p39_lag60 > p39_lag14


def test_sigma_uncertainty_widens_posterior():
    r = json.loads(RESULTS_JSON.read_text())
    w_10 = r["sensitivity_grid"]["advected_soda"]["lag14d_sig1.0C"]["joint"]["A_soda_synoptic"]["ci90_width"]
    w_15 = r["sensitivity_grid"]["advected_soda"]["lag14d_sig1.5C"]["joint"]["A_soda_synoptic"]["ci90_width"]
    assert w_15 > w_10
