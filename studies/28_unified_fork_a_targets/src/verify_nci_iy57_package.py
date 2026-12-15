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
target (all 45 features including M167 FE0194/FE0196 and U2b control) in <60 s.

Corrected 2026-12-15 after an audit:
- Inputs are reprojected from the CRS they declare (GeoJSON "crs" member, the
  layer CRS for Shapefile/GPKG, or --nci-crs). Geographic is no longer assumed
  for projected files; coordinates that cannot be lon/lat raise an error.
- Trackline features are buffered by the swath width before any area overlap
  (they used to have zero area, so a line through a target read as uncovered).
  There is no default swath: give --swath-width-m or a per-feature
  "swath_width_m" property, or the run stops.
- Verdicts rank by fractions of target area with thresholds frozen before the
  data arrived: effective coverage (coverage minus holidays) >= 90% is covered,
  otherwise a holiday >= 10% is confirmed, effective coverage < 1% is
  uncovered, anything else is partial. A holiday sliver no longer outranks
  full coverage.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pyproj import CRS, Transformer
from shapely.geometry import shape
from shapely.ops import transform as shp_transform
from shapely.ops import unary_union
from shapely.validation import make_valid

# Working CRS for all areas and distances (metres).
WORK_CRS = "EPSG:32746"
# RFC 7946: a GeoJSON file without a "crs" member is WGS84 lon/lat.
GEOJSON_DEFAULT_CRS = "EPSG:4326"

# Frozen decision thresholds (fractions of target area), set 2026-12-15 before
# any NCI/GA/ATSB data arrived. Do not tune them on the delivered data.
COVERED_MIN_FRAC = 0.90    # effective coverage (coverage minus holidays) >= 90% -> covered
HOLIDAY_MIN_FRAC = 0.10    # holiday area >= 10% of the target -> confirmed holiday
UNCOVERED_MAX_FRAC = 0.01  # effective coverage < 1% -> uncovered

LINE_TYPES = {"LineString", "MultiLineString", "LinearRing"}
POINT_TYPES = {"Point", "MultiPoint"}


def _transformer(src_crs: str):
    return Transformer.from_crs(CRS.from_user_input(src_crs), CRS.from_user_input(WORK_CRS), always_xy=True).transform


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


def _check_geographic_bounds(geoms: List[Any], crs_name: str, path: Path) -> None:
    if not geoms or not CRS.from_user_input(crs_name).is_geographic:
        return
    minx, miny, maxx, maxy = unary_union(geoms).bounds
    if minx < -180.0 or maxx > 360.0 or miny < -90.0 or maxy > 90.0:
        raise ValueError(
            f"{path}: coordinates span x {minx:.1f}..{maxx:.1f}, y {miny:.1f}..{maxy:.1f}, "
            f"which cannot be geographic {crs_name}. Declare the file's CRS (GeoJSON 'crs' "
            "member or --nci-crs)."
        )


def load_vector_features(path: Path, crs_override: Optional[str] = None) -> Tuple[List[Tuple[Any, Dict[str, Any]]], str]:
    """Load (geometry, properties) pairs and the CRS the file declares.

    GeoJSON: the legacy "crs" member if present, else WGS84 (RFC 7946).
    Shapefile/GPKG (needs fiona): the CRS stored with the layer.
    crs_override wins over both.
    """
    suffix = path.suffix.lower()
    feats: List[Tuple[Any, Dict[str, Any]]] = []
    if suffix in (".geojson", ".json"):
        with open(path) as f:
            data = json.load(f)
        declared = _geojson_declared_crs(data) or GEOJSON_DEFAULT_CRS
        for ft in data.get("features", []):
            if ft.get("geometry"):
                feats.append((make_valid(shape(ft["geometry"])), dict(ft.get("properties") or {})))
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
                    feats.append((make_valid(shape(feat["geometry"])), dict(feat.get("properties") or {})))
        if not declared and crs_override is None:
            raise ValueError(f"{path} declares no CRS; pass --nci-crs.")
    crs_name = crs_override or declared
    _check_geographic_bounds([g for g, _ in feats], crs_name, path)
    return feats, crs_name


def load_vector_geometries(path: Path, crs_override: Optional[str] = None) -> List[Any]:
    """Backward-compatible helper: geometries only, in the file's own CRS."""
    return [g for g, _ in load_vector_features(path, crs_override)[0]]


def _geom_types(geom) -> set:
    if geom.geom_type == "GeometryCollection":
        out = set()
        for g in geom.geoms:
            out |= _geom_types(g)
        return out
    return {geom.geom_type}


