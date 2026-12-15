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

Corrected 2026-12-15 after two audits (see REPORT.md section 4):
- Input: GeoJSON FeatureCollection, Feature or bare geometry, or Shapefile/GPKG
  with a CRS. A file with zero features stops the run unless --allow-empty.
- CRS: reprojected from the declared CRS. --nci-crs only fills in a missing
  one and must agree with a declared one. Coordinates that cannot be lon/lat,
  or data more than 500 km from every target, stop the run. Segments are split
  to about 1 km (0.01 deg or 1,000 m) before reprojection.
- Geometry: parts that are lines in the source are buffered by half the swath
  width each side (flat caps); there is no default swath. Polygons are repaired
  and never buffered. Points are refused, as targets and as data.
- Verdict, frozen before any data arrived, checked in this order:
  holiday inside the target >= 0.1 km2 or >= 10% of it -> confirmed holiday;
  effective coverage (coverage minus holidays) >= 90% -> covered;
  effective coverage < 1% -> uncovered; anything else -> partial.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import shapely
from pyproj import CRS, Transformer
from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, shape
from shapely.ops import transform as shp_transform
from shapely.ops import unary_union
from shapely.validation import make_valid

# Working CRS for all areas and distances (metres).
WORK_CRS = "EPSG:32746"
# RFC 7946: a GeoJSON file without a "crs" member is WGS84 lon/lat.
GEOJSON_DEFAULT_CRS = "EPSG:4326"

# Frozen decision rule, set 2026-12-15 before any NCI/GA/ATSB data arrived.
# Do not tune these on the delivered data. Checked in this order:
#   1. holiday inside the target >= HOLIDAY_MIN_AREA_M2, or >= HOLIDAY_MIN_FRAC of it -> CONFIRMED_NCI_HOLIDAY
#   2. effective coverage (coverage minus holidays) >= COVERED_MIN_FRAC          -> COVERED_IN_NCI_IY57_DISPLAY_OMISSION
#   3. effective coverage < UNCOVERED_MAX_FRAC                                    -> UNCOVERED_IN_NCI_IY57
#   4. anything else                                                              -> PENDING_OR_PARTIAL
COVERED_MIN_FRAC = 0.90
HOLIDAY_MIN_FRAC = 0.10
HOLIDAY_MIN_AREA_M2 = 100_000.0   # 0.1 km2: targets span 0.05-6,421 km2, so a fraction alone misses
UNCOVERED_MAX_FRAC = 0.01
FRAC_EPS = 1e-6                   # boundary values count as reached despite float noise
AREA_EPS_M2 = 1e-3

# Input sanity.
MAX_DATA_TARGET_GAP_M = 500_000.0  # data whose bounding box is > 500 km from every target is refused
DENSIFY_DEG = 0.01                 # ~1 km: segments are split before reprojection
DENSIFY_M = 1_000.0

LINE_TYPES = {"LineString", "MultiLineString", "LinearRing"}
POLY_TYPES = {"Polygon", "MultiPolygon"}
POINT_TYPES = {"Point", "MultiPoint"}


def _crs(name: str) -> CRS:
    return CRS.from_user_input(name)


def _transformer(src_crs: str):
    return Transformer.from_crs(_crs(src_crs), _crs(WORK_CRS), always_xy=True).transform


TO_UTM46S = _transformer(GEOJSON_DEFAULT_CRS)


def _to_utm(geom):
    return make_valid(shp_transform(TO_UTM46S, geom))


def _geojson_declared_crs(data: Dict[str, Any]) -> Optional[str]:
    crs = data.get("crs")
    if not crs:
        return None
    props = crs.get("properties", {}) if isinstance(crs, dict) else {}
    name = props.get("name") if isinstance(props, dict) else None
    if not name:
        raise ValueError(f"Unsupported GeoJSON crs member: {crs!r}")
    return str(name)


def _geojson_items(data: Dict[str, Any], path: Path) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    """(geometry dict, properties) from a FeatureCollection, a Feature or a bare geometry."""
    kind = data.get("type")
    if kind == "FeatureCollection":
        feats = data.get("features")
        if not isinstance(feats, list):
            raise ValueError(f"{path}: FeatureCollection without a features list")
        return [(ft["geometry"], dict(ft.get("properties") or {})) for ft in feats if ft.get("geometry")]
    if kind == "Feature":
        return [(data["geometry"], dict(data.get("properties") or {}))] if data.get("geometry") else []
    if kind in LINE_TYPES | POLY_TYPES | POINT_TYPES | {"GeometryCollection"}:
        return [(data, {})]
    raise ValueError(f"{path}: not GeoJSON (type {kind!r})")


