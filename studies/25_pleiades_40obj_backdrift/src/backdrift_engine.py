"""15-Day Backward Lagrangian Ensemble Engine for March 23, 2014 Pleiades 1A Objects.
Integrates backward from 2014-03-23 04:00:00 UTC to 2014-03-08 00:19:29 UTC
(15.153137 days = 1,309,231 s) using RK2 midpoint advection + GDP eddy diffusion.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import numpy as np
import xarray as xr

DRIFT_REPO = Path("<LOCAL_DATA_DIR>")
FILLED_ASCAT_NC = Path(
    "<LOCAL_DATA_DIR>"
)
SODA_NC = DRIFT_REPO / "data" / "soda_surface_2014_2015.nc"
GDP_VAR_NC = DRIFT_REPO / "data" / "gdp_variance.nc"
GDP_CLIM_NC = DRIFT_REPO / "data" / "gdp_monthlymeans.nc"

WORK_DIR = Path(__file__).resolve().parent.parent
NCEP_DAILY_U_NC = WORK_DIR / "data" / "uwnd.10m.gauss.2014.nc"
NCEP_DAILY_V_NC = WORK_DIR / "data" / "vwnd.10m.gauss.2014.nc"

# Exact physical & 7th-Arc constants (matching mh370_drift_bayesian/src/config.py & model_a_lagrangian.py)
SAT_LAT_DEG = 1.58
SAT_LON_DEG = 64.53
ARC7_CENTRAL_ANGLE_DEG = 45.60
EARTH_RADIUS_KM = 6371.0
SEC_PER_DAY = 86400.0
DEG_PER_M_LAT = 180.0 / (np.pi * EARTH_RADIUS_KM * 1000.0)
STOKES_COEFF = 0.012
LAGRANGIAN_TIMESCALE_SEC = 3.0 * SEC_PER_DAY
KH_MIN, KH_MAX = 500.0, 15000.0


def arc7_lon_for_lat(lat_deg: np.ndarray | float) -> np.ndarray | float:
    """Solve exact spherical 7th-arc longitude (deg E) for given latitude(s) (deg N)."""
    phi_s = np.deg2rad(SAT_LAT_DEG)
    lam_s = np.deg2rad(SAT_LON_DEG)
    th = np.deg2rad(ARC7_CENTRAL_ANGLE_DEG)
    phi = np.deg2rad(lat_deg)
    cos_dl = (np.cos(th) - np.sin(phi_s) * np.sin(phi)) / (np.cos(phi_s) * np.cos(phi))
    cos_dl = np.clip(cos_dl, -1.0, 1.0)
    lon = np.rad2deg(lam_s + np.arccos(cos_dl))
    return float(lon) if np.ndim(lat_deg) == 0 else lon


def compute_leeway_velocity(
    uw: np.ndarray,
    vw: np.ndarray,
    alpha_w: np.ndarray | float,
    cos_th: np.ndarray | float,
    sin_th: np.ndarray | float,
) -> Tuple[np.ndarray, np.ndarray]:
    """Rotate 10m wind (uw, vw) by CCW angle theta (positive = left of wind in SH) and scale by alpha_w."""
    u_lee = alpha_w * (uw * cos_th - vw * sin_th)
    v_lee = alpha_w * (uw * sin_th + vw * cos_th)
    return u_lee, v_lee


class RegularGridField:
    """Fast vectorized bilinear interpolator on a regular (lat, lon) grid with coastal NaN safety."""

    def __init__(self, lats: np.ndarray, lons: np.ndarray, data: np.ndarray) -> None:
        if lats[0] > lats[-1]:
            lats = lats[::-1]
            data = data[..., ::-1, :]
        if lons[0] > lons[-1]:
            lons = lons[::-1]
            data = data[..., :, ::-1]
        self.lats = np.asarray(lats, dtype=np.float64)
        self.lons = np.asarray(lons, dtype=np.float64)
        self.lat0 = float(self.lats[0])
        self.lon0 = float(self.lons[0])
        self.dlat = float(self.lats[1] - self.lats[0])
        self.dlon = float(self.lons[1] - self.lons[0])
        self.nlat = len(self.lats)
        self.nlon = len(self.lons)
        self.valid = np.isfinite(data)
        self.data_filled = np.where(self.valid, data, 0.0).astype(np.float64)

    def interp2d(self, lat: np.ndarray, lon: np.ndarray, t_idx: int | None = None) -> Tuple[np.ndarray, np.ndarray]:
        """Return (interpolated_value, is_wet_mask) at (lat, lon)."""
        fy = (lat - self.lat0) / self.dlat
        fx = (lon - self.lon0) / self.dlon
        in_bounds = (fy >= 0.0) & (fy <= self.nlat - 1.0001) & (fx >= 0.0) & (fx <= self.nlon - 1.0001)

        iy = np.clip(np.floor(fy).astype(np.int32), 0, self.nlat - 2)
        ix = np.clip(np.floor(fx).astype(np.int32), 0, self.nlon - 2)
        wy = np.clip(fy - iy, 0.0, 1.0)
        wx = np.clip(fx - ix, 0.0, 1.0)

        if t_idx is None:
            d = self.data_filled
            v = self.valid
        else:
            d = self.data_filled[t_idx]
            v = self.valid[t_idx]

        w00 = (1.0 - wy) * (1.0 - wx)
        w01 = (1.0 - wy) * wx
        w10 = wy * (1.0 - wx)
        w11 = wy * wx

        v00 = v[iy, ix]
        v01 = v[iy, ix + 1]
        v10 = v[iy + 1, ix]
        v11 = v[iy + 1, ix + 1]

        w_sum = w00 * v00 + w01 * v01 + w10 * v10 + w11 * v11
        val_sum = (
            w00 * d[iy, ix]
            + w01 * d[iy, ix + 1]
            + w10 * d[iy + 1, ix]
            + w11 * d[iy + 1, ix + 1]
        )
        is_wet = in_bounds & (w_sum > 1e-6)
        val = np.where(is_wet, val_sum / np.where(is_wet, w_sum, 1.0), 0.0)
        return val, is_wet

# Exact timestamps
T_CRASH_UTC = datetime(2014, 3, 8, 0, 19, 29, tzinfo=timezone.utc)
T_PLEIADES_UTC = datetime(2014, 3, 23, 4, 0, 0, tzinfo=timezone.utc)
BACKDRIFT_SECONDS = float((T_PLEIADES_UTC - T_CRASH_UTC).total_seconds())  # 1,309,231.0 s
BACKDRIFT_DAYS = BACKDRIFT_SECONDS / SEC_PER_DAY  # 15.1531366 days
NM_PER_KM = 1.0 / 1.852


def csiro_leeway_to_ccw_rad(leeway_deg: float) -> float:
    """Convert CSIRO SH leeway angle (negative = left of wind) to Cartesian CCW radians."""
    return float(np.deg2rad(-leeway_deg))


def haversine_km(
    lat1: np.ndarray | float,
    lon1: np.ndarray | float,
    lat2: np.ndarray | float,
    lon2: np.ndarray | float,
) -> np.ndarray | float:
    """Great-circle distance in km on Earth sphere (R = 6371.0 km)."""
    p1 = np.deg2rad(lat1)
    p2 = np.deg2rad(lat2)
    dp = p2 - p1
    dl = np.deg2rad(lon2 - lon1)
    a = np.sin(0.5 * dp) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(0.5 * dl) ** 2
    c = 2.0 * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
    return EARTH_RADIUS_KM * c


def signed_arc7_distance_nm(lat_deg: np.ndarray, lon_deg: np.ndarray) -> np.ndarray:
    """Signed perpendicular distance from the Inmarsat 00:19 UTC 7th Arc in nautical miles.

    Positive = outside/East-SE of the 7th Arc (central angle > 45.60 deg);
    Negative = inside/West-NW of the 7th Arc (central angle < 45.60 deg).
    """
    phi_s = np.deg2rad(SAT_LAT_DEG)
    lam_s = np.deg2rad(SAT_LON_DEG)
    phi = np.deg2rad(lat_deg)
    lam = np.deg2rad(lon_deg)
    cos_th = (
        np.sin(phi_s) * np.sin(phi)
        + np.cos(phi_s) * np.cos(phi) * np.cos(lam - lam_s)
    )
    th_deg = np.rad2deg(np.arccos(np.clip(cos_th, -1.0, 1.0)))
    d_km = np.deg2rad(th_deg - ARC7_CENTRAL_ANGLE_DEG) * EARTH_RADIUS_KM
    return d_km * NM_PER_KM


@dataclass
class BackdriftFields:
    u_soda: RegularGridField
    v_soda: RegularGridField
    u_gdp: RegularGridField
    v_gdp: RegularGridField
    u_wind_ascat: RegularGridField
    v_wind_ascat: RegularGridField
    kh: RegularGridField
    # Optional daily NCEP synoptic anomaly relative to March 2014 monthly mean (16 days: Mar 8..23)
    u_ncep_anom_daily: Optional[RegularGridField] = None
    v_ncep_anom_daily: Optional[RegularGridField] = None


def load_backdrift_fields(include_daily_ncep: bool = True) -> BackdriftFields:
    """Load SODA 3.3.1 March 2014 currents, Claude's gap-filled ASCAT+NCEP winds, GDP Kh & clim."""
    with xr.open_dataset(SODA_NC) as ds:
        lats_s = ds["latitude"].values
        lons_s = ds["longitude"].values
        u_s = ds["u"].sel(time="2014-03-16").isel(depth=0).values
        v_s = ds["v"].sel(time="2014-03-16").isel(depth=0).values

    with xr.open_dataset(GDP_CLIM_NC) as ds:
        lats_g = ds["latitude"].values
        lons_g = ds["longitude"].values
        # ClimatologicalMonth index 2 = March (0=Jan, 1=Feb, 2=Mar)
        u_g = np.transpose(ds["U"].isel(ClimatologicalMonth=2).values, (1, 0))
        v_g = np.transpose(ds["V"].isel(ClimatologicalMonth=2).values, (1, 0))

    with xr.open_dataset(FILLED_ASCAT_NC) as ds:
        lats_w = ds["latitude"].values
        lons_w = ds["longitude"].values
        uw = ds["x_wind"].sel(time="2014-03-16").isel(altitude=0).values
        vw = ds["y_wind"].sel(time="2014-03-16").isel(altitude=0).values

    with xr.open_dataset(GDP_VAR_NC) as ds:
        lats_v = ds["latitude"].values
        lons_v = ds["longitude"].values
        up2 = np.transpose(ds["Up2bar"].values, (1, 0))
        vp2 = np.transpose(ds["Vp2bar"].values, (1, 0))
        kh = np.clip(LAGRANGIAN_TIMESCALE_SEC * 0.5 * (up2 + vp2), KH_MIN, KH_MAX)
        med_kh = float(np.nanmedian(kh))
        kh = np.where(np.isfinite(kh), kh, med_kh)

    u_ncep_anom = None
    v_ncep_anom = None
    if include_daily_ncep and NCEP_DAILY_U_NC.exists() and NCEP_DAILY_V_NC.exists():
        with xr.open_dataset(NCEP_DAILY_U_NC) as du, xr.open_dataset(NCEP_DAILY_V_NC) as dv:
            # Slice Southern Indian Ocean box around [-50..-20, 70..115]
            lats_n = du["lat"].values
            lons_n = du["lon"].values
            lat_mask = (lats_n >= -52.0) & (lats_n <= -18.0)
            lon_mask = (lons_n >= 68.0) & (lons_n <= 118.0)

            u_mar = du["uwnd"].sel(time=slice("2014-03-01", "2014-03-31")).values[:, lat_mask, :][:, :, lon_mask]
            v_mar = dv["vwnd"].sel(time=slice("2014-03-01", "2014-03-31")).values[:, lat_mask, :][:, :, lon_mask]
            u_mar_mean = np.mean(u_mar, axis=0, keepdims=True)
            v_mar_mean = np.mean(v_mar, axis=0, keepdims=True)

            # Days Mar 8 (idx 7) through Mar 23 (idx 22) inclusive -> 16 days
            u_16 = du["uwnd"].sel(time=slice("2014-03-08", "2014-03-23")).values[:, lat_mask, :][:, :, lon_mask]
            v_16 = dv["vwnd"].sel(time=slice("2014-03-08", "2014-03-23")).values[:, lat_mask, :][:, :, lon_mask]
            u_ncep_anom = RegularGridField(lats_n[lat_mask], lons_n[lon_mask], u_16 - u_mar_mean)
            v_ncep_anom = RegularGridField(lats_n[lat_mask], lons_n[lon_mask], v_16 - v_mar_mean)

    return BackdriftFields(
        u_soda=RegularGridField(lats_s, lons_s, u_s),
        v_soda=RegularGridField(lats_s, lons_s, v_s),
        u_gdp=RegularGridField(lats_g, lons_g, u_g),
        v_gdp=RegularGridField(lats_g, lons_g, v_g),
        u_wind_ascat=RegularGridField(lats_w, lons_w, uw),
        v_wind_ascat=RegularGridField(lats_w, lons_w, vw),
        kh=RegularGridField(lats_v, lons_v, kh),
        u_ncep_anom_daily=u_ncep_anom,
        v_ncep_anom_daily=v_ncep_anom,
    )