def to_work_footprints(
    path: Path,
    swath_width_m: Optional[float] = None,
    crs_override: Optional[str] = None,
) -> Tuple[Any, str]:
    """Reproject a vector file to WORK_CRS and turn tracklines into swath footprints.

    Lines are buffered by half the swath width on each side (flat caps), using a
    per-feature "swath_width_m" property when present, else swath_width_m.
    Polygons pass through. Points are refused: a point has no footprint.
    """
    feats, crs_name = load_vector_features(path, crs_override)
    to_work = _transformer(crs_name)
    parts = []
    for geom, props in feats:
        g = make_valid(shp_transform(to_work, geom))
        types = _geom_types(g)
        if types & POINT_TYPES:
            raise ValueError(f"{path}: point geometries have no footprint; supply polygons or tracklines.")
        if types & LINE_TYPES:
            width = props.get("swath_width_m", swath_width_m)
            if width is None or float(width) <= 0:
                raise ValueError(
                    f"{path}: trackline features need a swath width "
                    "(per-feature 'swath_width_m' property or --swath-width-m)."
                )
            g = g.buffer(float(width) / 2.0, cap_style="flat")
        parts.append(g)
    return (unary_union(parts) if parts else None), crs_name


def classify(eff_cov_frac: Optional[float], hol_frac: float) -> str:
    """Rank by fractions of the target area with the frozen thresholds.

    eff_cov_frac is coverage minus holidays (None when no coverage file was given).
    A small holiday sliver inside full coverage does not outrank the coverage.
    """
    if eff_cov_frac is not None and eff_cov_frac >= COVERED_MIN_FRAC:
        return "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"
    if hol_frac >= HOLIDAY_MIN_FRAC:
        return "CONFIRMED_NCI_HOLIDAY"
    if eff_cov_frac is not None and eff_cov_frac < UNCOVERED_MAX_FRAC:
        return "UNCOVERED_IN_NCI_IY57"
    return "PENDING_OR_PARTIAL"


def verify_against_nci(
    targets_geojson: Path,
    holidays_path: Optional[Path] = None,
    coverage_path: Optional[Path] = None,
    swath_width_m: Optional[float] = None,
    nci_crs: Optional[str] = None,
) -> Dict[str, Any]:
    with open(targets_geojson) as f:
        tgt_fc = json.load(f)
    tgt_crs = _geojson_declared_crs(tgt_fc) or GEOJSON_DEFAULT_CRS
    tgt_to_work = _transformer(tgt_crs)

    hol_union, hol_crs = (None, None)
    if holidays_path is not None:
        hol_union, hol_crs = to_work_footprints(holidays_path, swath_width_m, nci_crs)

    cov_union, cov_crs = (None, None)
    if coverage_path is not None:
        cov_union, cov_crs = to_work_footprints(coverage_path, swath_width_m, nci_crs)
    effective_cov = None
    if cov_union is not None:
        effective_cov = cov_union.difference(hol_union) if hol_union is not None else cov_union

    rows: List[Dict[str, Any]] = []
    confirmed_holidays = 0
    covered_in_nci = 0

    for feat in tgt_fc["features"]:
        props = feat["properties"]
        geom_utm = make_valid(shp_transform(tgt_to_work, shape(feat["geometry"])))
        area_m2 = max(float(geom_utm.area), 1.0)

        hol_frac = 0.0
        hol_min_dist_km = None
        if hol_union is not None:
            hol_frac = min(float(geom_utm.intersection(hol_union).area) / area_m2, 1.0)
            hol_min_dist_km = round(float(geom_utm.distance(hol_union)) / 1000.0, 3)

        cov_frac = 0.0
        eff_frac: Optional[float] = None
        cov_min_dist_km = None
        if cov_union is not None:
            cov_frac = min(float(geom_utm.intersection(cov_union).area) / area_m2, 1.0)
            eff_frac = min(float(geom_utm.intersection(effective_cov).area) / area_m2, 1.0)
            cov_min_dist_km = round(float(geom_utm.distance(cov_union)) / 1000.0, 3)

        status = classify(eff_frac, hol_frac)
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
            "nci_holiday_overlap_pct": round(hol_frac * 100.0, 2),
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
                "covered_min_effective_coverage_frac": COVERED_MIN_FRAC,
                "holiday_min_frac": HOLIDAY_MIN_FRAC,
                "uncovered_max_effective_coverage_frac": UNCOVERED_MAX_FRAC,
            },
            "work_crs": WORK_CRS,
            "input_crs": {"targets": tgt_crs, "holidays": hol_crs, "coverage": cov_crs},
            "swath_width_m": swath_width_m,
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
        help="Override the CRS the NCI files declare (e.g. EPSG:32746); default is the declared CRS",
    )
    parser.add_argument("--out", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args(argv)

    report = verify_against_nci(
        args.targets, args.nci_holidays, args.nci_coverage,
        swath_width_m=args.swath_width_m, nci_crs=args.nci_crs,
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
