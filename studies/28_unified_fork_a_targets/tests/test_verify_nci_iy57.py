"""Regression tests for verify_nci_iy57_package.py (2026-12-15 audit fixes).

Each audit failure is kept as a permanent test:
1. a trackline straight through CODEX-B568 was classed UNCOVERED (lines have no area);
2. 100% coverage plus a 0.09% holiday sliver was classed CONFIRMED_NCI_HOLIDAY;
3. a projected-CRS input was read as lon/lat.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from pyproj import Transformer
from shapely.geometry import box, mapping, shape
from shapely.ops import transform as shp_transform

STUDY = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_nci", STUDY / "src" / "verify_nci_iy57_package.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)

TARGET_ID = "CODEX-B568"
UTM = "EPSG:32746"
TO_UTM = Transformer.from_crs("EPSG:4326", UTM, always_xy=True).transform
TO_LL = Transformer.from_crs(UTM, "EPSG:4326", always_xy=True).transform


@pytest.fixture()
def target(tmp_path: Path):
    """The real B568 polygon, alone, as a targets file; returns (path, polygon in UTM)."""
    fc = json.loads((STUDY / "unified_3harness_targets.geojson").read_text())
    feat = next(f for f in fc["features"] if f["properties"]["id"] == TARGET_ID)
    p = tmp_path / "targets.geojson"
    p.write_text(json.dumps({"type": "FeatureCollection", "features": [feat]}))
    return p, shp_transform(TO_UTM, shape(feat["geometry"]))


def _write(path: Path, geoms, crs: str | None = None, props=None):
    fc = {
        "type": "FeatureCollection",
        "features": [{"type": "Feature", "properties": dict(props or {}), "geometry": mapping(g)} for g in geoms],
    }
    if crs:
        fc["crs"] = {"type": "name", "properties": {"name": crs}}
    path.write_text(json.dumps(fc))
    return path


def _verdict(report):
    (row,) = report["target_verdicts"]
    assert row["id"] == TARGET_ID
    return row


def test_trackline_through_target_counts_as_coverage(target, tmp_path):
    tpath, tgt = target
    c = tgt.centroid
    from shapely.geometry import LineString

    line = shp_transform(TO_LL, LineString([(c.x - 5000, c.y), (c.x + 5000, c.y)]))
    cov = _write(tmp_path / "tracklines.geojson", [line])
    row = _verdict(V.verify_against_nci(tpath, coverage_path=cov, swath_width_m=1000.0))
    assert row["nci_effective_coverage_pct"] == 100.0
    assert row["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_trackline_swath_from_feature_property(target, tmp_path):
    tpath, tgt = target
    c = tgt.centroid
    from shapely.geometry import LineString

    line = shp_transform(TO_LL, LineString([(c.x, c.y - 5000), (c.x, c.y + 5000)]))
    cov = _write(tmp_path / "tracklines.geojson", [line], props={"swath_width_m": 800})
    row = _verdict(V.verify_against_nci(tpath, coverage_path=cov))
    assert row["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_trackline_without_swath_width_is_refused(target, tmp_path):
    tpath, tgt = target
    c = tgt.centroid
    from shapely.geometry import LineString

    line = shp_transform(TO_LL, LineString([(c.x - 5000, c.y), (c.x + 5000, c.y)]))
    cov = _write(tmp_path / "tracklines.geojson", [line])
    with pytest.raises(ValueError, match="swath width"):
        V.verify_against_nci(tpath, coverage_path=cov)


def test_holiday_sliver_does_not_outrank_full_coverage(target, tmp_path):
    tpath, tgt = target
    cov_poly = shp_transform(TO_LL, tgt.buffer(2000))
    # A square holiday inside the target covering ~0.09% of its area.
    side = (0.0009 * tgt.area) ** 0.5
    c = tgt.centroid
    hol_poly = shp_transform(TO_LL, box(c.x, c.y, c.x + side, c.y + side))
    cov = _write(tmp_path / "coverage.geojson", [cov_poly])
    hol = _write(tmp_path / "holidays.geojson", [hol_poly])
    row = _verdict(V.verify_against_nci(tpath, holidays_path=hol, coverage_path=cov))
    assert 0.05 <= row["nci_holiday_overlap_pct"] <= 0.15
    assert row["nci_coverage_overlap_pct"] == 100.0
    assert row["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_large_holiday_inside_coverage_is_confirmed(target, tmp_path):
    tpath, tgt = target
    cov_poly = shp_transform(TO_LL, tgt.buffer(2000))
    minx, miny, maxx, maxy = tgt.bounds
    hol_poly = shp_transform(TO_LL, box(minx - 10, miny - 10, (minx + maxx) / 2, maxy + 10))  # west half
    cov = _write(tmp_path / "coverage.geojson", [cov_poly])
    hol = _write(tmp_path / "holidays.geojson", [hol_poly])
    row = _verdict(V.verify_against_nci(tpath, holidays_path=hol, coverage_path=cov))
    assert 40.0 <= row["nci_holiday_overlap_pct"] <= 60.0
    assert row["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_no_coverage_anywhere_is_uncovered(target, tmp_path):
    tpath, tgt = target
    far = shp_transform(TO_LL, box(tgt.centroid.x + 20000, tgt.centroid.y, tgt.centroid.x + 25000, tgt.centroid.y + 5000))
    cov = _write(tmp_path / "coverage.geojson", [far])
    row = _verdict(V.verify_against_nci(tpath, coverage_path=cov))
    assert row["nci_verdict"] == "UNCOVERED_IN_NCI_IY57"


def test_projected_crs_input_is_reprojected(target, tmp_path):
    tpath, tgt = target
    cov_utm = tgt.buffer(2000)  # metres, EPSG:32746
    cov = _write(tmp_path / "coverage_utm.geojson", [cov_utm], crs="urn:ogc:def:crs:EPSG::32746")
    report = V.verify_against_nci(tpath, coverage_path=cov)
    row = _verdict(report)
    assert report["metadata"]["input_crs"]["coverage"] == "urn:ogc:def:crs:EPSG::32746"
    assert row["nci_coverage_overlap_pct"] == 100.0
    assert row["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_projected_crs_override_flag(target, tmp_path):
    tpath, tgt = target
    cov = _write(tmp_path / "coverage_utm_nocrs.geojson", [tgt.buffer(2000)])
    row = _verdict(V.verify_against_nci(tpath, coverage_path=cov, nci_crs="EPSG:32746"))
    assert row["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_undeclared_projected_coordinates_are_refused(target, tmp_path):
    tpath, tgt = target
    cov = _write(tmp_path / "coverage_utm_nocrs.geojson", [tgt.buffer(2000)])
    with pytest.raises(ValueError, match="cannot be geographic"):
        V.verify_against_nci(tpath, coverage_path=cov)


def test_thresholds_are_frozen():
    assert (V.COVERED_MIN_FRAC, V.HOLIDAY_MIN_FRAC, V.UNCOVERED_MAX_FRAC) == (0.90, 0.10, 0.01)
    assert V.HOLIDAY_MIN_AREA_M2 == 100_000.0
