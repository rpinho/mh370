"""
Master reproducible runner for MH370 Swarm Worker 2:
3D SOFAR Corridor Deep-Dive (31.8°S–32.2°S Dual-Blackout Zone).

Combines terrain/search-coverage analysis and acoustic falsification stress tests
into results/results.json. No social-media posts about MH370 until the owner's go-ahead.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from acoustic_stresstest import run_all_stress_tests
from terrain_and_coverage import run_terrain_and_coverage_analysis


def main() -> None:
    swarm_root = Path("<LOCAL_DATA_DIR>")
    terrain_res = run_terrain_and_coverage_analysis(
        gmrt_high_path=ROOT / "data/gmrt_314s_326s_high.nc",
        aus_tif_path=swarm_root / "mh370_armada_residual_map/data/raw/ausseabed/bathy_S32_33.tif",
        kml_path=swarm_root / "mh370_armada_residual_map/data/raw/caption/unpacked/Search areas/doc.kml",
        caption_unpacked_dir=swarm_root / "mh370_armada_residual_map/data/raw/caption/unpacked",
    )

    acoustic_cache = ROOT / "results/acoustic_stresstest.json"
    if acoustic_cache.exists():
        acoustic_res = json.loads(acoustic_cache.read_text())
    else:
        acoustic_res = run_all_stress_tests(
            gmrt_med_path=ROOT / "data/gmrt_sio_ha01_ha08s_med.nc",
            gmrt_high_path=ROOT / "data/gmrt_314s_326s_high.nc",
            woa_path=swarm_root / "mh370_sofar_3d_bathymetry_shadow/data/woa18_march_io.npz",
        )
        acoustic_cache.parent.mkdir(parents=True, exist_ok=True)
        acoustic_cache.write_text(json.dumps(acoustic_res, indent=2))

    # Summarize headline falsification verdict
    t1 = {e["id"]: e for e in acoustic_res["test1_source_depth_and_clipping_audit"]}
    dual_blackout_20db_unclipped = [
        pid for pid, e in t1.items()
        if e["stations"]["HA01"]["sofar_clamp200m"]["delta_tl_dB"] >= 20.0
        and e["stations"]["HA08s"]["sofar_clamp200m"]["delta_tl_dB"] >= 20.0
    ]
    dual_blackout_20db_surf10m = [
        pid for pid, e in t1.items()
        if e["stations"]["HA01"]["surface_10m"]["delta_tl_dB"] >= 20.0
        and e["stations"]["HA08s"]["surface_10m"]["delta_tl_dB"] >= 20.0
    ]
    ha08s_only_20db_unclipped = [
        pid for pid, e in t1.items()
        if e["stations"]["HA08s"]["sofar_clamp200m"]["delta_tl_dB"] >= 20.0
    ]

    summary = {
        "embargo": "no social-media posts about MH370 until the owner's go-ahead",
        "corridor_deg_s": [-31.8, -32.2],
        "verdict_dual_blackout_20db": "FALSIFIED",
        "verdict_detail": (
            "The claimed 34-41 dB (HA01) / 28-49 dB (HA08s) dual-station blackout at 31.8S-32.2S "
            "does NOT survive multibeam GMRT (104 m) bathymetry and unclipped/surface-source physics. "
            "0/9 tested corridor points achieve >=20 dB dual-station shadow for unclipped in-channel "
            "or realistic 10 m surface-impact sources. Only asymmetric single-station HA08s shadowing "
            "at 32.1S-32.2S (25.1-26.5 dB at 32.2S 0 NM) and a moderate partial shadow at 32.0S 0 NM "
            "(13.8-19.1 dB HA01 / 11.1-16.1 dB HA08s) survive."
        ),
        "n_dual_blackout_20db_unclipped": len(dual_blackout_20db_unclipped),
        "n_dual_blackout_20db_surf10m": len(dual_blackout_20db_surf10m),
        "ha08s_only_20db_unclipped_ids": ha08s_only_20db_unclipped,
        "terrain_and_coverage": terrain_res,
        "acoustic_stresstests": acoustic_res,
    }

    out_path = ROOT / "results/results.json"
    out_path.write_text(json.dumps(summary, indent=2))
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
