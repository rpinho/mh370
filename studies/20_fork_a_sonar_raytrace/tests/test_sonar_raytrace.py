"""Unit & analytical physics tests for 3D Geometric SSS Ray-Tracing Engine."""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pytest
from rasterio.transform import from_origin

BASE_DIR = "../20_fork_a_sonar_raytrace"
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from sonar_raytrace import SonarConfig, raytrace_1d_profile, trace_parallel_survey


def test_analytical_1d_upward_ridge_shadow_length():
    """Analytical step-ridge: h=100m, ridge height H=50m at r0=200m -> L_shadow = r0*H/(h-H) = 200m."""
    r = np.arange(10.0, 1001.0, 1.0)
    z = np.full_like(r, -4000.0)
    # Ridge crest of height H=50m at r0=200m
    z[r == 200.0] = -3950.0
    illum = raytrace_1d_profile(r, z, z_fish_m=-3900.0, r_nadir_m=60.0, r_max_m=1000.0)

    # Analytical shadow: (200, 400] m is occluded; r > 400 m is illuminated again
    shadow_r = r[(r > 200.0) & (~illum)]
    assert shadow_r[0] == pytest.approx(201.0, abs=1.0)
    assert shadow_r[-1] == pytest.approx(400.0, abs=1.0)
    assert abs((shadow_r[-1] - 200.0) - 200.0) <= 1.0
    # Clear before ridge (in swath) and after shadow
    assert np.all(illum[(r >= 60.0) & (r <= 200.0)])
    assert np.all(illum[(r > 400.0) & (r <= 1000.0)])


def test_analytical_1d_downward_step_cliff_shadow_length():
    """Analytical downward step-cliff: h=100m, drop D=50m at r0=200m -> L_shadow = r0*D/h = 100m."""
    r = np.arange(10.0, 1001.0, 1.0)
    z = np.where(r <= 200.0, -4000.0, -4050.0)
    illum = raytrace_1d_profile(r, z, z_fish_m=-3900.0, r_nadir_m=60.0, r_max_m=1000.0)

    # Analytical shadow: (200, 300] m occluded; r > 300 m illuminated
    shadow_r = r[(r > 200.0) & (~illum)]
    assert shadow_r[0] == pytest.approx(201.0, abs=1.0)
    assert shadow_r[-1] == pytest.approx(300.0, abs=1.0)
    assert abs((shadow_r[-1] - 200.0) - 100.0) <= 1.0
    assert np.all(illum[(r > 300.0) & (r <= 1000.0)])


def test_analytical_1d_tall_ridge_total_occlusion():
    """Ridge taller than towfish altitude (H=120m > h=100m) occludes entire swath behind crest."""
    r = np.arange(10.0, 1001.0, 5.0)
    z = np.full_like(r, -4000.0)
    z[r == 200.0] = -3880.0  # 20 m above towfish (-3900 m)
    illum = raytrace_1d_profile(r, z, z_fish_m=-3900.0, r_nadir_m=60.0, r_max_m=1000.0)
    assert not np.any(illum[r > 200.0])


def test_2d_synthetic_step_cliff_shadow_length():
    """Verify full 2D trace_parallel_survey recovers analytical downward step-cliff shadow (L=100m)."""
    # Grid: 10 m pixels, Easting x in [0, 3000], Northing y in [0, 1000]
    res = 10.0
    nx, ny = 300, 100
    transform = from_origin(0.0, ny * res, res, res)

    # Survey heading North (azimuth=0 deg T), starboard is +East (+x).
    # Target center x0 will be at 1500 m. Place line at v_line = 0 (x = 1500 m).
    # Place downward step-cliff of D=50 m at x = 1700 m (r0 = +200 m starboard).
    x_centers = (np.arange(nx) + 0.5) * res
    dem = np.where(x_centers[None, :] <= 1700.0, -4000.0, -4050.0)
    dem = np.broadcast_to(dem, (ny, nx)).copy()

    # Target mask: central strip y in [300, 700], x in [1565, 2400] (starboard swath [65, 900] m)
    target_mask = np.zeros((ny, nx), dtype=bool)
    target_mask[30:70, 157:240] = True

    # Place single line at x = 1500 m by setting huge line spacing (5000 m) and phase_offset to align x=1500
    # Note: target center x0 = mean(x_centers[157:240]) = 1985 m, so v_line at x=1500 is phase_offset = -485 m
    x0 = float(np.mean(x_centers[157:240]))
    cfg = SonarConfig(
        altitude_m=100.0,
        cable_smooth_m=200.0,
        swath_half_width_m=1000.0,
        nadir_blind_half_width_m=60.0,
        line_spacing_m=5000.0,
        ray_step_m=5.0,
    )
    res_2d = trace_parallel_survey(
        dem, transform, target_mask, azimuth_deg=0.0, cfg=cfg, phase_offset_m=1500.0 - x0
    )

    # Check middle row (row 50) along starboard range r = x - 1500
    shadow_row = res_2d["terrain_shadow"][50, :]
    shadow_x = x_centers[shadow_row]
    r_shadow = shadow_x - 1500.0
    # Analytical shadow is (200, 300] m -> length = 100 m +/- 10 m pixel quantization
    assert len(r_shadow) >= 8
    assert r_shadow[0] == pytest.approx(205.0, abs=10.0)
    assert r_shadow[-1] == pytest.approx(295.0, abs=10.0)
    measured_len = (r_shadow[-1] - r_shadow[0]) + res
    assert measured_len == pytest.approx(100.0, abs=15.0)


