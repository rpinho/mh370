"""Pytest suite for MH370 Swarm Worker 7: Public Satellite Optical/SAR Catalog Audit."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from audit_satellite_catalog import (
    CORRIDOR_HALF_WIDTH_KM,
    build_7th_arc_polyline,
    build_cloud_lookup,
    haversine_km,
    lon_on_7th_arc,
    min_distance_polygon_to_polyline_km,
    point_in_polygon,
)

BASE_DIR = Path(__file__).resolve().parent
RESULTS_JSON = BASE_DIR / "results.json"
CATALOG_CSV = BASE_DIR / "catalog_modis_viirs_7th_arc.csv"


def test_7th_arc_waypoints_match_atsb_geometry():
    """Verify spherical 7th Arc model reproduces published ATSB 7th Arc waypoints within ~0.5 deg."""
    # Published ATSB 7th Arc reference longitudes (deg E)
    expected = [
        (-25.0, 101.6),
        (-30.0, 98.1),
        (-32.0, 96.4),
        (-34.5, 93.8),
        (-35.6, 92.5),
        (-38.0, 88.8),
        (-40.0, 84.9),
    ]
    for lat, exp_lon in expected:
        got = lon_on_7th_arc(lat)
        assert abs(got - exp_lon) < 0.35, f"At {lat}S expected ~{exp_lon}E, got {got:.3f}E"


def test_haversine_known_distance():
    """1 degree of latitude is ~111.195 km."""
    d = haversine_km(-30.0, 95.0, -31.0, 95.0)
    assert 111.0 < d < 111.4


def test_polygon_to_arc_intersection_and_distance():
    arc = build_7th_arc_polyline(-40.0, -25.0, 0.25)
    # Polygon straddling the 7th Arc near 32S, 96.4E
    inside_poly = [(-33.0, 95.0), (-33.0, 98.0), (-31.0, 98.0), (-31.0, 95.0)]
    d_in, lats_in = min_distance_polygon_to_polyline_km(inside_poly, arc)
    assert d_in == 0.0
    assert -32.0 in lats_in

    # Polygon far west of the 7th Arc (70E..72E)
    far_poly = [(-33.0, 70.0), (-33.0, 72.0), (-31.0, 72.0), (-31.0, 70.0)]
    d_far, lats_far = min_distance_polygon_to_polyline_km(far_poly, arc)
    assert d_far > 1200.0
    assert lats_far == []


def test_point_in_polygon():
    square = [(-35.0, 90.0), (-35.0, 95.0), (-30.0, 95.0), (-30.0, 90.0)]
    assert point_in_polygon(-32.5, 92.5, square) is True
    assert point_in_polygon(-29.0, 92.5, square) is False


def test_build_cloud_lookup_parses_mod35():
    sample = [
        {
            "umm": {
                "TemporalExtent": {
                    "RangeDateTime": {"BeginningDateTime": "2014-03-12T02:35:00.000Z"}
                },
                "AdditionalAttributes": [
                    {"Name": "CloudCoverPct250m", "Values": ["33.88"]},
                    {"Name": "ClearPct250m", "Values": ["66.12"]},
                ],
            }
        }
    ]
    lk = build_cloud_lookup(sample)
    assert lk["2014-03-12T02:35:00.000Z"]["cloud_cover_pct"] == pytest.approx(33.88)
    assert lk["2014-03-12T02:35:00.000Z"]["clear_pct"] == pytest.approx(66.12)


def test_results_json_exists_and_invariants_hold():
    assert RESULTS_JSON.exists(), "results.json must be generated"
    data = json.loads(RESULTS_JSON.read_text(encoding="utf-8"))

    # Positive control must prove STAC queries work
    stac = data["high_res_optical_stac_audit"]
    assert stac["positive_control_usgs_wa_land"]["matched"] > 0
    # Open-ocean Landsat/ASTER/SAR checks must be explicitly recorded
    for k in [
        "usgs_landsat_c2l1",
        "usgs_landsat_c2l2_sr",
        "pc_landsat_c2_l1",
        "pc_landsat_c2_l2",
        "pc_aster_l1t",
        "e84_landsat_c2_l2",
    ]:
        assert stac[k]["matched"] == 0

    assert data["public_sar_audit"]["asf_granule_count"] == 0

    # MODIS/VIIRS corridor counts must be populated and internally consistent
    ms = data["medium_res_summary"]
    assert ms["MOD02QKM"]["cmr_hits_bbox"] == 75
    assert ms["MYD02QKM"]["cmr_hits_bbox"] == 74
    assert ms["VNP02IMG"]["cmr_hits_bbox"] == 157
    assert ms["MOD02QKM"]["corridor_day"] > 0
    assert ms["MYD02QKM"]["corridor_day"] > 0

    # All low-cloud entries must strictly satisfy < 40% and <= 150 km corridor
    for rec in data["low_cloud_lt40_modis_250m_7th_arc"]:
        assert rec["cloud_cover_pct"] < 40.0
        assert rec["min_dist_to_7th_arc_km"] <= CORRIDOR_HALF_WIDTH_KM
        assert rec["day_night"] == "Day"
        assert rec["download_url"].startswith("https://")

    # Priority windows must have real granules on Mar 8, Mar 16, Mar 23
    pw = data["priority_windows"]
    assert len(pw["march_8_first_daylight_passes"]) > 0
    assert len(pw["march_16_31p8S_32p2S_day_hits"]) > 0
    assert len(pw["march_23_34p5S_35p6S_day_hits"]) > 0


def test_csv_catalog_integrity():
    assert CATALOG_CSV.exists(), "catalog_modis_viirs_7th_arc.csv must exist"
    with CATALOG_CSV.open("r", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) > 200
    for row in rows:
        assert float(row["min_dist_to_7th_arc_km"]) <= CORRIDOR_HALF_WIDTH_KM
        assert row["download_url"].startswith("https://")
