"""Pytest verification suite for the blind placebo-controlled WSPRnet MH370 audit."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from fetch_wspr_data import (
    BOX_LAT_MAX,
    BOX_LAT_MIN,
    BOX_LON_MAX,
    BOX_LON_MIN,
    DATA_DIR,
    NIGHT_LABELS,
    great_circle_intersects_box,
    latlon_to_unit_xyz,
)
from wspr_audit import (
    CANDIDATE_TRACKS,
    PLACEBO_NIGHTS,
    TARGET_NIGHT,
    compute_link_anomalies,
    empirical_p_upper,
    generate_null_shifts,
    interpolate_track,
    load_night_data,
    point_to_great_circle_arc_km,
    rel_sec_from_hm,
)

AUDIT_DIR = Path(__file__).resolve().parent
RESULTS_PATH = AUDIT_DIR / "results.json"


def test_real_data_files_present_and_nonempty() -> None:
    """All 8 nights of real wspr.live data (raw + filtered npz) must exist and be non-empty."""
    assert len(NIGHT_LABELS) == 8
    assert TARGET_NIGHT == "2014-03-08"
    assert len(PLACEBO_NIGHTS) == 7

    for night in NIGHT_LABELS:
        raw_gz = DATA_DIR / f"raw_{night}.tsv.gz"
        box_npz = DATA_DIR / f"box_{night}.npz"
        assert raw_gz.exists() and raw_gz.stat().st_size > 100_000, f"Missing/small raw file {raw_gz}"
        assert box_npz.exists() and box_npz.stat().st_size > 1_000, f"Missing/small npz file {box_npz}"

        d = np.load(box_npz, allow_pickle=False)
        assert int(d["n_global"]) > 90_000
        assert len(d["time"]) > 400
        # Physical WSPR bounds check
        assert np.all((d["snr"] >= -40) & (d["snr"] <= 30))
        assert np.all((d["drift"] >= -10) & (d["drift"] <= 10))
        assert np.all((d["tx_lat"] >= -90) & (d["tx_lat"] <= 90))
        assert np.all((d["rx_lat"] >= -90) & (d["rx_lat"] <= 90))


def test_great_circle_arc_distance_exactness() -> None:
    """Verify spherical cross-track and endpoint clipping distances."""
    # Equator arc from (0, 80) to (0, 100)
    u1 = latlon_to_unit_xyz(np.array([0.0, 0.0]), np.array([80.0, 80.0]))
    u2 = latlon_to_unit_xyz(np.array([0.0, 0.0]), np.array([100.0, 100.0]))
    # Point 1: (1.0 deg N, 90.0 deg E) -> on-arc cross-track = 1 deg = 111.195 km
    # Point 2: (0.0 deg N, 102.0 deg E) -> past endpoint (0, 100) = 2 deg = 222.390 km
    p = latlon_to_unit_xyz(np.array([1.0, 0.0]), np.array([90.0, 102.0]))
    d = point_to_great_circle_arc_km(p, u1, u2)
    assert math.isclose(float(d[0]), 6371.0088 * math.radians(1.0), rel_tol=1e-4)
    assert math.isclose(float(d[1]), 6371.0088 * math.radians(2.0), rel_tol=1e-4)


def test_great_circle_box_intersection() -> None:
    """Path from Perth (-32, 116) to Europe (50, 10) must intersect SIO box; US-to-US must not."""
    hit = great_circle_intersects_box(
        np.array([-32.0, 40.0]),
        np.array([116.0, -100.0]),
        np.array([50.0, 35.0]),
        np.array([10.0, -80.0]),
    )
    assert bool(hit[0]) is True
    assert bool(hit[1]) is False


def test_leave_one_out_baseline_no_self_leakage() -> None:
    """Verify +/-1h leave-one-out SNR baseline excludes the spot itself."""
    rel_t = np.array([0, 600, 1200, 1800], dtype=np.int64)
    band = np.array([14, 14, 14, 14], dtype=np.int16)
    tx = np.array(["VK1A"] * 4)
    rx = np.array(["G0A"] * 4)
    # 3 baseline spots at -10 dB, 1 anomalous spot at -2 dB (+8 dB deviation)
    snr = np.array([-10, -10, -2, -10], dtype=np.int16)
    drift = np.array([0, 0, 1, 0], dtype=np.int16)

    anoms = compute_link_anomalies(rel_t, band, tx, rx, snr, drift, window_sec=3600, min_bg=2)
    assert anoms["n_bg"][2] == 3
    assert math.isclose(float(anoms["delta_snr"][2]), 8.0, abs_tol=1e-9)
    assert bool(anoms["snr_3db"][2]) is True
    assert bool(anoms["snr_6db"][2]) is True
    assert bool(anoms["godfrey_dual"][2]) is True
    # Normal spot at index 0 sees mean((-10, -2, -10)) = -7.333 -> delta = -2.667 (< 3 dB)
    assert bool(anoms["snr_3db"][0]) is False


def test_null_shifts_and_empirical_p() -> None:
    """Verify 100 null tracks (50 spatial + 50 time) and exact empirical p-value formula."""
    nulls = generate_null_shifts(n_spatial=50, n_time=50, seed=20140308)
    assert len(nulls) == 100
    assert sum(1 for s in nulls if s["kind"] == "spatial") == 50
    assert sum(1 for s in nulls if s["kind"] == "time") == 50
    for s in nulls:
        if s["kind"] == "spatial":
            assert math.hypot(s["lat_shift"], s["lon_shift"]) >= 2.0
        else:
            assert s["time_shift_sec"] >= 16 * 60

    assert math.isclose(empirical_p_upper(10.0, [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]), 1.0 / 8.0)
    assert math.isclose(empirical_p_upper(0.0, [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0]), 1.0)


def test_results_json_integrity_and_null_verdict() -> None:
    """Verify results.json exists, has exact counts, and confirms no track beats placebo/null at p<0.05."""
    assert RESULTS_PATH.exists(), "results.json not found; run wspr_audit.py first"
    r = json.loads(RESULTS_PATH.read_text())

    meta = r["metadata"]
    assert meta["total_global_spots_8_nights"] == 873_362
    assert meta["total_box_spots_10h_8_nights"] == 8_239
    assert meta["n_null_tracks"] == 100
    assert len(r["box_summary_all_bands"]) == 8

    # Across all 3 radii (50, 100, 200 km) and all 4 tracks, check no p_null_100 < 0.05
    # and no p_placebo_night_rate < 0.05 (min possible for 7 placebo nights is 1/8 = 0.125)
    for r_key in ["R_50km", "R_100km", "R_200km"]:
        tracks = r["track_results_by_radius"][r_key]
        assert len(tracks) == 4
        for tid, td in tracks.items():
            for m_key, m_val in td["metrics"].items():
                assert 0.0 < m_val["p_placebo_night_rate"] <= 1.0
                assert 0.0 < m_val["p_null_100_rate"] <= 1.0
                assert m_val["p_null_100_rate"] >= 0.05, f"Unexpected p<0.05 on {r_key}/{tid}/{m_key}"
                assert m_val["p_fisher_placebo_pooled"] >= 0.05, (
                    f"Unexpected pooled Fisher p<0.05 on {r_key}/{tid}/{m_key}"
                )
