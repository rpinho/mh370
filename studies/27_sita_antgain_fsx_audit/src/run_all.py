"""Run complete Wave 4 Worker 5 audit: Part A (SITA Ant Gain / C-Channel) + Part B (FSX 6-Waypoint Audit)."""

from __future__ import annotations

import json
from pathlib import Path

from part_a_sita_antgain import run_part_a
from part_b_fsx_audit import run_part_b

OUT_DIR = Path("../27_sita_antgain_fsx_audit")


def main() -> None:
    results = {
        "embargo": "no social-media posts about MH370 until the owner's go-ahead",
        "part_a_sita_antgain": run_part_a(),
        "part_b_fsx_audit": run_part_b(),
    }
    out_path = OUT_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Wrote {out_path}")

    # Compact console summary
    pa = results["part_a_sita_antgain"]
    print("\n=== PART A SUMMARY ===")
    print("Telephony Gain dBi all blank:", pa["lead59_audit"]["all_current_and_initial_ant_gain_dbi_blank"])
    print("Telephony EIRP dBW all blank:", pa["lead59_audit"]["all_current_and_initial_aes_eirp_dbw_blank"])
    print("Call 1 bursts:", pa["c_channel_bursts"]["call1_total_bursts"], "Call 2 bursts:", pa["c_channel_bursts"]["call2_total_bursts"])
    print("Initial Rx (C2 - C1) dB:", pa["c_channel_bursts"]["initial_rx_diff_call2_minus_call1_db"])
    print("Final Rx (C2 - C1) dB:", pa["c_channel_bursts"]["final_rx_diff_call2_minus_call1_db"])
    print("Call 2 plateau 2 SD (dB):", round(pa["c_channel_bursts"]["call2_phases"]["init_plateau_2"]["rx_sd_db"], 4))
    print("Call 2 final SD (dB):", round(pa["c_channel_bursts"]["call2_phases"]["final_steady_state"]["rx_sd_db"], 4))
    print("Fork A 34.5S vs Zero-Loiter 37.36S link delta (dB):", pa["link_geometry"]["delta_link_fork_a_345s_minus_zero_loiter_db"])

    pb = results["part_b_fsx_audit"]
    print("\n=== PART B SUMMARY ===")
    print("10N->45S1 bearing:", pb["geometry_audit"]["bearing_10n_to_45s1_deg"], "vs 10N->NZPG:", pb["geometry_audit"]["bearing_10n_to_nzpg_deg"])
    print("XT 45S1 from 10N->NZPG (NM):", pb["geometry_audit"]["xt_45s1_from_10n_nzpg_nm"], "MC p-val:", pb["geometry_audit"]["mc_random_south_bearing_p_value"])
    for k, v in pb["propagated_tracks_ncep_20140308"].items():
        print(f"  {k:28s}: Arc7=({v['lat_arc7']:7.3f}, {v['lon_arc7']:7.3f}) BTO_RMS={v['bto_rms_2_7_us']:6.1f}us BFO6={v['bfo_rms_6_hz']:5.2f}Hz Fuel={v['fuel_margin_kg']:+6.0f}kg dForkA={v['dist_to_fork_a_345s_nm']:6.1f}NM")
    print("Terminal descent:", pb["terminal_descent_audit"])


if __name__ == "__main__":
    main()
