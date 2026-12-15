"""
Assemble unified results.json for MH370 Wave 2 Worker 4:
Deep Forensic Audit of Hypothesis B (37.18°S–37.75°S & #1 Diamantina Cluster -37.650, 88.529).
"""

from __future__ import annotations

import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    p1 = json.loads((root / "results/pillar1_terrain_provenance.json").read_text())
    p2 = json.loads((root / "results/pillar2_barnacle_sst_lag.json").read_text())
    p3 = json.loads((root / "results/pillar3_acoustic_check.json").read_text())

    combined = {
        "embargo": "no social-media posts about MH370 until the owner's go-ahead",
        "worker": "MH370 Wave 2 Worker 4 (12_diamantina_3765s_deepdive)",
        "hypothesis": "Hypothesis B: 37.18S-37.75S Zero-Loiter Envelope & #1 Diamantina Cluster (-37.650, 88.529)",
        "executive_verdict": {
            "overall": "PARTIALLY SURVIVES (CONDITIONAL ON >=14-21d BARNACLE LAG & QUIET IMPACT); FAILS ACOUSTIC SHADOWING",
            "pillar1_terrain_and_provenance": "SURVIVES STRONGLY — Genuine extreme sonar blind spot (-17.85 NM inside 7th Arc, max slope 61.2 deg at 97 m GMRT, POD_DT=0.186, POD_AUV=0.438; 6.68% unimaged even in 4-layer mosaic; only 0.10% AUV-only infill; 0% OI 2018/2024/Armada).",
            "pillar2_barnacle_sst_drift_lag": "CONDITIONAL / PENALIZED — Severely penalized at 0-7d lag (15.50-16.48C on Mar 8 -> 14.3x-148.6x SST penalty vs 34.5S, 47.8x joint SODA+SST), softens at 14-45d lag as SODA northward drift (+0.34 to +2.16 deg) warms particles to 17.5-18.8C (SST penalty drops to 1.3x-2.4x, but joint SODA+SST still favors 34.5S by 4.3x-6.6x).",
            "pillar3_acoustic_ha01_ha08s": "FAILS ACOUSTIC-SHADOW HYPOTHESIS (COMPLETELY OPEN TO BOTH STATIONS) — 0/6 Hypothesis B points have >=20 dB shadow at HA01 or HA08s. Diamantina #1 has +0.30 dB (HA01) and +0.14 dB (HA08s) in-channel SOFAR loss (+8.38 / +4.49 dB for 10 m surface impact). Consistent with CTBTO non-detection only because surface B777 impacts do not require acoustic shadowing (see Wave 1 Worker 3).",
        },
        "pillar1_terrain_and_provenance": p1,
        "pillar2_barnacle_sst_drift_lag": p2,
        "pillar3_acoustic_check": p3,
    }

    out_path = root / "results.json"
    out_path.write_text(json.dumps(combined, indent=2))
    print(f"Wrote {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
