"""Verification tests for MH370 Top-10 Steep-Slope Sonar Holiday Pinpoint."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import shape

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
WORK_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC_DIR))

from pinpoint_top10_holidays import (  # noqa: E402
    ARC_PRIOR_SIGMA_NM,
    DOC_KML,
    MAX_ARC_OFFSET_NM,
    MIN_CLUSTER_AREA_KM2,
    SeventhArc,
    arc_offset_prior,
    compute_effective_pod,
    compute_slope_and_relief,
)


def test_flat_seabed_with_border_nans_negative_control():
    z = np.full((60, 60), -4000.0, dtype=np.float64)
    z[0, :] = np.nan
    z[-1, :] = np.nan
    lat_1d = np.linspace(-34.5, -35.0, 60)
    slope, sigma_z, relief = compute_slope_and_relief(z, lat_1d, 0.0022, 0.0018)
    assert float(np.max(slope)) < 1e-9
    assert float(np.max(sigma_z)) < 1e-9
    assert float(np.max(relief)) < 1e-9
    pod_atsb = compute_effective_pod(slope, sigma_z, "atsb_towfish")
    pod_auv = compute_effective_pod(slope, sigma_z, "hugin_auv")
    assert np.allclose(pod_atsb, 0.90, atol=1e-9)
    assert np.allclose(pod_auv, 0.92, atol=1e-9)


def test_steep_ramp_positive_control():
    H, W = 50, 50
    lat_1d = np.linspace(-35.0, -35.09, H)
    dlat_deg = abs(lat_1d[1] - lat_1d[0])
    dy_m = dlat_deg * (math.pi / 180.0) * 6371.0088 * 1000.0
    target_slope_deg = 35.0
    y_m = np.arange(H) * dy_m
    z = -4000.0 - np.tan(math.radians(target_slope_deg)) * y_m[:, None]
    z = np.broadcast_to(z, (H, W)).copy()
    slope, sigma_z, _ = compute_slope_and_relief(z, lat_1d, 0.0022, dlat_deg)
    interior_slope = slope[5:-5, 5:-5]
    assert abs(float(np.mean(interior_slope)) - target_slope_deg) < 0.05
    pod_atsb = compute_effective_pod(interior_slope, sigma_z[5:-5, 5:-5], "atsb_towfish")
    pod_auv = compute_effective_pod(interior_slope, sigma_z[5:-5, 5:-5], "hugin_auv")
    assert float(np.mean(pod_atsb)) < 0.01
    assert float(np.mean(pod_auv)) < 0.15


def test_seventh_arc_signed_offset():
    arc = SeventhArc(DOC_KML)
    lat0 = -35.0
    lon0 = float(np.interp(lat0, arc.raw_lat, arc.raw_lon))
    d_on = float(arc.signed_cross_arc_nm(np.array([lat0]), np.array([lon0]))[0])
    d_east = float(arc.signed_cross_arc_nm(np.array([lat0]), np.array([lon0 + 0.3]))[0])
    d_west = float(arc.signed_cross_arc_nm(np.array([lat0]), np.array([lon0 - 0.3]))[0])
    assert abs(d_on) < 0.1
    assert d_east > 5.0
    assert d_west < -5.0


def test_arc_offset_prior_values():
    assert math.isclose(float(arc_offset_prior(0.0, ARC_PRIOR_SIGMA_NM)), 1.0, rel_tol=1e-9)
    assert math.isclose(float(arc_offset_prior(10.0, ARC_PRIOR_SIGMA_NM)), math.exp(-0.5), rel_tol=1e-9)
    assert math.isclose(float(arc_offset_prior(-20.0, ARC_PRIOR_SIGMA_NM)), math.exp(-2.0), rel_tol=1e-9)


def test_results_and_geojson_consistency():
    res_path = WORK_DIR / "results.json"
    geo_path = WORK_DIR / "nci_iy57_check_targets.geojson"
    assert res_path.exists()
    assert geo_path.exists()

    res = json.loads(res_path.read_text(encoding="utf-8"))
    geo = json.loads(geo_path.read_text(encoding="utf-8"))

    assert "social-media posts" in res["metadata"]["social_media_policy"]
    assert "social-media posts" in geo["metadata"]["social_media_policy"]

    top10 = res["top10_targets"]
    feats = geo["features"]
    assert len(top10) == 10
    assert len(feats) == 10

    # Strictly descending joint score (pure natural ranking)
    scores = [t["joint_score_integrated"] for t in top10]
    assert scores == sorted(scores, reverse=True)

    # Spans both surviving hypotheses
    hyps = {t["hypothesis"] for t in top10}
    assert any(h.startswith("Fork A") for h in hyps)
    assert any(h.startswith("Diamantina") for h in hyps)

    for t, f in zip(top10, feats):
        assert f["id"] == t["target_id"]
        assert abs(t["arc_offset_nm"]) <= MAX_ARC_OFFSET_NM
        assert t["area_km2"] >= MIN_CLUSTER_AREA_KM2
        lat_min, lat_max, lon_min, lon_max = t["bbox"]
        assert lat_min <= t["centroid_lat"] <= lat_max
        assert lon_min <= t["centroid_lon"] <= lon_max
        assert 0.0 <= t["mean_pod_post_armada"] <= 1.0
        assert 0.0 <= t["mean_pod_pre_armada"] <= 1.0
        assert t["mean_pod_post_armada"] >= t["mean_pod_pre_armada"] - 1e-6
        g = shape(f["geometry"])
        assert g.is_valid
        assert not g.is_empty
        assert g.geom_type in {"Polygon", "MultiPolygon"}
