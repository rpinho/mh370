"""MH370 Wave 4 Worker 6: 60-Second NCI iy57 (pending NCI `iy57` data request) & GA M167 Verification Tool.

Usage (the instant NCI responds to pending NCI `iy57` data request with `data_holidays`,
`coverage`, or `tracklines` GeoJSON/Shapefile/GeoPackage files):

    python src/verify_nci_iy57_package.py \\
        --targets unified_3harness_targets.geojson \\
        --nci-holidays /path/to/iy57_data_holidays.geojson \\
        [--nci-coverage /path/to/iy57_coverage_or_tracklines.geojson] \\
        [--swath-width-m 1000] [--nci-crs EPSG:32746] \\
        --out nci_iy57_verification_report.json

Supports pure-JSON GeoJSON out of the box (and optional fiona/geopandas for
Shapefile/GPKG when available). Evaluates EVERY Antigravity, Claude, and Codex
target (all 45 features including FE0194 (tM165), FE0196 (M167) and U2b control) in <60 s.

Corrected 2026-12-15 after three reviews (see REPORT.md section 4 and its amendments):
- Input: GeoJSON FeatureCollection, Feature or bare geometry, or Shapefile/GPKG
  with a CRS. Several --nci-coverage / --nci-holidays files are unioned. A GPKG
  with more than one layer needs --coverage-layer / --holidays-layer. A file
  with no features, or with zero total area, stops the run unless --allow-empty.
- CRS: every feature goes source CRS -> lon/lat (split to ~1 km) -> clipped to
  the Indian Ocean work region (60-130 E, 10-60 S) -> UTM 46S. Features wholly
  outside the region are dropped with a warning; nothing left stops the run.
  --nci-crs fills in a missing CRS (--holidays-crs for the holiday files) and
  must agree with a declared one.
- Geometry: coverage lines are buffered by half the swath width each side; there
  is no default swath. Holiday files are never buffered: closed rings become
  polygons, open lines are refused. Points and zero-length lines are refused.
- Location: data more than 500 km from every target, or coverage within 25 km
  of no target, stop the run. Targets with no coverage within 25 km read
  NO_DATA_NEARBY, and a loud warning is printed when that is more than half.
- Verdict rule: see VERDICT RULE below and REPORT.md section 4.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union

import shapely
from pyproj import CRS, Transformer
from shapely.errors import GEOSException
from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, box, shape
from shapely.ops import transform as shp_transform
from shapely.ops import unary_union
from shapely.validation import make_valid

# Working CRS for all areas and distances (metres).
WORK_CRS = "EPSG:32746"
# RFC 7946: a GeoJSON file without a "crs" member is WGS84 lon/lat.
GEOJSON_DEFAULT_CRS = "EPSG:4326"
LONLAT = "EPSG:4326"

# VERDICT RULE, frozen 2026-12-15 before any NCI/GA/ATSB data arrived
# (amendment 2 the same day; REPORT.md section 4). Checked in this order:
#   0. coverage given, no coverage within NO_DATA_NEARBY_M of the target and no holiday in it -> NO_DATA_NEARBY
#   1. coverage given and raw coverage (before removing holidays) < UNCOVERED_MAX_FRAC         -> UNCOVERED_IN_NCI_IY57
#   2. holiday >= HOLIDAY_MIN_FRAC of the target                                                -> CONFIRMED_NCI_HOLIDAY
#   3. effective coverage (coverage minus holidays) >= COVERED_MIN_FRAC:
#        holiday >= HOLIDAY_MIN_AREA_M2                                                         -> COVERED_WITH_HOLIDAY
#        otherwise                                                                              -> COVERED_IN_NCI_IY57_DISPLAY_OMISSION
#   4. anything else (holiday area is reported)                                                 -> PENDING_OR_PARTIAL
COVERED_MIN_FRAC = 0.90
HOLIDAY_MIN_FRAC = 0.10
HOLIDAY_MIN_AREA_M2 = 100_000.0   # 0.1 km2
UNCOVERED_MAX_FRAC = 0.01
NO_DATA_NEARBY_M = 25_000.0
FRAC_EPS = 1e-5                   # boundaries count as reached within 0.001 percentage points
AREA_EPS_M2 = 1e-3

VERDICTS = (
    "NO_DATA_NEARBY",
    "UNCOVERED_IN_NCI_IY57",
    "CONFIRMED_NCI_HOLIDAY",
    "COVERED_WITH_HOLIDAY",
    "COVERED_IN_NCI_IY57_DISPLAY_OMISSION",
    "PENDING_OR_PARTIAL",
)

# Input sanity.
REGION_LONLAT = (60.0, -60.0, 130.0, -10.0)  # minlon, minlat, maxlon, maxlat
MAX_DATA_TARGET_GAP_M = 500_000.0
DENSIFY_DEG = 0.01                 # ~1 km
DENSIFY_M = 1_000.0

LINE_TYPES = {"LineString", "MultiLineString", "LinearRing"}
POLY_TYPES = {"Polygon", "MultiPolygon"}
POINT_TYPES = {"Point", "MultiPoint"}

PathArg = Union[None, Path, str, Sequence[Union[Path, str]]]


class InputError(ValueError):
    """A clear, user-facing problem with an input file."""


def _crs(name: str) -> CRS:
    return CRS.from_user_input(name)


def _transformer(src_crs: str, dst_crs: str = WORK_CRS):
    return Transformer.from_crs(_crs(src_crs), _crs(dst_crs), always_xy=True).transform


TO_UTM46S = _transformer(LONLAT)
LONLAT_TO_WORK = TO_UTM46S
REGION = box(*REGION_LONLAT)


def _to_utm(geom):
    return make_valid(shp_transform(TO_UTM46S, geom))


def _paths(arg: PathArg) -> List[Path]:
    if arg is None:
        return []
    if isinstance(arg, (str, Path)):
        return [Path(arg)]
    return [Path(a) for a in arg]


def _geojson_declared_crs(data: Dict[str, Any]) -> Optional[str]:
    crs = data.get("crs")
    if not crs:
        return None
    props = crs.get("properties", {}) if isinstance(crs, dict) else {}
    name = props.get("name") if isinstance(props, dict) else None
    if not name:
        raise InputError(f"Unsupported GeoJSON crs member: {crs!r}")
    return str(name)


def _geojson_items(data: Dict[str, Any], path: Path) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """(geometry dict, properties) from a FeatureCollection, a Feature or a bare geometry."""
    kind = data.get("type")
    if kind == "FeatureCollection":
        feats = data.get("features")
        if not isinstance(feats, list):
            raise InputError(f"{path}: FeatureCollection without a features list")
        return [(ft["geometry"], dict(ft.get("properties") or {})) for ft in feats if ft.get("geometry")]
    if kind == "Feature":
        return [(data["geometry"], dict(data.get("properties") or {}))] if data.get("geometry") else []
    if kind in LINE_TYPES | POLY_TYPES | POINT_TYPES | {"GeometryCollection"}:
        return [(data, {})]
    raise InputError(f"{path}: not GeoJSON (type {kind!r})")


def _crs_equal(a: str, b: str) -> bool:
    return _crs(a).equals(_crs(b), ignore_axis_order=True)


def _shape(g: Dict[str, Any], path: Path, i: int):
    try:
        geom = shapely.force_2d(shape(g))
    except Exception as exc:  # malformed coordinates, XYZM, etc.
        raise InputError(f"{path}: feature {i}: unreadable geometry ({type(exc).__name__}: {exc})") from exc
    coords = shapely.get_coordinates(geom)
    if coords.size and not all(math.isfinite(v) for v in coords.ravel()):
        raise InputError(f"{path}: feature {i}: non-finite coordinates")
    return geom


def load_vector_features(
    path: Path,
    crs_override: Optional[str] = None,
    allow_empty: bool = False,
    layer: Optional[str] = None,
) -> Tuple[List[Tuple[Any, Dict[str, Any]]], str]:
    """Load (2D geometry, properties) pairs and the CRS of the file.

    GeoJSON: FeatureCollection, Feature or bare geometry; CRS from the legacy
    "crs" member, else WGS84 (RFC 7946). Shapefile/GPKG (needs fiona): the
    layer CRS (.prj); a multi-layer source needs `layer`. crs_override must
    agree with a declared CRS; it only fills in a CRS the file does not declare.
    """
    path = Path(path)
    suffix = path.suffix.lower()
    raw: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []
    if suffix in (".geojson", ".json"):
        if layer is not None:
            raise InputError(f"{path}: GeoJSON has no layers; drop the layer option.")
        try:
            with open(path) as f:
                data = json.load(f)
        except json.JSONDecodeError as exc:
            raise InputError(f"{path}: not valid JSON ({exc})") from exc
        if not isinstance(data, dict):
            raise InputError(f"{path}: not GeoJSON")
        declared = _geojson_declared_crs(data)
        raw = _geojson_items(data, path)
    else:
        try:
            import fiona  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                f"Reading {suffix} requires fiona (or convert to GeoJSON via ogr2ogr)."
            ) from exc
        layers = fiona.listlayers(path)
        if layer is None and len(layers) > 1:
            raise InputError(
                f"{path} has {len(layers)} layers {layers}; choose one with --coverage-layer / --holidays-layer."
            )
        if layer is not None and layer not in layers:
            raise InputError(f"{path}: no layer {layer!r} (layers: {layers})")
        with fiona.open(path, layer=layer) as src:
            declared = src.crs_wkt or None
            for feat in src:
                if feat.get("geometry"):
                    g = feat["geometry"]
                    g = g.__geo_interface__ if hasattr(g, "__geo_interface__") else g
                    raw.append((dict(g), dict(feat.get("properties") or {})))
        if declared is None and crs_override is None:
            raise InputError(f"{path} declares no CRS (.prj missing); pass --nci-crs / --holidays-crs.")
    if declared and crs_override and not _crs_equal(declared, crs_override):
        raise InputError(
            f"{path} declares CRS {_crs(declared).name!r} but the override is {_crs(crs_override).name!r}; "
            "fix the file or drop the override."
        )
    crs_name = declared or crs_override or GEOJSON_DEFAULT_CRS
    try:
        _crs(crs_name)
    except Exception as exc:
        raise InputError(f"{path}: unknown CRS {crs_name!r} ({exc})") from exc
    feats = [(_shape(g, path, i), p) for i, (g, p) in enumerate(raw)]
    if not feats and not allow_empty:
        raise InputError(f"{path}: no features. Pass --allow-empty if an empty file is expected.")
    _check_geographic_bounds([g for g, _ in feats], crs_name, path)
    return feats, crs_name


def _check_geographic_bounds(geoms: List[Any], crs_name: str, path: Path) -> None:
    if not geoms or not _crs(crs_name).is_geographic:
        return
    minx, miny, maxx, maxy = GeometryCollection(geoms).bounds
    if not all(math.isfinite(v) for v in (minx, miny, maxx, maxy)):
        raise InputError(f"{path}: non-finite coordinates")
    if minx < -180.0 or maxx > 360.0 or miny < -90.0 or maxy > 90.0:
        raise InputError(
            f"{path}: coordinates span x {minx:.1f}..{maxx:.1f}, y {miny:.1f}..{maxy:.1f}, "
            f"which cannot be geographic {crs_name}. Declare the file's CRS (GeoJSON 'crs' "
            "member or --nci-crs / --holidays-crs)."
        )


def load_vector_geometries(path: Path, crs_override: Optional[str] = None) -> List[Any]:
    """Backward-compatible helper: repaired geometries only, in the file's own CRS."""
    return [make_valid(g) for g, _ in load_vector_features(path, crs_override)[0]]


