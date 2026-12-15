"""Pytest suite for MH370 Wave 3 Worker 3: Armada 2025-2026 Coverage & Post-2026 Posterior."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

OUT_DIR = Path("../17_armada_2025_2026_post_posterior")
SRC_DIR = OUT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import armada_post2026_posterior as mod  # noqa: E402
import audit_oi2018_holidays as w4  # noqa: E402


def test_transit_vs_dwell_synthetic_controls():
    """Positive & negative controls: reject isolated slowdowns and high-speed transits, accept sustained AUV dwell."""
    arc = w4.SeventhArc(w4.DOC_KML)
    lon_346 = float(arc.arc_lon_at_lat(-34.6))

    synthetic_fixes = [
        # 1. Port / out-of-corridor fix (Fremantle)
        {"ts": "2026-12-01 00:00", "dt": datetime(2026, 12, 1, 0, 0), "speed_kts": 0.0, "lat": -32.05, "lon": 115.74, "label": "port"},
        # 2. High-speed transit inside corridor (7.5 kn)
        {"ts": "2026-12-05 12:00", "dt": datetime(2026, 12, 5, 12, 0), "speed_kts": 7.5, "lat": -34.60, "lon": lon_346, "label": "transit"},
        # 3. Isolated single slow fix during transit (2.9 kn, > 300 km from cluster)
        {"ts": "2026-12-04 01:00", "dt": datetime(2026, 12, 4, 1, 0), "speed_kts": 2.9, "lat": -28.93, "lon": float(arc.arc_lon_at_lat(-28.93)), "label": "isolated"},
        # 4. Sustained 4-fix AUV dwell cluster (< 4 kn within 2 km)
        {"ts": "2026-12-06 05:00", "dt": datetime(2026, 12, 6, 5, 0), "speed_kts": 1.2, "lat": -35.50, "lon": float(arc.arc_lon_at_lat(-35.50)) - 0.20, "label": "dwell1"},
        {"ts": "2026-12-06 06:00", "dt": datetime(2026, 12, 6, 6, 0), "speed_kts": 0.8, "lat": -35.51, "lon": float(arc.arc_lon_at_lat(-35.50)) - 0.21, "label": "dwell2"},
        {"ts": "2026-12-06 07:00", "dt": datetime(2026, 12, 6, 7, 0), "speed_kts": 2.1, "lat": -35.51, "lon": float(arc.arc_lon_at_lat(-35.50)) - 0.19, "label": "dwell3"},
        {"ts": "2026-12-06 08:00", "dt": datetime(2026, 12, 6, 8, 0), "speed_kts": 1.5, "lat": -35.52, "lon": float(arc.arc_lon_at_lat(-35.50)) - 0.20, "label": "dwell4"},
    ]
    cl = mod.classify_transit_vs_dwell(synthetic_fixes, arc)
    assert cl["total"] == 7
    assert len(cl["out_of_corridor_or_port"]) == 1
    assert len(cl["high_speed_transit"]) == 1
    assert len(cl["isolated_slow_transit"]) == 1
    assert len(cl["sustained_auv_dwell"]) == 4


def test_inventory_fix_partition_conservation():
    """Every phase's 4 fix classes sum exactly to total_fixes and reject > 40% transit fixes."""
    res = json.loads((OUT_DIR / "results.json").read_text(encoding="utf-8"))
    assert "social-media posts" in res["metadata"]["social_media_policy"]
    assert len(res["armada_phase_inventory"]) == 4
    for ph in res["armada_phase_inventory"]:
        fp = ph["fix_partition"]
        s = (
            fp["out_of_corridor_or_port"]
            + fp["high_speed_transit_gt4kt"]
            + fp["isolated_slow_transit_lt3nb"]
            + fp["sustained_auv_dwell_le4kt"]
        )
        assert s == fp["total_fixes"]
        assert fp["sustained_auv_dwell_le4kt"] > 0
        assert fp["transit_rejected_pct"] > 40.0


