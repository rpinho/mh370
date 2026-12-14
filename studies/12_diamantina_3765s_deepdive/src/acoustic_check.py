"""
Pillar 3: 3D SOFAR Acoustic Propagation Check (HA01 Cape Leeuwin & HA08s Diego Garcia)
for Hypothesis B (37.18°S–37.75°S & #1 Diamantina Cluster at -37.650, 88.529).

Reuses Worker 2's bug-fixed GMRT wide-angle Parabolic Equation (PE) solver
(02_sofar_318s_deepdive/src/acoustic_stresstest.py) with real 97 m GMRT multibeam
over 36.9°S–38.1°S composited onto regional SIO GMRT + NOAA WOA18 March climatology.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

SOFAR_SRC = Path("../02_sofar_318s_deepdive/src")
if str(SOFAR_SRC) not in sys.path:
    sys.path.insert(0, str(SOFAR_SRC))

from acoustic_stresstest import (  # noqa: E402
    STATIONS,
    CompositeOceanEnv,
    pe_shadow_pair,
)
from terrain_and_coverage import seventh_arc_lon  # noqa: E402


def run_pillar3(
    gmrt_med_path: Path,
    gmrt_high_path: Path,
    woa_path: Path,
) -> dict[str, Any]:
    env = CompositeOceanEnv(
        gmrt_med_path=gmrt_med_path,
        gmrt_high_path=gmrt_high_path,
        woa_path=woa_path,
    )

    targets = [
        {"id": "37.18S_0NM", "lat": -37.180, "lon": seventh_arc_lon(-37.180)},
        {"id": "37.36S_0NM", "lat": -37.360, "lon": seventh_arc_lon(-37.360)},
        {"id": "37.65S_0NM", "lat": -37.650, "lon": seventh_arc_lon(-37.650)},
        {"id": "37.75S_0NM", "lat": -37.750, "lon": seventh_arc_lon(-37.750)},
        {"id": "diamantina_rank1_centroid", "lat": -37.650, "lon": 88.529},
        # Shallowest scarp flank inside Cluster #1 (test strongest possible local wall)
        {"id": "diamantina_rank1_scarp_west", "lat": -37.620, "lon": 88.450},
        # Positive control from Worker 2 (known HA08s shadow, HA01 open)
        {"id": "ctrl_32.2S_0NM", "lat": -32.200, "lon": seventh_arc_lon(-32.200)},
    ]

    results_list: list[dict[str, Any]] = []
    for t in targets:
        entry: dict[str, Any] = {
            "id": t["id"],
            "lat": round(t["lat"], 4),
            "lon": round(t["lon"], 4),
            "stations": {},
        }
        for st_key, st in STATIONS.items():
            tr = env.extract_transect(
                t["lat"], t["lon"], st["lat"], st["lon"], dr_km=2.0
            )
            h0 = float(tr["depth_m"][0])
            imin = int(np.argmin(tr["depth_m"]))
            min_h = float(tr["depth_m"][imin])
            r_min_h = float(tr["r_km"][imin])
            z_sofar0 = float(tr["z_sofar_r"][0])
            min_clearance_m = float(np.min(tr["depth_m"] - tr["z_sofar_r"]))
            min_lat_path = float(np.min(tr["lats"]))

            # Bug-fixed unclipped in-channel SOFAR source (clamp=200m) + 10 m ocean-surface impact
            p_sofar_5hz = pe_shadow_pair(
                tr, freq_hz=5.0, z_s=z_sofar0, z_r=st["z_r"], clamp_margin_m=200.0
            )
            p_surf_5hz = pe_shadow_pair(
                tr, freq_hz=5.0, z_s=10.0, z_r=st["z_r"], clamp_margin_m=200.0
            )

            st_out: dict[str, Any] = {
                "range_km": round(float(tr["total_km"]), 1),
                "min_lat_along_path": round(min_lat_path, 3),
                "h0_m": round(h0, 1),
                "z_sofar0_m": round(z_sofar0, 1),
                "min_h_m": round(min_h, 1),
                "r_min_h_km": round(r_min_h, 1),
                "min_clearance_above_sofar_m": round(min_clearance_m, 1),
                "sofar_5hz": p_sofar_5hz,
                "surface_10m_5hz": p_surf_5hz,
            }

            # 10 Hz check on the three core Hypothesis B points
            if t["id"] in ("37.36S_0NM", "37.65S_0NM", "diamantina_rank1_centroid"):
                st_out["sofar_10hz"] = pe_shadow_pair(
                    tr, freq_hz=10.0, z_s=z_sofar0, z_r=st["z_r"], clamp_margin_m=200.0
                )
                st_out["surface_10m_10hz"] = pe_shadow_pair(
                    tr, freq_hz=10.0, z_s=10.0, z_r=st["z_r"], clamp_margin_m=200.0
                )

            # Azimuthal bypass check (+/- 2 deg) if any path exceeds 10 dB
            if max(p_sofar_5hz["delta_tl_dB"], p_surf_5hz["delta_tl_dB"]) >= 10.0 and t["id"] != "ctrl_32.2S_0NM":
                bow_km = float(tr["total_km"]) * np.tan(np.radians(2.0)) / 2.0
                bypass = {}
                for sign_lbl, bkm in (("plus2deg", bow_km), ("minus2deg", -bow_km)):
                    tr_b = env.extract_transect(
                        t["lat"], t["lon"], st["lat"], st["lon"], dr_km=2.0, lateral_bow_km=bkm
                    )
                    bypass[sign_lbl] = {
                        "min_h_m": round(float(np.min(tr_b["depth_m"])), 1),
                        "sofar_5hz_delta_tl_dB": pe_shadow_pair(
                            tr_b, freq_hz=5.0, z_s=z_sofar0, z_r=st["z_r"], clamp_margin_m=200.0
                        )["delta_tl_dB"],
                        "surface_10m_5hz_delta_tl_dB": pe_shadow_pair(
                            tr_b, freq_hz=5.0, z_s=10.0, z_r=st["z_r"], clamp_margin_m=200.0
                        )["delta_tl_dB"],
                    }
                st_out["azimuthal_bypass_pm2deg"] = bypass

            entry["stations"][st_key] = st_out
        results_list.append(entry)

    # Summarize Hypothesis B acoustic visibility
    hyp_b = [r for r in results_list if r["id"] != "ctrl_32.2S_0NM"]
    max_ha01_sofar = max(r["stations"]["HA01"]["sofar_5hz"]["delta_tl_dB"] for r in hyp_b)
    max_ha08s_sofar = max(r["stations"]["HA08s"]["sofar_5hz"]["delta_tl_dB"] for r in hyp_b)
    max_ha01_surf = max(r["stations"]["HA01"]["surface_10m_5hz"]["delta_tl_dB"] for r in hyp_b)
    max_ha08s_surf = max(r["stations"]["HA08s"]["surface_10m_5hz"]["delta_tl_dB"] for r in hyp_b)

    return {
        "targets": results_list,
        "hypothesis_b_summary": {
            "n_targets_tested": len(hyp_b),
            "max_ha01_sofar_5hz_delta_tl_dB": round(max_ha01_sofar, 2),
            "max_ha08s_sofar_5hz_delta_tl_dB": round(max_ha08s_sofar, 2),
            "max_ha01_surface_10m_5hz_delta_tl_dB": round(max_ha01_surf, 2),
            "max_ha08s_surface_10m_5hz_delta_tl_dB": round(max_ha08s_surf, 2),
            "any_ge_20dB_shadow_ha01_or_ha08s": bool(
                max(max_ha01_sofar, max_ha08s_sofar, max_ha01_surf, max_ha08s_surf) >= 20.0
            ),
        },
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    swarm_root = Path("<LOCAL_DATA_DIR>")
    res = run_pillar3(
        gmrt_med_path=swarm_root / "mh370_swarm_1214/02_sofar_318s_deepdive/data/gmrt_sio_ha01_ha08s_med.nc",
        gmrt_high_path=root / "data/gmrt_369s_381s_high.nc",
        woa_path=swarm_root / "mh370_sofar_3d_bathymetry_shadow/data/woa18_march_io.npz",
    )
    out = root / "results/pillar3_acoustic_check.json"
    out.write_text(json.dumps(res, indent=2))
    print(f"Wrote {out}")
    print("\n=== ACOUSTIC SUMMARY (5 Hz Wide-Angle PE, GMRT 97m + SIO + WOA18 March) ===")
    for r in res["targets"]:
        h1 = r["stations"]["HA01"]
        h8 = r["stations"]["HA08s"]
        print(
            f"{r['id']:28s} | h0={h1['h0_m']:6.1f}m | "
            f"HA01: min_h={h1['min_h_m']:6.1f}m (@{h1['r_min_h_km']:6.1f}km), dTL_sofar={h1['sofar_5hz']['delta_tl_dB']:+5.2f}dB, dTL_10m={h1['surface_10m_5hz']['delta_tl_dB']:+5.2f}dB | "
            f"HA08s: min_h={h8['min_h_m']:6.1f}m (@{h8['r_min_h_km']:6.1f}km), dTL_sofar={h8['sofar_5hz']['delta_tl_dB']:+5.2f}dB, dTL_10m={h8['surface_10m_5hz']['delta_tl_dB']:+5.2f}dB"
        )