def _parts(geom) -> List[Any]:
    if geom.is_empty:
        return []
    if hasattr(geom, "geoms") and geom.geom_type in ("GeometryCollection", "MultiPolygon", "MultiLineString", "MultiPoint"):
        out = []
        for g in geom.geoms:
            out.extend(_parts(g))
        return out
    return [geom]


def _polygonal(geom):
    """Only the area parts of a geometry (make_valid can leave stray lines and points)."""
    if geom is None:
        return None
    polys = [g for g in _parts(geom) if g.geom_type == "Polygon" and not g.is_empty and g.area > 0]
    return MultiPolygon(polys) if polys else None


def _lines(geom):
    ls = [g for g in _parts(geom) if g.geom_type in ("LineString", "LinearRing") and g.length > 0]
    return shapely.MultiLineString(ls) if ls else None


def _densify_step(crs_name: str) -> float:
    c = _crs(crs_name)
    if c.is_geographic:
        return DENSIFY_DEG
    factor = c.axis_info[0].unit_conversion_factor if c.axis_info else 1.0
    return DENSIFY_M / (factor or 1.0)


def _swath(props: Dict[str, Any], default: Optional[float], path: Path) -> float:
    width = props.get("swath_width_m")
    if width is None:            # missing or null property -> CLI value
        width = default
    try:
        w = float(width) if width is not None else None
    except (TypeError, ValueError):
        w = None
    if w is None or not math.isfinite(w) or w <= 0:
        raise InputError(
            f"{path}: trackline features need a finite, positive swath width "
            f"(per-feature 'swath_width_m' property or --swath-width-m); got {width!r}."
        )
    return w


