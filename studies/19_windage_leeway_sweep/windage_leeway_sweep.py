"""2D CSIRO Windage x Leeway Sensitivity Sweep for MH370 Multi-Item Debris Drift.
Tests whether the Fork A (34.5S-35.6S) vs Zero-Loiter (37.36S) drift preference
holds across the entire physically measured CSIRO Griffin et al. (2017) windage x
leeway parameter envelope for the flaperon and flat honeycomb panels, jointly
combining:
  1. WIO multi-item arrival-time + location likelihood (SODA 3.3.1 + gap-filled
     ASCAT/NCEP R1 winds + NOAA GDP eddy diffusivity + hierarchical beaching delay).
  2. Zero-find Western Australia beach constraint weighted by real WA beach search
     effort subregions (Kimberley/Pilbara, Gascoyne/Mid-West, Perth/SW, South Coast).
  3. Real NOAA OISST v2.1 daily SST barnacle colonization likelihood (18-22 C,
     advected along each parameter point's own flaperon ensemble).
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
import json
import os
from pathlib import Path
import sys
import time
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.special import erf, logsumexp
import xarray as xr

# Upstream real-data repositories (read-only imports)
DRIFT_REPO = Path("<LOCAL_DATA_DIR>")
WA_REPO = Path("<LOCAL_DATA_DIR>")
SST_DIR = Path("../06_barnacle_sst_drift")
FILLED_ASCAT_NC = Path(
    "<LOCAL_DATA_DIR>"
)
OLD_ASCAT_NC = DRIFT_REPO / "data" / "ascat_wind_2014_2016.nc"
DAILY_OISST_NC = SST_DIR / "data" / "oisst_v21_io_daily_201403_201507.nc"

if str(DRIFT_REPO) not in sys.path:
    sys.path.insert(0, str(DRIFT_REPO))

from src.config import (  # noqa: E402
    ARC_LATS,
    ARC_LONS,
    COASTAL_REGIONS,
    DATA_DIR as DRIFT_DATA_DIR,
    EARTH_RADIUS_KM,
    MAX_DRIFT_DAYS,
    N_REGIONS,
    N_TIME_BINS,
    TIME_BIN_DAYS,
    get_real_debris_catalog,
)
from src.inference import (  # noqa: E402
    ForwardKernel,
    apply_beaching_delay_to_kernel,
    compute_posterior,
    debris_items_to_observations,
)
from src.model_a_lagrangian import (  # noqa: E402
    DEG_PER_M_LAT,
    KH_MAX,
    KH_MIN,
    LAGRANGIAN_TIMESCALE_SEC,
    SEC_PER_DAY,
    STOKES_COEFF,
    RegularGridField,
    compute_leeway_velocity,
)

# Import WA effort & geometry directly by module path to avoid src/ name clash
import importlib.util  # noqa: E402


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


_wa_geom = _load_module("wa_geometry", WA_REPO / "src" / "geometry.py")
_wa_effort = _load_module("wa_effort_model", WA_REPO / "src" / "effort_model.py")
CoastMask = _wa_geom.CoastMask
classify_wa_subregion = _wa_geom.classify_wa_subregion
WA_SUBREGION_EFFORT_MEDIAN = _wa_effort.WA_SUBREGION_EFFORT_MEDIAN
compute_region_weighted_r_eff = _wa_effort.compute_region_weighted_r_eff

# CSIRO Griffin et al. (2017) physical parameter sweep grids
# Convention: leeway_deg <= 0 means LEFT of wind in Southern Hemisphere
# (CCW rotation theta_ccw_deg = -leeway_deg >= 0 in Cartesian (u=East, v=North)).
FLAPERON_WINDAGE_PCT: Tuple[float, ...] = (0.8, 1.2, 1.6, 2.0, 2.5)
FLAPERON_LEEWAY_DEG: Tuple[float, ...] = (-25.0, -20.0, -15.0, -10.0, 0.0)
FLAT_PANEL_WINDAGE_PCT: Tuple[float, ...] = (0.0, 0.3, 0.6, 1.0)
FLAT_PANEL_LEEWAY_DEG: float = 0.0

# Equal-width 3-bin (1.5 deg) candidate bands on ARC_LATS (0.5 deg grid)
FORK_A_BAND = (-35.5, -34.5)       # 34.5S, 35.0S, 35.5S
ZERO_LOITER_BAND = (-38.0, -37.0)  # 37.0S, 37.5S, 38.0S (centered on 37.36S)
EXACT_FORK_A_LAT = -35.0
EXACT_ZERO_LOITER_LAT = -37.36

WORK_DIR = Path(__file__).resolve().parent


def csiro_leeway_to_ccw_rad(leeway_deg: float) -> float:
    """Convert CSIRO SH leeway angle (negative = left of wind) to Cartesian CCW radians.

    In (u=East, v=North), rotating counter-clockwise (positive theta_ccw) deflects
    a wind vector (uw, vw) to the LEFT when looking downwind:
      (uw, vw) x (u_lee, v_lee) = alpha * |w|^2 * sin(theta_ccw) > 0 for leeway_deg < 0.
    """
    return float(np.deg2rad(-leeway_deg))


def norm_cdf(x: np.ndarray | float) -> np.ndarray | float:
    return 0.5 * (1.0 + erf(np.asarray(x, dtype=np.float64) / np.sqrt(2.0)))


def sst_interval_log_likelihood(
    sst_model: np.ndarray,
    t_low: float = 18.0,
    t_high: float = 22.0,
    sigma_eff: np.ndarray | float = 1.5,
) -> np.ndarray:
    """Log-likelihood of observing earliest barnacle colonization SST in [t_low, t_high]."""
    s = np.asarray(sigma_eff, dtype=np.float64)
    p = (norm_cdf((t_high - sst_model) / s) - norm_cdf((t_low - sst_model) / s)) / (t_high - t_low)
    return np.log(np.clip(p, 1e-300, None))


def load_sweep_fields(wind_nc_path: Path) -> Tuple[Dict[str, RegularGridField], CoastMask, RegularGridField]:
    """Load real SODA 3.3.1 currents, NOAA GDP climatology & variance, wind field, WA coast mask, and daily OISST."""
    with xr.open_dataset(DRIFT_DATA_DIR / "gdp_monthlymeans.nc") as ds:
        lats = ds["latitude"].values
        lons = ds["longitude"].values
        u_gdp = np.transpose(ds["U"].values, (0, 2, 1))
        v_gdp = np.transpose(ds["V"].values, (0, 2, 1))

    with xr.open_dataset(DRIFT_DATA_DIR / "gdp_variance.nc") as ds:
        lats_v = ds["latitude"].values
        lons_v = ds["longitude"].values
        up2 = np.transpose(ds["Up2bar"].values, (1, 0))
        vp2 = np.transpose(ds["Vp2bar"].values, (1, 0))
        kh = np.clip(LAGRANGIAN_TIMESCALE_SEC * 0.5 * (up2 + vp2), KH_MIN, KH_MAX)
        med_kh = float(np.nanmedian(kh))
        kh = np.where(np.isfinite(kh), kh, med_kh)

    with xr.open_dataset(wind_nc_path) as ds:
        lats_w = ds["latitude"].values
        lons_w = ds["longitude"].values
        uw = ds["x_wind"].values
        vw = ds["y_wind"].values
        if uw.ndim == 4:
            uw = uw[:, 0, :, :]
            vw = vw[:, 0, :, :]

    with xr.open_dataset(DRIFT_DATA_DIR / "soda_surface_2014_2015.nc") as ds:
        lats_s = ds["latitude"].values
        lons_s = ds["longitude"].values
        u_s = ds["u"].values[:, 0, :, :]
        v_s = ds["v"].values[:, 0, :, :]

    fields = {
        "u_clim": RegularGridField(lats, lons, u_gdp),
        "v_clim": RegularGridField(lats, lons, v_gdp),
        "kh": RegularGridField(lats_v, lons_v, kh),
        "u_wind": RegularGridField(lats_w, lons_w, uw),
        "v_wind": RegularGridField(lats_w, lons_w, vw),
        "u_soda": RegularGridField(lats_s, lons_s, u_s),
        "v_soda": RegularGridField(lats_s, lons_s, v_s),
    }

    coast_mask = CoastMask(str(DRIFT_DATA_DIR / "gdp_monthlymeans.nc"), buffer_cells=2)

    with xr.open_dataset(DAILY_OISST_NC) as ds_day:
        daily_sst = RegularGridField(
            ds_day["lat"].values,
            ds_day["lon"].values,
            ds_day["sst"].values,
        )

    return fields, coast_mask, daily_sst


@dataclass
class GridRunOutput:
    tag: str
    item_type: str  # "flaperon" or "flat_panel"
    windage_pct: float
    leeway_deg: float
    stokes_coeff: float
    wind_source: str
    n_particles_per_lat: int
    wio_probs: np.ndarray            # (31, 7, 220) smoothed arrival probabilities
    n_wa_by_lat: np.ndarray          # (31,) integer WA beaching counts
    n_wio_by_lat: np.ndarray         # (31,) integer WIO beaching counts
    wa_subregion_counts: np.ndarray  # (31, 4) counts in WA subregions 1..4
    sst_lag0_mean: np.ndarray        # (31,)
    sst_lag14_mean: np.ndarray       # (31,)
    sst_lag14_sd: np.ndarray         # (31,)
    sst_lag30_mean: np.ndarray       # (31,)
    sst_lag30_sd: np.ndarray         # (31,)


# Process-local cached fields for ProcessPoolExecutor workers
_WORKER_CACHE: Dict[str, Tuple[Dict[str, RegularGridField], CoastMask, RegularGridField]] = {}


def _get_worker_fields(wind_nc_str: str):
    if wind_nc_str not in _WORKER_CACHE:
        _WORKER_CACHE[wind_nc_str] = load_sweep_fields(Path(wind_nc_str))
    return _WORKER_CACHE[wind_nc_str]


def simulate_parameter_point(
    tag: str,
    item_type: str,
    windage_pct: float,
    leeway_deg: float,
    stokes_coeff: float,
    wind_nc_str: str,
    n_particles_per_lat: int = 2000,
    p_beach_per_day: float = 0.15,
    smooth_sigma_days: float = 15.0,
    seed: int = 20140308,
) -> GridRunOutput:
    """Run Heun/RK2 Lagrangian SDE for one exact (windage_pct, leeway_deg) grid point."""
    fields, coast_mask, daily_sst = _get_worker_fields(wind_nc_str)

    n_lat = len(ARC_LATS)
    n_tot = n_lat * n_particles_per_lat
    dt_sec = SEC_PER_DAY

    r_lat_min = np.array([r.lat_min for r in COASTAL_REGIONS])
    r_lat_max = np.array([r.lat_max for r in COASTAL_REGIONS])
    r_lon_min = np.array([r.lon_min for r in COASTAL_REGIONS])
    r_lon_max = np.array([r.lon_max for r in COASTAL_REGIONS])

    rng = np.random.default_rng(seed)
    lat_idx_of_p = np.repeat(np.arange(n_lat, dtype=np.int32), n_particles_per_lat)
    lat = ARC_LATS[lat_idx_of_p].astype(np.float64) + rng.normal(0.0, 0.15, size=n_tot)
    lon = ARC_LONS[lat_idx_of_p].astype(np.float64) + rng.normal(0.0, 0.15, size=n_tot)
    active = np.ones(n_tot, dtype=np.bool_)

    alpha_w = float(windage_pct) / 100.0
    theta_ccw = csiro_leeway_to_ccw_rad(leeway_deg)
    cos_th = float(np.cos(theta_ccw))
    sin_th = float(np.sin(theta_ccw))

    n_wind_months = fields["u_wind"].data_filled.shape[0]
    n_soda_months = fields["u_soda"].data_filled.shape[0]

    counts = np.zeros((n_lat, N_REGIONS, N_TIME_BINS), dtype=np.float64)
    n_wa_by_lat = np.zeros(n_lat, dtype=np.int64)
    n_wio_by_lat = np.zeros(n_lat, dtype=np.int64)
    wa_sub_counts = np.zeros((n_lat, 4), dtype=np.int64)

    crash_day_idx = 7  # 2014-03-08 in daily OISST (starts 2014-03-01)
    sst_snapshots: Dict[int, Tuple[np.ndarray, np.ndarray]] = {}

    def record_sst(lag_day: int) -> None:
        t_idx = crash_day_idx + lag_day
        vals, wet = daily_sst.interp2d(lat, lon, t_idx=t_idx)
        arr = np.where(wet, vals, np.nan).reshape(n_lat, n_particles_per_lat)
        sst_snapshots[lag_day] = (np.nanmean(arr, axis=1), np.nanstd(arr, axis=1))

    record_sst(0)

    for day in range(MAX_DRIFT_DAYS):
        if not np.any(active):
            break
        idx_act = np.flatnonzero(active)
        la = lat[idx_act]
        lo = lon[idx_act]

        months_elapsed = int((day + 7) // 30.4375)
        clim_m = (2 + months_elapsed) % 12
        wind_m = min(months_elapsed, n_wind_months - 1)

        def get_vel(la_q: np.ndarray, lo_q: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
            if months_elapsed < n_soda_months:
                uc, _ = fields["u_soda"].interp2d(la_q, lo_q, t_idx=months_elapsed)
                vc, _ = fields["v_soda"].interp2d(la_q, lo_q, t_idx=months_elapsed)
            else:
                uc, _ = fields["u_clim"].interp2d(la_q, lo_q, t_idx=clim_m)
                vc, _ = fields["v_clim"].interp2d(la_q, lo_q, t_idx=clim_m)
            uw, wet_w = fields["u_wind"].interp2d(la_q, lo_q, t_idx=wind_m)
            vw, _ = fields["v_wind"].interp2d(la_q, lo_q, t_idx=wind_m)
            uw = np.where(wet_w, uw, 0.0)
            vw = np.where(wet_w, vw, 0.0)

            u_lee, v_lee = compute_leeway_velocity(uw, vw, alpha_w, cos_th, sin_th)
            u_tot = uc + stokes_coeff * uw + u_lee
            v_tot = vc + stokes_coeff * vw + v_lee
            return u_tot, v_tot

        # Heun / RK2 advection step
        u1, v1 = get_vel(la, lo)
        cos_la = np.maximum(np.cos(np.deg2rad(la)), 0.15)
        la_pred = la + v1 * dt_sec * DEG_PER_M_LAT
        lo_pred = lo + u1 * dt_sec * DEG_PER_M_LAT / cos_la

        u2, v2 = get_vel(la_pred, lo_pred)
        u_mid = 0.5 * (u1 + u2)
        v_mid = 0.5 * (v1 + v2)

        # Spatially varying eddy diffusion (Euler-Maruyama)
        kh_vals, _ = fields["kh"].interp2d(la, lo)
        sigma_m = np.sqrt(2.0 * kh_vals * dt_sec)
        dlat_diff = rng.standard_normal(len(idx_act)) * sigma_m * DEG_PER_M_LAT
        dlon_diff = rng.standard_normal(len(idx_act)) * sigma_m * DEG_PER_M_LAT / cos_la

        la_new = la + v_mid * dt_sec * DEG_PER_M_LAT + dlat_diff
        lo_new = lo + u_mid * dt_sec * DEG_PER_M_LAT / cos_la + dlon_diff

        out_dom = (la_new < -51.5) | (la_new > 9.5) | (lo_new < 10.5) | (lo_new > 124.5)
        _, is_wet_new = fields["u_clim"].interp2d(la_new, lo_new, t_idx=clim_m)

        t_bin = day // TIME_BIN_DAYS
        captured = np.zeros(len(idx_act), dtype=np.bool_)

        # 1) Check WIO coastal capture boxes (exact mh370_drift_bayesian boxes)
        for r_i in range(N_REGIONS):
            in_r = (
                (~captured)
                & (la_new >= r_lat_min[r_i])
                & (la_new <= r_lat_max[r_i])
                & (lo_new >= r_lon_min[r_i])
                & (lo_new <= r_lon_max[r_i])
            )
            if np.any(in_r):
                hits = in_r & ((~is_wet_new) | (rng.random(len(idx_act)) < p_beach_per_day))
                if np.any(hits):
                    captured |= hits
                    lat_ids = lat_idx_of_p[idx_act[hits]]
                    np.add.at(counts[:, r_i, t_bin], lat_ids, 1.0)
                    np.add.at(n_wio_by_lat, lat_ids, 1)

        # 2) Check Western Australia coastal stranding (exact CoastMask from mh370_wa_beach_effort)
        in_wa_zone = (~captured) & (~out_dom) & (lo_new >= 112.0) & (lo_new <= 125.5) & (la_new >= -36.5) & (la_new <= -13.5)
        if np.any(in_wa_zone):
            wa_idx = np.flatnonzero(in_wa_zone)
            is_wa = coast_mask.is_wa_coast(la_new[wa_idx], lo_new[wa_idx])
            if np.any(is_wa):
                wa_cand = wa_idx[is_wa]
                wa_hits_local = (~is_wet_new[wa_cand]) | (rng.random(len(wa_cand)) < p_beach_per_day)
                if np.any(wa_hits_local):
                    wa_hit_idx = wa_cand[wa_hits_local]
                    captured[wa_hit_idx] = True
                    lat_ids = lat_idx_of_p[idx_act[wa_hit_idx]]
                    np.add.at(n_wa_by_lat, lat_ids, 1)
                    subs = classify_wa_subregion(la_new[wa_hit_idx], lo_new[wa_hit_idx])
                    for lid, sc in zip(lat_ids, subs):
                        if 1 <= sc <= 4:
                            wa_sub_counts[lid, sc - 1] += 1

        # Rollback non-captured land collisions
        keep_old = (~captured) & (~out_dom) & (~is_wet_new)
        lat[idx_act] = np.where(keep_old, la, la_new)
        lon[idx_act] = np.where(keep_old, lo, lo_new)
        active[idx_act[captured | out_dom]] = False

        if day + 1 in (14, 30):
            record_sst(day + 1)

    probs = counts / float(n_particles_per_lat)
    if smooth_sigma_days > 0.0:
        sigma_bins = smooth_sigma_days / TIME_BIN_DAYS
        probs = gaussian_filter1d(probs, sigma=sigma_bins, axis=2, mode="nearest")
        probs = np.maximum(probs, 0.0)

    return GridRunOutput(
        tag=tag,
        item_type=item_type,
        windage_pct=windage_pct,
        leeway_deg=leeway_deg,
        stokes_coeff=stokes_coeff,
        wind_source=Path(wind_nc_str).name,
        n_particles_per_lat=n_particles_per_lat,
        wio_probs=probs,
        n_wa_by_lat=n_wa_by_lat,
        n_wio_by_lat=n_wio_by_lat,
        wa_subregion_counts=wa_sub_counts,
        sst_lag0_mean=sst_snapshots[0][0],
        sst_lag14_mean=sst_snapshots[14][0],
        sst_lag14_sd=sst_snapshots[14][1],
        sst_lag30_mean=sst_snapshots[30][0],
        sst_lag30_sd=sst_snapshots[30][1],
    )


def compute_wa_zero_find_ll(
    n_total: int,
    n_wa_by_lat: np.ndarray,
    n_wio_by_lat: np.ndarray,
    wa_sub_counts: np.ndarray,
    k_wio: int,
    n_mc: int = 1500,
    seed: int = 20261214,
) -> Tuple[np.ndarray, np.ndarray]:
    """Compute hierarchical Bayesian zero-WA-find log-likelihood P(k_wa=0 | k_wio, phi_k).

    Uses exact WA subregion effort weighting (Perth/SW=2.5, Gascoyne=0.8, South Coast=0.7,
    Kimberley/Pilbara=0.25) as the LogNormal median R_eff with log_sigma=0.97, and
    Jeffreys Dirichlet(0.5, 0.5, 0.5) for finite-sample (p_wa, p_wio, p_other).
    """
    rng = np.random.default_rng(seed)
    n_lat = len(n_wa_by_lat)
    log_ml = np.zeros(n_lat, dtype=np.float64)
    r_eff_vec = np.ones(n_lat, dtype=np.float64)

    for bi in range(n_lat):
        sub_dict = {k + 1: float(wa_sub_counts[bi, k]) for k in range(4)}
        r_eff = compute_region_weighted_r_eff(sub_dict)
        r_eff_vec[bi] = r_eff

        n_wa = int(n_wa_by_lat[bi])
        n_wio = int(n_wio_by_lat[bi])
        n_other = max(n_total - n_wa - n_wio, 0)
        alpha = np.array([n_wa + 0.5, n_wio + 0.5, n_other + 0.5], dtype=np.float64)
        draws = rng.dirichlet(alpha, size=n_mc)
        rho = draws[:, 0] / np.maximum(draws[:, 1], 1e-12)

        r_draws = np.exp(rng.normal(np.log(r_eff), 0.97, size=n_mc))
        q_wa = np.clip((r_draws * rho) / (1.0 + r_draws * rho), 1e-12, 1.0 - 1e-12)
        # k_wa = 0 out of k_tot = k_wio trials -> log((1 - q_wa)^k_wio)
        ll_draws = float(k_wio) * np.log(1.0 - q_wa)
        log_ml[bi] = float(logsumexp(ll_draws) - np.log(n_mc))

    return log_ml, r_eff_vec


def compare_fork_a_vs_3736(log_lik: np.ndarray) -> dict:
    """Compare Fork A (34.5S-35.6S) vs Zero-Loiter (37.36S) using band & exact-point Bayes factors."""
    ll = np.asarray(log_lik, dtype=np.float64)
    post = np.exp(ll - logsumexp(ll))

    fork_a_mask = (ARC_LATS >= FORK_A_BAND[0] - 1e-6) & (ARC_LATS <= FORK_A_BAND[1] + 1e-6)
    zl_mask = (ARC_LATS >= ZERO_LOITER_BAND[0] - 1e-6) & (ARC_LATS <= ZERO_LOITER_BAND[1] + 1e-6)
    p_fork_a = float(np.sum(post[fork_a_mask]))
    p_zl = float(np.sum(post[zl_mask]))

    ln10 = np.log(10.0)
    log10_bf_band = float((logsumexp(ll[fork_a_mask]) - logsumexp(ll[zl_mask])) / ln10)

    # Exact interpolated point comparison: -35.0S vs -37.36S
    order = np.argsort(ARC_LATS)
    lats_asc = ARC_LATS[order]
    ll_asc = ll[order]
    ll_35p0 = float(np.interp(EXACT_FORK_A_LAT, lats_asc, ll_asc))
    ll_37p36 = float(np.interp(EXACT_ZERO_LOITER_LAT, lats_asc, ll_asc))
    log10_bf_point = float((ll_35p0 - ll_37p36) / ln10)

    map_lat = float(ARC_LATS[int(np.argmax(ll))])
    mean_lat = float(np.sum(ARC_LATS * post))
    std_lat = float(np.sqrt(np.sum(((ARC_LATS - mean_lat) ** 2) * post)))

    return {
        "map_lat": round(map_lat, 2),
        "mean_lat": round(mean_lat, 3),
        "std_lat": round(std_lat, 3),
        "p_fork_a_band": round(p_fork_a, 5),
        "p_3736_band": round(p_zl, 5),
        "log10_bf_band_fork_a_vs_3736": round(log10_bf_band, 4),
        "bf_band_fork_a_vs_3736": round(float(10.0 ** np.clip(log10_bf_band, -50, 50)), 4),
        "log10_bf_point_35p0_vs_37p36": round(log10_bf_point, 4),
        "fork_a_wins_band": bool(log10_bf_band > 0.0),
        "fork_a_wins_point": bool(log10_bf_point > 0.0),
    }


def evaluate_joint_grid(
    flaperon_runs: Dict[Tuple[float, float], GridRunOutput],
    flat_runs: Dict[float, GridRunOutput],
    catalog_subset: str = "primary",
    sst_lag: int = 14,
    sst_sigma_cal: float = 1.5,
) -> dict:
    """Evaluate all 25 flaperon x 4 flat-panel = 100 parameter combinations."""
    items = get_real_debris_catalog(catalog_subset)
    # Map D01 -> "flaperon", all other items -> "flat_panel"
    obs = []
    n_flap = 0
    n_flat = 0
    for d in items:
        cls = "flaperon" if d.item_id == "D01" else "flat_panel"
        if cls == "flaperon":
            n_flap += 1
        else:
            n_flat += 1
        r_idx = [r.name for r in COASTAL_REGIONS].index(d.region)
        t_idx = int(np.clip(int(d.dt_days // TIME_BIN_DAYS), 0, N_TIME_BINS - 1))
        obs.append((r_idx, t_idx, cls))

    # Pre-convolve beaching delay and precompute WA zero-find LL + SST LL per run
    flap_delayed: Dict[Tuple[float, float], np.ndarray] = {}
    flap_wa_ll: Dict[Tuple[float, float], np.ndarray] = {}
    flap_sst_ll: Dict[Tuple[float, float], np.ndarray] = {}
    for key, run in flaperon_runs.items():
        k_raw = ForwardKernel(name=run.tag, probs_by_class={"flaperon": run.wio_probs}, metadata={})
        k_del = apply_beaching_delay_to_kernel(k_raw, sigma_log_beta=0.6)
        flap_delayed[key] = k_del.probs_by_class["flaperon"]
        wa_ll, _ = compute_wa_zero_find_ll(
            run.n_particles_per_lat,
            run.n_wa_by_lat,
            run.n_wio_by_lat,
            run.wa_subregion_counts,
            k_wio=n_flap,
            seed=20261214 + int(key[0] * 100) + int(abs(key[1]) * 10),
        )
        flap_wa_ll[key] = wa_ll
        sst_m = run.sst_lag14_mean if sst_lag == 14 else run.sst_lag30_mean
        sst_s = run.sst_lag14_sd if sst_lag == 14 else run.sst_lag30_sd
        sig_eff = np.sqrt(sst_sigma_cal ** 2 + np.nan_to_num(sst_s, nan=0.5) ** 2)
        flap_sst_ll[key] = sst_interval_log_likelihood(sst_m, 18.0, 22.0, sig_eff)

    flat_delayed: Dict[float, np.ndarray] = {}
    flat_wa_ll: Dict[float, np.ndarray] = {}
    for w_p, run in flat_runs.items():
        k_raw = ForwardKernel(name=run.tag, probs_by_class={"flat_panel": run.wio_probs}, metadata={})
        k_del = apply_beaching_delay_to_kernel(k_raw, sigma_log_beta=0.6)
        flat_delayed[w_p] = k_del.probs_by_class["flat_panel"]
        wa_ll, _ = compute_wa_zero_find_ll(
            run.n_particles_per_lat,
            run.n_wa_by_lat,
            run.n_wio_by_lat,
            run.wa_subregion_counts,
            k_wio=n_flat,
            seed=20261299 + int(w_p * 100),
        )
        flat_wa_ll[w_p] = wa_ll

    grid_records = []
    for w_f in FLAPERON_WINDAGE_PCT:
        for lee_f in FLAPERON_LEEWAY_DEG:
            f_key = (w_f, lee_f)
            for w_p in FLAT_PANEL_WINDAGE_PCT:
                k_joint = ForwardKernel(
                    name=f"f{w_f:.1f}_{lee_f:+.0f}_p{w_p:.1f}",
                    probs_by_class={
                        "flaperon": flap_delayed[f_key],
                        "flat_panel": flat_delayed[w_p],
                    },
                    metadata={},
                )
                post_wio = compute_posterior(k_joint, obs, mode="conditional_wio", pi_bg=0.08)
                ll_wio = post_wio.log_likelihood
                ll_wa = flap_wa_ll[f_key] + flat_wa_ll[w_p]
                ll_sst = flap_sst_ll[f_key]
                ll_wio_wa = ll_wio + ll_wa
                ll_wio_sst = ll_wio + ll_sst
                ll_total = ll_wio + ll_wa + ll_sst

                grid_records.append({
                    "flaperon_windage_pct": w_f,
                    "flaperon_leeway_deg": lee_f,
                    "flat_panel_windage_pct": w_p,
                    "wio_only": compare_fork_a_vs_3736(ll_wio),
                    "wio_plus_wa": compare_fork_a_vs_3736(ll_wio_wa),
                    "wio_plus_sst": compare_fork_a_vs_3736(ll_wio_sst),
                    "full_joint": compare_fork_a_vs_3736(ll_total),
                })

    def summarize_component(comp: str) -> dict:
        n_tot = len(grid_records)
        wins_band = sum(1 for r in grid_records if r[comp]["fork_a_wins_band"])
        wins_pt = sum(1 for r in grid_records if r[comp]["fork_a_wins_point"])
        bfs_band = [r[comp]["log10_bf_band_fork_a_vs_3736"] for r in grid_records]
        bfs_pt = [r[comp]["log10_bf_point_35p0_vs_37p36"] for r in grid_records]
        maps = [r[comp]["map_lat"] for r in grid_records]
        worst_idx = int(np.argmin(bfs_band))
        best_idx = int(np.argmax(bfs_band))
        return {
            "n_grid_points": n_tot,
            "fork_a_wins_band_count": wins_band,
            "fork_a_wins_band_pct": round(100.0 * wins_band / n_tot, 2),
            "fork_a_wins_point_count": wins_pt,
            "fork_a_wins_point_pct": round(100.0 * wins_pt / n_tot, 2),
            "log10_bf_band_min": round(float(np.min(bfs_band)), 4),
            "log10_bf_band_median": round(float(np.median(bfs_band)), 4),
            "log10_bf_band_max": round(float(np.max(bfs_band)), 4),
            "bf_band_min": round(float(10.0 ** np.min(bfs_band)), 4),
            "bf_band_median": round(float(10.0 ** np.median(bfs_band)), 4),
            "bf_band_max": round(float(10.0 ** np.max(bfs_band)), 4),
            "log10_bf_point_min": round(float(np.min(bfs_pt)), 4),
            "log10_bf_point_median": round(float(np.median(bfs_pt)), 4),
            "log10_bf_point_max": round(float(np.max(bfs_pt)), 4),
            "map_lat_min": round(float(np.min(maps)), 2),
            "map_lat_median": round(float(np.median(maps)), 2),
            "map_lat_max": round(float(np.max(maps)), 2),
            "worst_case_for_fork_a": {
                "flaperon_windage_pct": grid_records[worst_idx]["flaperon_windage_pct"],
                "flaperon_leeway_deg": grid_records[worst_idx]["flaperon_leeway_deg"],
                "flat_panel_windage_pct": grid_records[worst_idx]["flat_panel_windage_pct"],
                "log10_bf_band": grid_records[worst_idx][comp]["log10_bf_band_fork_a_vs_3736"],
                "log10_bf_point": grid_records[worst_idx][comp]["log10_bf_point_35p0_vs_37p36"],
                "map_lat": grid_records[worst_idx][comp]["map_lat"],
            },
            "best_case_for_fork_a": {
                "flaperon_windage_pct": grid_records[best_idx]["flaperon_windage_pct"],
                "flaperon_leeway_deg": grid_records[best_idx]["flaperon_leeway_deg"],
                "flat_panel_windage_pct": grid_records[best_idx]["flat_panel_windage_pct"],
                "log10_bf_band": grid_records[best_idx][comp]["log10_bf_band_fork_a_vs_3736"],
                "log10_bf_point": grid_records[best_idx][comp]["log10_bf_point_35p0_vs_37p36"],
                "map_lat": grid_records[best_idx][comp]["map_lat"],
            },
        }

    return {
        "catalog_subset": catalog_subset,
        "n_items": len(items),
        "sst_lag_days": sst_lag,
        "sst_sigma_cal_c": sst_sigma_cal,
        "summary": {
            "wio_only": summarize_component("wio_only"),
            "wio_plus_wa": summarize_component("wio_plus_wa"),
            "wio_plus_sst": summarize_component("wio_plus_sst"),
            "full_joint": summarize_component("full_joint"),
        },
        "grid": grid_records,
    }


def run_sweep_ensemble(
    stokes_coeff: float,
    wind_nc: Path,
    n_particles_per_lat: int = 2000,
    max_workers: int = 10,
) -> Tuple[Dict[Tuple[float, float], GridRunOutput], Dict[float, GridRunOutput]]:
    """Run all 25 flaperon + 4 flat-panel Lagrangian ensembles in parallel."""
    jobs = []
    seed_base = 20140308 if stokes_coeff > 0 else 20140999
    idx = 0
    for w_f in FLAPERON_WINDAGE_PCT:
        for lee_f in FLAPERON_LEEWAY_DEG:
            idx += 1
            jobs.append((
                f"flaperon_w{w_f:.1f}_l{lee_f:+.0f}_s{stokes_coeff:.3f}",
                "flaperon",
                w_f,
                lee_f,
                stokes_coeff,
                str(wind_nc),
                n_particles_per_lat,
                seed_base + idx * 17,
            ))
    for w_p in FLAT_PANEL_WINDAGE_PCT:
        idx += 1
        jobs.append((
            f"flat_w{w_p:.1f}_l0_s{stokes_coeff:.3f}",
            "flat_panel",
            w_p,
            FLAT_PANEL_LEEWAY_DEG,
            stokes_coeff,
            str(wind_nc),
            n_particles_per_lat,
            seed_base + idx * 17,
        ))

    flaperon_runs: Dict[Tuple[float, float], GridRunOutput] = {}
    flat_runs: Dict[float, GridRunOutput] = {}

    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futs = {
            pool.submit(
                simulate_parameter_point,
                tag=j[0],
                item_type=j[1],
                windage_pct=j[2],
                leeway_deg=j[3],
                stokes_coeff=j[4],
                wind_nc_str=j[5],
                n_particles_per_lat=j[6],
                seed=j[7],
            ): j
            for j in jobs
        }
        for fut in as_completed(futs):
            res = fut.result()
            if res.item_type == "flaperon":
                flaperon_runs[(res.windage_pct, res.leeway_deg)] = res
            else:
                flat_runs[res.windage_pct] = res

    return flaperon_runs, flat_runs


def run_old_ascat_diagnostic(n_particles_per_lat: int = 2000) -> dict:
    """Quantify how much the corrupt April/May 2014 ASCAT wind file shifted the nominal CSIRO point."""
    nominal_f_w, nominal_f_l, nominal_p_w = 1.6, -20.0, 0.3
    out = {}
    for label, wpath in (("gap_filled_ascat_ncep", FILLED_ASCAT_NC), ("old_corrupt_ascat", OLD_ASCAT_NC)):
        r_f = simulate_parameter_point(
            tag=f"diag_{label}_flap",
            item_type="flaperon",
            windage_pct=nominal_f_w,
            leeway_deg=nominal_f_l,
            stokes_coeff=STOKES_COEFF,
            wind_nc_str=str(wpath),
            n_particles_per_lat=n_particles_per_lat,
            seed=20140308,
        )
        r_p = simulate_parameter_point(
            tag=f"diag_{label}_flat",
            item_type="flat_panel",
            windage_pct=nominal_p_w,
            leeway_deg=0.0,
            stokes_coeff=STOKES_COEFF,
            wind_nc_str=str(wpath),
            n_particles_per_lat=n_particles_per_lat,
            seed=20140399,
        )
        # Evaluate on primary N=10
        items = get_real_debris_catalog("primary")
        obs = []
        for d in items:
            cls = "flaperon" if d.item_id == "D01" else "flat_panel"
            r_idx = [r.name for r in COASTAL_REGIONS].index(d.region)
            t_idx = int(np.clip(int(d.dt_days // TIME_BIN_DAYS), 0, N_TIME_BINS - 1))
            obs.append((r_idx, t_idx, cls))

        k_raw = ForwardKernel(
            name=label,
            probs_by_class={"flaperon": r_f.wio_probs, "flat_panel": r_p.wio_probs},
            metadata={},
        )
        k_del = apply_beaching_delay_to_kernel(k_raw, sigma_log_beta=0.6)
        ll_wio = compute_posterior(k_del, obs, mode="conditional_wio", pi_bg=0.08).log_likelihood
        ll_wa_f, _ = compute_wa_zero_find_ll(
            n_particles_per_lat, r_f.n_wa_by_lat, r_f.n_wio_by_lat, r_f.wa_subregion_counts, k_wio=1, seed=20261214
        )
        ll_wa_p, _ = compute_wa_zero_find_ll(
            n_particles_per_lat, r_p.n_wa_by_lat, r_p.n_wio_by_lat, r_p.wa_subregion_counts, k_wio=9, seed=20261299
        )
        sig_eff = np.sqrt(1.5 ** 2 + np.nan_to_num(r_f.sst_lag14_sd, nan=0.5) ** 2)
        ll_sst = sst_interval_log_likelihood(r_f.sst_lag14_mean, 18.0, 22.0, sig_eff)

        out[label] = {
            "wio_only": compare_fork_a_vs_3736(ll_wio),
            "wio_plus_wa": compare_fork_a_vs_3736(ll_wio + ll_wa_f + ll_wa_p),
            "full_joint": compare_fork_a_vs_3736(ll_wio + ll_wa_f + ll_wa_p + ll_sst),
            "wa_hits_35p0S_flap": int(r_f.n_wa_by_lat[int(np.argmin(np.abs(ARC_LATS - (-35.0))))]),
            "wa_hits_37p5S_flap": int(r_f.n_wa_by_lat[int(np.argmin(np.abs(ARC_LATS - (-37.5))))]),
            "wio_hits_35p0S_flap": int(r_f.n_wio_by_lat[int(np.argmin(np.abs(ARC_LATS - (-35.0))))]),
            "wio_hits_37p5S_flap": int(r_f.n_wio_by_lat[int(np.argmin(np.abs(ARC_LATS - (-37.5))))]),
        }
    return out


def main() -> dict:
    t0 = time.time()
    assert FILLED_ASCAT_NC.exists(), f"Missing gap-filled ASCAT wind file: {FILLED_ASCAT_NC}"
    assert DAILY_OISST_NC.exists(), f"Missing daily OISST file: {DAILY_OISST_NC}"

    n_p = int(os.environ.get("SWEEP_N_PARTICLES", "2000"))
    workers = int(os.environ.get("SWEEP_WORKERS", "10"))
    print(f"[1/4] Running Primary 2D CSIRO Sweep (stokes={STOKES_COEFF}, N_p={n_p}, gap-filled ASCAT+NCEP)...")
    flap_primary, flat_primary = run_sweep_ensemble(
        stokes_coeff=STOKES_COEFF,
        wind_nc=FILLED_ASCAT_NC,
        n_particles_per_lat=n_p,
        max_workers=workers,
    )
    print(f"      Done in {time.time() - t0:.1f}s")

    t1 = time.time()
    print(f"[2/4] Running No-Extra-Stokes Ablation (stokes=0.0, N_p={n_p}, total windage = CSIRO windage_pct)...")
    flap_nostokes, flat_nostokes = run_sweep_ensemble(
        stokes_coeff=0.0,
        wind_nc=FILLED_ASCAT_NC,
        n_particles_per_lat=n_p,
        max_workers=workers,
    )
    print(f"      Done in {time.time() - t1:.1f}s")

    t2 = time.time()
    print("[3/4] Running Corrupt April/May 2014 ASCAT Diagnostic...")
    ascat_diag = run_old_ascat_diagnostic(n_particles_per_lat=n_p)
    print(f"      Done in {time.time() - t2:.1f}s")

    print("[4/4] Evaluating Joint Likelihoods across all 100 (flaperon x flat-panel) grid points...")
    eval_primary_n10 = evaluate_joint_grid(flap_primary, flat_primary, catalog_subset="primary", sst_lag=14)
    eval_primary_n7 = evaluate_joint_grid(
        flap_primary, flat_primary, catalog_subset="confirmed_almost_certain_7", sst_lag=14
    )
    eval_primary_lag30 = evaluate_joint_grid(flap_primary, flat_primary, catalog_subset="primary", sst_lag=30)
    eval_nostokes_n10 = evaluate_joint_grid(flap_nostokes, flat_nostokes, catalog_subset="primary", sst_lag=14)
    eval_nostokes_n7 = evaluate_joint_grid(
        flap_nostokes, flat_nostokes, catalog_subset="confirmed_almost_certain_7", sst_lag=14
    )

    # Extract WA stranding & SST summary diagnostics across the 25 flaperon points
    wa_sst_diagnostics = []
    idx_35 = int(np.argmin(np.abs(ARC_LATS - (-35.0))))
    idx_375 = int(np.argmin(np.abs(ARC_LATS - (-37.5))))
    for w_f in FLAPERON_WINDAGE_PCT:
        for lee_f in FLAPERON_LEEWAY_DEG:
            r = flap_primary[(w_f, lee_f)]
            wa_sst_diagnostics.append({
                "windage_pct": w_f,
                "leeway_deg": lee_f,
                "wa_pct_35p0S": round(100.0 * r.n_wa_by_lat[idx_35] / n_p, 2),
                "wa_pct_37p5S": round(100.0 * r.n_wa_by_lat[idx_375] / n_p, 2),
                "wio_pct_35p0S": round(100.0 * r.n_wio_by_lat[idx_35] / n_p, 2),
                "wio_pct_37p5S": round(100.0 * r.n_wio_by_lat[idx_375] / n_p, 2),
                "sst_14d_35p0S": round(float(r.sst_lag14_mean[idx_35]), 2),
                "sst_14d_37p5S": round(float(r.sst_lag14_mean[idx_375]), 2),
            })

    results = {
        "metadata": {
            "privacy": "no social-media posts about MH370 until the owner's go-ahead",
            "currents": "SODA 3.3.1 synoptic (2014-03 to 2015-12) + NOAA GDP climatology (2016+) + GDP variance Kh",
            "winds_primary": str(FILLED_ASCAT_NC),
            "winds_diagnostic_old": str(OLD_ASCAT_NC),
            "sst_source": str(DAILY_OISST_NC),
            "wa_effort_source": str(WA_REPO / "src" / "effort_model.py"),
            "n_particles_per_lat": n_p,
            "arc_lats": ARC_LATS.tolist(),
            "flaperon_windage_pct": list(FLAPERON_WINDAGE_PCT),
            "flaperon_leeway_deg_sh_left_negative": list(FLAPERON_LEEWAY_DEG),
            "flat_panel_windage_pct": list(FLAT_PANEL_WINDAGE_PCT),
            "flat_panel_leeway_deg": FLAT_PANEL_LEEWAY_DEG,
            "fork_a_band": list(FORK_A_BAND),
            "zero_loiter_band": list(ZERO_LOITER_BAND),
            "runtime_sec": round(time.time() - t0, 1),
        },
        "primary_stokes_0p012_N10": eval_primary_n10,
        "primary_stokes_0p012_N7": eval_primary_n7,
        "primary_stokes_0p012_N10_lag30d": eval_primary_lag30,
        "ablation_no_extra_stokes_N10": eval_nostokes_n10,
        "ablation_no_extra_stokes_N7": eval_nostokes_n7,
        "ascat_corrupt_vs_filled_diagnostic": ascat_diag,
        "flaperon_wa_sst_diagnostics": wa_sst_diagnostics,
    }

    out_path = WORK_DIR / "results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nWrote {out_path} in {time.time() - t0:.1f}s")

    for name, block in (
        ("PRIMARY (stokes=1.2%, N=10, lag=14d)", eval_primary_n10),
        ("PRIMARY (stokes=1.2%, N=7,  lag=14d)", eval_primary_n7),
        ("PRIMARY (stokes=1.2%, N=10, lag=30d)", eval_primary_lag30),
        ("NO-EXTRA-STOKES (stokes=0%, N=10)", eval_nostokes_n10),
        ("NO-EXTRA-STOKES (stokes=0%, N=7)", eval_nostokes_n7),
    ):
        print(f"\n=== {name} ===")
        for comp in ("wio_only", "wio_plus_wa", "wio_plus_sst", "full_joint"):
            s = block["summary"][comp]
            print(
                f"  {comp:13s}: ForkA wins band {s['fork_a_wins_band_count']:3d}/{s['n_grid_points']} "
                f"({s['fork_a_wins_band_pct']:5.1f}%), point {s['fork_a_wins_point_count']:3d}/{s['n_grid_points']} "
                f"({s['fork_a_wins_point_pct']:5.1f}%) | log10BF_band [{s['log10_bf_band_min']:+.3f}, "
                f"med {s['log10_bf_band_median']:+.3f}, {s['log10_bf_band_max']:+.3f}] | MAP med {s['map_lat_median']:.1f}S"
            )
    return results


if __name__ == "__main__":
    main()