def test_exact_w6_reproduction_and_bayes_monotonicity():
    """Verify exact reproduction of Worker 6 POD_2018, probability conservation, and Bayes monotonicity."""
    res = json.loads((OUT_DIR / "results.json").read_text(encoding="utf-8"))
    assert res["metadata"]["worker_06_pod18_max_abs_diff"] < 1e-6

    z = np.load(OUT_DIR / "data" / "post2026_posteriors_2d.npz")
    pod18 = z["pod_eff_2018"]
    for k in ("pod_eff_official_23_r5p5", "pod_eff_contract_234_r5p5", "pod_eff_all_1234_r5p5", "pod_eff_all_1234_r5p5_ais_disc"):
        pod26 = z[k]
        assert pod26.shape == (60, 16)
        assert np.all(pod26 >= pod18 - 1e-12)
        assert np.all((pod26 >= 0.0) & (pod26 <= 1.0))

    # Strict nesting: official_23 <= contract_234 <= all_1234
    assert np.all(z["pod_eff_official_23_r5p5"] <= z["pod_eff_contract_234_r5p5"] + 1e-12)
    assert np.all(z["pod_eff_contract_234_r5p5"] <= z["pod_eff_all_1234_r5p5"] + 1e-12)
    assert np.all(z["pod_eff_all_1234_r5p5_ais_disc"] <= z["pod_eff_all_1234_r5p5"] + 1e-12)

    for rk in ("regime_1_zero_loiter", "regime_2_late_fmt_delay", "regime_3_glide_ber_edge"):
        for sk in ("official_23_r5p5", "contract_234_r5p5", "all_1234_r5p5", "all_1234_r5p5_ais_disc"):
            p = z[f"{rk}_{sk}_post"]
            assert p.shape == (60, 16)
            assert np.all(p >= 0.0)
            assert abs(float(p.sum()) - 1.0) < 1e-9


def test_regime1_zero_clearance_physical_invariant():
    """Armada 2025-2026 never went south of 36.525S, so Regime 1 (37S-39S) must have ~0% clearance."""
    res = json.loads((OUT_DIR / "results.json").read_text(encoding="utf-8"))
    r1 = res["regimes"]["regime_1_zero_loiter"]["scenarios"]["all_1234_r5p5"]
    assert r1["delta_prior_mass_cleared_by_armada"] < 1e-4
    assert r1["relative_residual_reduction_pct"] < 0.05


def test_top10_and_claude_crosscheck_completeness():
    """All 10 targets and both Claude S34_35 patches are audited; official Phases 2+3 touch 0/10 targets."""
    res = json.loads((OUT_DIR / "results.json").read_text(encoding="utf-8"))
    cc = res["top10_and_claude_crosscheck"]
    assert cc["counts"]["total_targets"] == 10
    assert cc["counts"]["untouched_by_official_phases_2_3"] == 10
    # Diamantina targets H05 & H09 must be 100% untouched by all Armada phases
    by_id = {t["target_id"]: t for t in cc["targets"]}
    for tid in ("MH370-H05", "MH370-H09"):
        assert by_id[tid]["overlap_pct_r5p5"]["all_1234"] == 0.0
    # Claude L1 & L2 axis-aligned bboxes must be > 40 km from official Phases 2 & 3 (actual diagonal L1 is 69-80 km)
    for cname in ("L1_359km2_lane", "L2_52km2_patch"):
        d = cc["claude_s34_35_patches"][cname]["min_dist_km_to_dwell"]
        assert d["phase_2_official_2025"] > 40.0
        assert d["phase_3_official_2025_26"] > 40.0
        assert cc["claude_s34_35_patches"][cname]["overlap_pct_r5p5"]["phase_2_official_2025"] == 0.0
        assert cc["claude_s34_35_patches"][cname]["overlap_pct_r5p5"]["phase_3_official_2025_26"] == 0.0
