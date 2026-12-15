"""Cases from the third review of the Study 28 verifier (2026-12-15, Fable r2/r3).

Each finding is a permanent test. Synthetic target: a 10 x 10 km square (100 km2)
at UTM 46S 500000 E, 6100000 N (about 93.0 E, 35.2 S) unless a test says otherwise.
"""
from __future__ import annotations

import importlib.util
import json
from collections import Counter
from pathlib import Path

import pytest
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, box, mapping
from shapely.ops import transform as T

STUDY = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_nci_r3", STUDY / "src" / "verify_nci_iy57_package.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)

TG = STUDY / "unified_3harness_targets.geojson"
LL = Transformer.from_crs(32746, 4326, always_xy=True).transform
X, Y = 500000.0, 6100000.0
TGT = box(X, Y, X + 10000, Y + 10000)
FULL = box(85, -41, 98, -30)  # lon/lat, covers every real target


def sq(x, y, s):
    return box(x, y, x + s, y + s)


class Files:
    def __init__(self, d: Path):
        self.d, self.n = d, 0

    def fc(self, geoms, crs=None, props=None):
        self.n += 1
        p = self.d / f"f{self.n}.geojson"
        data = {"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": dict(props or {}),
             "geometry": g if isinstance(g, dict) else mapping(g)} for g in geoms]}
        if crs:
            data["crs"] = {"type": "name", "properties": {"name": crs}}
        p.write_text(json.dumps(data))
        return p

    def target(self, geom_utm=TGT):
        return self.fc([T(LL, geom_utm)], props={"id": "T", "harness": "x", "lat": 0, "lon": 0})


@pytest.fixture()
def f(tmp_path):
    return Files(tmp_path)


def one(rep):
    (r,) = rep["target_verdicts"]
    return r


# 1. far-side data (UTM wraps far from its meridian) ---------------------------------

@pytest.mark.parametrize("geom", [box(-90, -5, -85, 0), box(-88, -1, -86, 1)])
def test_far_side_coverage_is_refused(f, geom):
    with pytest.raises(V.InputError, match="work region"):
        V.verify_against_nci(TG, coverage_path=f.fc([geom]))


def test_far_side_trackline_is_refused(f):
    with pytest.raises(V.InputError, match="work region"):
        V.verify_against_nci(TG, coverage_path=f.fc([LineString([(-89, -0.5), (-85, -0.5)])]), swath_width_m=1000)


def test_far_side_holiday_is_refused(f):
    with pytest.raises(V.InputError, match="work region"):
        V.verify_against_nci(TG, holidays_path=f.fc([box(-90, -5, -85, 0)]))


