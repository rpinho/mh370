"""Adversarial cases from the 2026-12-15 independent review of the Study 28 verifier.

Each finding is a permanent test. Synthetic target: a 4 x 4 km square (16 km2)
built in UTM 46S around 93E 38S unless a test says otherwise.
"""
from __future__ import annotations

import importlib.util
import json
from collections import Counter
from pathlib import Path

import pytest
from pyproj import Transformer
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box, mapping, shape
from shapely.ops import transform as T

STUDY = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_nci_adv", STUDY / "src" / "verify_nci_iy57_package.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)

U = Transformer.from_crs(4326, 32746, always_xy=True).transform
LL = Transformer.from_crs(32746, 4326, always_xy=True).transform
LON, LAT = 93.0, -38.0
X, Y = U(LON, LAT)
TGT = box(X - 2000, Y - 2000, X + 2000, Y + 2000)  # UTM metres
COV = T(LL, TGT.buffer(3000))                       # lon/lat, covers the target
TP = {"id": "T", "harness": "x", "lat": LAT, "lon": LON}


class Files:
    def __init__(self, d: Path):
        self.d = d
        self.n = 0

    def fc(self, geoms, crs=None, props=None, raw=None):
        self.n += 1
        p = self.d / f"f{self.n}.geojson"
        data = raw if raw is not None else {
            "type": "FeatureCollection",
            "features": [{"type": "Feature", "properties": dict(props or {}), "geometry": mapping(g)} for g in geoms],
        }
        if crs:
            data["crs"] = {"type": "name", "properties": {"name": crs}}
        p.write_text(json.dumps(data))
        return p

    def target(self, geom=None, crs=None, many=None):
        if many is not None:
            self.n += 1
            p = self.d / f"t{self.n}.geojson"
            p.write_text(json.dumps({"type": "FeatureCollection", "features": [
                {"type": "Feature", "properties": dict(TP, id=i), "geometry": mapping(g)} for i, g in many]}))
            return p
        return self.fc([geom if geom is not None else T(LL, TGT)], crs=crs, props=TP)


@pytest.fixture()
def f(tmp_path):
    return Files(tmp_path)


def strip(frac):
    """West strip of the target covering `frac` of it, in lon/lat."""
    return T(LL, box(X - 2000, Y - 2000, X - 2000 + 4000 * frac, Y + 2000))


def row(rep, i=0):
    return rep["target_verdicts"][i]


# 1. GeoJSON that is not a FeatureCollection; empty inputs ------------------------

def test_bare_feature_holiday_is_read(f):
    hol = f.fc(None, raw={"type": "Feature", "properties": {}, "geometry": mapping(strip(0.5))})
    r = row(V.verify_against_nci(f.target(), hol, f.fc([COV])))
    assert r["nci_holiday_overlap_pct"] == pytest.approx(50, abs=0.1)
    assert r["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_bare_geometry_holiday_is_read(f):
    hol = f.fc(None, raw=mapping(strip(0.5)))
    assert row(V.verify_against_nci(f.target(), hol, f.fc([COV])))["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_bare_feature_coverage_is_read(f):
    cov = f.fc(None, raw={"type": "Feature", "properties": {}, "geometry": mapping(COV)})
    assert row(V.verify_against_nci(f.target(), coverage_path=cov))["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_empty_coverage_raises(f):
    with pytest.raises(ValueError, match="no features"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([]))


def test_empty_holidays_raise(f):
    with pytest.raises(ValueError, match="no features"):
        V.verify_against_nci(f.target(), f.fc([]), f.fc([COV]))


def test_empty_allowed_explicitly(f):
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([]), allow_empty=True))
    assert r["nci_verdict"] == "NO_DATA_NEARBY"
    r = row(V.verify_against_nci(f.target(), f.fc([]), f.fc([COV]), allow_empty=True))
    assert r["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_not_geojson_raises(f):
    with pytest.raises(ValueError, match="not GeoJSON"):
        V.verify_against_nci(f.target(), coverage_path=f.fc(None, raw={"type": "Topology"}))


# 2. make_valid leftovers must not be buffered --------------------------------------

def _spiked_half():
    hc = list(strip(0.5).exterior.coords)
    return Polygon(hc[:2] + [(hc[1][0] + 0.3, hc[1][1]), hc[1]] + hc[2:])


def test_spiked_polygon_not_inflated_by_swath(f):
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([_spiked_half()]), swath_width_m=3000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(50, abs=0.1)
    assert r["nci_verdict"] == "PENDING_OR_PARTIAL"


def test_spiked_polygon_needs_no_swath(f):
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([_spiked_half()])))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(50, abs=0.1)


