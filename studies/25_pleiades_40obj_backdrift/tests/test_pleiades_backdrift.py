"""Reproducible unit & physics tests for March 23 Pleiades 1A 40-Object Back-Drift.
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from src.backdrift_engine import (
    BACKDRIFT_SECONDS,
    csiro_leeway_to_ccw_rad,
    compute_leeway_velocity,
    haversine_km,
    load_backdrift_fields,
    run_backward_ensemble,
    signed_arc7_distance_nm,
    arc7_lon_for_lat,
)
from src.pleiades_catalog import (
    derive_scene_footprints,
    parse_ga_2017_13_catalog,
    sample_footprint_placebo,
)

WORK_DIR = Path(__file__).resolve().parent.parent


def test_ga_2017_13_catalog_exact_counts_and_swap_fix():
    """Verify exact parsing of all 70 objects from GA Record 2017/13 and PHR_2 pt 12^ swap fix."""
    objs = parse_ga_2017_13_catalog()
    assert len(objs) == 70
    n_cat5 = sum(1 for o in objs if o.origin_rating == 5)
    n_cat4 = sum(1 for o in objs if o.origin_rating == 4)
    assert n_cat5 == 12
    assert n_cat4 == 27
    assert n_cat5 + n_cat4 == 39

    by_scene_cat5 = {
        sc: sum(1 for o in objs if o.scene == sc and o.origin_rating == 5)
        for sc in ("PHR_1", "PHR_2", "PHR_3", "PHR_4")
    }
    assert by_scene_cat5 == {"PHR_1": 1, "PHR_2": 0, "PHR_3": 2, "PHR_4": 9}

    # Check PHR_2 Point 12^ lat/lon swap correction
    phr2_12 = next(o for o in objs if o.obj_id == "PHR_2_12")
    assert phr2_12.ga_pdf_latlon_swapped is True
    assert phr2_12.mod_co_detected is True
    assert -35.4 < phr2_12.lat < -35.1
    assert 91.2 < phr2_12.lon < 91.5

    # Every object must lie in the Southern Indian Ocean Pleiades box
    for o in objs:
        assert -36.0 < o.lat < -34.0
        assert 90.0 < o.lon < 92.0


def test_scene_footprints_contain_all_objects():
    """All 70 objects must lie strictly inside their derived 25 km x 20 km scene footprints."""
    objs = parse_ga_2017_13_catalog()
    fps = derive_scene_footprints(objs)
    assert set(fps.keys()) == {"PHR_1", "PHR_2", "PHR_3", "PHR_4"}
    for o in objs:
        fp = fps[o.scene]
        assert fp.lat_min <= o.lat <= fp.lat_max
        assert fp.lon_min <= o.lon <= fp.lon_max

    plac = sample_footprint_placebo(fps, {"PHR_1": 10, "PHR_2": 10, "PHR_3": 10, "PHR_4": 10}, seed=123)
    assert len(plac) == 40


def test_sh_leeway_left_of_downwind_sign():
    """Negative CSIRO SH leeway (-15 deg) must deflect strictly LEFT of downwind in (u=E, v=N)."""
    uw = np.array([10.0, 0.0, -8.0])
    vw = np.array([0.0, 10.0, -6.0])
    th = csiro_leeway_to_ccw_rad(-15.0)
    ul, vl = compute_leeway_velocity(uw, vw, 0.02, np.cos(th), np.sin(th))
    # 2D cross product w x u_lee > 0 iff u_lee is to the LEFT of w
    cross = uw * vl - vw * ul
    assert np.all(cross > 0.0)


def test_rk2_time_reversibility_deterministic():
    """Deterministic forward 15.153d advection followed by backward 15.153d must recover start < 0.5 km."""
    fields = load_backdrift_fields(include_daily_ncep=False)
    lat0 = np.array([-34.51, -35.21])
    lon0 = np.array([91.32, 90.49])
    # Forward 15.153 days with Kh = 0
    lat_fwd, lon_fwd = run_backward_ensemble(
        lat0, lon0, fields, windage_pct=1.5, leeway_deg=-15.0,
        n_particles_per_obj=1, kh_scale=0.0, direction=+1.0, seed=1,
    )
    # Backward 15.153 days with Kh = 0
    lat_rec, lon_rec = run_backward_ensemble(
        lat_fwd[:, 0], lon_fwd[:, 0], fields, windage_pct=1.5, leeway_deg=-15.0,
        n_particles_per_obj=1, kh_scale=0.0, direction=-1.0, seed=1,
    )
    err_km = haversine_km(lat0, lon0, lat_rec[:, 0], lon_rec[:, 0])
    assert np.all(err_km < 0.5), f"Reversibility error too large: {err_km} km"


def test_pure_diffusion_analytical_variance():
    """Zero-current, zero-wind ensemble must match exact 2*Kh*T Fickian variance."""
    fields = load_backdrift_fields(include_daily_ncep=False)
    lat0 = np.array([-34.51])
    lon0 = np.array([91.32])
    kh_local, _ = fields.kh.interp2d(lat0, lon0)
    expected_sigma_km = float(np.sqrt(2.0 * kh_local[0] * BACKDRIFT_SECONDS) / 1000.0)

    end_lat, end_lon = run_backward_ensemble(
        lat0, lon0, fields, windage_pct=0.0, leeway_deg=0.0,
        n_particles_per_obj=4000, current_source="zero", wind_mode="zero",
        stokes_coeff=0.0, kh_scale=1.0, seed=42,
    )
    # Approximate N-S displacement std in km
    dy_km = (end_lat[0] - lat0[0]) * 111.1949
    obs_sigma_km = float(np.std(dy_km))
    # Spatial Kh varies slightly over ~100 km, so allow 15% tolerance
    assert abs(obs_sigma_km - expected_sigma_km) / expected_sigma_km < 0.15


def test_arc7_signed_distance_and_results_schema():
    """Verify 7th-Arc signed distance geometry and saved results.json schema & embargo."""
    lat_test = np.array([-35.0, -35.0, -35.0])
    lon_arc = arc7_lon_for_lat(-35.0)
    lon_test = np.array([lon_arc, lon_arc + 0.5, lon_arc - 0.5])
    d_nm = signed_arc7_distance_nm(lat_test, lon_test)
    assert abs(d_nm[0]) < 0.05
    assert d_nm[1] > 15.0   # East = positive
    assert d_nm[2] < -15.0  # West = negative

    res_path = WORK_DIR / "results.json"
    if res_path.exists():
        d = json.loads(res_path.read_text(encoding="utf-8"))
        assert d["metadata"]["social_media_policy"] is True
        assert d["catalog_summary"]["n_cat5"] == 12
        assert d["catalog_summary"]["n_cat45"] == 39
        assert d["catalog_summary"]["n_total"] == 70
        assert "primary_soda_ascat_monthly" in d
        assert "placebo_uniform_40" in d
        assert "placebo_lifts" in d
        assert "sensitivity_daily_ncep_synoptic" in d
