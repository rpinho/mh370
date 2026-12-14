"""Verification tests for MH370 Wave 2 Worker 6: Master 2D Bayesian Posterior."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

OUT_DIR = Path("../14_master_bayesian_posterior")
SRC_DIR = OUT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import build_master_posterior as bmp  # noqa: E402


@pytest.fixture(scope="module")
def master_data():
    res = json.loads((OUT_DIR / "results.json").read_text(encoding="utf-8"))
    npz = np.load(OUT_DIR / "data" / "master_posteriors_2d.npz")
    return res, npz


def test_grid_shape_and_non_negativity(master_data):
    _, npz = master_data
    pod = npz["pod_eff"]
    assert pod.shape == (60, 16)
    assert np.all(np.isfinite(pod))
    assert np.all(pod >= 0.0) and np.all(pod <= 1.0)

    for key in ["r1_prior", "r1_post", "r2_prior", "r2_post", "r3_prior", "r3_post"]:
        arr = npz[key]
        assert arr.shape == (60, 16)
        assert np.all(np.isfinite(arr))
        assert np.all(arr >= 0.0)


def test_probability_conservation(master_data):
    res, npz = master_data
    for rk, pfx in [
        ("regime_1_zero_loiter", "r1"),
        ("regime_2_late_fmt_delay", "r2"),
        ("regime_3_glide_ber_edge", "r3"),
    ]:
        p_prior = npz[f"{pfx}_prior"]
        p_post = npz[f"{pfx}_post"]
        assert np.isclose(p_prior.sum(), 1.0, atol=1e-12)
        assert np.isclose(p_post.sum(), 1.0, atol=1e-12)

        reg = res["regimes"][rk]
        assert np.isclose(reg["p_unfound_in_corridor"] + reg["p_cleared_by_2014_2018"], 1.0, atol=1e-6)
        # 1-degree band sums must equal 1.0
        band_prior_sum = sum(b["pre_search_prior"] for b in reg["per_1deg_bands"])
        band_post_sum = sum(b["post_search_residual"] for b in reg["per_1deg_bands"])
        assert np.isclose(band_prior_sum, 1.0, atol=1e-4)
        assert np.isclose(band_post_sum, 1.0, atol=1e-4)


def test_bayes_rule_exact_and_monotonic(master_data):
    res, npz = master_data
    pod = npz["pod_eff"]
    for rk, pfx in [
        ("regime_1_zero_loiter", "r1"),
        ("regime_2_late_fmt_delay", "r2"),
        ("regime_3_glide_ber_edge", "r3"),
    ]:
        p_prior = npz[f"{pfx}_prior"]
        p_post = npz[f"{pfx}_post"]
        u_post = p_prior * (1.0 - pod)
        p_unfound = float(u_post.sum())
        assert np.isclose(p_unfound, res["regimes"][rk]["p_unfound_in_corridor"], atol=1e-6)
        assert np.allclose(p_post, u_post / p_unfound, rtol=1e-10, atol=1e-15)

        # Monotonicity: ratio = P_post / P_prior = (1 - POD) / P_unfound is strictly decreasing in POD
        valid = p_prior > 1e-15
        ratios = p_post[valid] / p_prior[valid]
        pods_v = pod[valid]
        order = np.argsort(pods_v)
        # Sorted by ascending POD -> ratios must be non-increasing
        diffs = np.diff(ratios[order])
        assert np.all(diffs <= 1e-12)

        # Unsearched cells (POD == 0) receive exact boost 1 / P_unfound
        unsearched = valid & (pod == 0.0)
        if np.any(unsearched):
            assert np.allclose(p_post[unsearched] / p_prior[unsearched], 1.0 / p_unfound, rtol=1e-10)


def test_grid_matches_worker_04_totals(master_data):
    res, _ = master_data
    gv = res["grid_verification_vs_worker_04_25S_39_5S"]
    assert abs(gv["area_rel_diff_pct"]) < 0.05
    assert abs(gv["cleared_rel_diff_pct"]) < 0.05


def test_physical_regime_consistency(master_data):
    res, _ = master_data
    r1 = res["regimes"]["regime_1_zero_loiter"]
    r2 = res["regimes"]["regime_2_late_fmt_delay"]
    r3 = res["regimes"]["regime_3_glide_ber_edge"]

    # Regime 1 (Zero-Loiter) concentrates south of 37S
    assert r1["posterior_mean_lat_deg"] < -37.0
    assert r1["target_corridors"]["37.0S_38.0S_atsb_north"]["residual"] > 0.50

    # Regime 2 (0-35 min Late-FMT) shifts north into 34S-36S (Fork A)
    assert -36.0 <= r2["posterior_mean_lat_deg"] <= -34.0
    assert r2["target_corridors"]["34.5S_35.75S_fork_a"]["residual"] > r2["target_corridors"]["34.5S_35.75S_fork_a"]["prior"]

    # Regime 3 (sigma_cross = 45 NM) has strictly higher P_unfound and higher unsearched flank share than Regime 2
    assert r3["p_unfound_in_corridor"] > r2["p_unfound_in_corridor"]
    assert r3["residual_by_search_class"]["unsearched_lt5pct_cov"] > r2["residual_by_search_class"]["unsearched_lt5pct_cov"]
    assert r3["out_of_corridor_tail_frac"] > 0.35

    # Top 5 cells strictly ordered descending
    for r in (r1, r2, r3):
        posts = [c["residual_posterior"] for c in r["top_5_cells"]]
        assert posts == sorted(posts, reverse=True)
        assert len(posts) == 5
