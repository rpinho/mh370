"""Main entry point to run the full MH370 OCXO Calibration & 00:19 UTC Bayesian Audit."""

from __future__ import annotations

import json
from pathlib import Path

from .bayesian_audit import run_df0_sensitivity_sweep, run_hypothesis_comparison
from .calibration import calibrate_1825_ocxo, calibrate_delta_f0


def run_all(output_json: Path | None = None) -> dict:
    df0_cal = calibrate_delta_f0()
    ocxo_cal = calibrate_1825_ocxo(seed=20261214)

    mu_df0 = df0_cal["joint"]["mean_hz"]
    se_df0 = df0_cal["joint"]["se_hz"]

    baseline = run_hypothesis_comparison(mu_df0=mu_df0, sigma_df0=se_df0, seed=20261214)
    sensitivity = run_df0_sensitivity_sweep(
        mu_df0=mu_df0, sigmas_df0=(round(se_df0, 2), 5.0, 15.0, 30.0), seed=20261214
    )

    out = {
        "policy": "no social-media posts about MH370 until the owner's go-ahead",
        "delta_f0_calibration": df0_cal,
        "ocxo_1825_calibration": ocxo_cal,
        "bayesian_0019_baseline": baseline,
        "df0_sensitivity_sweep": sensitivity,
    }
    if output_json is not None:
        output_json.parent.mkdir(parents=True, exist_ok=True)
        output_json.write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    res = run_all(root / "results.json")
    print("Saved results.json")
    print("Δf_0 early:", round(res["delta_f0_calibration"]["early_1600_1707"]["mean_hz"], 2), "±", round(res["delta_f0_calibration"]["early_1600_1707"]["se_hz"], 2), "Hz")
    print("Δf_0 cruise:", round(res["delta_f0_calibration"]["cruise_1941_0011"]["mean_hz"], 2), "±", round(res["delta_f0_calibration"]["cruise_1941_0011"]["se_hz"], 2), "Hz")
    print("Δf_0 joint:", round(res["delta_f0_calibration"]["joint"]["mean_hz"], 2), "±", round(res["delta_f0_calibration"]["joint"]["se_hz"], 2), "Hz")
    oc = res["ocxo_1825_calibration"]["mcmc_posterior"]
    print("18:25 OCXO A:", round(oc["A_hz"]["median"], 2), "Hz, tau:", round(oc["tau_s"]["median"], 2), "s, 8s drop:", round(oc["drop_8s_hz"]["median"], 2), "Hz")
    bf = res["bayesian_0019_baseline"]["bayes_factors"]
    for k, v in bf.items():
        print(f"  {k}: {v:+.2f}")