def _to_lonlat(geom, crs_name: str):
    """Densify in the source CRS and reproject to lon/lat."""
    g = shapely.segmentize(geom, _densify_step(crs_name))
    if _crs_equal(crs_name, LONLAT):
        return g
    return shp_transform(_transformer(crs_name, LONLAT), g)


def _clip_to_region(geom_ll):
    """Clip a lon/lat geometry to the work region; returns (clipped or None, was_clipped)."""
    if not geom_ll.intersects(REGION):
        return None, True
    if REGION.contains(geom_ll):
        return geom_ll, False
    g = geom_ll.intersection(REGION)
    return (None if g.is_empty else g), True


def _lonlat_to_work(geom_ll):
    return shp_transform(LONLAT_TO_WORK, shapely.segmentize(geom_ll, DENSIFY_DEG))


def to_work_footprints(
    path: PathArg,
    swath_width_m: Optional[float] = None,
    crs_override: Optional[str] = None,
    allow_empty: bool = False,
    kind: str = "coverage",
    layer: Optional[str] = None,
    warnings: Optional[List[str]] = None,
) -> Tuple[Any, Optional[str]]:
    """Footprints in WORK_CRS from one or more files, unioned (overlaps count once).

    Each source part is handled by its own type before any repair:
    - coverage lines are buffered by half the swath width each side (flat caps);
    - holiday lines are never buffered: closed rings become polygons, open lines are refused;
    - polygons are repaired and only their area parts kept; never buffered;
    - points and zero-length lines are refused.
    Everything passes through lon/lat and is clipped to the work region first.
    """
    warnings = warnings if warnings is not None else []
    paths = _paths(path)
    out = []
    crs_names = []
    for p in paths:
        feats, crs_name = load_vector_features(p, crs_override, allow_empty, layer)
        crs_names.append(crs_name)
        dropped = clipped = 0
        try:
            for i, (geom, props) in enumerate(feats):
                for part in _parts(geom):
                    t = part.geom_type
                    if t in POINT_TYPES:
                        raise InputError(f"{p}: feature {i}: point geometries have no footprint; supply polygons or tracklines.")
                    if t in LINE_TYPES:
                        if part.length == 0:
                            raise InputError(f"{p}: feature {i}: zero-length line.")
                        if kind == "holidays":
                            if not part.is_closed or len(part.coords) < 4:
                                raise InputError(
                                    f"{p}: feature {i}: open line in a holiday file. Holidays must be polygons "
                                    "or closed outlines; they are never buffered."
                                )
                            part = Polygon(part.coords)
                            t = "Polygon"
                    if t in LINE_TYPES:
                        width = _swath(props, swath_width_m, p)
                        ll, was = _clip_to_region(_to_lonlat(part, crs_name))
                        dropped += ll is None
                        clipped += was and ll is not None
                        ll = _lines(ll) if ll is not None else None
                        if ll is not None:
                            out.append(_lonlat_to_work(ll).buffer(width / 2.0, cap_style="flat"))
                    elif t == "Polygon":
                        poly = _polygonal(make_valid(part))
                        if poly is None:
                            continue
                        ll = _polygonal(make_valid(_to_lonlat(poly, crs_name)))
                        if ll is None:
                            continue
                        ll, was = _clip_to_region(ll)
                        dropped += ll is None
                        clipped += was and ll is not None
                        poly = _polygonal(make_valid(_lonlat_to_work(_polygonal(ll)))) if _polygonal(ll) is not None else None
                        if poly is not None:
                            out.append(poly)
                    else:
                        raise InputError(f"{p}: feature {i}: unsupported geometry type {t}")
        except GEOSException as exc:
            raise InputError(f"{p}: geometry error ({exc})") from exc
        if dropped or clipped:
            warnings.append(
                f"{p}: {dropped} feature part(s) outside the work region {REGION_LONLAT} dropped, "
                f"{clipped} clipped to it."
            )
    union = _polygonal(unary_union(out)) if out else None
    if paths and (union is None or union.area <= AREA_EPS_M2) and not allow_empty:
        names = ", ".join(str(p) for p in paths)
        raise InputError(
            f"{names}: no area left in the work region (empty, zero-area or wholly outside "
            f"{REGION_LONLAT}). Check --nci-crs / --holidays-crs, or pass --allow-empty if that is expected."
        )
    return union, (crs_names[0] if len(set(crs_names)) == 1 else ", ".join(crs_names)) if crs_names else None