def test_negative_control_flat_abyssal_plain():
    """Flat seabed: zero terrain shadow, exact ~8.57% nadir blind in 1-pass, 0.00% blind in dual-look."""
    res = 25.0
    nx, ny = 200, 200  # 5 km x 5 km
    transform = from_origin(0.0, ny * res, res, res)
    dem = np.full((ny, nx), -4000.0, dtype=np.float64)

    target_mask = np.zeros((ny, nx), dtype=bool)
    target_mask[40:160, 40:160] = True  # 3 km x 3 km interior

    cfg = SonarConfig(ray_step_m=25.0)
    r1 = trace_parallel_survey(dem, transform, target_mask, azimuth_deg=40.0, cfg=cfg, phase_offset_m=0.0)
    r2 = trace_parallel_survey(dem, transform, target_mask, azimuth_deg=40.0, cfg=cfg, phase_offset_m=700.0)

    n_pix = int(np.sum(target_mask))
    terrain_pct = np.sum(r1["terrain_shadow"]) / n_pix * 100.0
    nadir_pct = np.sum(r1["nadir_blind"]) / n_pix * 100.0
    dual_blind_pct = np.sum(target_mask & (~(r1["illuminated"] | r2["illuminated"]))) / n_pix * 100.0

    assert terrain_pct == 0.0
    # Expected nadir fraction = 2 * 60 / 1400 = 8.57% (+/- 1.5% due to finite box phase)
    assert 6.5 <= nadir_pct <= 10.5
    assert dual_blind_pct == 0.0


def test_downward_horizon_blocks_above_towfish_cliff():
    """Upslope cliff rising above towfish altitude is blocked when enforce_horizon=True."""
    r = np.arange(50.0, 501.0, 10.0)
    # 30 deg upslope wall: rises 100 m by r=173 m, exceeding towfish z_fish = -3900 m
    z = -4000.0 + r * np.tan(np.deg2rad(30.0))
    illum_los = raytrace_1d_profile(r, z, z_fish_m=-3900.0, enforce_horizon=False)
    illum_hor = raytrace_1d_profile(r, z, z_fish_m=-3900.0, enforce_horizon=True)

    assert np.all(illum_los[r >= 60.0])  # Pure LOS sees the facing ramp
    assert not np.any(illum_hor[z > -3900.0])  # Downward transducer misses above-fish wall
    assert np.all(illum_hor[(r >= 60.0) & (z <= -3900.0)])


def test_results_json_integrity_and_embargo():
    """Verify generated results.json and blind_pockets.geojson satisfy schema, monotonicity, and embargo."""
    res_path = os.path.join(BASE_DIR, "results.json")
    gj_path = os.path.join(BASE_DIR, "blind_pockets.geojson")
    assert os.path.exists(res_path)
    assert os.path.exists(gj_path)

    with open(res_path) as f:
        data = json.load(f)
    assert data["metadata"]["social_media_policy"] is True

    for tid in ["MH370-H01", "MH370-H02", "MH370-H03", "MH370-H04"]:
        assert tid in data["targets"]
        t = data["targets"][tid]
        r = t["gmrt_50m_raytrace"]
        sp = r["single_pass_parallel_040T"]["blind_pct_mean"]
        dual = r["dual_look_parallel_040T"]["surviving_blind_pct_mean"]
        quad = r["orthogonal_infill_130T"]["quad_look_blind_pct"]
        dh_sp = r["downward_transducer_horizon_040T"]["single_pass_blind_pct_mean"]
        dh_dual = r["downward_transducer_horizon_040T"]["dual_look_surviving_blind_pct_mean"]

        # Monotonicity: quad <= dual <= single_pass, and horizon >= pure LOS
        assert quad <= dual <= sp
        assert dh_sp >= sp
        assert dh_dual >= dual
        # GMRT vs AusSeabed cross-verification must show high correlation
        assert t["gmrt_vs_ausseabed_elevation_xcheck"]["pearson_r"] > 0.98
        assert len(r["pockets_dual_look_040T_surviving"]) >= 1

    with open(gj_path) as f:
        gj = json.load(f)
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) >= 4
