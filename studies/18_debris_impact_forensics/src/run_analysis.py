"""Reproducible runner for MH370 Wave 3 Worker 4: Structural Impact-Energy Forensics."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from .bayesian_forensics import (
    compute_001929_only_bfo_bayes_factor,
    compute_joint_evidence_synthesis,
    compute_structural_bayes_factors,
)
from .debris_catalog import HISTORICAL_WATER_IMPACTS, OFFICIAL_MH370_DEBRIS
from .impact_physics import build_b777_impact_regime_table


def run_all(output_path: Path | None = None) -> dict:
    impact_physics = build_b777_impact_regime_table()
    structural = compute_structural_bayes_factors()
    bfo_001929 = compute_001929_only_bfo_bayes_factor()
    joint = compute_joint_evidence_synthesis(structural, bfo_001929)

    results = {
        "policy": "HARD MH370 SOCIAL EMBARGO - STRICTLY LOCAL AND PRIVATE RESEARCH ONLY",
        "worker": "MH370 Wave 3 Worker 4: Structural Impact-Energy Forensics",
        "official_mh370_debris_inventory": [asdict(item) for item in OFFICIAL_MH370_DEBRIS],
        "historical_water_impact_comparators": [asdict(case) for case in HISTORICAL_WATER_IMPACTS],
        "impact_physics_b777": impact_physics,
        "structural_bayes_factors": structural,
        "bfo_001929_only_001937_discarded": bfo_001929,
        "joint_evidence_synthesis": joint,
    }

    if output_path is not None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    return results


if __name__ == "__main__":
    out_file = Path(__file__).resolve().parent.parent / "results.json"
    res = run_all(out_file)
    print(json.dumps(res["joint_evidence_synthesis"], indent=2))
    print("\n--- Structural (Jeffreys dampened E3=0.5) ---")
    print(json.dumps(res["structural_bayes_factors"]["jeffreys_dampened_E3_0p5"]["H1_vs_H2a_controlled_ditching"], indent=2))
    print("\n--- Structural (Correlated conservative) ---")
    print(json.dumps(res["structural_bayes_factors"]["correlated_conservative_sensitivity"]["H1_vs_H2a_correlated_with_conservative_E3"], indent=2))
    print("\n--- 00:19:29-only BFO ---")
    print(json.dumps(res["bfo_001929_only_001937_discarded"], indent=2))
