"""
Reproducible pytest verification suite for MH370 Swarm Worker 2:
3D SOFAR Corridor Deep-Dive (31.8°S–32.2°S Dual-Blackout Zone).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from acoustic_stresstest import (
    apply_surface_mixed_layer,
    fresnel_halfwidth_km,
    knife_edge_loss_dB,
    run_pe_tl,
    shift_sofar_axis,
)
from terrain_and_coverage import (
    compute_terrain_derivatives,
    koopman_pod,
    seventh_arc_point,
)


def test_seventh_arc_geometry_ugib_and_319s() -> None:
    """Verify 7th Arc geometry matches UGIB LEP (-34.23, 93.79) and 31.9S (96.228E)."""
    lat_u, lon_u = seventh_arc_point(-34.23, 0.0)
    assert abs(lat_u - (-34.23)) < 1e-6
    assert abs(lon_u - 93.79) < 0.01

    lat_b, lon_b = seventh_arc_point(-31.9, 0.0)
    assert abs(lat_b - (-31.9)) < 1e-6
    assert abs(lon_b - 96.2278) < 0.01


def test_terrain_derivatives_synthetic_plane() -> None:
    """Exact verification of Horn's 3x3 slope and rugosity on a tilted plane."""
    lats = np.linspace(-32.0, -31.9, 101)
    lons = np.linspace(96.0, 96.1, 101)
    # Construct plane with exact 45-degree northward slope (dz/dy = 1.0)
    dlat_m = float(np.median(np.diff(lats))) * 111132.95
    yy = np.arange(len(lats))[:, None] * dlat_m
    elev = -3000.0 + np.broadcast_to(yy, (len(lats), len(lons)))
    deriv = compute_terrain_derivatives(lats, lons, elev)
    interior_slope = deriv["slope_deg"][2:-2, 2:-2]
    interior_rug = deriv["rugosity_ratio"][2:-2, 2:-2]
    assert np.allclose(interior_slope, 45.0, atol=0.1)
    assert np.allclose(interior_rug, np.sqrt(2.0), atol=1e-3)


def test_koopman_pod_bounds_and_monotonicity() -> None:
    """Verify Koopman sonar POD decreases monotonically with slope and relief."""
    p_flat = koopman_pod(np.array([0.0]), np.array([0.0]))[0]
    p_mod = koopman_pod(np.array([10.0]), np.array([50.0]))[0]
    p_cliff = koopman_pod(np.array([45.0]), np.array([130.0]))[0]
    assert abs(p_flat - 0.90) < 1e-9
    assert p_flat > p_mod > p_cliff >= 0.0
    assert p_cliff < 0.01


def test_pe_flat_ocean_conservation_and_sofar_shift() -> None:
    """Verify PE solver runs cleanly on a flat synthetic ocean and shift_sofar_axis hits target depth."""
    z_grid = np.linspace(0.0, 8000.0, 257)
    r_km = np.linspace(0.0, 400.0, 101)
    # Canonical Munk-like profile with axis at 1100 m
    eta = 2.0 * (z_grid - 1100.0) / 1300.0
    c_1d = 1490.0 * (1.0 + 0.00737 * (eta - 1.0 + np.exp(-eta)))
    c_zr = np.broadcast_to(c_1d[:, None], (len(z_grid), len(r_km))).copy()

    for target in (800.0, 1100.0, 1400.0):
        c_sh = shift_sofar_axis(z_grid, c_zr, target)
        z_mask = (z_grid >= 200.0) & (z_grid <= 2500.0)
        new_axis = float(z_grid[z_mask][int(np.argmin(c_sh[z_mask, 0]))])
        assert abs(new_axis - target) <= 35.0

    # Surface mixed layer creates positive sound-speed gradient at top
    c_duct = apply_surface_mixed_layer(z_grid, c_zr, 100.0)
    assert c_duct[2, 0] > c_duct[0, 0]

    # Flat ocean PE produces finite, physical TL (in-channel stronger than surface source)
    h_flat = np.full_like(r_km, 5000.0)
    tl_sofar = run_pe_tl(r_km, h_flat, z_grid, c_zr, freq_hz=5.0, z_s=1100.0, z_r=1100.0)
    tl_surf = run_pe_tl(r_km, h_flat, z_grid, c_zr, freq_hz=5.0, z_s=10.0, z_r=1100.0)
    assert np.isfinite(tl_sofar) and np.isfinite(tl_surf)
    assert tl_surf > tl_sofar + 10.0  # Surface coupling deficit


def test_fresnel_and_knife_edge_physics() -> None:
    wf = fresnel_halfwidth_km(5.0, 100.0, 1600.0)
    assert 4.5 < wf < 6.0
    assert knife_edge_loss_dB(-1.0) == 0.0
    assert knife_edge_loss_dB(0.0) > 5.0
    assert knife_edge_loss_dB(3.0) > knife_edge_loss_dB(1.0)


def test_results_json_integrity_and_falsification_verdict() -> None:
    """Verify results/results.json exists, passes cross-checks, and matches falsification findings."""
    res_path = ROOT / "results/results.json"
    assert res_path.exists(), "Run src/run_deepdive.py before pytest"
    data = json.loads(res_path.read_text())

    assert "social-media posts" in data["embargo"]
    assert data["verdict_dual_blackout_20db"] == "FALSIFIED"
    assert data["n_dual_blackout_20db_unclipped"] == 0
    assert data["n_dual_blackout_20db_surf10m"] == 0
    assert "32.2S_0NM" in data["ha08s_only_20db_unclipped_ids"]

    tc = data["terrain_and_coverage"]
    assert tc["ausseabed_s32_33_crosscheck"]["rmse_m"] < 20.0
    assert tc["core_318s_322s_pm40nm"]["frac_in_atsb_2014_2017"] == 0.0
    assert tc["core_318s_322s_inner_pm20nm"]["frac_in_oi_2018"] == 1.0
    assert tc["core_318s_322s_west_flank_m40_m22nm"]["frac_in_oi_2018"] <= 0.15
    assert tc["core_318s_322s_pm40nm"]["slope_max_deg"] > 40.0
