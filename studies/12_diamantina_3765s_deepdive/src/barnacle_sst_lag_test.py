"""
Pillar 2: Barnacle SST & SODA Northward-Drift Colonization-Lag Stress Test
for Hypothesis B (37.18°S, 37.36°S, 37.65°S, and Diamantina #1 at -37.650, 88.529)
relative to Fork A (34.5°S) across colonization lags of 0, 7, 14, 21, 30, 45 (and 60) days.

Uses 100% real NOAA OISST v2.1 daily/monthly data (06_barnacle_sst_drift/data/)
and real SODA 3.3.1 synoptic currents + ASCAT 2014 winds (mh370_drift_bayesian).
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from scipy.special import erf
import xarray as xr

DRIFT_REPO = Path("<LOCAL_DATA_DIR>")
if str(DRIFT_REPO) not in sys.path:
    sys.path.insert(0, str(DRIFT_REPO))

from src.config import ARC_LATS, ARC_LONS  # noqa: E402
from src.model_a_lagrangian import (  # noqa: E402
    DEG_PER_M_LAT,
    LEEWAY_PARAMS,
    SEC_PER_DAY,
    STOKES_COEFF,
    RegularGridField,
    compute_leeway_velocity,
    load_ocean_fields,
)

OISST_DIR = Path("../06_barnacle_sst_drift/data")
DAILY_NC = OISST_DIR / "oisst_v21_io_daily_201403_201507.nc"
MONTHLY_NC = OISST_DIR / "oisst_v21_io_monthly_201403_201507.nc"
DRIFT_RESULTS_JSON = DRIFT_REPO / "results" / "unblinded_results.json"

LAGS_DAYS = (0, 7, 14, 21, 30, 45, 60)
SIGMA_CAL_PRIMARY = 1.0
SIGMA_CAL_WIDE = 1.5


def norm_cdf(x: np.ndarray | float) -> np.ndarray | float:
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=np.float64) / np.sqrt(2.0)))


def sst_interval_log_likelihood(
    sst_model: float | np.ndarray,
    t_low: float,
    t_high: float,
    sigma_eff: float | np.ndarray,
) -> float | np.ndarray:
    s = np.asarray(sigma_eff, dtype=np.float64)
    p = (norm_cdf((t_high - sst_model) / s) - norm_cdf((t_low - sst_model) / s)) / (t_high - t_low)
    return np.log(np.clip(p, 1e-300, None))


def sst_floor_log_likelihood(
    sst_model: float | np.ndarray,
    t_floor: float,
    sigma_eff: float | np.ndarray,
) -> float | np.ndarray:
    s = np.asarray(sigma_eff, dtype=np.float64)
    p = norm_cdf((sst_model - t_floor) / s)
    return np.log(np.clip(p, 1e-300, None))


def arc_lon_interp(lat_deg: float) -> float:
    """Interpolate 7th-Arc longitude on the exact mh370_drift_bayesian arc."""
    order = np.argsort(ARC_LATS)
    return float(np.interp(lat_deg, ARC_LATS[order], ARC_LONS[order]))


def run_pillar2(n_particles_per_site: int = 1000, seed: int = 20140308) -> dict[str, Any]:
    ds_day = xr.open_dataset(DAILY_NC)
    ds_mon = xr.open_dataset(MONTHLY_NC)
    daily_field = RegularGridField(
        ds_day["lat"].values,
        ds_day["lon"].values,
        ds_day["sst"].values,
    )

    sites = {
        "34.50S_0NM_ref": (-34.50, arc_lon_interp(-34.50)),
        "35.00S_0NM": (-35.00, arc_lon_interp(-35.00)),
        "37.18S_0NM": (-37.18, arc_lon_interp(-37.18)),
        "37.36S_0NM": (-37.36, arc_lon_interp(-37.36)),
        "37.65S_0NM": (-37.65, arc_lon_interp(-37.65)),
        "diamantina_rank1_37.65S_88.53E": (-37.650, 88.529),
    }
    site_names = list(sites.keys())
    site_lats = np.array([sites[k][0] for k in site_names], dtype=np.float64)
    site_lons = np.array([sites[k][1] for k in site_names], dtype=np.float64)

    # 1. Static monthly & daily-lag SST at each launch site
    lat_da = xr.DataArray(site_lats, dims="site")
    lon_da = xr.DataArray(site_lons, dims="site")
    mon_sst = ds_mon["sst"].interp(lat=lat_da, lon=lon_da, method="linear")
    day_sst = ds_day["sst"].interp(lat=lat_da, lon=lon_da, method="linear").values.astype(np.float64)
    crash_idx = 7  # 2014-03-08 (index 0 = 2014-03-01)

    static_summary: dict[str, Any] = {}
    for i, name in enumerate(site_names):
        lags_st = {}
        for lag in LAGS_DAYS:
            c = crash_idx + lag
            win = day_sst[max(0, c - 3) : min(day_sst.shape[0], c + 4), i]
            lags_st[str(lag)] = {
                "date": str(ds_day["time"].values[c])[:10],
                "sst_exact_day_c": round(float(day_sst[c, i]), 3),
                "sst_7d_mean_c": round(float(np.mean(win)), 3),
                "sst_7d_std_c": round(float(np.std(win)), 3),
            }
        static_summary[name] = {
            "lat": round(float(site_lats[i]), 4),
            "lon": round(float(site_lons[i]), 4),
            "mar_2014_c": round(float(mon_sst.sel(time="2014-03-01").values[i]), 3),
            "apr_2014_c": round(float(mon_sst.sel(time="2014-04-01").values[i]), 3),
            "may_2014_c": round(float(mon_sst.sel(time="2014-05-01").values[i]), 3),
            "lags": lags_st,
        }

    # 2. Advected SODA 3.3.1 + ASCAT particle ensemble for each site
    fields = load_ocean_fields("soda_synoptic")
    u_curr = fields["u_soda"]
    v_curr = fields["v_soda"]
    u_wind = fields["u_wind"]
    v_wind = fields["v_wind"]
    kh_field = fields["kh"]

    rng = np.random.default_rng(seed)
    n_sites = len(site_names)
    n_tot = n_sites * n_particles_per_site
    lat = np.repeat(site_lats, n_particles_per_site).astype(np.float64)
    lon = np.repeat(site_lons, n_particles_per_site).astype(np.float64)

    a_min, a_max, th_mean, th_std = LEEWAY_PARAMS["high_flaperon"]
    alpha_w = rng.uniform(a_min, a_max, size=n_tot)
    theta_rad = np.deg2rad(rng.normal(th_mean, th_std, size=n_tot))
    cos_th = np.cos(theta_rad)
    sin_th = np.sin(theta_rad)

    dt_days = 0.5
    dt_sec = dt_days * SEC_PER_DAY
    n_steps = int(max(LAGS_DAYS) / dt_days)

    advected_by_lag: dict[int, dict[str, Any]] = {}

    def record(lag_d: int) -> None:
        t_idx = crash_idx + lag_d
        sst_vals, wet = daily_field.interp2d(lat, lon, t_idx=t_idx)
        sst_2d = np.where(wet, sst_vals, np.nan).reshape(n_sites, n_particles_per_site)
        lat_2d = lat.reshape(n_sites, n_particles_per_site)
        lon_2d = lon.reshape(n_sites, n_particles_per_site)
        entry: dict[str, Any] = {}
        for i, name in enumerate(site_names):
            s = sst_2d[i][np.isfinite(sst_2d[i])]
            mean_s = float(np.mean(s))
            std_s = float(np.std(s))
            mean_lat = float(np.mean(lat_2d[i]))
            mean_lon = float(np.mean(lon_2d[i]))
            entry[name] = {
                "date": str(ds_day["time"].values[t_idx])[:10],
                "mean_sst_c": round(mean_s, 3),
                "std_sst_c": round(std_s, 3),
                "p10_sst_c": round(float(np.percentile(s, 10)), 3),
                "p50_sst_c": round(float(np.percentile(s, 50)), 3),
                "p90_sst_c": round(float(np.percentile(s, 90)), 3),
                "frac_ge_18c": round(float(np.mean(s >= 18.0)), 4),
                "mean_lat": round(mean_lat, 3),
                "mean_lon": round(mean_lon, 3),
                "northward_drift_deg": round(mean_lat - float(site_lats[i]), 3),
            }
        advected_by_lag[lag_d] = entry

    record(0)
    for step in range(1, n_steps + 1):
        t_days = (step - 0.5) * dt_days
        months_elapsed = int((7.0 + t_days) // 30.4375)
        soda_idx = min(months_elapsed, u_curr.data_filled.shape[0] - 1)
        wind_idx = min(months_elapsed, u_wind.data_filled.shape[0] - 1)

        uc, _ = u_curr.interp2d(lat, lon, t_idx=soda_idx)
        vc, _ = v_curr.interp2d(lat, lon, t_idx=soda_idx)
        uw, _ = u_wind.interp2d(lat, lon, t_idx=wind_idx)
        vw, _ = v_wind.interp2d(lat, lon, t_idx=wind_idx)
        kh, _ = kh_field.interp2d(lat, lon)

        u_lee, v_lee = compute_leeway_velocity(uw, vw, alpha_w, cos_th, sin_th)
        u_tot = uc + STOKES_COEFF * uw + u_lee
        v_tot = vc + STOKES_COEFF * vw + v_lee

        sigma_m = np.sqrt(2.0 * np.maximum(kh, 100.0) * dt_sec)
        dx = u_tot * dt_sec + sigma_m * rng.standard_normal(n_tot)
        dy = v_tot * dt_sec + sigma_m * rng.standard_normal(n_tot)

        dlat = dy * DEG_PER_M_LAT
        cos_lat = np.maximum(np.cos(np.deg2rad(lat)), 0.15)
        dlon = (dx * DEG_PER_M_LAT) / cos_lat

        new_lat = np.clip(lat + dlat, -44.75, -10.25)
        new_lon = np.clip(lon + dlon, 40.25, 114.75)
        _, wet_next = daily_field.interp2d(new_lat, new_lon, t_idx=crash_idx + int(step * dt_days))
        lat = np.where(wet_next, new_lat, lat)
        lon = np.where(wet_next, new_lon, lon)

        cur_day = step * dt_days
        if cur_day in LAGS_DAYS and int(cur_day) not in advected_by_lag:
            record(int(cur_day))

    ds_day.close()
    ds_mon.close()

    # 3. Load unblinded drift log-likelihoods (Model A SODA synoptic & Model B undrogued GDP)
    drift_data = json.loads(DRIFT_RESULTS_JSON.read_text())
    arc_lats_drift = np.array(drift_data["arc_lats"], dtype=np.float64)
    order = np.argsort(arc_lats_drift)
    ll_drift_soda = np.array(
        drift_data["physics_ablations"]["A_soda_synoptic_beach"]["log_likelihood"], dtype=np.float64
    )
    ll_drift_gdp = np.array(
        drift_data["physics_ablations"]["B_undrogued_only_beach"]["log_likelihood"], dtype=np.float64
    )

    def interp_drift_ll(lat_deg: float, arr: np.ndarray) -> float:
        return float(np.interp(lat_deg, arc_lats_drift[order], arr[order]))

    drift_ref_soda = interp_drift_ll(-34.50, ll_drift_soda)
    drift_ref_gdp = interp_drift_ll(-34.50, ll_drift_gdp)

    # 4. Exact log-likelihood penalties relative to 34.50S as a function of colonization lag
    penalties_vs_34p5: dict[str, Any] = {}
    targets = [
        "37.18S_0NM",
        "37.36S_0NM",
        "37.65S_0NM",
        "diamantina_rank1_37.65S_88.53E",
    ]
    for lag in LAGS_DAYS:
        ref = advected_by_lag[lag]["34.50S_0NM_ref"]
        sig_ref_1 = math.hypot(SIGMA_CAL_PRIMARY, ref["std_sst_c"])
        sig_ref_15 = math.hypot(SIGMA_CAL_WIDE, ref["std_sst_c"])
        ll_ref_int_1 = float(sst_interval_log_likelihood(ref["mean_sst_c"], 18.0, 22.0, sig_ref_1))
        ll_ref_int_15 = float(sst_interval_log_likelihood(ref["mean_sst_c"], 18.0, 22.0, sig_ref_15))
        ll_ref_flr_1 = float(sst_floor_log_likelihood(ref["mean_sst_c"], 18.0, sig_ref_1))

        # Static reference
        st_ref = static_summary["34.50S_0NM_ref"]["lags"][str(lag)]["sst_7d_mean_c"]
        ll_st_ref_int_1 = float(sst_interval_log_likelihood(st_ref, 18.0, 22.0, SIGMA_CAL_PRIMARY))

        lag_block: dict[str, Any] = {
            "ref_34.50S_adv_sst_c": ref["mean_sst_c"],
            "ref_34.50S_adv_std_c": ref["std_sst_c"],
            "ref_34.50S_static_sst_c": st_ref,
            "targets": {},
        }
        for tname in targets:
            t = advected_by_lag[lag][tname]
            tlat = sites[tname][0]
            sig_t_1 = math.hypot(SIGMA_CAL_PRIMARY, t["std_sst_c"])
            sig_t_15 = math.hypot(SIGMA_CAL_WIDE, t["std_sst_c"])

            ll_t_int_1 = float(sst_interval_log_likelihood(t["mean_sst_c"], 18.0, 22.0, sig_t_1))
            ll_t_int_15 = float(sst_interval_log_likelihood(t["mean_sst_c"], 18.0, 22.0, sig_t_15))
            ll_t_flr_1 = float(sst_floor_log_likelihood(t["mean_sst_c"], 18.0, sig_t_1))

            st_t = static_summary[tname]["lags"][str(lag)]["sst_7d_mean_c"]
            ll_st_t_int_1 = float(sst_interval_log_likelihood(st_t, 18.0, 22.0, SIGMA_CAL_PRIMARY))

            dln_adv_int_1 = ll_t_int_1 - ll_ref_int_1
            dln_adv_int_15 = ll_t_int_15 - ll_ref_int_15
            dln_adv_flr_1 = ll_t_flr_1 - ll_ref_flr_1
            dln_st_int_1 = ll_st_t_int_1 - ll_st_ref_int_1

            dln_drift_soda = interp_drift_ll(tlat, ll_drift_soda) - drift_ref_soda
            dln_drift_gdp = interp_drift_ll(tlat, ll_drift_gdp) - drift_ref_gdp

            lag_block["targets"][tname] = {
                "adv_sst_c": t["mean_sst_c"],
                "adv_std_c": t["std_sst_c"],
                "northward_drift_deg": t["northward_drift_deg"],
                "frac_ge_18c": t["frac_ge_18c"],
                "static_sst_c": st_t,
                "delta_lnL_sst_adv_int18_22_s1p0": round(dln_adv_int_1, 4),
                "lr_sst_adv_int18_22_s1p0": round(math.exp(dln_adv_int_1), 4),
                "delta_lnL_sst_adv_int18_22_s1p5": round(dln_adv_int_15, 4),
                "delta_lnL_sst_adv_floor18_s1p0": round(dln_adv_flr_1, 4),
                "delta_lnL_sst_static_int18_22_s1p0": round(dln_st_int_1, 4),
                "lr_sst_static_int18_22_s1p0": round(math.exp(dln_st_int_1), 4),
                "delta_lnL_drift_soda_only": round(dln_drift_soda, 4),
                "delta_lnL_joint_soda_plus_sst_adv_s1p0": round(dln_drift_soda + dln_adv_int_1, 4),
                "joint_lr_soda_vs_34p5": round(math.exp(dln_drift_soda + dln_adv_int_1), 4),
                "delta_lnL_joint_gdp_plus_sst_adv_s1p0": round(dln_drift_gdp + dln_adv_int_1, 4),
            }
        penalties_vs_34p5[str(lag)] = lag_block

    return {
        "n_particles_per_site": n_particles_per_site,
        "seed": seed,
        "lags_days": list(LAGS_DAYS),
        "static_sst": static_summary,
        "advected_sst_by_lag": {str(k): v for k, v in advected_by_lag.items()},
        "penalties_vs_34p5S": penalties_vs_34p5,
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    res = run_pillar2(n_particles_per_site=1000, seed=20140308)
    out = root / "results/pillar2_barnacle_sst_lag.json"
    out.write_text(json.dumps(res, indent=2))
    print(f"Wrote {out}")
    print("\n=== SUMMARY: Advected SST & Delta ln L vs 34.50S (interval [18,22]C, sigma=1.0C) ===")
    for lag in LAGS_DAYS:
        b = res["penalties_vs_34p5S"][str(lag)]
        t36 = b["targets"]["37.36S_0NM"]
        t65 = b["targets"]["37.65S_0NM"]
        td1 = b["targets"]["diamantina_rank1_37.65S_88.53E"]
        print(
            f"Lag {lag:2d}d | ref 34.5S={b['ref_34.50S_adv_sst_c']:.2f}C | "
            f"37.36S={t36['adv_sst_c']:.2f}C (dlnL={t36['delta_lnL_sst_adv_int18_22_s1p0']:+.3f}, LR={t36['lr_sst_adv_int18_22_s1p0']:.3f}, joint_LR={t36['joint_lr_soda_vs_34p5']:.3f}) | "
            f"37.65S={t65['adv_sst_c']:.2f}C (dlnL={t65['delta_lnL_sst_adv_int18_22_s1p0']:+.3f}, LR={t65['lr_sst_adv_int18_22_s1p0']:.3f}) | "
            f"Diam#1={td1['adv_sst_c']:.2f}C (dlnL={td1['delta_lnL_sst_adv_int18_22_s1p0']:+.3f}, LR={td1['lr_sst_adv_int18_22_s1p0']:.3f})"
        )