def test_abutting_tiles_not_inflated(f):
    mp = MultiPolygon([T(LL, box(X - 2000, Y - 2000, X - 1000, Y + 2000)),
                       T(LL, box(X - 1000, Y - 2000, X - 400, Y + 2000))])  # true 40%
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([mp]), swath_width_m=4000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(40, abs=0.1)


# 3. absolute holiday floor ----------------------------------------------------------

def test_one_km2_holiday_in_every_real_target_is_flagged(f):
    fc = json.loads((STUDY / "unified_3harness_targets.geojson").read_text())
    hs = []
    for ft in fc["features"]:
        c = T(U, shape(ft["geometry"])).representative_point()
        hs.append(T(LL, box(c.x - 500, c.y - 500, c.x + 500, c.y + 500)))
    rep = V.verify_against_nci(STUDY / "unified_3harness_targets.geojson", f.fc(hs), f.fc([box(85, -40, 98, -31)]))
    # Amendment 2: >= 10% of the target is CONFIRMED; under 10% but >= 0.1 km2 at full
    # coverage is COVERED_WITH_HOLIDAY (the 15 targets over 10 km2). None reads plain COVERED.
    assert Counter(r["nci_verdict"] for r in rep["target_verdicts"]) == {
        "CONFIRMED_NCI_HOLIDAY": 30, "COVERED_WITH_HOLIDAY": 15}


def test_holiday_below_floor_and_fraction_stays_covered(f):
    side = (0.09e6) ** 0.5  # 0.09 km2 in a 16 km2 target (0.56%)
    hol = T(LL, box(X, Y, X + side, Y + side))
    r = row(V.verify_against_nci(f.target(), f.fc([hol]), f.fc([COV])))
    assert r["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_holiday_exactly_at_floor_is_covered_with_holiday(f):
    tU = f.target(TGT, crs="EPSG:32746")
    hol = f.fc([box(X, Y, X + 1000, Y + 100)], crs="EPSG:32746")  # 0.1 km2 exactly
    r = row(V.verify_against_nci(tU, hol, f.fc([TGT.buffer(10)], crs="EPSG:32746")))
    assert r["nci_verdict"] == "COVERED_WITH_HOLIDAY"


# 4. CRS and location sanity ---------------------------------------------------------

def test_override_disagreeing_with_declared_crs_raises(f):
    cov = f.fc([TGT.buffer(3000)], crs="EPSG:32746")
    with pytest.raises(ValueError, match="declares CRS"):
        V.verify_against_nci(f.target(), coverage_path=cov, nci_crs="EPSG:32747")


def test_override_matching_declared_crs_is_fine(f):
    cov = f.fc([TGT.buffer(3000)], crs="urn:ogc:def:crs:EPSG::32746")
    r = row(V.verify_against_nci(f.target(), coverage_path=cov, nci_crs="EPSG:32746"))
    assert r["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


@pytest.mark.parametrize("crs", [None, "urn:ogc:def:crs:EPSG::4326"])
def test_swapped_lat_lon_at_lon_88_raises(f, crs):
    x, y = U(88.0, LAT)
    t = box(x - 2000, y - 2000, x + 2000, y + 2000)
    swapped = T(lambda a, b, z=None: (b, a), T(LL, t.buffer(3000)))
    with pytest.raises(ValueError, match="from every target|work region"):
        V.verify_against_nci(f.target(T(LL, t)), coverage_path=f.fc([swapped], crs=crs))


def test_data_far_from_targets_raises(f):
    far = box(60, -20, 61, -19)
    with pytest.raises(ValueError, match="from every target"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([far]))


def test_undeclared_projected_targets_raise(f):
    with pytest.raises(ValueError, match="cannot be geographic"):
        V.verify_against_nci(f.target(TGT), coverage_path=f.fc([COV]))


@pytest.mark.parametrize("crs,geom", [
    ("EPSG:3857", T(Transformer.from_crs(32746, 3857, always_xy=True).transform, TGT.buffer(3000))),
    ("urn:ogc:def:crs:EPSG::32747", T(Transformer.from_crs(32746, 32747, always_xy=True).transform, TGT.buffer(3000))),
    ("urn:ogc:def:crs:OGC:1.3:CRS84", COV),
])
def test_declared_crs_variants(f, crs, geom):
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([geom], crs=crs)))
    assert r["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_3d_coordinates(f):
    cov3 = T(lambda a, b, z=None: (a, b, -4000.0 + 0 * a), COV)
    assert row(V.verify_against_nci(f.target(), coverage_path=f.fc([cov3])))["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


# 5. densify before reprojection -----------------------------------------------------

def test_sparse_two_vertex_line_hits_small_target(f):
    small = f.target(T(LL, box(X - 110, Y - 110, X + 110, Y + 110)))
    line = LineString([(LON - 1.0, LAT), (LON + 1.0, LAT)])  # ~176 km along the parallel
    r = row(V.verify_against_nci(small, coverage_path=f.fc([line]), swath_width_m=200))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(200 / 220 * 100, abs=1.0)


def test_sparse_six_degree_line_through_target(f):
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([LineString([(90, LAT), (96, LAT)])]), swath_width_m=2000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(50, abs=0.5)


def test_sparse_polygon_edge_follows_parallel(f):
    big = Polygon([(90, -37.99), (96, -37.99), (96, -39), (90, -39)])
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([big])))
    assert 70 < r["nci_coverage_overlap_pct"] < 85  # edge cuts the target; it does not miss it