def evaluate_forward_velocity(
    lat: np.ndarray,
    lon: np.ndarray,
    fields: BackdriftFields,
    windage_frac: float,
    leeway_deg: float,
    stokes_coeff: float = STOKES_COEFF,
    current_source: str = "soda",
    wind_mode: str = "ascat_filled_monthly",
    day_since_mar08: float = 7.5,
) -> Tuple[np.ndarray, np.ndarray]:
    """Evaluate forward ocean+Stokes+leeway velocity (u_east, v_north) in m/s."""
    if current_source == "soda":
        uc, _ = fields.u_soda.interp2d(lat, lon)
        vc, _ = fields.v_soda.interp2d(lat, lon)
    elif current_source == "gdp":
        uc, _ = fields.u_gdp.interp2d(lat, lon)
        vc, _ = fields.v_gdp.interp2d(lat, lon)
    elif current_source == "zero":
        uc = np.zeros_like(lat, dtype=np.float64)
        vc = np.zeros_like(lat, dtype=np.float64)
    else:
        raise ValueError(f"Unknown current_source: {current_source}")

    if wind_mode == "zero":
        uw = np.zeros_like(lat, dtype=np.float64)
        vw = np.zeros_like(lat, dtype=np.float64)
    else:
        uw, _ = fields.u_wind_ascat.interp2d(lat, lon)
        vw, _ = fields.v_wind_ascat.interp2d(lat, lon)
        if wind_mode == "ascat_plus_ncep_daily":
            if fields.u_ncep_anom_daily is None or fields.v_ncep_anom_daily is None:
                raise ValueError("Daily NCEP anomaly fields not loaded")
            day_idx = int(np.clip(np.floor(day_since_mar08), 0, 15))
            du, _ = fields.u_ncep_anom_daily.interp2d(lat, lon, t_idx=day_idx)
            dv, _ = fields.v_ncep_anom_daily.interp2d(lat, lon, t_idx=day_idx)
            uw = uw + du
            vw = vw + dv
        elif wind_mode != "ascat_filled_monthly":
            raise ValueError(f"Unknown wind_mode: {wind_mode}")

    theta_ccw = csiro_leeway_to_ccw_rad(leeway_deg)
    u_lee, v_lee = compute_leeway_velocity(
        uw, vw, windage_frac, np.cos(theta_ccw), np.sin(theta_ccw)
    )
    u_tot = uc + stokes_coeff * uw + u_lee
    v_tot = vc + stokes_coeff * vw + v_lee
    return u_tot, v_tot


