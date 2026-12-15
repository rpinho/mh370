"""Pytest suite for 2D CSIRO Windage x Leeway Sensitivity Sweep."""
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

from windage_leeway_sweep import (  # noqa: E402
    ARC_LATS,
    FILLED_ASCAT_NC,
    FLAPERON_LEEWAY_DEG,
    FLAPERON_WINDAGE_PCT,
    FLAT_PANEL_WINDAGE_PCT,
    OLD_ASCAT_NC,
    compare_fork_a_vs_3736,
    compute_leeway_velocity,
    compute_wa_zero_find_ll,
    csiro_leeway_to_ccw_rad,
    sst_interval_log_likelihood,
)


def test_sh_coriolis_leeway_left_of_wind_all_directions():
    """Negative CSIRO leeway_deg must deflect strictly LEFT of downwind in (u=East, v=North)."""
    winds = [(10.0, 0.0), (-10.0, 0.0), (0.0, 10.0), (0.0, -10.0), (7.0, -7.0)]
    for lee_deg in (-25.0, -20.0, -15.0, -10.0):
        th = csiro_leeway_to_ccw_rad(lee_deg)
        c, s = np.cos(th), np.sin(th)
        for uw, vw in winds:
            ul, vl = compute_leeway_velocity(np.array([uw]), np.array([vw]), 0.02, c, s)
            # 2D cross product w x v_lee > 0 iff v_lee is strictly left (CCW) of w
            cross = float(uw * vl[0] - vw * ul[0])
            assert cross > 0.0, f"Expected left-of-wind for leeway={lee_deg}, wind=({uw},{vw})"
    # Zero leeway must have zero cross product
    th0 = csiro_leeway_to_ccw_rad(0.0)
    ul0, vl0 = compute_leeway_velocity(np.array([10.0]), np.array([0.0]), 0.02, np.cos(th0), np.sin(th0))
    assert np.isclose(vl0[0], 0.0, atol=1e-12)
    assert np.isclose(ul0[0], 0.2, atol=1e-12)


def test_gap_filled_ascat_fixes_april_may_2014_bug():
    """Verify gap-filled ASCAT+NCEP has valid May 2014 ocean winds where old ASCAT was all-NaN."""
    assert FILLED_ASCAT_NC.exists()
    with xr.open_dataset(FILLED_ASCAT_NC) as ds:
        uw = ds["x_wind"].values[:, 0, :, :]
        assert int(np.isfinite(uw[1]).sum()) > 85000  # April 2014
        assert int(np.isfinite(uw[2]).sum()) > 85000  # May 2014
    if OLD_ASCAT_NC.exists():
        with xr.open_dataset(OLD_ASCAT_NC) as ds_old:
            uw_old = ds_old["x_wind"].values[:, 0, :, :]
            assert int(np.isfinite(uw_old[2]).sum()) == 0  # Confirmed missing May 2014 in old file


def test_wa_zero_find_likelihood_penalizes_higher_wa_ratio():
    """Higher WA/WIO stranding ratio must strictly lower the k_wa=0 marginal log-likelihood."""
    n_tot = 2000
    n_wa = np.array([0, 50, 200, 600], dtype=np.int64)
    n_wio = np.array([400, 400, 400, 400], dtype=np.int64)
    subs = np.array([[0, 0, 10, 0]] * 4, dtype=np.int64)  # Perth/SW effort
    ll, r_eff = compute_wa_zero_find_ll(n_tot, n_wa, n_wio, subs, k_wio=10, n_mc=2000, seed=123)
    assert np.all(np.isclose(r_eff, 2.5))
    assert ll[0] > ll[1] > ll[2] > ll[3]


def test_barnacle_sst_likelihood_peaks_in_18_22c():
    """Barnacle SST [18, 22] C interval likelihood must peak at 20 C and penalize 16 C and 25 C."""
    ssts = np.array([15.0, 17.0, 20.0, 23.0, 25.0])
    ll = sst_interval_log_likelihood(ssts, 18.0, 22.0, 1.5)
    assert int(np.argmax(ll)) == 2
    assert ll[2] > ll[1] > ll[0]
    assert ll[2] > ll[3] > ll[4]


def test_compare_fork_a_vs_3736_symmetry_and_direction():
    """Flat LL gives 0 log10 BF; peaking at -35.0S gives positive BF; peaking at -37.5S gives negative."""
    flat = np.zeros_like(ARC_LATS)
    res_flat = compare_fork_a_vs_3736(flat)
    assert np.isclose(res_flat["log10_bf_band_fork_a_vs_3736"], 0.0, atol=1e-6)
    assert np.isclose(res_flat["log10_bf_point_35p0_vs_37p36"], 0.0, atol=1e-6)

    ll_a = -0.5 * ((ARC_LATS - (-35.0)) / 1.0) ** 2
    res_a = compare_fork_a_vs_3736(ll_a)
    assert res_a["fork_a_wins_band"] is True
    assert res_a["fork_a_wins_point"] is True
    assert res_a["log10_bf_band_fork_a_vs_3736"] > 0.5

    ll_b = -0.5 * ((ARC_LATS - (-37.5)) / 1.0) ** 2
    res_b = compare_fork_a_vs_3736(ll_b)
    assert res_b["fork_a_wins_band"] is False
    assert res_b["fork_a_wins_point"] is False
    assert res_b["log10_bf_band_fork_a_vs_3736"] < -0.5


def test_results_json_complete_and_finite():
    """Verify results.json exists, has 100 grid points per sweep, zero NaNs, and privacy tag."""
    res_path = WORK_DIR / "results.json"
    if not res_path.exists():
        pytest.skip("results.json not generated yet")
    data = json.loads(res_path.read_text())
    assert "social-media posts" in data["metadata"]["privacy"]
    expected_n = len(FLAPERON_WINDAGE_PCT) * len(FLAPERON_LEEWAY_DEG) * len(FLAT_PANEL_WINDAGE_PCT)
    assert expected_n == 100

    for key in (
        "primary_stokes_0p012_N10",
        "primary_stokes_0p012_N7",
        "primary_stokes_0p012_N10_lag30d",
        "ablation_no_extra_stokes_N10",
        "ablation_no_extra_stokes_N7",
    ):
        blk = data[key]
        assert len(blk["grid"]) == expected_n
        for comp in ("wio_only", "wio_plus_wa", "wio_plus_sst", "full_joint"):
            s = blk["summary"][comp]
            assert 0 <= s["fork_a_wins_band_count"] <= expected_n
            assert 0 <= s["fork_a_wins_point_count"] <= expected_n
            assert np.isfinite(s["log10_bf_band_min"])
            assert np.isfinite(s["log10_bf_band_median"])
            assert np.isfinite(s["log10_bf_band_max"])
