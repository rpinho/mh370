"""Exact 3D WGS84 geometry, Inmarsat-3F1 ephemeris, BTO, BFO, and banked-descent kinematics."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
from scipy.interpolate import CubicHermiteSpline, CubicSpline, PchipInterpolator
from scipy.optimize import brentq

from .data_log import (
    BFO_BIAS_NOMINAL_HZ,
    BTO_BIAS_US,
    BTO_LOGON_OFFSET_US,
    C_LIGHT_KM_S,
    F_DOWN_HZ,
    F_UP_HZ,
    GES_PERTH_ECEF_KM,
    G_ACCEL_M_S2,
    SAT_AFC_HZ,
    SAT_AFC_T,
    SAT_NOMINAL_LON_DEG,
    SAT_NOMINAL_RADIUS_KM,
    SAT_TABLE2_POS_KM,
    SAT_TABLE2_T,
    SAT_TABLE4_POS_KM,
    SAT_TABLE4_T,
    SAT_TABLE4_VEL_KM_S,
)

# WGS84 ellipsoid constants (km)
A_WGS84_KM = 6378.137
F_WGS84 = 1.0 / 298.257223563
E2_WGS84 = F_WGS84 * (2.0 - F_WGS84)


def geodetic_to_ecef_km(
    lat_deg: float | np.ndarray,
    lon_deg: float | np.ndarray,
    alt_km: float | np.ndarray = 0.0,
) -> np.ndarray:
    """Convert WGS84 geodetic (lat, lon, alt_km) to ECEF (km)."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    sin_lat, cos_lat = np.sin(lat), np.cos(lat)
    sin_lon, cos_lon = np.sin(lon), np.cos(lon)
    N = A_WGS84_KM / np.sqrt(1.0 - E2_WGS84 * sin_lat * sin_lat)
    x = (N + alt_km) * cos_lat * cos_lon
    y = (N + alt_km) * cos_lat * sin_lon
    z = (N * (1.0 - E2_WGS84) + alt_km) * sin_lat
    return np.stack([x, y, z], axis=-1)


