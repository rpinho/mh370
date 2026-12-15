"""MH370 Wave 4 Worker 6: 60-Second NCI iy57 (pending NCI `iy57` data request) & GA M167 Verification Tool.

Usage (the instant NCI responds to pending NCI `iy57` data request with `data_holidays`,
`coverage`, or `tracklines` GeoJSON/Shapefile/GeoPackage files):

    python src/verify_nci_iy57_package.py \\
        --targets unified_3harness_targets.geojson \\
        --nci-holidays /path/to/iy57_data_holidays.geojson \\
        [--nci-coverage /path/to/iy57_coverage.geojson] \\
        --out nci_iy57_verification_report.json

Supports pure-JSON GeoJSON out of the box (and optional fiona/geopandas for
Shapefile/GPKG when available). Evaluates EVERY Antigravity, Claude, and Codex
target (all 45 features including M167 FE0194/FE0196 and U2b control) in <60 s.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely.validation import make_valid

TO_UTM46S = Transformer.from_crs("EPSG:4326", "EPSG:32746", always_xy=True).transform


def _to_utm(geom):
    from shapely.ops import transform as shp_transform

    return make_valid(shp_transform(TO_UTM46S, geom))


def load_vector_geometries(path: Path) -> List[Any]:
    """Load polygon/line geometries from GeoJSON (or Shapefile/GPKG if fiona installed)."""
    suffix = path.suffix.lower()
    if suffix in (".geojson", ".json"):
        with open(path) as f:
            data = json.load(f)
        feats = data.get("features", [])
        return [make_valid(shape(ft["geometry"])) for ft in feats if ft.get("geometry")]
    try:
        import fiona  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            f"Reading {suffix} requires fiona (or convert to GeoJSON via ogr2ogr)."
        ) from exc
    geoms = []
    with fiona.open(path) as src:
        for feat in src:
            if feat.get("geometry"):
                geoms.append(make_valid(shape(feat["geometry"])))
    return geoms


def verify_against_nci(
    targets_geojson: Path,
    holidays_path: Optional[Path] = None,
    coverage_path: Optional[Path] = None,
) -> Dict[str, Any]:
    with open(targets_geojson) as f:
        tgt_fc = json.load(f)

    hol_union = None
    if holidays_path is not None:
        hol_geoms = [_to_utm(g) for g in load_vector_geometries(holidays_path)]
        if hol_geoms:
            hol_union = unary_union(hol_geoms)

    cov_union = None
    if coverage_path is not None:
        cov_geoms = [_to_utm(g) for g in load_vector_geometries(coverage_path)]
        if cov_geoms:
            cov_union = unary_union(cov_geoms)

    rows: List[Dict[str, Any]] = []
    confirmed_holidays = 0
    covered_in_nci = 0

    for feat in tgt_fc["features"]:
        props = feat["properties"]
        geom_utm = _to_utm(shape(feat["geometry"]))
        area_m2 = max(float(geom_utm.area), 1.0)

        hol_overlap_pct = 0.0
        hol_min_dist_km = None
        if hol_union is not None:
            hol_overlap_pct = round(float(geom_utm.intersection(hol_union).area / area_m2) * 100.0, 2)
            hol_min_dist_km = round(float(geom_utm.distance(hol_union)) / 1000.0, 3)

        cov_overlap_pct = 0.0
        cov_min_dist_km = None
        if cov_union is not None:
            cov_overlap_pct = round(float(geom_utm.intersection(cov_union).area / area_m2) * 100.0, 2)
            cov_min_dist_km = round(float(geom_utm.distance(cov_union)) / 1000.0, 3)

        if hol_overlap_pct > 0.0:
            status = "CONFIRMED_NCI_HOLIDAY"
            confirmed_holidays += 1
        elif cov_union is not None and cov_overlap_pct >= 90.0:
            status = "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"
            covered_in_nci += 1
        elif cov_union is not None and cov_overlap_pct == 0.0:
            status = "UNCOVERED_IN_NCI_IY57"
        else:
            status = "PENDING_OR_PARTIAL"

        rows.append({
            "id": props["id"],
            "unified_cluster_id": props.get("unified_cluster_id"),
            "harness": props["harness"],
            "lat": props["lat"],
            "lon": props["lon"],
            "nci_holiday_overlap_pct": hol_overlap_pct,
            "nci_holiday_min_dist_km": hol_min_dist_km,
            "nci_coverage_overlap_pct": cov_overlap_pct,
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
        },
        "target_verdicts": rows,
    }


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="60-second NCI iy57 verification against unified 3-harness targets.")
    parser.add_argument("--targets", type=Path, required=True, help="Path to unified_3harness_targets.geojson")
    parser.add_argument("--nci-holidays", type=Path, default=None, help="Path to NCI iy57 data_holidays vector file")
    parser.add_argument("--nci-coverage", type=Path, default=None, help="Path to NCI iy57 coverage vector file")
    parser.add_argument("--out", type=Path, required=True, help="Output JSON report path")
    args = parser.parse_args(argv)

    report = verify_against_nci(args.targets, args.nci_holidays, args.nci_coverage)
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