def run_backward_ensemble(
    start_lats: np.ndarray,
    start_lons: np.ndarray,
    fields: BackdriftFields,
    windage_pct: float,
    leeway_deg: float,
    n_particles_per_obj: int = 2000,
    dt_hours: float = 3.0,
    total_seconds: float = BACKDRIFT_SECONDS,
    stokes_coeff: float = STOKES_COEFF,
    current_source: str = "soda",
    wind_mode: str = "ascat_filled_monthly",
    kh_scale: float = 1.0,
    seed: int = 20140323,
    direction: float = -1.0,
) -> Tuple[np.ndarray, np.ndarray]:
    """Run vectorized RK2 advection + Gaussian eddy diffusion for N particles per object.

    direction = -1.0 for backward drift (2014-03-23 04:00 -> 2014-03-08 00:19 UTC).
    direction = +1.0 for forward drift (used in reversibility unit tests).

    Returns (end_lats, end_lons) of shape (n_objects, n_particles_per_obj).
    """
    n_obj = len(start_lats)
    lat = np.repeat(np.asarray(start_lats, dtype=np.float64), n_particles_per_obj)
    lon = np.repeat(np.asarray(start_lons, dtype=np.float64), n_particles_per_obj)

    windage_frac = windage_pct / 100.0
    dt_sec = dt_hours * 3600.0
    n_full = int(total_seconds // dt_sec)
    rem_sec = total_seconds - n_full * dt_sec
    step_secs = [dt_sec] * n_full + ([rem_sec] if rem_sec > 1.0 else [])

    rng = np.random.default_rng(seed)
    # Time coordinate: days since 2014-03-08 00:00 UTC
    t_day = BACKDRIFT_DAYS if direction < 0 else 0.0

    for step_s in step_secs:
        t_mid = t_day + direction * (0.5 * step_s / SEC_PER_DAY)

        # RK2 stage 1
        u1, v1 = evaluate_forward_velocity(
            lat, lon, fields, windage_frac, leeway_deg,
            stokes_coeff=stokes_coeff, current_source=current_source,
            wind_mode=wind_mode, day_since_mar08=t_day,
        )
        cos_lat1 = np.cos(np.deg2rad(np.clip(lat, -80.0, 80.0)))
        lat_mid = lat + direction * (v1 * (0.5 * step_s) * DEG_PER_M_LAT)
        lon_mid = lon + direction * (u1 * (0.5 * step_s) * DEG_PER_M_LAT / cos_lat1)

        # RK2 stage 2 (midpoint velocity)
        u2, v2 = evaluate_forward_velocity(
            lat_mid, lon_mid, fields, windage_frac, leeway_deg,
            stokes_coeff=stokes_coeff, current_source=current_source,
            wind_mode=wind_mode, day_since_mar08=t_mid,
        )
        cos_lat_mid = np.cos(np.deg2rad(np.clip(lat_mid, -80.0, 80.0)))
        dlat_adv = direction * (v2 * step_s * DEG_PER_M_LAT)
        dlon_adv = direction * (u2 * step_s * DEG_PER_M_LAT / cos_lat_mid)

        if kh_scale > 0.0:
            kh_vals, _ = fields.kh.interp2d(lat_mid, lon_mid)
            sigma_m = np.sqrt(2.0 * kh_scale * np.maximum(kh_vals, 0.0) * step_s)
            z_lat = rng.standard_normal(lat.shape)
            z_lon = rng.standard_normal(lon.shape)
            dlat_diff = z_lat * sigma_m * DEG_PER_M_LAT
            dlon_diff = z_lon * sigma_m * DEG_PER_M_LAT / cos_lat_mid
        else:
            dlat_diff = 0.0
            dlon_diff = 0.0

        lat = lat + dlat_adv + dlat_diff
        lon = lon + dlon_adv + dlon_diff
        t_day = t_day + direction * (step_s / SEC_PER_DAY)

    return lat.reshape(n_obj, n_particles_per_obj), lon.reshape(n_obj, n_particles_per_obj)


def summarize_cloud_vs_targets(
    lats: np.ndarray,
    lons: np.ndarray,
    targets: List[Dict],
    kde_bandwidth_km: float = 25.0,
) -> Dict:
    """Compute exact March 8 origin statistics, 7th-Arc intersection, and target overlap metrics."""
    flat_lat = np.asarray(lats, dtype=np.float64).ravel()
    flat_lon = np.asarray(lons, dtype=np.float64).ravel()
    n_tot = len(flat_lat)

    mean_lat = float(np.mean(flat_lat))
    mean_lon = float(np.mean(flat_lon))
    med_lat = float(np.median(flat_lat))
    med_lon = float(np.median(flat_lon))

    km_per_deg_lat = EARTH_RADIUS_KM * np.pi / 180.0
    km_per_deg_lon = km_per_deg_lat * np.cos(np.deg2rad(mean_lat))
    sd_lat_km = float(np.std(flat_lat) * km_per_deg_lat)
    sd_lon_km = float(np.std(flat_lon) * km_per_deg_lon)
    iqr_lat_km = float((np.percentile(flat_lat, 75) - np.percentile(flat_lat, 25)) * km_per_deg_lat)
    iqr_lon_km = float((np.percentile(flat_lon, 75) - np.percentile(flat_lon, 25)) * km_per_deg_lon)

    arc_d_nm = signed_arc7_distance_nm(flat_lat, flat_lon)
    arc_w = np.exp(-0.5 * (arc_d_nm / 10.0) ** 2)
    w_sum = float(np.sum(arc_w))
    if w_sum > 0.0:
        arc_cond_lat_mean = float(np.sum(arc_w * flat_lat) / w_sum)
        arc_cond_lat_sd = float(np.sqrt(np.sum(arc_w * (flat_lat - arc_cond_lat_mean) ** 2) / w_sum))
        arc_cond_lon_mean = float(np.sum(arc_w * flat_lon) / w_sum)
    else:
        arc_cond_lat_mean = mean_lat
        arc_cond_lat_sd = float(np.std(flat_lat))
        arc_cond_lon_mean = mean_lon

    frac_within_15nm = float(np.mean(np.abs(arc_d_nm) <= 15.0))
    frac_within_20nm = float(np.mean(np.abs(arc_d_nm) <= 20.0))

    # Evaluate each target (MH370-H01..H10 + 37.36S reference)
    inv_2h2 = 1.0 / (2.0 * kde_bandwidth_km ** 2)
    kde_norm = 1.0 / (2.0 * np.pi * kde_bandwidth_km ** 2 * n_tot)
    target_metrics: List[Dict] = []

    for t in targets:
        t_lat = float(t["centroid_lat"])
        t_lon = float(t["centroid_lon"])
        dist_km = haversine_km(flat_lat, flat_lon, t_lat, t_lon)
        centroid_dist_km = float(haversine_km(mean_lat, mean_lon, t_lat, t_lon))
        median_dist_km = float(haversine_km(med_lat, med_lon, t_lat, t_lon))

        frac_25 = float(np.mean(dist_km <= 25.0))
        frac_50 = float(np.mean(dist_km <= 50.0))
        frac_100 = float(np.mean(dist_km <= 100.0))
        kde_per_km2 = float(np.sum(np.exp(-(dist_km ** 2) * inv_2h2)) * kde_norm)

        bbox = t.get("bbox")
        if bbox is not None:
            b_lat_min, b_lat_max, b_lon_min, b_lon_max = bbox
            in_bbox = float(
                np.mean(
                    (flat_lat >= b_lat_min)
                    & (flat_lat <= b_lat_max)
                    & (flat_lon >= b_lon_min)
                    & (flat_lon <= b_lon_max)
                )
            )
        else:
            in_bbox = 0.0

        target_metrics.append(
            {
                "target_id": t["target_id"],
                "hypothesis": t["hypothesis"],
                "centroid_lat": t_lat,
                "centroid_lon": t_lon,
                "arc_offset_nm": float(t["arc_offset_nm"]),
                "centroid_dist_km": centroid_dist_km,
                "median_dist_km": median_dist_km,
                "frac_within_25km": frac_25,
                "frac_within_50km": frac_50,
                "frac_within_100km": frac_100,
                "frac_in_bbox": in_bbox,
                "kde_density_per_km2": kde_per_km2,
            }
        )

    # Sort copy by KDE density descending to find best target
    best_by_kde = max(target_metrics, key=lambda x: x["kde_density_per_km2"])
    best_by_dist = min(target_metrics, key=lambda x: x["centroid_dist_km"])

    # Compute density ratio relative to 37.36S reference if present
    ref_3736 = next((x for x in target_metrics if x["target_id"] == "ZERO_LOITER_3736S"), None)
    for m in target_metrics:
        m["rel_to_best_kde"] = (
            m["kde_density_per_km2"] / best_by_kde["kde_density_per_km2"]
            if best_by_kde["kde_density_per_km2"] > 0.0
            else 0.0
        )
        if ref_3736 and ref_3736["kde_density_per_km2"] > 0.0:
            m["bf_vs_3736s"] = m["kde_density_per_km2"] / ref_3736["kde_density_per_km2"]
        else:
            m["bf_vs_3736s"] = None

    return {
        "n_particles_total": n_tot,
        "origin_mean_lat": mean_lat,
        "origin_mean_lon": mean_lon,
        "origin_median_lat": med_lat,
        "origin_median_lon": med_lon,
        "sd_lat_km": sd_lat_km,
        "sd_lon_km": sd_lon_km,
        "iqr_lat_km": iqr_lat_km,
        "iqr_lon_km": iqr_lon_km,
        "mean_arc_offset_nm": float(np.mean(arc_d_nm)),
        "median_arc_offset_nm": float(np.median(arc_d_nm)),
        "frac_within_15nm_arc7": frac_within_15nm,
        "frac_within_20nm_arc7": frac_within_20nm,
        "arc7_conditioned_lat_mean": arc_cond_lat_mean,
        "arc7_conditioned_lat_sd": arc_cond_lat_sd,
        "arc7_conditioned_lon_mean": arc_cond_lon_mean,
        "best_target_by_kde": best_by_kde["target_id"],
        "best_target_by_dist": best_by_dist["target_id"],
        "targets": target_metrics,
    }