def _crs_equal(a: str, b: str) -> bool:
    return _crs(a).equals(_crs(b), ignore_axis_order=True)


def load_vector_features(
    path: Path, crs_override: Optional[str] = None, allow_empty: bool = False
) -> Tuple[List[Tuple[Any, Dict[str, Any]]], str]:
    """Load (raw geometry, properties) pairs and the CRS of the file.

    GeoJSON: FeatureCollection, Feature or bare geometry; CRS from the legacy
    "crs" member, else WGS84 (RFC 7946). Shapefile/GPKG (needs fiona): the
    layer CRS (.prj). crs_override must agree with a declared CRS; it only
    fills in a CRS the file does not declare. Geometries are returned
    unrepaired so the caller can see what the source type was.
    """
    suffix = path.suffix.lower()
    raw: List[Tuple[Dict[str, Any], Dict[str, Any]]] = []
    if suffix in (".geojson", ".json"):
        with open(path) as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError(f"{path}: not GeoJSON")
        declared = _geojson_declared_crs(data)
        raw = _geojson_items(data, path)
    else:
        try:
            import fiona  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                f"Reading {suffix} requires fiona (or convert to GeoJSON via ogr2ogr)."
            ) from exc
        with fiona.open(path) as src:
            declared = src.crs_wkt or None
            for feat in src:
                if feat.get("geometry"):
                    raw.append((feat["geometry"], dict(feat.get("properties") or {})))
        if declared is None and crs_override is None:
            raise ValueError(f"{path} declares no CRS (.prj missing); pass --nci-crs.")
    if declared and crs_override and not _crs_equal(declared, crs_override):
        raise ValueError(
            f"{path} declares CRS {_crs(declared).name!r} but --nci-crs is {_crs(crs_override).name!r}; "
            "fix the file or drop the override."
        )
    crs_name = declared or crs_override or GEOJSON_DEFAULT_CRS
    feats = [(shape(g), p) for g, p in raw]
    if not feats and not allow_empty:
        raise ValueError(f"{path}: no features. Pass --allow-empty if an empty file is expected.")
    _check_geographic_bounds([g for g, _ in feats], crs_name, path)
    return feats, crs_name