def _check_near_targets(fp, targets_union, paths: Sequence[Path]) -> None:
    if fp is None or not paths:
        return
    gap = fp.envelope.distance(targets_union.envelope)
    if not math.isfinite(gap) or gap > MAX_DATA_TARGET_GAP_M:
        raise InputError(
            f"{', '.join(map(str, paths))}: data lie {gap / 1000.0:.0f} km from every target (limit "
            f"{MAX_DATA_TARGET_GAP_M / 1000.0:.0f} km). Wrong CRS or swapped lat/lon?"
        )


def classify(
    eff_cov_frac: Optional[float],
    hol_frac: float,
    hol_area_m2: float = 0.0,
    cov_frac: Optional[float] = None,
    cov_dist_m: Optional[float] = None,
) -> str:
    """Apply the frozen VERDICT RULE (see the constants above).

    eff_cov_frac and cov_frac are None when no coverage file was given; cov_frac
    defaults to eff_cov_frac; cov_dist_m is the distance to the nearest coverage.
    """
    if cov_frac is None:
        cov_frac = eff_cov_frac
    if eff_cov_frac is not None:
        if cov_dist_m is not None and cov_dist_m > NO_DATA_NEARBY_M and hol_area_m2 <= AREA_EPS_M2:
            return "NO_DATA_NEARBY"
        if cov_frac < UNCOVERED_MAX_FRAC - FRAC_EPS:
            return "UNCOVERED_IN_NCI_IY57"
    if hol_frac >= HOLIDAY_MIN_FRAC - FRAC_EPS:
        return "CONFIRMED_NCI_HOLIDAY"
    if eff_cov_frac is not None and eff_cov_frac >= COVERED_MIN_FRAC - FRAC_EPS:
        if hol_area_m2 >= HOLIDAY_MIN_AREA_M2 - AREA_EPS_M2:
            return "COVERED_WITH_HOLIDAY"
        return "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"
    return "PENDING_OR_PARTIAL"


