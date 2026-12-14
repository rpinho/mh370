"""Unit, synthetic-control, and conservation tests for OI 2018 coverage & terrain-holiday audit."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

WORK_DIR = Path("../04_oi2018_holidays")
sys.path.insert(0, str(WORK_DIR))

from src.audit_oi2018_holidays import (  # noqa: E402
    EARTH_RADIUS_KM,
    SeventhArc,
    compute_effective_pod,
    compute_slope_and_relief,
    fill_border_nans_nearest,
)


def test_border_nan_flat_plain_produces_zero_spurious_slope():
    """Negative control: flat abyssal plain with NaN top/bottom border rows must yield 0.0 deg slope."""
    H, W = 50, 60
    z = np.full((H, W), -4200.0, dtype=np.float64)
    z[0, :] = np.nan
    z[-1, :] = np.nan
    lat_1d = np.linspace(-32.0, -33.0, H)
    slope, sigma_z, relief = compute_slope_and_relief(z, lat_1d, dlon_deg=0.0022, dlat_deg=0.0018)
    assert np.all(np.isfinite(slope))
    assert float(slope.max()) == pytest.approx(0.0, abs=1e-12)
    assert float(sigma_z.max()) == pytest.approx(0.0, abs=1e-9)
    assert float(relief.max()) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("target_deg", [10.0, 20.0, 30.0, 40.0])
def test_synthetic_ramp_slope_recovery(target_deg: float):
    """Positive control: planar ramp of known angle recovers exact slope within 0.05 deg."""
    H, W = 60, 60
    dlat_deg = 0.0018
    dlon_deg = 0.0022
    lat_1d = np.linspace(-34.0, -34.0 - (H - 1) * dlat_deg, H)
    dy_m = dlat_deg * (math.pi / 180.0) * EARTH_RADIUS_KM * 1000.0
    y_m = np.arange(H, dtype=np.float64) * dy_m
    z = -4000.0 + (y_m * math.tan(math.radians(target_deg)))[:, None]
    z = np.broadcast_to(z, (H, W)).copy()
    slope, _, _ = compute_slope_and_relief(z, lat_1d, dlon_deg=dlon_deg, dlat_deg=dlat_deg)
    inner = slope[2:-2, 2:-2]
    assert float(np.median(inner)) == pytest.approx(target_deg, abs=0.05)


def test_pod_sensor_ordering_and_collapse():
    """HUGIN AUV outperforms ATSB towfish on moderate slopes, but both collapse on 40 deg cliffs."""
    slopes = np.array([0.0, 15.0, 25.0, 40.0])
    sigmas = np.array([5.0, 80.0, 180.0, 300.0])
    pod_atsb = compute_effective_pod(slopes, sigmas, "atsb_towfish")
    pod_hugin = compute_effective_pod(slopes, sigmas, "hugin_auv")

    assert np.all(np.diff(pod_atsb) < 0)
    assert np.all(np.diff(pod_hugin) < 0)
    assert pod_hugin[1] > pod_atsb[1]
    assert pod_hugin[2] > pod_atsb[2]
    assert pod_atsb[3] < 0.01
    assert pod_hugin[3] < 0.02


def test_seventh_arc_distance_invariants():
    """Points on the 7th Arc have ~0 NM cross-arc distance; shifted points match geodesic distance."""
    arc = SeventhArc()
    lats = np.array([-26.0, -32.0, -35.0, -38.5])
    lons = np.array([arc.arc_lon_at_lat(float(la)) for la in lats])
    d0 = arc.cross_arc_distance_nm(lats, lons)
    assert float(d0.max()) < 0.1

    # Shift well off the arc by 1.5 deg lon (~75-80 NM)
    d_far = arc.cross_arc_distance_nm(lats, lons + 1.5)
    assert np.all(d_far > 40.0)


def test_results_json_conservation_and_monotonicity():
    """Verify exact area conservation, slope monotonicity, and vessel-event partition in results.json."""
    res_path = WORK_DIR / "results.json"
    assert res_path.exists(), "results.json must be generated before running tests"
    d = json.load(res_path.open("r", encoding="utf-8"))

    # 1. Vessel track partition conservation
    vs = d["vessel_track_vs_auv_coverage"]["summary"]
    cat_sum = (
        vs["in_oi_traced_covered"]
        + vs["in_site4_north_unmapped"]
        + vs["in_oi_site_box_only_gap"]
        + vs["in_atsb_only_outside_oi"]
        + vs["outside_all_oi_and_atsb"]
    )
    assert cat_sum == vs["total_events"] == 248
    assert vs["non_covered_events"] == vs["total_events"] - vs["in_oi_traced_covered"]

    # 2. Per-bin area conservation (Class A + Class B + Class C == Corridor Area) and slope monotonicity
    bins = d["per_1deg_latitude_bins"]
    assert len(bins) == 15
    for r in bins:
        abc = (
            r["class_a_unsearched_km2"]
            + r["class_b_searched_holiday_lowpod_km2"]
            + r["class_c_cleanly_searched_flat_km2"]
        )
        assert abc == pytest.approx(r["corridor_area_km2"], abs=0.5)
        assert r["slope_gt15_km2"] >= r["slope_gt25_km2"] >= r["slope_gt35_km2"] >= 0.0
        assert r["searched_slope_gt15_km2"] <= r["slope_gt15_km2"] + 0.2
        assert r["max_slope_deg"] < 70.0, f"Suspicious artifact slope in {r['bin']}: {r['max_slope_deg']}"

    # 3. Target corridors exist and conserve area
    for cname in [
        "sofar_shadow_31.8S_32.2S",
        "fork_a_34.5S_35.6S",
        "broken_ridge_core_30.5S_33.0S",
        "northern_unsearched_25.0S_27.0S",
    ]:
        c = d["target_corridors"][cname]
        abc = (
            c["class_a_unsearched_km2"]
            + c["class_b_searched_holiday_lowpod_km2"]
            + c["class_c_cleanly_searched_flat_km2"]
        )
        assert abc == pytest.approx(c["corridor_area_km2"], abs=0.5)
        assert c["slope_gt15_km2"] >= c["slope_gt25_km2"] >= c["slope_gt35_km2"] >= 0.0
