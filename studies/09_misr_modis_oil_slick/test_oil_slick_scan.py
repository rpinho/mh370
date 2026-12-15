#!/usr/bin/env python3
"""Unit & integration tests for MH370 Wave 2 Worker 1 MODIS 250 m oil-slick scan."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pytest

from download_imagery import dist_to_7th_arc_km
from oil_slick_scan import (
    BBOX_LAT_MAX,
    BBOX_LAT_MIN,
    BBOX_LON_MAX,
    BBOX_LON_MIN,
    build_coordinate_grids,
    compute_cloud_and_clear_masks,
    compute_local_contrast,
    extract_candidates,
)

BASE_DIR = Path(__file__).resolve().parent


def test_7th_arc_waypoints_zero_distance() -> None:
    """Verify 7th Arc spherical model matches Wave 1 audit waypoints to <1 km."""
    waypoints = [
        (-34.5, 93.733),
        (-35.6, 92.381),
        (-38.0, 88.875),
    ]
    for lat, lon in waypoints:
        assert abs(dist_to_7th_arc_km(lat, lon)) < 1.0


def test_coordinate_grids_and_pixel_area() -> None:
    lats, lons, dist_km, px_area = build_coordinate_grids(height=200, width=400)
    assert lats.shape == (200,)
    assert lons.shape == (400,)
    assert dist_km.shape == (200, 400)
    assert px_area.shape == (200,)
    # Check lat runs North -> South
    assert lats[0] > lats[-1]
    assert math.isclose(lats[0], BBOX_LAT_MAX - (BBOX_LAT_MAX - BBOX_LAT_MIN) / 400.0, abs_tol=1e-4)
    # Total area of 5 deg x 10 deg box at ~36S should be ~500,000 km^2
    total_area = float(np.sum(px_area) * 400)
    assert 480_000 < total_area < 520_000


def test_cloud_mask_dilates_halos_and_excludes_swir_clouds() -> None:
    tc = np.full((60, 60, 4), [15, 25, 45, 255], dtype=np.uint8)
    b7 = np.full((60, 60, 4), [0, 5, 10, 255], dtype=np.uint8)
    # Place a single SWIR-bright cloud pixel at (30, 30)
    b7[30, 30, 0] = 60
    valid, cloud_raw, clear_ocean = compute_cloud_and_clear_masks(tc, b7, dilation_px=5)
    assert valid.all()
    assert cloud_raw[30, 30]
    assert int(cloud_raw.sum()) == 1
    # Pixels within radius 5 of (30, 30) must be masked out
    assert not clear_ocean[30, 35]
    assert not clear_ocean[34, 33]
    # Pixel far away remains clear
    assert clear_ocean[5, 5]


def test_local_contrast_and_candidate_recovery() -> None:
    rng = np.random.default_rng(42)
    h, w = 160, 160
    clear = np.ones((h, w), dtype=bool)
    # Smooth ocean background + small realistic noise
    yy, xx = np.mgrid[0:h, 0:w]
    signal = 20.0 + 0.05 * xx + rng.normal(0, 1.0, size=(h, w)).astype(np.float32)
    swir = np.zeros((h, w), dtype=np.float32)

    # Inject a bright 4x4 oil-sheen anomaly with ZERO SWIR signature at (80, 80)
    signal[78:82, 78:82] += 30.0
    residual, z_score, _, analysis_mask = compute_local_contrast(signal, clear)
    swir_res, _, _, _ = compute_local_contrast(swir, clear)

    lats = np.linspace(-34.0, -35.0, h)
    lons = np.linspace(92.0, 93.0, w)
    dist_km = np.zeros((h, w), dtype=np.float32)
    px_area = np.full(h, 0.0625, dtype=np.float64)
    cloud_dist_px = np.full((h, w), 50.0, dtype=np.float32)

    cands = extract_candidates(
        z_score=z_score,
        residual=residual,
        swir_res=swir_res,
        swir_raw=swir,
        corridor_mask=analysis_mask,
        cloud_dist_px=cloud_dist_px,
        lats=lats,
        lons=lons,
        dist_km=dist_km,
        px_area_km2=px_area,
    )
    surviving = [c for c in cands if c["veto_reason"] is None]
    assert len(surviving) == 1
    assert surviving[0]["polarity"] == "bright"
    assert surviving[0]["n_pixels"] >= 12
    assert abs(surviving[0]["row"] - 80) <= 2
    assert abs(surviving[0]["col"] - 80) <= 2

    # Now add SWIR signature -> must be vetoed as swir_cloud_fragment
    swir[78:82, 78:82] += 12.0
    swir_res2, _, _, _ = compute_local_contrast(swir, clear)
    cands2 = extract_candidates(
        z_score=z_score,
        residual=residual,
        swir_res=swir_res2,
        swir_raw=swir,
        corridor_mask=analysis_mask,
        cloud_dist_px=cloud_dist_px,
        lats=lats,
        lons=lons,
        dist_km=dist_km,
        px_area_km2=px_area,
    )
    assert len(cands2) == 1
    assert cands2[0]["veto_reason"] == "swir_cloud_fragment"


def test_results_json_and_outputs_exist() -> None:
    res_path = BASE_DIR / "results.json"
    assert res_path.exists(), "results.json must exist"
    data = json.loads(res_path.read_text())
    assert data["metadata"]["social_media_policy"] == "no social-media posts about MH370 until the owner's go-ahead"
    assert len(data["pass_results"]) == 12
    ev_passes = [p for p in data["pass_results"] if p["group"] == "event"]
    pl_passes = [p for p in data["pass_results"] if p["group"] == "placebo"]
    assert len(ev_passes) == 6
    assert len(pl_passes) == 6
    # Verify real injection-recovery completeness reached >=90% for bright slicks
    lim = data["injection_recovery_limits"]["min_detectable_area_90pct_km2"]["bright"]
    assert any(v is not None for v in lim.values())
    # Verify figures were generated
    for fname in [
        "fig1_march8_10_overview.png",
        "fig2_placebo_vs_event_stats.png",
        "fig3_detection_limits.png",
    ]:
        assert (BASE_DIR / "figures" / fname).exists()