def load_targets(targets_geojson: Path) -> Tuple[List[Tuple[Any, Dict[str, Any]]], str]:
    """Targets as (polygon in WORK_CRS, properties). Points, lines and out-of-region targets are refused."""
    feats, crs_name = load_vector_features(targets_geojson)
    out = []
    try:
        for geom, props in feats:
            if any(p.geom_type != "Polygon" for p in _parts(geom)):
                raise InputError(
                    f"{targets_geojson}: target {props.get('id')!r} is a {geom.geom_type}; targets must be polygons."
                )
            ll = _polygonal(make_valid(_to_lonlat(_polygonal(make_valid(geom)), crs_name)))
            if ll is None:
                raise InputError(f"{targets_geojson}: target {props.get('id')!r} has no area.")
            if not REGION.contains(ll):
                raise InputError(
                    f"{targets_geojson}: target {props.get('id')!r} lies outside the work region {REGION_LONLAT}."
                )
            poly = _polygonal(make_valid(_lonlat_to_work(ll)))
            if poly is None or poly.area <= 0:
                raise InputError(f"{targets_geojson}: target {props.get('id')!r} has no area.")
            out.append((poly, props))
    except GEOSException as exc:
        raise InputError(f"{targets_geojson}: geometry error ({exc})") from exc
    return out, crs_name


