"""Joint MH370 Debris-Drift + Lepas Barnacle SST/Isotope Calibration using real NOAA OISST v2.1."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from scipy.special import erf
import xarray as xr

# Import exact 7th-arc geometry and SODA/ASCAT ocean physics from mh370_drift_bayesian
DRIFT_REPO = Path("<LOCAL_DATA_DIR>")
if str(DRIFT_REPO) not in sys.path:
    sys.path.insert(0, str(DRIFT_REPO))

from src.config import ARC_LATS, ARC_LONS, EARTH_RADIUS_KM  # noqa: E402
from src.model_a_lagrangian import (  # noqa: E402
    DEG_PER_M_LAT,
    LEEWAY_PARAMS,
    SEC_PER_DAY,
    STOKES_COEFF,
    RegularGridField,
    compute_leeway_velocity,
    load_ocean_fields,
)

WORK_DIR = Path(__file__).resolve().parent
DATA_DIR = WORK_DIR / "data"
MONTHLY_NC = DATA_DIR / "oisst_v21_io_monthly_201403_201507.nc"
DAILY_NC = DATA_DIR / "oisst_v21_io_daily_201403_201507.nc"
DRIFT_RESULTS_JSON = DRIFT_REPO / "results" / "unblinded_results.json"

LAGS_DAYS = (0, 14, 30, 60)
SIGMAS_C = (1.0, 1.5)
KEY_ARC_LATS = (-28.0, -29.5, -30.0, -32.0, -33.5, -34.5, -35.0, -35.5, -37.5, -39.0)

# Equal-width 3-bin (1.5 deg) candidate bands centered on key 7th-Arc hypotheses
CANDIDATE_BANDS: Dict[str, Tuple[float, float]] = {
    "29S_30S": (-30.0, -29.0),
    "31p8S_32p2S": (-32.5, -31.5),
    "33p5S": (-34.0, -33.0),
    "34p5S_35p6S": (-35.5, -34.5),
    "37p36S": (-38.0, -37.0),
    "39S": (-39.5, -38.5),
}


def norm_cdf(x: np.ndarray | float) -> np.ndarray | float:
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=np.float64) / np.sqrt(2.0)))


def sst_interval_log_likelihood(
    sst_model: np.ndarray,
    t_low: float,
    t_high: float,
    sigma_eff: np.ndarray | float,
) -> np.ndarray:
    """Log-likelihood of observing earliest colonization SST in [t_low, t_high] with Gaussian error sigma_eff."""
    s = np.asarray(sigma_eff, dtype=np.float64)
    p = (norm_cdf((t_high - sst_model) / s) - norm_cdf((t_low - sst_model) / s)) / (t_high - t_low)
    return np.log(np.clip(p, 1e-300, None))


def sst_gaussian_log_likelihood(
    sst_model: np.ndarray,
    t_center: float,
    sigma_eff: np.ndarray | float,
) -> np.ndarray:
    """Gaussian log-likelihood centered at t_center with error sigma_eff."""
    s = np.asarray(sigma_eff, dtype=np.float64)
    return -0.5 * ((sst_model - t_center) / s) ** 2 - np.log(s * np.sqrt(2.0 * np.pi))


def sst_floor_log_likelihood(
    sst_model: np.ndarray,
    t_floor: float,
    sigma_eff: np.ndarray | float,
) -> np.ndarray:
    """Conservative ecological lower-bound likelihood P(T_true >= t_floor | sst_model, sigma_eff)."""
    s = np.asarray(sigma_eff, dtype=np.float64)
    p = norm_cdf((sst_model - t_floor) / s)
    return np.log(np.clip(p, 1e-300, None))


def normalize_log_posterior(log_like: np.ndarray) -> np.ndarray:
    ll = np.asarray(log_like, dtype=np.float64)
    m = float(np.max(ll))
    w = np.exp(ll - m)
    return w / float(np.sum(w))


def summarize_posterior(lats: np.ndarray, log_like: np.ndarray) -> dict:
    """Compute MAP, mean, SD, 90% equal-tailed CI, entropy, and candidate-band probabilities."""
    p = normalize_log_posterior(log_like)
    # lats are ordered -25.0 down to -40.0; sort ascending for CDF quantiles
    order = np.argsort(lats)
    l_asc = lats[order]
    p_asc = p[order]
    cdf = np.cumsum(p_asc)

    # Interpolate 5th and 95th percentiles on continuous bin edges
    edges = np.empty(len(l_asc) + 1)
    edges[1:-1] = 0.5 * (l_asc[:-1] + l_asc[1:])
    edges[0] = l_asc[0] - 0.5 * (l_asc[1] - l_asc[0])
    edges[-1] = l_asc[-1] + 0.5 * (l_asc[-1] - l_asc[-2])
    cdf_ext = np.concatenate([[0.0], cdf])
    ci90_low = float(np.interp(0.05, cdf_ext, edges))
    ci90_high = float(np.interp(0.95, cdf_ext, edges))

    map_idx = int(np.argmax(p))
    mean_lat = float(np.sum(lats * p))
    std_lat = float(np.sqrt(np.sum(((lats - mean_lat) ** 2) * p)))
    entropy_bits = float(-np.sum(np.where(p > 1e-300, p * np.log2(np.clip(p, 1e-300, None)), 0.0)))

    band_probs: Dict[str, float] = {}
    for bname, (lo, hi) in CANDIDATE_BANDS.items():
        mask = (lats >= lo - 1e-6) & (lats <= hi + 1e-6)
        band_probs[bname] = round(float(np.sum(p[mask])), 5)

    # Point-level log10 Bayes factors relative to 35.0S
    lat_to_ll = {round(float(lat), 2): float(ll) for lat, ll in zip(lats, log_like)}
    ref_ll = lat_to_ll[-35.0]
    bf_vs_35 = {
        f"{abs(lat):.1f}S": round((lat_to_ll[round(lat, 2)] - ref_ll) / np.log(10.0), 4)
        for lat in KEY_ARC_LATS
    }

    return {
        "map_lat": round(float(lats[map_idx]), 2),
        "mean_lat": round(mean_lat, 3),
        "std_lat": round(std_lat, 3),
        "ci90_low": round(ci90_low, 3),
        "ci90_high": round(ci90_high, 3),
        "ci90_width": round(ci90_high - ci90_low, 3),
        "entropy_bits": round(entropy_bits, 3),
        "band_probs": band_probs,
        "log10_bf_vs_35p0S": bf_vs_35,
        "posterior": [round(float(x), 6) for x in p],
        "log_likelihood": [round(float(x), 6) for x in log_like],
    }


def load_oisst_fields() -> Tuple[xr.Dataset, xr.Dataset, RegularGridField]:
    if not MONTHLY_NC.exists() or not DAILY_NC.exists():
        raise FileNotFoundError(
            f"Real NOAA OISST v2.1 files missing in {DATA_DIR}. Run fetch_oisst.py first."
        )
    ds_mon = xr.open_dataset(MONTHLY_NC)
    ds_day = xr.open_dataset(DAILY_NC)
    daily_field = RegularGridField(
        ds_day["lat"].values,
        ds_day["lon"].values,
        ds_day["sst"].values,
    )
    return ds_mon, ds_day, daily_field


def extract_static_arc7_sst(ds_mon: xr.Dataset, ds_day: xr.Dataset) -> dict:
    """Extract real NOAA OISST v2.1 monthly and daily-lag SST profiles along the 7th Arc."""
    lat_da = xr.DataArray(ARC_LATS, dims="arc")
    lon_da = xr.DataArray(ARC_LONS, dims="arc")

    mon_arc = ds_mon["sst"].interp(lat=lat_da, lon=lon_da, method="linear")
    sst_mar = mon_arc.sel(time="2014-03-01").values.astype(np.float64)
    sst_apr = mon_arc.sel(time="2014-04-01").values.astype(np.float64)
    sst_may = mon_arc.sel(time="2014-05-01").values.astype(np.float64)
    sst_mam = mon_arc.sel(time=slice("2014-03-01", "2014-05-01")).mean(dim="time").values.astype(np.float64)

    # Daily lag windows centered on 2014-03-08 + lag_days (+/- 3 days, 7-day window)
    # Time index 0 in ds_day is 2014-03-01 -> crash day 2014-03-08 is index 7
    day_arc = ds_day["sst"].interp(lat=lat_da, lon=lon_da, method="linear").values.astype(np.float64)
    crash_idx = 7  # 2014-03-08
    lag_profiles: Dict[int, Dict[str, np.ndarray]] = {}
    for lag in LAGS_DAYS:
        c = crash_idx + lag
        w = day_arc[max(0, c - 3) : min(day_arc.shape[0], c + 4), :]
        lag_profiles[lag] = {
            "mean": np.mean(w, axis=0),
            "std": np.std(w, axis=0),
            "center_date": str(ds_day["time"].values[c])[:10],
        }

    return {
        "arc_lats": ARC_LATS.tolist(),
        "arc_lons": [round(float(x), 3) for x in ARC_LONS],
        "march_2014": sst_mar,
        "april_2014": sst_apr,
        "may_2014": sst_may,
        "mar_may_2014_mean": sst_mam,
        "static_lags": lag_profiles,
    }


def simulate_advected_lag_sst(
    daily_field: RegularGridField,
    n_particles_per_lat: int = 500,
    seed: int = 20140308,
) -> Dict[int, Dict[str, np.ndarray]]:
    """Propagate high_flaperon particles from 7th Arc for 60 days using SODA 3.3.1 + ASCAT and sample real daily OISST."""
    fields = load_ocean_fields("soda_synoptic")
    u_curr = fields["u_soda"]
    v_curr = fields["v_soda"]
    u_wind = fields["u_wind"]
    v_wind = fields["v_wind"]
    kh_field = fields["kh"]

    rng = np.random.default_rng(seed)
    n_lats = len(ARC_LATS)
    n_tot = n_lats * n_particles_per_lat
    lat = np.repeat(ARC_LATS, n_particles_per_lat).astype(np.float64)
    lon = np.repeat(ARC_LONS, n_particles_per_lat).astype(np.float64)

    a_min, a_max, th_mean, th_std = LEEWAY_PARAMS["high_flaperon"]
    alpha_w = rng.uniform(a_min, a_max, size=n_tot)
    theta_rad = np.deg2rad(rng.normal(th_mean, th_std, size=n_tot))
    cos_th = np.cos(theta_rad)
    sin_th = np.sin(theta_rad)

    dt_days = 0.5
    dt_sec = dt_days * SEC_PER_DAY
    n_steps = int(max(LAGS_DAYS) / dt_days)
    crash_day_idx = 7  # 2014-03-08 in ds_day (starts 2014-03-01)

    out: Dict[int, Dict[str, np.ndarray]] = {}

    def record(lag_d: int) -> None:
        t_idx = crash_day_idx + lag_d
        sst_vals, wet = daily_field.interp2d(lat, lon, t_idx=t_idx)
        sst_2d = np.where(wet, sst_vals, np.nan).reshape(n_lats, n_particles_per_lat)
        lat_2d = lat.reshape(n_lats, n_particles_per_lat)
        lon_2d = lon.reshape(n_lats, n_particles_per_lat)
        out[lag_d] = {
            "mean_sst": np.nanmean(sst_2d, axis=1),
            "std_sst": np.nanstd(sst_2d, axis=1),
            "mean_lat": np.mean(lat_2d, axis=1),
            "mean_lon": np.mean(lon_2d, axis=1),
        }

    record(0)
    for step in range(1, n_steps + 1):
        t_days = (step - 0.5) * dt_days
        # SODA 3.3.1 starts 2014-03 (index 0), matching model_a_lagrangian.py:218
        months_elapsed = int((7.0 + t_days) // 30.4375)
        soda_idx = min(months_elapsed, u_curr.data_filled.shape[0] - 1)
        # ASCAT starts 2014-03-01 (index 0)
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
        # Keep particles in wet ocean cells
        _, wet_next = daily_field.interp2d(new_lat, new_lon, t_idx=crash_day_idx + int(step * dt_days))
        lat = np.where(wet_next, new_lat, lat)
        lon = np.where(wet_next, new_lon, lon)

        cur_day = step * dt_days
        if cur_day in LAGS_DAYS and int(cur_day) not in out:
            record(int(cur_day))

    return out


def extract_reunion_approach_sst(ds_mon: xr.Dataset) -> dict:
    """Verify real NOAA OISST v2.1 SSTs offshore of Reunion and along the WIO approach corridor (2014-03 to 2015-07)."""
    # Use wet ocean cells immediately surrounding Reunion (avoids land-mask NaN at island center)
    reunion_box = ds_mon["sst"].sel(lat=slice(-21.5, -20.5), lon=slice(55.0, 56.25)).mean(dim=("lat", "lon"), skipna=True)
    corridor = ds_mon["sst"].sel(lat=slice(-24.0, -20.0), lon=slice(55.0, 70.0)).mean(dim=("lat", "lon"), skipna=True)
    months = [str(t)[:7] for t in ds_mon["time"].values]
    return {
        "months": months,
        "reunion_offshore_sst_c": [round(float(x), 2) for x in reunion_box.values],
        "wio_corridor_20S_24S_55E_70E_sst_c": [round(float(x), 2) for x in corridor.values],
        "feb_jul_2015_reunion_range_c": [
            round(float(np.min(reunion_box.sel(time=slice("2015-02-01", "2015-07-01")).values)), 2),
            round(float(np.max(reunion_box.sel(time=slice("2015-02-01", "2015-07-01")).values)), 2),
        ],
    }


def run_full_analysis() -> dict:
    ds_mon, ds_day, daily_field = load_oisst_fields()
    static_sst = extract_static_arc7_sst(ds_mon, ds_day)
    advected_sst = simulate_advected_lag_sst(daily_field, n_particles_per_lat=500, seed=20140308)
    reunion_sst = extract_reunion_approach_sst(ds_mon)
    ds_mon.close()
    ds_day.close()

    with DRIFT_RESULTS_JSON.open() as f:
        drift_data = json.load(f)

    # Verify arc_lats exact alignment
    assert np.allclose(drift_data["arc_lats"], ARC_LATS), "ARC_LATS mismatch with drift_bayesian!"

    drift_models: Dict[str, np.ndarray] = {
        "A_soda_synoptic": np.asarray(drift_data["physics_ablations"]["A_soda_synoptic_beach"]["log_likelihood"]),
        "A_gdp_clim": np.asarray(drift_data["primary_conditional_wio"]["A_beach"]["log_likelihood"]),
        "B_undrogued": np.asarray(drift_data["physics_ablations"]["B_undrogued_only_beach"]["log_likelihood"]),
        "C_gyre_ig": np.asarray(drift_data["primary_conditional_wio"]["C_beach"]["log_likelihood"]),
    }

    drift_only_summaries = {
        mname: summarize_posterior(ARC_LATS, ll) for mname, ll in drift_models.items()
    }

    # Primary baseline: earliest colonization SST in [18, 22] C, lag = 14 days (advected & static), sigma_cal = 1.0 & 1.5 C
    sensitivity_grid: Dict[str, dict] = {}
    for mode in ("static_arc7", "advected_soda"):
        sensitivity_grid[mode] = {}
        for lag in LAGS_DAYS:
            if mode == "static_arc7":
                sst_vec = static_sst["static_lags"][lag]["mean"]
                disp_sd = static_sst["static_lags"][lag]["std"]
            else:
                sst_vec = advected_sst[lag]["mean_sst"]
                disp_sd = advected_sst[lag]["std_sst"]

            for sigma_c in SIGMAS_C:
                key = f"lag{lag}d_sig{sigma_c:.1f}C"
                sigma_eff = np.sqrt(sigma_c ** 2 + disp_sd ** 2)
                ll_sst = sst_interval_log_likelihood(sst_vec, 18.0, 22.0, sigma_eff)

                entry = {
                    "lag_days": lag,
                    "sigma_cal_c": sigma_c,
                    "mean_disp_sd_c": round(float(np.mean(disp_sd)), 3),
                    "sst_only": summarize_posterior(ARC_LATS, ll_sst),
                    "joint": {},
                }
                for mname, ll_drift in drift_models.items():
                    s_joint = summarize_posterior(ARC_LATS, ll_drift + ll_sst)
                    w_drift = drift_only_summaries[mname]["ci90_width"]
                    s_joint["ci90_width_reduction_pct"] = round(
                        100.0 * (w_drift - s_joint["ci90_width"]) / w_drift, 1
                    )
                    s_joint["mean_shift_deg"] = round(
                        s_joint["mean_lat"] - drift_only_summaries[mname]["mean_lat"], 3
                    )
                    entry["joint"][mname] = s_joint
                sensitivity_grid[mode][key] = entry

    # Alternative SST-likelihood ablations (at reference lag=14d advected, sigma_cal=1.5C)
    sst_14_adv = advected_sst[14]["mean_sst"]
    sd_14_adv = advected_sst[14]["std_sst"]
    sig_eff_ref = np.sqrt(1.5 ** 2 + sd_14_adv ** 2)
    ablation_ll = {
        "interval_18_22_sig1p5": sst_interval_log_likelihood(sst_14_adv, 18.0, 22.0, sig_eff_ref),
        "gaussian_20p0_sig1p5": sst_gaussian_log_likelihood(sst_14_adv, 20.0, sig_eff_ref),
        "gaussian_19p0_sig1p5": sst_gaussian_log_likelihood(sst_14_adv, 19.0, sig_eff_ref),
        "gaussian_21p0_sig1p5": sst_gaussian_log_likelihood(sst_14_adv, 21.0, sig_eff_ref),
        "gaussian_22p0_sig1p5": sst_gaussian_log_likelihood(sst_14_adv, 22.0, sig_eff_ref),
        "thermal_floor_18p0_only": sst_floor_log_likelihood(sst_14_adv, 18.0, sig_eff_ref),
    }
    likelihood_ablations = {}
    for aname, ll_sst in ablation_ll.items():
        likelihood_ablations[aname] = {
            "sst_only": summarize_posterior(ARC_LATS, ll_sst),
            "joint_A_soda_synoptic": summarize_posterior(ARC_LATS, drift_models["A_soda_synoptic"] + ll_sst),
            "joint_B_undrogued": summarize_posterior(ARC_LATS, drift_models["B_undrogued"] + ll_sst),
            "joint_C_gyre_ig": summarize_posterior(ARC_LATS, drift_models["C_gyre_ig"] + ll_sst),
        }

    # Build clean table of 7th-Arc SST profile
    arc7_profile = []
    for i, lat in enumerate(ARC_LATS):
        arc7_profile.append({
            "lat": round(float(lat), 2),
            "lon": round(float(ARC_LONS[i]), 3),
            "sst_2014_03": round(float(static_sst["march_2014"][i]), 2),
            "sst_2014_04": round(float(static_sst["april_2014"][i]), 2),
            "sst_2014_05": round(float(static_sst["may_2014"][i]), 2),
            "sst_2014_mam": round(float(static_sst["mar_may_2014_mean"][i]), 2),
            "sst_static_lag0d": round(float(static_sst["static_lags"][0]["mean"][i]), 2),
            "sst_static_lag14d": round(float(static_sst["static_lags"][14]["mean"][i]), 2),
            "sst_static_lag30d": round(float(static_sst["static_lags"][30]["mean"][i]), 2),
            "sst_static_lag60d": round(float(static_sst["static_lags"][60]["mean"][i]), 2),
            "sst_adv_lag14d_mean": round(float(advected_sst[14]["mean_sst"][i]), 2),
            "sst_adv_lag14d_sd": round(float(advected_sst[14]["std_sst"][i]), 2),
            "sst_adv_lag30d_mean": round(float(advected_sst[30]["mean_sst"][i]), 2),
            "sst_adv_lag30d_sd": round(float(advected_sst[30]["std_sst"][i]), 2),
            "sst_adv_lag60d_mean": round(float(advected_sst[60]["mean_sst"][i]), 2),
            "sst_adv_lag60d_sd": round(float(advected_sst[60]["std_sst"][i]), 2),
            "adv_lag60d_mean_lat": round(float(advected_sst[60]["mean_lat"][i]), 2),
        })

    results = {
        "metadata": {
            "privacy": "no social-media posts about MH370 until the owner's go-ahead",
            "sst_source": "NOAA/NCEI OISST v2.1 0.25-deg Daily & Monthly (real data, 2014-03 to 2015-07)",
            "barnacle_reference": "Al-Qattan, Herbert, Spero, McCarthy, McGeady, Tao, & Power (2023), AGU Advances 4(4), doi:10.1029/2023AV000915",
            "drift_source": str(DRIFT_RESULTS_JSON),
            "arc_lats": ARC_LATS.tolist(),
            "candidate_bands": {k: list(v) for k, v in CANDIDATE_BANDS.items()},
        },
        "arc7_sst_profile": arc7_profile,
        "reunion_approach_sst": reunion_sst,
        "drift_only": drift_only_summaries,
        "sensitivity_grid": sensitivity_grid,
        "likelihood_ablations": likelihood_ablations,
    }

    out_json = WORK_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"Wrote {out_json}")
    return results


if __name__ == "__main__":
    res = run_full_analysis()
    print("\n=== 7TH ARC MARCH-MAY 2014 REAL NOAA OISST v2.1 PROFILE (KEY LATS) ===")
    print(f"{'Lat':>6} {'Lon':>7} {'Mar14':>6} {'Apr14':>6} {'May14':>6} {'Lag0':>6} {'Adv14':>6} {'Adv30':>6} {'Adv60':>6}")
    for row in res["arc7_sst_profile"]:
        if row["lat"] in (-25.0, -28.0, -30.0, -32.0, -33.5, -34.5, -35.0, -35.5, -37.5, -39.0, -40.0):
            print(
                f"{row['lat']:6.1f} {row['lon']:7.2f} {row['sst_2014_03']:6.2f} "
                f"{row['sst_2014_04']:6.2f} {row['sst_2014_05']:6.2f} {row['sst_static_lag0d']:6.2f} "
                f"{row['sst_adv_lag14d_mean']:6.2f} {row['sst_adv_lag30d_mean']:6.2f} {row['sst_adv_lag60d_mean']:6.2f}"
            )
    print("\n=== JOINT POSTERIOR SUMMARY (A_soda_synoptic, [18-22 C] interval) ===")
    d0 = res["drift_only"]["A_soda_synoptic"]
    print(f"Drift-only:  MAP={d0['map_lat']:5.1f}  Mean={d0['mean_lat']:6.2f} +/- {d0['std_lat']:4.2f}  90%CI=[{d0['ci90_low']:.2f}, {d0['ci90_high']:.2f}] (W={d0['ci90_width']:.2f})")
    for mode in ("static_arc7", "advected_soda"):
        for key, val in res["sensitivity_grid"][mode].items():
            j = val["joint"]["A_soda_synoptic"]
            print(
                f"{mode:13s} {key:14s}: MAP={j['map_lat']:5.1f}  Mean={j['mean_lat']:6.2f} +/- {j['std_lat']:4.2f}  "
                f"90%CI=[{j['ci90_low']:.2f}, {j['ci90_high']:.2f}] (W={j['ci90_width']:.2f}, {j['ci90_width_reduction_pct']:+5.1f}%)"
            )