def enu_basis(
    lat_deg: float | np.ndarray, lon_deg: float | np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return local (East, North, Up) unit vectors in ECEF."""
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    sin_lat, cos_lat = np.sin(lat), np.cos(lat)
    sin_lon, cos_lon = np.sin(lon), np.cos(lon)
    e_east = np.stack([-sin_lon, cos_lon, np.zeros_like(sin_lon)], axis=-1)
    e_north = np.stack([-sin_lat * cos_lon, -sin_lat * sin_lon, cos_lat], axis=-1)
    e_up = np.stack([cos_lat * cos_lon, cos_lat * sin_lon, sin_lat], axis=-1)
    return e_east, e_north, e_up


def velocity_ecef_km_s(
    lat_deg: float | np.ndarray,
    lon_deg: float | np.ndarray,
    gs_m_s: float | np.ndarray,
    track_deg: float | np.ndarray,
    vz_m_s: float | np.ndarray = 0.0,
) -> np.ndarray:
    """Convert (ground speed m/s, true track deg ETN, vertical speed m/s up) to ECEF km/s."""
    e_east, e_north, e_up = enu_basis(lat_deg, lon_deg)
    trk = np.deg2rad(track_deg)
    v_e = (gs_m_s * np.sin(trk)) * 1e-3
    v_n = (gs_m_s * np.cos(trk)) * 1e-3
    v_u = vz_m_s * 1e-3
    return (
        np.expand_dims(v_e, -1) * e_east
        + np.expand_dims(v_n, -1) * e_north
        + np.expand_dims(v_u, -1) * e_up
    )


class SatelliteEphemeris:
    """C1 Inmarsat-3F1 ECEF position/velocity interpolator from Ashton Tables 2 & 4."""

    def __init__(self) -> None:
        self._hermite = [
            CubicHermiteSpline(SAT_TABLE4_T, SAT_TABLE4_POS_KM[:, i], SAT_TABLE4_VEL_KM_S[:, i])
            for i in range(3)
        ]
        self._early = [
            CubicSpline(SAT_TABLE2_T, SAT_TABLE2_POS_KM[:, i], bc_type="natural")
            for i in range(3)
        ]
        self._sat_afc = PchipInterpolator(SAT_AFC_T, SAT_AFC_HZ, extrapolate=True)
        self._t_split = float(SAT_TABLE4_T[0])

    def pos_vel(self, t_sec: float | np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        scalar = np.ndim(t_sec) == 0
        t = np.atleast_1d(np.asarray(t_sec, dtype=float))
        pos = np.empty((t.size, 3), dtype=float)
        vel = np.empty((t.size, 3), dtype=float)
        mask_early = t < self._t_split
        mask_main = ~mask_early
        if np.any(mask_early):
            te = t[mask_early]
            for i in range(3):
                pos[mask_early, i] = self._early[i](te)
                vel[mask_early, i] = self._early[i].derivative(1)(te)
        if np.any(mask_main):
            tm = t[mask_main]
            for i in range(3):
                pos[mask_main, i] = self._hermite[i](tm)
                vel[mask_main, i] = self._hermite[i].derivative(1)(tm)
        if scalar:
            return pos[0], vel[0]
        return pos.reshape(np.shape(t_sec) + (3,)), vel.reshape(np.shape(t_sec) + (3,))

    def sat_afc_hz(self, t_sec: float | np.ndarray) -> float | np.ndarray:
        val = self._sat_afc(t_sec)
        return float(val) if np.ndim(t_sec) == 0 else np.asarray(val, dtype=float)


EPHEMERIS = SatelliteEphemeris()

_NOM_LON_RAD = np.deg2rad(SAT_NOMINAL_LON_DEG)
SAT_NOMINAL_ECEF_KM = np.array(
    [
        SAT_NOMINAL_RADIUS_KM * np.cos(_NOM_LON_RAD),
        SAT_NOMINAL_RADIUS_KM * np.sin(_NOM_LON_RAD),
        0.0,
    ],
    dtype=float,
)


def range_from_bto_km(
    t_sec: float,
    bto_corr_us: float,
    bto_bias_us: float = BTO_BIAS_US,
) -> float:
    p_s, _ = EPHEMERIS.pos_vel(t_sec)
    r_sat_ges = float(np.linalg.norm(p_s - GES_PERTH_ECEF_KM))
    return 0.5 * C_LIGHT_KM_S * (bto_corr_us - bto_bias_us) * 1e-6 - r_sat_ges


def solve_arc_lon_for_lat(
    t_sec: float,
    lat_deg: float,
    bto_corr_us: float,
    alt_km: float = 10.0,
    east_of_sat: bool = True,
    bto_bias_us: float = BTO_BIAS_US,
) -> float:
    target_r = range_from_bto_km(t_sec, bto_corr_us, bto_bias_us)
    p_s, _ = EPHEMERIS.pos_vel(t_sec)

    def resid(lon: float) -> float:
        p_x = geodetic_to_ecef_km(lat_deg, lon, alt_km)
        return float(np.linalg.norm(p_s - p_x)) - target_r

    lo, hi = (65.0, 125.0) if east_of_sat else (5.0, 64.0)
    return float(brentq(resid, lo, hi, xtol=1e-6))


def elevation_angle_deg(
    t_sec: float | np.ndarray,
    lat_deg: float | np.ndarray,
    lon_deg: float | np.ndarray,
    alt_km: float | np.ndarray = 10.0,
) -> float | np.ndarray:
    p_s, _ = EPHEMERIS.pos_vel(t_sec)
    p_x = geodetic_to_ecef_km(lat_deg, lon_deg, alt_km)
    los = p_s - p_x
    los_u = los / np.linalg.norm(los, axis=-1, keepdims=True)
    _, _, e_up = enu_basis(lat_deg, lon_deg)
    sin_el = np.sum(los_u * e_up, axis=-1)
    el = np.rad2deg(np.arcsin(np.clip(sin_el, -1.0, 1.0)))
    return float(el) if np.ndim(el) == 0 else el


@dataclass(frozen=True)
class BFOComponents:
    df_up_ac: float | np.ndarray
    df_up_sat: float | np.ndarray
    df_down: float | np.ndarray
    df_comp: float | np.ndarray
    df_sat_afc: float | np.ndarray
    df_bias: float | np.ndarray
    df_ocxo: float | np.ndarray
    bfo_total: float | np.ndarray
    elevation_deg: float | np.ndarray


def predict_bfo_components(
    t_sec: float | np.ndarray,
    lat_deg: float | np.ndarray,
    lon_deg: float | np.ndarray,
    alt_km: float | np.ndarray,
    gs_m_s: float | np.ndarray,
    track_deg: float | np.ndarray,
    vz_m_s: float | np.ndarray = 0.0,
    bfo_bias_hz: float | np.ndarray = BFO_BIAS_NOMINAL_HZ,
    ocxo_hz: float | np.ndarray = 0.0,
) -> BFOComponents:
    """Exact 3D BFO forward model (Ashton Eq. 2; Holland Eqs. 1-4)."""
    p_s, v_s = EPHEMERIS.pos_vel(t_sec)
    p_x = geodetic_to_ecef_km(lat_deg, lon_deg, alt_km)
    v_x = velocity_ecef_km_s(lat_deg, lon_deg, gs_m_s, track_deg, vz_m_s)

    r_xs = p_s - p_x
    u_xs = r_xs / np.linalg.norm(r_xs, axis=-1, keepdims=True)
    df_up_ac = (F_UP_HZ / C_LIGHT_KM_S) * np.sum(v_x * u_xs, axis=-1)
    df_up_sat = -(F_UP_HZ / C_LIGHT_KM_S) * np.sum(v_s * u_xs, axis=-1)

    r_sg = GES_PERTH_ECEF_KM - p_s
    u_sg = r_sg / np.linalg.norm(r_sg, axis=-1, keepdims=True)
    df_down = (F_DOWN_HZ / C_LIGHT_KM_S) * np.sum(v_s * u_sg, axis=-1)

    # SDU open-loop Doppler pre-compensation: sea-level horizontal velocity, nominal 64.5E equatorial sat
    p_x_hat = geodetic_to_ecef_km(lat_deg, lon_deg, 0.0)
    v_x_hat = velocity_ecef_km_s(lat_deg, lon_deg, gs_m_s, track_deg, 0.0)
    r_xs_hat = SAT_NOMINAL_ECEF_KM - p_x_hat
    u_xs_hat = r_xs_hat / np.linalg.norm(r_xs_hat, axis=-1, keepdims=True)
    df_comp = -(F_UP_HZ / C_LIGHT_KM_S) * np.sum(v_x_hat * u_xs_hat, axis=-1)

    df_sat_afc = EPHEMERIS.sat_afc_hz(t_sec)
    bfo_total = df_up_ac + df_up_sat + df_down + df_comp + df_sat_afc + bfo_bias_hz + ocxo_hz

    _, _, e_up = enu_basis(lat_deg, lon_deg)
    el_deg = np.rad2deg(np.arcsin(np.clip(np.sum(u_xs * e_up, axis=-1), -1.0, 1.0)))

    return BFOComponents(
        df_up_ac=df_up_ac,
        df_up_sat=df_up_sat,
        df_down=df_down,
        df_comp=df_comp,
        df_sat_afc=df_sat_afc,
        df_bias=bfo_bias_hz,
        df_ocxo=ocxo_hz,
        bfo_total=bfo_total,
        elevation_deg=el_deg,
    )


def vertical_doppler_sensitivity_hz_per_100fpm(
    t_sec: float, lat_deg: float, lon_deg: float, alt_km: float = 10.0
) -> float:
    el_rad = np.deg2rad(elevation_angle_deg(t_sec, lat_deg, lon_deg, alt_km))
    vz_100fpm_km_s = 100.0 * 0.00508 * 1e-3
    return float((F_UP_HZ / C_LIGHT_KM_S) * vz_100fpm_km_s * np.sin(el_rad))


def propagate_banked_descent(
    t_grid: np.ndarray,
    lat0_deg: float,
    lon0_deg: float,
    alt0_km: float,
    gs0_m_s: float,
    track0_deg: float,
    vz0_m_s: float,
    az_m_s2: float,
    bank_deg: float,
    gs_accel_m_s2: float = 0.0,
) -> dict[str, np.ndarray]:
    """Integrate 3D banked & accelerating trajectory over t_grid (seconds).

    Coordinated turn rate: omega = g * tan(bank) / max(gs, 50 m/s).
    """
    t = np.asarray(t_grid, dtype=float)
    dt = t - t[0]
    gs = np.maximum(50.0, gs0_m_s + gs_accel_m_s2 * dt)
    omega = G_ACCEL_M_S2 * np.tan(np.deg2rad(bank_deg)) / np.maximum(gs0_m_s, 50.0)
    track_deg = (track0_deg + np.rad2deg(omega * dt)) % 360.0
    vz = vz0_m_s + az_m_s2 * dt

    trk_rad = np.deg2rad(track_deg)
    v_e = gs * np.sin(trk_rad)
    v_n = gs * np.cos(trk_rad)

    lat = np.empty_like(t)
    lon = np.empty_like(t)
    alt = np.empty_like(t)
    lat[0], lon[0], alt[0] = lat0_deg, lon0_deg, alt0_km
    for i in range(1, len(t)):
        step = t[i] - t[i - 1]
        v_n_mid = 0.5 * (v_n[i - 1] + v_n[i])
        v_e_mid = 0.5 * (v_e[i - 1] + v_e[i])
        vz_mid = 0.5 * (vz[i - 1] + vz[i])
        lat[i] = lat[i - 1] + np.rad2deg((v_n_mid * step * 1e-3) / A_WGS84_KM)
        cos_l = max(np.cos(np.deg2rad(0.5 * (lat[i - 1] + lat[i]))), 1e-4)
        lon[i] = lon[i - 1] + np.rad2deg((v_e_mid * step * 1e-3) / (A_WGS84_KM * cos_l))
        alt[i] = max(0.0, alt[i - 1] + vz_mid * step * 1e-3)

    return {
        "t": t,
        "lat": lat,
        "lon": lon,
        "alt_km": alt,
        "gs_m_s": gs,
        "track_deg": track_deg,
        "vz_m_s": vz,
    }