def _check_geographic_bounds(geoms: List[Any], crs_name: str, path: Path) -> None:
    if not geoms or not _crs(crs_name).is_geographic:
        return
    minx, miny, maxx, maxy = GeometryCollection(geoms).bounds
    if not all(math.isfinite(v) for v in (minx, miny, maxx, maxy)):
        raise ValueError(f"{path}: non-finite coordinates")
    if minx < -180.0 or maxx > 360.0 or miny < -90.0 or maxy > 90.0:
        raise ValueError(
            f"{path}: coordinates span x {minx:.1f}..{maxx:.1f}, y {miny:.1f}..{maxy:.1f}, "
            f"which cannot be geographic {crs_name}. Declare the file's CRS (GeoJSON 'crs' "
            "member or --nci-crs)."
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
    polys = [g for g in _parts(geom) if g.geom_type == "Polygon" and not g.is_empty]
    return MultiPolygon(polys) if polys else None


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
        raise ValueError(
            f"{path}: trackline features need a finite, positive swath width "
            f"(per-feature 'swath_width_m' property or --swath-width-m); got {width!r}."
        )
    return w


def _to_work(geom, crs_name: str):
    """Densify in the source CRS, then reproject to WORK_CRS."""
    return shp_transform(_transformer(crs_name), shapely.segmentize(geom, _densify_step(crs_name)))


def to_work_footprints(
    path: Path,
    swath_width_m: Optional[float] = None,
    crs_override: Optional[str] = None,
    allow_empty: bool = False,
) -> Tuple[Any, str]:
    """Reproject a vector file to WORK_CRS and turn tracklines into swath footprints.

    Each source part is handled by its own type before any repair:
    - lines are buffered by half the swath width on each side (flat caps), using
      a per-feature "swath_width_m" property when set, else swath_width_m;
    - polygons are repaired and only their area parts kept; never buffered;
    - points are refused (a point has no footprint).
    Overlapping features are unioned, so overlaps count once.
    """
    feats, crs_name = load_vector_features(path, crs_override, allow_empty)
    out = []
    for geom, props in feats:
        for part in _parts(geom):
            t = part.geom_type
            if t in POINT_TYPES:
                raise ValueError(f"{path}: point geometries have no footprint; supply polygons or tracklines.")
            if t in LINE_TYPES:
                width = _swath(props, swath_width_m, path)
                line = _to_work(part, crs_name)
                out.append(line.buffer(width / 2.0, cap_style="flat"))
            elif t == "Polygon":
                poly = _polygonal(make_valid(part))
                if poly is None:
                    continue
                poly = _polygonal(make_valid(_to_work(poly, crs_name)))
                if poly is not None:
                    out.append(poly)
            else:
                raise ValueError(f"{path}: unsupported geometry type {t}")
    union = _polygonal(unary_union(out)) if out else None
    return union, crs_name


def _check_near_targets(fp, targets_union, path: Optional[Path]) -> None:
    if fp is None or path is None:
        return
    gap = fp.envelope.distance(targets_union.envelope)
    if not math.isfinite(gap) or gap > MAX_DATA_TARGET_GAP_M:
        raise ValueError(
            f"{path}: data lie {gap / 1000.0:.0f} km from every target (limit "
            f"{MAX_DATA_TARGET_GAP_M / 1000.0:.0f} km). Wrong CRS or swapped lat/lon?"
        )


def classify(eff_cov_frac: Optional[float], hol_frac: float, hol_area_m2: float = 0.0) -> str:
    """Apply the frozen rule (see the constants above)."""
    if hol_area_m2 >= HOLIDAY_MIN_AREA_M2 - AREA_EPS_M2 or hol_frac >= HOLIDAY_MIN_FRAC - FRAC_EPS:
        return "CONFIRMED_NCI_HOLIDAY"
    if eff_cov_frac is not None and eff_cov_frac >= COVERED_MIN_FRAC - FRAC_EPS:
        return "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"
    if eff_cov_frac is not None and eff_cov_frac < UNCOVERED_MAX_FRAC - FRAC_EPS:
        return "UNCOVERED_IN_NCI_IY57"
    return "PENDING_OR_PARTIAL"


def load_targets(targets_geojson: Path) -> Tuple[List[Tuple[Any, Dict[str, Any]]], str]:
    """Targets as (polygon in WORK_CRS, properties). Points and lines are refused."""
    feats, crs_name = load_vector_features(targets_geojson)
    out = []
    for geom, props in feats:
        if any(p.geom_type not in ("Polygon",) for p in _parts(geom)):
            raise ValueError(
                f"{targets_geojson}: target {props.get('id')!r} is a {geom.geom_type}; targets must be polygons."
            )
        poly = _polygonal(make_valid(_to_work(_polygonal(make_valid(geom)), crs_name)))
        if poly is None or poly.area <= 0:
            raise ValueError(f"{targets_geojson}: target {props.get('id')!r} has no area.")
        out.append((poly, props))
    return out, crs_name


def verify_against_nci(
    targets_geojson: Path,
    holidays_path: Optional[Path] = None,
    coverage_path: Optional[Path] = None,
    swath_width_m: Optional[float] = None,
    nci_crs: Optional[str] = None,
    allow_empty: bool = False,
) -> Dict[str, Any]:
    targets, tgt_crs = load_targets(targets_geojson)
    targets_union = unary_union([g for g, _ in targets])

    hol_union, hol_crs = (None, None)
    if holidays_path is not None:
        hol_union, hol_crs = to_work_footprints(holidays_path, swath_width_m, nci_crs, allow_empty)
        _check_near_targets(hol_union, targets_union, holidays_path)

    cov_union, cov_crs = (None, None)
    cov_given = coverage_path is not None
    if cov_given:
        cov_union, cov_crs = to_work_footprints(coverage_path, swath_width_m, nci_crs, allow_empty)
        _check_near_targets(cov_union, targets_union, coverage_path)
    effective_cov = None
    if cov_union is not None:
        effective_cov = cov_union.difference(hol_union) if hol_union is not None else cov_union

    rows: List[Dict[str, Any]] = []
    confirmed_holidays = 0
    covered_in_nci = 0

    for geom_utm, props in targets:
        area_m2 = float(geom_utm.area)

        hol_area = 0.0
        hol_min_dist_km = None
        if hol_union is not None:
            hol_area = float(geom_utm.intersection(hol_union).area)
            hol_min_dist_km = round(float(geom_utm.distance(hol_union)) / 1000.0, 3)
        hol_frac = min(hol_area / area_m2, 1.0)

        cov_frac = 0.0
        eff_frac: Optional[float] = 0.0 if cov_given else None
        cov_min_dist_km = None
        if cov_union is not None:
            cov_frac = min(float(geom_utm.intersection(cov_union).area) / area_m2, 1.0)
            eff_frac = min(float(geom_utm.intersection(effective_cov).area) / area_m2, 1.0)
            cov_min_dist_km = round(float(geom_utm.distance(cov_union)) / 1000.0, 3)

        status = classify(eff_frac, hol_frac, hol_area)
        if status == "CONFIRMED_NCI_HOLIDAY":
            confirmed_holidays += 1
        elif status == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION":
            covered_in_nci += 1

        rows.append({
            "id": props["id"],
            "unified_cluster_id": props.get("unified_cluster_id"),
            "harness": props["harness"],
            "lat": props["lat"],
            "lon": props["lon"],
            "target_area_km2": round(area_m2 / 1e6, 4),
            "nci_holiday_overlap_pct": round(hol_frac * 100.0, 2),
            "nci_holiday_overlap_km2": round(hol_area / 1e6, 4),
            "nci_holiday_min_dist_km": hol_min_dist_km,
            "nci_coverage_overlap_pct": round(cov_frac * 100.0, 2),
            "nci_effective_coverage_pct": None if eff_frac is None else round(eff_frac * 100.0, 2),
            "nci_coverage_min_dist_km": cov_min_dist_km,
            "nci_verdict": status,
        })

    return {
        "metadata": {
            "nci_ticket": "pending NCI `iy57` data request",
            "social_embargo": "HARD MH370 SOCIAL EMBARGO — STRICTLY LOCAL & PRIVATE RESEARCH ONLY",
            "verified_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "targets_checked": len(rows),
            "confirmed_nci_holidays": confirmed_holidays,
            "covered_in_nci_display_omissions": covered_in_nci,
            "thresholds_frozen_2026_12_15": {
                "order": "holiday, covered, uncovered, partial",
                "holiday_min_area_m2": HOLIDAY_MIN_AREA_M2,
                "holiday_min_frac": HOLIDAY_MIN_FRAC,
                "covered_min_effective_coverage_frac": COVERED_MIN_FRAC,
                "uncovered_max_effective_coverage_frac": UNCOVERED_MAX_FRAC,
            },
            "work_crs": WORK_CRS,
            "input_crs": {"targets": tgt_crs, "holidays": hol_crs, "coverage": cov_crs},
            "swath_width_m": swath_width_m,
            "allow_empty": allow_empty,
        },
        "target_verdicts": rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="60-second NCI iy57 verification against unified 3-harness targets.")
    parser.add_argument("--targets", type=Path, required=True, help="Path to unified_3harness_targets.geojson")
    parser.add_argument("--nci-holidays", type=Path, default=None, help="Path to NCI iy57 data_holidays vector file")
    parser.add_argument("--nci-coverage", type=Path, default=None, help="Path to NCI iy57 coverage vector file")
    parser.add_argument(
        "--swath-width-m", type=float, default=None,
        help="Full swath width (m) for trackline features without a 'swath_width_m' property",
    )
    parser.add_argument(
        "--nci-crs", default=None,
        help="CRS for NCI files that declare none (e.g. EPSG:32746); must agree with a declared CRS",
    )
    parser.add_argument(
        "--allow-empty", action="store_true",
        help="Accept NCI files with zero features (an empty coverage file then means nothing is covered)",
    )
    parser.add_argument("--out", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args(argv)

    report = verify_against_nci(
        args.targets, args.nci_holidays, args.nci_coverage,
        swath_width_m=args.swath_width_m, nci_crs=args.nci_crs, allow_empty=args.allow_empty,
    )
    with open(args.out, "w") as f:
        json.dump(report, f, indent=2)
    print(
        f"Verified {report['metadata']['targets_checked']} targets: "
        f"{report['metadata']['confirmed_nci_holidays']} confirmed NCI holidays, "
        f"{report['metadata']['covered_in_nci_display_omissions']} covered display omissions."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