# 6. boundaries, points, null swath --------------------------------------------------

def _utm(f):
    return f.target(TGT, crs="EPSG:32746")


def _ufc(f, g):
    return f.fc([g], crs="EPSG:32746")


def test_exactly_ten_percent_holiday_is_confirmed(f):
    # 1.6 km2 is over the floor too; use a 0.9 km2 target so only the fraction applies
    t = box(X - 500, Y - 900, X + 500, Y)  # 0.9 km2
    tp = f.target(t, crs="EPSG:32746")
    hol = _ufc(f, box(X - 500, Y - 900, X - 400, Y))  # 0.09 km2 = 10%, under the floor
    r = row(V.verify_against_nci(tp, hol, _ufc(f, t.buffer(10))))
    assert r["nci_holiday_overlap_pct"] == pytest.approx(10)
    assert r["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"


def test_just_under_ten_percent_small_holiday_is_covered(f):
    t = box(X - 500, Y - 900, X + 500, Y)
    tp = f.target(t, crs="EPSG:32746")
    hol = _ufc(f, box(X - 500, Y - 900, X - 401, Y))  # 9.9%
    assert row(V.verify_against_nci(tp, hol, _ufc(f, t.buffer(10))))["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_exactly_ninety_percent_coverage_is_covered(f):
    cov = _ufc(f, box(X - 2000, Y - 2000, X - 2000 + 3600, Y + 2000))
    assert row(V.verify_against_nci(_utm(f), coverage_path=cov))["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_exactly_one_percent_coverage_is_not_uncovered(f):
    cov = _ufc(f, box(X - 2000, Y - 2000, X - 2000 + 40, Y + 2000))
    r = row(V.verify_against_nci(_utm(f), coverage_path=cov))
    assert r["nci_effective_coverage_pct"] == pytest.approx(1.0)
    assert r["nci_verdict"] == "PENDING_OR_PARTIAL"


def test_point_target_raises(f):
    with pytest.raises(ValueError, match="targets must be polygons"):
        V.verify_against_nci(f.target(Point(LON, LAT)), coverage_path=f.fc([COV]))


def test_point_coverage_raises(f):
    with pytest.raises(ValueError, match="no footprint"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([Point(LON, LAT)]))


def test_null_swath_property_falls_back_to_cli(f):
    line = T(LL, LineString([(X - 10000, Y), (X + 10000, Y)]))
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([line], props={"swath_width_m": None}), swath_width_m=1000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(25, abs=0.1)


@pytest.mark.parametrize("w", [0, float("nan"), float("inf"), "wide"])
def test_bad_swath_widths_raise(f, w):
    line = T(LL, LineString([(X - 10000, Y), (X + 10000, Y)]))
    with pytest.raises(ValueError, match="swath width"):
        V.verify_against_nci(f.target(), coverage_path=f.fc([line], props={"swath_width_m": w}))


# Untested cases the review listed ---------------------------------------------------

def test_overlaps_count_once(f):
    line = T(LL, LineString([(X - 10000, Y), (X + 10000, Y)]))
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([line, line]), swath_width_m=1000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(25, abs=0.1)
    r = row(V.verify_against_nci(f.target(), f.fc([strip(0.06), strip(0.06)]), f.fc([COV])))
    assert r["nci_holiday_overlap_pct"] == pytest.approx(6, abs=0.1)


def test_holidays_only_runs(f):
    r = row(V.verify_against_nci(f.target(), f.fc([strip(0.5)])))
    assert r["nci_effective_coverage_pct"] is None
    assert r["nci_verdict"] == "CONFIRMED_NCI_HOLIDAY"
    tiny = T(LL, box(X, Y, X + 100, Y + 100))  # 0.01 km2, 0.06%
    assert row(V.verify_against_nci(f.target(), f.fc([tiny])))["nci_verdict"] == "PENDING_OR_PARTIAL"


def test_multipolygon_coverage(f):
    mp = MultiPolygon([T(LL, box(X - 2500, Y - 2500, X, Y + 2500)), T(LL, box(X, Y - 2500, X + 2500, Y + 2500))])
    assert row(V.verify_against_nci(f.target(), coverage_path=f.fc([mp])))["nci_coverage_overlap_pct"] == pytest.approx(100, abs=0.01)


def test_invalid_bowtie_coverage_is_repaired_not_crashed(f):
    bow = Polygon([(LON - 0.1, LAT - 0.1), (LON + 0.1, LAT + 0.1), (LON + 0.1, LAT - 0.1), (LON - 0.1, LAT + 0.1)])
    r = row(V.verify_against_nci(f.target(), coverage_path=f.fc([bow])))
    assert 0 < r["nci_coverage_overlap_pct"] < 100


def test_targets_at_several_latitudes(f):
    many, lines = [], []
    for i, lat in enumerate((-33.0, -38.0, -40.0)):
        x, y = U(LON, lat)
        many.append((f"T{i}", T(LL, box(x - 2000, y - 2000, x + 2000, y + 2000))))
        lines.append(T(LL, LineString([(x - 10000, y), (x + 10000, y)])))
    rep = V.verify_against_nci(f.target(many=many), coverage_path=f.fc(lines), swath_width_m=2000)
    for r in rep["target_verdicts"]:
        assert r["nci_coverage_overlap_pct"] == pytest.approx(50, abs=0.1)


# Shapefile + .prj -------------------------------------------------------------------

def _shp(tmp_path, name, geom, epsg):
    fiona = pytest.importorskip("fiona")
    from fiona.crs import CRS as FC
    p = tmp_path / name
    with fiona.open(p, "w", driver="ESRI Shapefile", schema={"geometry": geom.geom_type, "properties": {"a": "int"}},
                    crs=FC.from_epsg(epsg)) as out:
        out.write({"geometry": mapping(geom), "properties": {"a": 1}})
    return p


@pytest.mark.parametrize("epsg,geom", [
    (32746, TGT.buffer(3000)),
    (3857, T(Transformer.from_crs(32746, 3857, always_xy=True).transform, TGT.buffer(3000))),
    (4326, COV),
])
def test_shapefile_with_prj(f, tmp_path, epsg, geom):
    p = _shp(tmp_path, f"c{epsg}.shp", geom, epsg)
    assert row(V.verify_against_nci(f.target(), coverage_path=p))["nci_verdict"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_shapefile_without_prj_raises(f, tmp_path):
    p = _shp(tmp_path, "noprj.shp", TGT.buffer(3000), 32746)
    p.with_suffix(".prj").unlink()
    with pytest.raises(ValueError, match="declares no CRS"):
        V.verify_against_nci(f.target(), coverage_path=p)


def test_shapefile_trackline(f, tmp_path):
    line = T(Transformer.from_crs(32746, 3857, always_xy=True).transform, LineString([(X - 10000, Y), (X + 10000, Y)]))
    p = _shp(tmp_path, "line.shp", line, 3857)
    r = row(V.verify_against_nci(f.target(), coverage_path=p, swath_width_m=2000))
    assert r["nci_coverage_overlap_pct"] == pytest.approx(50, abs=0.1)
