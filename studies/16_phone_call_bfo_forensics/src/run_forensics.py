"""Run the complete sub-minute MH370 phone-call BFO forensic audit and save results.json."""

from __future__ import annotations

import json
from pathlib import Path

from extract_calls import write_extracted_datasets
from phone_call_forensics import LOCAL_ROOT, run_full_audit


def main() -> None:
    write_extracted_datasets()
    results = run_full_audit()
    out_path = LOCAL_ROOT / "results.json"
    out_path.write_text(json.dumps(results, indent=2) + "\n")

    c1 = results["call1_1839_1841"]
    c2 = results["call2_2313_2315"]
    print("=== CALIBRATION ===")
    print(json.dumps(results["calibration"], indent=2))
    print("\n=== CALL 1 (18:39:55 - 18:40:56 UTC, N=51) ===")
    print("Azimuth:", json.dumps(c1["azimuth_compass"], indent=2))
    print("Turn rate:", json.dumps(c1["turn_rate_inversion"], indent=2))
    print("Vertical rate:", json.dumps(c1["vertical_rate_check"], indent=2))
    for k, h in c1["hypotheses"].items():
        print(
            f"  {k:40s} | pred={h['pred_mean_hz']:6.2f} Hz | bias={h['mean_residual_hz']:+6.2f} | "
            f"shapeRMS={h['rms_shape_only_hz']:5.2f} | shapeRej={h['shape_rejection_sigma']:5.2f}σ | "
            f"absZ(cons)={h['abs_offset_z_conservative']:4.2f}σ"
        )
    print("\n=== CALL 2 (23:14:01 - 23:15:02 UTC, N=29) ===")
    print("Internal step:", json.dumps(c2["internal_step_analysis"], indent=2))
    print("Uncertainties:", json.dumps(c2["uncertainty_regimes_hz"], indent=2))
    for k, sc in c2["scenarios"].items():
        print(
            f"  {k:20s} | lat={sc['call2_lat_deg']:6.2f} | pred(unw/tw/sr)="
            f"{sc['pred_unweighted_mean_hz']:.2f}/{sc['pred_time_weighted_mean_hz']:.2f}/{sc['pred_status_report_mean_hz']:.2f} | "
            f"res(unw/tw)={sc['resid_unweighted_hz']:+5.2f}/{sc['resid_time_weighted_hz']:+5.2f} | "
            f"z_tw(naive/emp/cons)={sc['z_time_weighted']['naive_1.55Hz']:+4.2f}/"
            f"{sc['z_time_weighted']['empirical_3.27Hz']:+4.2f}/"
            f"{sc['z_time_weighted']['conservative_4.56Hz']:+4.2f}"
        )
    print("Pairwise:", json.dumps(c2["pairwise_fork_a_vs_zero_loiter"], indent=2))


if __name__ == "__main__":
    main()
