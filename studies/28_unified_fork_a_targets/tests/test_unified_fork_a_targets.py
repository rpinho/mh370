"""Pytest verification suite for MH370 Wave 4 Worker 6: Master 3-Harness Fork A Unification.

Runs cleanly with `pytest -q` (pure stdlib + subprocess check on verify_nci_iy57_package.py).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parents[1]
RESULTS_JSON = OUT_DIR / "results.json"
GEOJSON_PATH = OUT_DIR / "unified_3harness_targets.geojson"
REPORT_MD = OUT_DIR / "REPORT.md"
VERIFY_SCRIPT = OUT_DIR / "src" / "verify_nci_iy57_package.py"
GEO_PYTHON = Path(sys.executable)  # needs shapely + pyproj


def _load_results():
    with open(RESULTS_JSON) as f:
        return json.load(f)


def test_zero_drop_3harness_inventory():
    res = _load_results()
    meta = res["metadata"]
    assert meta["total_raw_targets_ingested"] == 45
    assert meta["counts_by_harness"] == {"Antigravity": 10, "Claude": 9, "Codex": 26}
    ids = {t["id"] for t in res["all_targets"]}

    # Antigravity MH370-H01..H10
    for i in range(1, 11):
        assert f"MH370-H{i:02d}" in ids

    # Claude L1, L2, B3..B8, EQ-175
    for cid in ("CLAUDE-L1", "CLAUDE-L2", "CLAUDE-B5", "CLAUDE-B6", "CLAUDE-B8", "CLAUDE-EQ-175"):
        assert cid in ids

    # Codex 19 enclosed native-image blanks + special sites + M167 + U2b control
    native_blanks = [t for t in res["all_targets"] if t["category"] == "native_4product_enclosed_blank"]
    assert len(native_blanks) == 19
    assert sum(1 for t in native_blanks if t["survives_both_dhj0"]) == 16
    for xid in (
        "CODEX-B568",
        "CODEX-B673",
        "CODEX-B692",
        "CODEX-SITE-A",
        "CODEX-SITE-12062",
        "CODEX-SITE-1005",
        "CODEX-M167-FE0194",
        "CODEX-M167-FE0196",
        "CODEX-CTRL-U2B",
    ):
        assert xid in ids


def test_multi_harness_convergences_and_triple_criteria():
    res = _load_results()
    clusters = {c["unified_id"]: c for c in res["master_clusters"]}

    # U-01: Antigravity MH370-H01 + Codex B568 (triple-criteria verified!)
    u01 = clusters["U-01"]
    assert u01["harnesses"] == ["Antigravity", "Codex"]
    assert "MH370-H01" in u01["member_ids"] and "CODEX-B568" in u01["member_ids"]
    assert u01["zero_official_armada_234"] is True
    assert u01["has_proven_50m_gmrt_shadow"] is True
    assert u01["has_phase_invariant_gmrt_shadow"] is True
    assert u01["has_proven_phase2_mosaic_blank"] is True
    assert u01["survives_both_dhj0_conventions"] is True

    # U-02: Only 3-harness convergence (Antigravity + Claude + Codex)
    u02 = clusters["U-02"]
    assert u02["harnesses"] == ["Antigravity", "Claude", "Codex"]
    assert "MH370-H10" in u02["member_ids"]
    assert "CLAUDE-L1" in u02["member_ids"]
    assert "CODEX-SITE-A" in u02["member_ids"]
    assert "CODEX-SITE-12062" in u02["member_ids"]
    assert "CODEX-M167-FE0196" in u02["member_ids"]
    assert u02["zero_official_armada_234"] is True

    # U-04: Claude B5 + Codex 34.5613S (B673) within 0.2 km
    u04 = clusters["U-04"]
    assert u04["harnesses"] == ["Claude", "Codex"]
    assert "CODEX-B673" in u04["member_ids"] and "CLAUDE-B5" in u04["member_ids"]
    assert u04["zero_official_armada_234"] is True

    # U-05: MH370-H04 triple-criteria verified
    u05 = clusters["U-05"]
    assert u05["rep_id"] == "MH370-H04"
    assert u05["zero_official_armada_234"] is True
    assert u05["has_proven_50m_gmrt_shadow"] is True
    assert u05["has_proven_phase2_mosaic_blank"] is True

    # Verify GMRT Pocket #1 of H01 is within 0.75 km of CODEX-B568
    p_hits = [
        p for p in res["gmrt_pocket_vs_codex_mosaic_checks"]
        if p["agy_target"] == "MH370-H01"
        and p["pocket_type"] == "top_phase_invariant_pockets"
        and p["pocket_rank"] == 1
    ]
    assert len(p_hits) == 1
    assert p_hits[0]["nearest_codex_blank_id"] == "CODEX-B568"
    assert p_hits[0]["nearest_codex_blank_dist_km"] < 0.75


def test_markalltiles_mosaic_enforcement():
    res = _load_results()
    by_id = {t["id"]: t for t in res["all_targets"]}

    # Imaged steep-slope shadow targets must be flagged as imaged in Phase 2 mosaic
    assert by_id["MH370-H02"]["markalltiles"]["polygon_blank_primary_pct"] == 0.0
    assert by_id["MH370-H02"]["markalltiles"]["verdict"] == "IMAGED_IN_PHASE2_MOSAIC_SLOPE_SHADOW_ONLY"

    # Confirmed Phase 2 mosaic blanks
    assert by_id["CODEX-B568"]["markalltiles"]["polygon_blank_primary_pct"] == 100.0
    assert by_id["CODEX-B673"]["markalltiles"]["polygon_blank_primary_pct"] == 100.0
    assert by_id["CLAUDE-L1"]["markalltiles"]["polygon_blank_primary_pct"] >= 95.0
    assert by_id["MH370-H04"]["markalltiles"]["polygon_blank_primary_pct"] == 100.0
    assert by_id["MH370-H10"]["markalltiles"]["polygon_blank_primary_pct"] >= 50.0

    # H03 must show ~45% official Armada 2025-26 overlap; H01/H02/H04/H10 must show 0%
    assert 40.0 <= by_id["MH370-H03"]["armada"]["official_234"]["overlap_r5p5_pct"] <= 50.0
    for tid in ("MH370-H01", "MH370-H02", "MH370-H04", "MH370-H10"):
        assert by_id[tid]["armada"]["official_234"]["overlap_r5p5_pct"] == 0.0


def test_geojson_and_embargo_compliance():
    with open(GEOJSON_PATH) as f:
        gj = json.load(f)
    assert gj["type"] == "FeatureCollection"
    assert len(gj["features"]) == 45
    assert "social-media posts" in gj["metadata"]["social_media_policy"]
    assert gj["metadata"]["nci_ticket"] == "pending NCI `iy57` data request"

    # The public REPORT.md carries no embargo banner (removed at release), so
    # the embargo is checked in the GeoJSON metadata above only.


def test_nci_iy57_60s_verifier_cli(tmp_path: Path):
    # Synthetic NCI iy57 holiday polygon covering CODEX-B568 (-34.5163, 93.8919)
    hol_gj = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"holiday_type": "terrain_shadow"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[93.88, -34.53], [93.90, -34.53], [93.90, -34.50], [93.88, -34.50], [93.88, -34.53]]],
            },
        }],
    }
    # Synthetic NCI iy57 coverage polygon covering FE0194 (-34.6816, 92.7710)
    cov_gj = {
        "type": "FeatureCollection",
        "features": [{
            "type": "Feature",
            "properties": {"vessel": "Fugro Equator AUV"},
            "geometry": {
                "type": "Polygon",
                "coordinates": [[[92.75, -34.70], [92.80, -34.70], [92.80, -34.66], [92.75, -34.66], [92.75, -34.70]]],
            },
        }],
    }
    hol_p = tmp_path / "syn_holidays.geojson"
    cov_p = tmp_path / "syn_coverage.geojson"
    out_p = tmp_path / "syn_report.json"
    hol_p.write_text(json.dumps(hol_gj))
    cov_p.write_text(json.dumps(cov_gj))

    proc = subprocess.run(
        [
            str(GEO_PYTHON),
            str(VERIFY_SCRIPT),
            "--targets", str(GEOJSON_PATH),
            "--nci-holidays", str(hol_p),
            "--nci-coverage", str(cov_p),
            "--out", str(out_p),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    assert proc.returncode == 0
    rep = json.loads(out_p.read_text())
    assert rep["metadata"]["targets_checked"] == 45
    vmap = {r["id"]: r["nci_verdict"] for r in rep["target_verdicts"]}
    # Amendment 2: the synthetic coverage (near FE0194) does not reach B568 or H01,
    # so raw coverage < 1% reads UNCOVERED whatever the holiday says.
    assert vmap["CODEX-B568"] == "UNCOVERED_IN_NCI_IY57"
    # H01 is a 55.67 km2 region; the 2 x 3 km synthetic holiday covers 7.9% of it
    # (about 4.4 km2). It still has no coverage, so it is UNCOVERED; the holiday is reported.
    rows = {r["id"]: r for r in rep["target_verdicts"]}
    assert 7.0 < rows["MH370-H01"]["nci_holiday_overlap_pct"] < 9.0
    assert rows["MH370-H01"]["nci_holiday_overlap_km2"] > 0.1
    assert vmap["MH370-H01"] == "UNCOVERED_IN_NCI_IY57"
    assert vmap["CODEX-M167-FE0194"] == "COVERED_IN_NCI_IY57_DISPLAY_OMISSION"


def test_equator_contact_points_are_distinct_from_comparison_disks():
    """U-02 membership follows disk overlap, not containment of the FE0196 point."""
    from shapely.geometry import Point, shape

    features = {f["properties"]["id"]: f for f in json.loads(GEOJSON_PATH.read_text())["features"]}
    targets = {t["id"]: t for t in _load_results()["all_targets"]}
    lane = shape(features["CLAUDE-L1"]["geometry"])
    for contact, mission in (("FE0196", "M167"), ("FE0194", "tM165")):
        key = "CODEX-M167-" + contact
        props = features[key]["properties"]
        assert not lane.covers(Point(props["lon"], props["lat"]))
        assert lane.intersects(shape(features[key]["geometry"])) == (contact == "FE0196")
        assert f"_{mission}_" in props["notes"]
        assert "outside" in props["notes"]
        assert "unknown" in props["oi2018_status"]
        for field in ("notes", "oi2018_status"):
            assert targets[key][field] == props[field]
    report = REPORT_MD.read_text()
    assert "134 m outside" in report and "33.93%" in report