@pytest.mark.parametrize("extra", [
    Polygon([(179, -40), (-179, -40), (-179, -39), (179, -39)]),
    box(-100, 30, -99, 31),
    box(-180, -90, 180, -85),
])
def test_far_features_beside_local_data_are_dropped_with_warning(f, extra):
    rep = V.verify_against_nci(f.target(), coverage_path=f.fc([T(LL, TGT), extra]))
    assert one(rep)["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"
    assert any("work region" in w for w in rep["metadata"]["warnings"])


def test_world_bbox_does_not_crash(f):
    rep = V.verify_against_nci(f.target(), coverage_path=f.fc([box(-180, -90, 180, 90)]))
    assert one(rep)["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


# 2. several files, several layers, partial packages ---------------------------------

def test_multi_layer_gpkg_needs_a_layer(f, tmp_path):
    fiona = pytest.importorskip("fiona")
    g = tmp_path / "pkg.gpkg"
    schema = {"geometry": "Polygon", "properties": {}}
    with fiona.open(g, "w", driver="GPKG", layer="tracklines_meta", crs="EPSG:4326", schema=schema) as d:
        d.write({"geometry": mapping(box(90, -33, 90.01, -32.99)), "properties": {}})
    with fiona.open(g, "w", driver="GPKG", layer="coverage", crs="EPSG:4326", schema=schema) as d:
        d.write({"geometry": mapping(FULL), "properties": {}})
    with pytest.raises(V.InputError, match="2 layers"):
        V.verify_against_nci(TG, coverage_path=g)
    rep = V.verify_against_nci(TG, coverage_path=g, coverage_layer="coverage")
    assert rep["metadata"]["verdict_counts"]["COVERED_IN_NCI_IY57_DISPLAY_OMISSION"] == 45
    with pytest.raises(V.InputError, match="no layer"):
        V.verify_against_nci(TG, coverage_path=g, coverage_layer="nope")


def test_several_coverage_files_are_unioned(f):
    west, east = f.fc([box(85, -41, 91, -30)]), f.fc([box(91, -41, 98, -30)])
    rep = V.verify_against_nci(TG, coverage_path=[west, east])
    assert Counter(r["nci_verdict"] for r in rep["target_verdicts"]) == {"COVERED_IN_NCI_IY57_DISPLAY_OMISSION": 45}


def test_cli_repeated_coverage_flag_unions(f, tmp_path):
    out = tmp_path / "o.json"
    assert V.main(["--targets", str(TG), "--nci-coverage", str(f.fc([box(85, -41, 91, -30)])),
                   "--nci-coverage", str(f.fc([box(91, -41, 98, -30)])), "--out", str(out)]) == 0
    rep = json.loads(out.read_text())
    assert rep["metadata"]["verdict_counts"]["COVERED_IN_NCI_IY57_DISPLAY_OMISSION"] == 45
    assert len(rep["metadata"]["input_files"]["coverage"]) == 2


def test_single_tile_package_marks_far_targets_no_data_nearby(f):
    rep = V.verify_against_nci(TG, coverage_path=f.fc([box(93, -35, 94, -34)]))
    c = Counter(r["nci_verdict"] for r in rep["target_verdicts"])
    assert c["NO_DATA_NEARBY"] > 22
    assert "UNCOVERED_IN_NCI_IY57" not in c or c["UNCOVERED_IN_NCI_IY57"] < c["NO_DATA_NEARBY"]
    assert any(w.startswith("WARNING") and "no coverage data within 25 km" in w for w in rep["metadata"]["warnings"])
    far = [r for r in rep["target_verdicts"] if r["nci_verdict"] == "NO_DATA_NEARBY"]
    assert all(r["nci_coverage_min_dist_km"] > 25 and "no coverage data" in r["notes"] for r in far)


# 3. holiday outlines are never buffered ---------------------------------------------

def test_closed_holiday_outline_becomes_a_polygon(f):
    ring = LineString(list(sq(X + 2000, Y + 2000, 300).exterior.coords))  # 0.09 km2
    r = one(V.verify_against_nci(f.target(), f.fc([T(LL, ring)]), f.fc([T(LL, sq(X - 1000, Y - 1000, 12000))]),
                                 swath_width_m=4000))
    assert r["nci_holiday_overlap_km2"] == pytest.approx(0.09, abs=0.001)
    assert r["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_open_holiday_line_is_refused(f):
    line = T(LL, LineString([(X, Y + 5000), (X + 10000, Y + 5000)]))
    with pytest.raises(V.InputError, match="open line in a holiday file"):
        V.verify_against_nci(f.target(), f.fc([line]), f.fc([T(LL, TGT)]), swath_width_m=4000)


# 4. wrong UTM zone across the whole target set --------------------------------------

def test_wrong_zone_warns_loudly(f):
    cov = f.fc([box(100000, 5700000, 900000, 6400000)])  # UTM 46S numbers read as 45S
    rep = V.verify_against_nci(TG, coverage_path=cov, nci_crs="EPSG:32745")
    assert any(w.startswith("WARNING") for w in rep["metadata"]["warnings"])


def test_coverage_near_no_target_is_refused(f):
    cov = f.fc([T(LL, sq(X + 50000, Y, 1000))])
    with pytest.raises(V.InputError, match="no coverage within 25 km of any target"):
        V.verify_against_nci(f.target(), coverage_path=cov)


def test_wrong_zone_override_on_small_set_is_refused(f):
    cov = f.fc([TGT])
    with pytest.raises(V.InputError, match="from every target"):
        V.verify_against_nci(f.target(), coverage_path=cov, nci_crs="EPSG:32745")


# 5. zero-area coverage is empty -----------------------------------------------------

def test_zero_area_coverage_is_refused(f):
    lo, la = LL(X, Y)
    deg = {"type": "Polygon", "coordinates": [[[lo, la], [lo + 0.1, la], [lo, la], [lo, la]]]}
    with pytest.raises(V.InputError, match="no area"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([deg]))
    assert one(V.verify_against_nci(f.target(), coverage_path=f.fc([deg]), allow_empty=True))["nci_verdict"] == "NO_DATA_NEARBY"


# 6. amended verdict rule ------------------------------------------------------------

def test_zero_coverage_is_uncovered_whatever_the_holiday(f):
    small = sq(X, Y, 224)  # 0.05 km2
    near = f.fc([T(LL, sq(X + 5000, Y, 1000))])  # coverage 5 km away, none over the target
    for hol in (box(X, Y, X + 23, Y + 224), sq(X - 200, Y - 200, 700)):
        r = one(V.verify_against_nci(f.target(small), f.fc([T(LL, hol)]), near))
        assert r["nci_holiday_overlap_km2"] > 0
        assert r["nci_verdict"] == "UNCOVERED_IN_NCI_IY57"


def test_holiday_inside_coverage_over_ten_percent_is_confirmed(f):
    r = one(V.verify_against_nci(f.target(), f.fc([T(LL, sq(X, Y, 5000))]), f.fc([T(LL, TGT.buffer(1000))])))
    assert r["nci_effective_coverage_pct"] == pytest.approx(75, abs=0.1)
    assert r["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_target_wholly_inside_holiday_within_coverage_is_confirmed(f):
    # Raw coverage gates UNCOVERED; effective coverage is 0 here but the target was surveyed.
    r = one(V.verify_against_nci(f.target(), f.fc([T(LL, TGT.buffer(100))]), f.fc([T(LL, TGT.buffer(1000))])))
    assert r["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_covered_with_holiday(f):
    big = sq(X, Y, 80000)  # 6,400 km2
    r = one(V.verify_against_nci(f.target(big), f.fc([T(LL, sq(X + 100, Y + 100, 332))]),
                                 f.fc([T(LL, sq(X - 1000, Y - 1000, 82000))])))
    assert r["nci_holiday_overlap_km2"] == pytest.approx(0.11, abs=0.005)
    assert r["nci_holiday_overlap_frac"] < 0.001
    assert r["nci_verdict"] == "COVERED_WITH_HOLIDAY"


def test_partial_coverage_reports_holiday_area(f):
    hol = T(LL, sq(X + 100, Y + 100, 1000))  # 1 km2, 1%
    cov = T(LL, box(X - 1000, Y - 1000, X + 6000, Y + 11000))  # ~60%
    r = one(V.verify_against_nci(f.target(), f.fc([hol]), f.fc([cov])))
    assert r["nci_verdict"] == "PENDING_OR_PARTIAL"
    assert r["nci_holiday_overlap_km2"] == pytest.approx(1.0, abs=0.01)
    assert "holiday 1.0" in r["notes"]


def test_one_percent_boundary_tolerates_reprojection_noise(f):
    spike = Polygon([(X, Y), (X + 1000, Y), (X + 1000, Y + 1000), (X + 1000, Y + 9000), (X + 1000, Y + 1000), (X, Y + 1000)])
    r = one(V.verify_against_nci(f.target(), coverage_path=f.fc([T(LL, spike)]), swath_width_m=5000))
    assert r["nci_verdict"] == "PENDING_OR_PARTIAL"


def test_rule_order_is_frozen():
    assert V.VERDICTS == ("NO_DATA_NEARBY", "UNCOVERED_IN_NCI_IY57", "CONFIRMED_NCI_HOLIDAY",
                          "COVERED_WITH_HOLIDAY", "COVERED_IN_NCI_IY57_DISPLAY_OMISSION", "PENDING_OR_PARTIAL")
    assert (V.NO_DATA_NEARBY_M, V.UNCOVERED_MAX_FRAC, V.HOLIDAY_MIN_FRAC, V.COVERED_MIN_FRAC, V.HOLIDAY_MIN_AREA_M2) == (
        25_000.0, 0.01, 0.10, 0.90, 100_000.0)


# 7. separate CRS for holidays -------------------------------------------------------

def test_holidays_crs(f):
    cov = f.fc([TGT.buffer(1000)])  # UTM numbers, no crs member
    hol = f.fc([T(LL, sq(X, Y, 1000))])  # lon/lat, no crs member
    with pytest.raises(V.InputError):
        V.verify_against_nci(f.target(), hol, cov, nci_crs="EPSG:32746")
    r = one(V.verify_against_nci(f.target(), hol, cov, nci_crs="EPSG:32746", holidays_crs="EPSG:4326"))
    assert r["nci_verdict"] == "COVERED_WITH_HOLIDAY"


# 8. clear errors instead of raw crashes ---------------------------------------------

def test_xyzm_is_a_clear_error(f):
    c4 = [[list(c) + [-4000.0, 5.0] for c in T(LL, TGT).exterior.coords]]
    with pytest.raises(V.InputError, match="unreadable geometry"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([{"type": "Polygon", "coordinates": c4}]))


def test_zero_length_line_is_a_clear_error(f):
    lo, la = LL(X, Y)
    with pytest.raises(V.InputError, match="zero-length line"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([{"type": "LineString", "coordinates": [[lo, la], [lo, la]]}]),
                             swath_width_m=1000)


def test_cli_reports_input_errors_without_traceback(f, tmp_path, capsys):
    rc = V.main(["--targets", str(TG), "--nci-coverage", str(f.fc([box(-90, -5, -85, 0)])), "--out", str(tmp_path / "o.json")])
    assert rc == 2
    assert "error:" in capsys.readouterr().err