def verify_against_nci(
    targets_geojson: Path,
    holidays_path: PathArg = None,
    coverage_path: PathArg = None,
    swath_width_m: Optional[float] = None,
    nci_crs: Optional[str] = None,
    allow_empty: bool = False,
    holidays_crs: Optional[str] = None,
    coverage_layer: Optional[str] = None,
    holidays_layer: Optional[str] = None,
) -> Dict[str, Any]:
    warnings: List[str] = []
    targets, tgt_crs = load_targets(targets_geojson)
    targets_union = unary_union([g for g, _ in targets])

    hol_paths, cov_paths = _paths(holidays_path), _paths(coverage_path)
    hol_union, hol_crs = (None, None)
    if hol_paths:
        hol_union, hol_crs = to_work_footprints(
            hol_paths, None, holidays_crs or nci_crs, allow_empty, "holidays", holidays_layer, warnings)
        _check_near_targets(hol_union, targets_union, hol_paths)

    cov_union, cov_crs = (None, None)
    cov_given = bool(cov_paths)
    if cov_given:
        cov_union, cov_crs = to_work_footprints(
            cov_paths, swath_width_m, nci_crs, allow_empty, "coverage", coverage_layer, warnings)
        _check_near_targets(cov_union, targets_union, cov_paths)
        if cov_union is not None and all(g.distance(cov_union) > NO_DATA_NEARBY_M for g, _ in targets):
            raise InputError(
                f"{', '.join(map(str, cov_paths))}: no coverage within {NO_DATA_NEARBY_M / 1000:.0f} km of any "
                "target. Wrong CRS or UTM zone?"
            )
    effective_cov = None
    if cov_union is not None:
        effective_cov = cov_union.difference(hol_union) if hol_union is not None else cov_union

    rows: List[Dict[str, Any]] = []
    counts = {v: 0 for v in VERDICTS}

    for geom_utm, props in targets:
        area_m2 = float(geom_utm.area)

        hol_area = 0.0
        hol_min_dist_km = None
        if hol_union is not None:
            hol_area = float(geom_utm.intersection(hol_union).area)
            hol_min_dist_km = round(float(geom_utm.distance(hol_union)) / 1000.0, 3)
        hol_frac = min(hol_area / area_m2, 1.0)

        cov_frac: Optional[float] = 0.0 if cov_given else None
        eff_frac: Optional[float] = 0.0 if cov_given else None
        cov_dist_m: Optional[float] = None
        if cov_union is not None:
            cov_frac = min(float(geom_utm.intersection(cov_union).area) / area_m2, 1.0)
            eff_frac = min(float(geom_utm.intersection(effective_cov).area) / area_m2, 1.0)
            cov_dist_m = float(geom_utm.distance(cov_union))
        elif cov_given:
            cov_dist_m = math.inf

        status = classify(eff_frac, hol_frac, hol_area, cov_frac, cov_dist_m)
        counts[status] += 1
        notes = []
        if status == "NO_DATA_NEARBY":
            notes.append(f"no coverage data within {NO_DATA_NEARBY_M / 1000:.0f} km")
        if hol_area > AREA_EPS_M2 and status == "PENDING_OR_PARTIAL":
            notes.append(f"holiday {hol_area / 1e6:.4f} km2 ({hol_frac * 100:.2f}% of target)")

        rows.append({
            "id": props["id"],
            "unified_cluster_id": props.get("unified_cluster_id"),
            "harness": props["harness"],
            "lat": props["lat"],
            "lon": props["lon"],
            "target_area_km2": round(area_m2 / 1e6, 4),
            "nci_holiday_overlap_pct": round(hol_frac * 100.0, 2),
            "nci_holiday_overlap_frac": round(hol_frac, 6),
            "nci_holiday_overlap_km2": round(hol_area / 1e6, 4),
            "nci_holiday_min_dist_km": hol_min_dist_km,
            "nci_coverage_overlap_pct": None if cov_frac is None else round(cov_frac * 100.0, 2),
            "nci_effective_coverage_pct": None if eff_frac is None else round(eff_frac * 100.0, 2),
            "nci_coverage_min_dist_km": None if cov_dist_m is None or not math.isfinite(cov_dist_m) else round(cov_dist_m / 1000.0, 3),
            "nci_verdict": status,
            "notes": "; ".join(notes) or None,
        })

    if cov_given and counts["NO_DATA_NEARBY"] * 2 > len(targets):
        warnings.append(
            f"WARNING: {counts['NO_DATA_NEARBY']} of {len(targets)} targets have no coverage data within "
            f"{NO_DATA_NEARBY_M / 1000:.0f} km. Partial package, or wrong CRS/UTM zone?"
        )
    for w in warnings:
        print(w, file=sys.stderr)
    confirmed_holidays = counts["CONFIRMED_NCI_HOLIDAY"]
    covered_in_nci = counts["COVERED_IN_NCI_IY57_DISPLAY_OMISSION"]

    return {
        "metadata": {
            "nci_ticket": "pending NCI `iy57` data request",
            "social_embargo": "HARD MH370 SOCIAL EMBARGO — STRICTLY LOCAL & PRIVATE RESEARCH ONLY",
            "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "targets_checked": len(rows),
            "confirmed_nci_holidays": confirmed_holidays,
            "covered_in_nci_display_omissions": covered_in_nci,
            "verdict_counts": counts,
            "thresholds_frozen_2026_12_15": {
                "amendment": 2,
                "order": "no_data_nearby, uncovered (raw coverage), holiday fraction, covered / covered_with_holiday, partial",
                "no_data_nearby_m": NO_DATA_NEARBY_M,
                "uncovered_max_raw_coverage_frac": UNCOVERED_MAX_FRAC,
                "holiday_min_frac": HOLIDAY_MIN_FRAC,
                "covered_min_effective_coverage_frac": COVERED_MIN_FRAC,
                "covered_with_holiday_min_area_m2": HOLIDAY_MIN_AREA_M2,
            },
            "work_region_lonlat": REGION_LONLAT,
            "work_crs": WORK_CRS,
            "input_crs": {"targets": tgt_crs, "holidays": hol_crs, "coverage": cov_crs},
            "input_files": {"holidays": [str(p) for p in hol_paths], "coverage": [str(p) for p in cov_paths]},
            "warnings": warnings,
            "swath_width_m": swath_width_m,
            "allow_empty": allow_empty,
        },
        "target_verdicts": rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="60-second NCI iy57 verification against unified 3-harness targets.")
    parser.add_argument("--targets", type=Path, required=True, help="Path to unified_3harness_targets.geojson")
    parser.add_argument("--nci-holidays", type=Path, action="append", default=None,
                        help="NCI iy57 data_holidays vector file (repeat for several; they are unioned)")
    parser.add_argument("--nci-coverage", type=Path, action="append", default=None,
                        help="NCI iy57 coverage or trackline vector file (repeat for several; they are unioned)")
    parser.add_argument("--coverage-layer", default=None, help="Layer name in a multi-layer coverage source (GPKG)")
    parser.add_argument("--holidays-layer", default=None, help="Layer name in a multi-layer holidays source (GPKG)")
    parser.add_argument(
        "--swath-width-m", type=float, default=None,
        help="Full swath width (m) for trackline features without a 'swath_width_m' property",
    )
    parser.add_argument(
        "--nci-crs", default=None,
        help="CRS for NCI files that declare none (e.g. EPSG:32746); must agree with a declared CRS",
    )
    parser.add_argument(
        "--holidays-crs", default=None,
        help="CRS for holiday files that declare none, if different from --nci-crs",
    )
    parser.add_argument(
        "--allow-empty", action="store_true",
        help="Accept NCI files with zero features or zero area (targets then read NO_DATA_NEARBY)",
    )
    parser.add_argument("--out", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args(argv)

    try:
        report = verify_against_nci(
            args.targets, args.nci_holidays, args.nci_coverage,
            swath_width_m=args.swath_width_m, nci_crs=args.nci_crs, allow_empty=args.allow_empty,
            holidays_crs=args.holidays_crs, coverage_layer=args.coverage_layer, holidays_layer=args.holidays_layer,
        )
    except InputError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    with open(args.out, "w") as f:
        json.dump(report, f, indent=2)
    print(
        f"Verified {report['metadata']['targets_checked']} targets: "
        f"{report['metadata']['confirmed_nci_holidays']} confirmed NCI holidays, "
        f"{report['metadata']['covered_in_nci_display_omissions']} covered display omissions. "
        f"All verdicts: {report['metadata']['verdict_counts']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
