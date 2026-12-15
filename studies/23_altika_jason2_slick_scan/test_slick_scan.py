#!/usr/bin/env python3
"""Unit & integration tests for MH370 Wave 4 Worker 1:
Cloud-Penetrating Ka/Ku-Band Radar Altimeter Oil-Slick Scan (Lead #56).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from download_altimetry import (
    DIAMANTINA_CENTER,
    FORK_A_CENTER,
    MANIFEST_PATH,
    dist_to_7th_arc_km,
    haversine_km,
)
from slick_scan import (
    RESULTS_PATH,
    SLICK_THRESHOLD_DB,
    compute_along_track_km,
    compute_local_median_baseline,
    exact_permutation_pvalue,
)


def test_haversine_and_7th_arc_geometry() -> None:
    # 1 degree of latitude is ~111.195 km
    d_lat = float(haversine_km(-35.0, 93.0, -34.0, 93.0))
    assert abs(d_lat - 111.195) < 0.2

    # Fork A (-35.05, 93.05) and Diamantina (-37.50, 89.35) lie within ~20 km of the 7th Arc
    d_fa = abs(float(dist_to_7th_arc_km(np.array([FORK_A_CENTER[0]]), np.array([FORK_A_CENTER[1]]))[0]))
    d_di = abs(float(dist_to_7th_arc_km(np.array([DIAMANTINA_CENTER[0]]), np.array([DIAMANTINA_CENTER[1]]))[0]))
    assert d_fa < 20.0
    assert d_di < 25.0


def test_along_track_and_local_median_detector_unit() -> None:
    # Build a synthetic 1D track of 30 points spaced ~5 km apart
    lats = np.linspace(-36.0, -34.7, 30)
    lons = np.full(30, 93.0)
    s_km = compute_along_track_km(lats, lons)
    assert s_km[0] == 0.0
    assert np.all(np.diff(s_km) > 4.0)

    # Flat clean ocean at 12.0 dB + one +4.5 dB oil-slick spike at index 15
    sig0 = np.full(30, 12.0, dtype=np.float64)
    sig0[15] = 16.5
    # Rain-attenuated point at index 14 (flagged non-clean) must NOT pull down baseline
    sig0[14] = 3.0
    clean = np.ones(30, dtype=bool)
    clean[14] = False

    base = compute_local_median_baseline(s_km, sig0, clean, half_window_km=25.0, min_pts=5)
    delta = sig0 - base
    assert abs(base[15] - 12.0) < 1e-9
    assert abs(delta[15] - 4.5) < 1e-9
    assert delta[15] > SLICK_THRESHOLD_DB
    # Clean non-spike points should have delta == 0
    assert np.allclose(delta[clean & (np.arange(30) != 15)], 0.0)


def test_exact_permutation_pvalue_known_cases() -> None:
    # Clearly higher event values: C(6, 3) = 20, only 1 of 20 combinations >= obs -> p = 0.05
    res_hi = exact_permutation_pvalue([10.0, 11.0, 12.0], [1.0, 2.0, 3.0])
    assert abs(res_hi["p_perm_mean"] - 0.05) < 1e-6
    assert res_hi["perm_method"].startswith("exact")

    # Clearly lower event values -> p = 1.0
    res_lo = exact_permutation_pvalue([1.0, 2.0, 3.0], [10.0, 11.0, 12.0])
    assert abs(res_lo["p_perm_mean"] - 1.0) < 1e-6


def test_manifest_real_downloads_integrity() -> None:
    assert MANIFEST_PATH.exists()
    manifest = json.loads(MANIFEST_PATH.read_text())
    assert len(manifest) >= 30

    missions = {r["mission"] for r in manifest}
    assert missions == {"SARAL/AltiKa", "Jason-2"}

    # Verify every file exists, is HTTP 200, non-empty, and SHA-256 matches
    for r in manifest:
        assert r["http_status"] == 200
        p = Path(r["local_path"])
        assert p.exists(), f"Missing file {p}"
        raw = p.read_bytes()
        assert len(raw) == r["size_bytes"]
        assert len(raw) > 100_000
        assert hashlib.sha256(raw).hexdigest() == r["sha256"]


def test_results_provenance_and_null_consistency() -> None:
    assert RESULTS_PATH.exists()
    res = json.loads(RESULTS_PATH.read_text())
    assert res["provenance"]["synthetic_data_used"] is False
    assert "social-media posts" in res["embargo"]

    # Check all three datasets exist and have real event + placebo passes
    for key in ("saral_ka_1hz", "jason2_ku_1hz", "jason2_ku_20hz"):
        ds = res["datasets"][key]
        assert ds["n_event_passes"] >= 5
        assert ds["n_placebo_passes"] >= 9
        assert ds["event_clean_pts"] > 200
        assert ds["placebo_clean_pts"] > 400
        # Null result: neither Fisher nor exact permutation shows significant event excess
        assert ds["fisher_exact_greater_p"] > 0.05
        assert ds["peak_delta_sig0_test"]["p_perm_mean"] > 0.05
        # Bloom-free (wind >= 3 m/s) has zero anomalies
        assert ds["event_anomalies_gt2db_wind_ge3ms"] == 0
        # Anti-false-negative check: zero rain/qual-flagged positive spikes
        for p in ds["passes"]:
            assert p["n_flagged_pos_spikes"] == 0

    # Verify key closest event passes are present
    j2_ev = {p["pass"]: p for p in res["datasets"]["jason2_ku_20hz"]["passes"] if p["window"] == "event"}
    assert 66 in j2_ev and j2_ev[66]["hours_since_arc7"] < 2.0
    assert j2_ev[66]["min_dist_fork_a_km"] < 60.0
    assert 168 in j2_ev and j2_ev[168]["min_dist_diamantina_km"] < 20.0
