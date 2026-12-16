"""Exact Inmarsat 3F1 BTO/BFO forward model + 4D wind-coupled Boeing 777-200ER trajectory integrator.

References:
- Ashton et al. (2015), Journal of Navigation 68, 1-22 (Tables 2, 3, 4, 6, 7, 9)
- Holland (2017/2018), arXiv:1702.02432 (BFO noise & AFC model)
- IGRF-2014 magnetic declination grid (2014-03-08)
- NOAA/NCEP Reanalysis 1 4xDaily pressure-level u, v, T (2014-03-07/08)
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy.interpolate import CubicHermiteSpline, RegularGridInterpolator
from scipy.optimize import brentq

from b777_fuel import (
    DEFAULT_B777,
    FT_TO_M,
    MS_TO_KT,
    NM_TO_M,
    B777_200ER_Params,
    RealAtmosphere2014,
    compute_mrc_lrc_mach,
    fuel_flow_kg_s,
)

# WGS84 ellipsoid
WGS84_A_KM = 6378.137
WGS84_F = 1.0 / 298.257223563
WGS84_E2 = WGS84_F * (2.0 - WGS84_F)
R_EARTH_MEAN_KM = 6371.0088
NM_TO_KM = 1.852


def hms_to_sec(h: int, m: int, s: float, next_day: bool = False) -> float:
    return (86400.0 if next_day else 0.0) + h * 3600.0 + m * 60.0 + float(s)


# Ashton et al. (2015) constants
C_LIGHT_KM_S = 299792.458
F_UP_HZ = 1646.6525e6
F_DOWN_HZ = 3615.1525e6
NOMINAL_BTO_BIAS_US = -495679.0
R600_LOGON_OFFSET_US = 4600.0
NOMINAL_BFO_BIAS_HZ = 150.0
NOMINAL_SAT_LON_DEG = 64.5
NOMINAL_SAT_R_KM = 42164.0

SIGMA_BTO_R1200_US = 29.0
SIGMA_BTO_R600_US = 43.0
SIGMA_BFO_HZ = 4.3

GES_PERTH_ECEF_KM = np.array([-2368.8, 4881.1, -3342.0], dtype=np.float64)
AES_KLIA_ECEF_KM = np.array([-1293.0, 6238.3, 303.5], dtype=np.float64)

# Last Malaysian military radar fix near MEKAR (Ashton 2015 Sec. 6.1)
RADAR_T_SEC = hms_to_sec(18, 22, 12)
RADAR_LAT_DEG = 6.50
RADAR_LON_DEG = 96.50
RADAR_INIT_TRACK_DEG = 300.0

# Satellite ECEF position (km) and velocity (km/s) from Ashton (2015) Table 4
SAT_TABLE4 = np.array([
    [hms_to_sec(16, 30, 0), 18122.9, 38080.0,  828.5, 0.00216, -0.00107,  0.06390],
    [hms_to_sec(16, 45, 0), 18124.8, 38079.0,  884.2, 0.00212, -0.00114,  0.05980],
    [hms_to_sec(16, 55, 0), 18126.1, 38078.3,  919.2, 0.00209, -0.00118,  0.05693],
    [hms_to_sec(17,  5, 0), 18127.3, 38077.6,  952.5, 0.00206, -0.00120,  0.05395],
    [hms_to_sec(18, 25, 0), 18136.7, 38071.8, 1148.5, 0.00188, -0.00117,  0.02690],
    [hms_to_sec(19, 40, 0), 18145.1, 38067.0, 1206.3, 0.00189, -0.00092, -0.00148],
    [hms_to_sec(20, 40, 0), 18152.1, 38064.0, 1159.7, 0.00200, -0.00077, -0.02422],
    [hms_to_sec(21, 40, 0), 18159.5, 38061.3, 1033.8, 0.00212, -0.00076, -0.04531],
    [hms_to_sec(22, 40, 0), 18167.2, 38058.3,  837.2, 0.00211, -0.00096, -0.06331],
    [hms_to_sec( 0, 10, 0, True), 18177.5, 38051.7, 440.0, 0.00160, -0.00151, -0.08188],
    [hms_to_sec( 0, 20, 0, True), 18178.4, 38050.8, 390.5, 0.00150, -0.00158, -0.08321],
], dtype=np.float64)

SAT_AFC_TABLE = np.array([
    [hms_to_sec(16, 30,  0),  29.0],
    [hms_to_sec(16, 42, 31),  27.0],
    [hms_to_sec(16, 55, 53),  26.0],
    [hms_to_sec(17,  7, 19),  24.2],
    [hms_to_sec(18, 25, 27),  11.0],
    [hms_to_sec(18, 39, 58),   8.0],
    [hms_to_sec(19, 41,  3),  -1.0],
    [hms_to_sec(20, 41,  5),  -1.0],
    [hms_to_sec(21, 41, 27), -18.0],
    [hms_to_sec(22, 41, 22), -29.0],
    [hms_to_sec(23, 14,  3), -33.0],
    [hms_to_sec( 0, 11,  0, True), -38.0],
    [hms_to_sec( 0, 19, 29, True), -38.0],
], dtype=np.float64)

# Real 7-arc BTO (R600 already corrected by -4600 us at Arc 1 & Arc 7) — Ashton 2015 Table 6
BTO_ARC_NAMES = ["Arc1_1825", "Arc2_1941", "Arc3_2041", "Arc4_2141", "Arc5_2241", "Arc6_0011", "Arc7_0019"]
BTO_ARC_TIMES_SEC = np.array([
    hms_to_sec(18, 25, 27),
    hms_to_sec(19, 41,  3),
    hms_to_sec(20, 41,  5),
    hms_to_sec(21, 41, 27),
    hms_to_sec(22, 41, 22),
    hms_to_sec( 0, 11,  0, True),
    hms_to_sec( 0, 19, 29, True),
], dtype=np.float64)
BTO_ARC_OBS_US = np.array([12520.0, 11500.0, 11740.0, 12780.0, 14540.0, 18040.0, 18400.0], dtype=np.float64)
BTO_ARC_SIGMAS_US = np.array([43.0, 29.0, 29.0, 29.0, 29.0, 29.0, 43.0], dtype=np.float64)

BFO_CRUISE_TIMES_SEC = np.array([
    hms_to_sec(18, 39, 58),
    hms_to_sec(19, 41,  3),
    hms_to_sec(20, 41,  5),
    hms_to_sec(21, 41, 27),
    hms_to_sec(22, 41, 22),
    hms_to_sec(23, 14,  3),
    hms_to_sec( 0, 11,  0, True),
], dtype=np.float64)
BFO_CRUISE_OBS_HZ = np.array([88.0, 111.0, 141.0, 168.0, 204.0, 217.0, 252.0], dtype=np.float64)
BFO_CRUISE_SIGMAS_HZ = np.full(len(BFO_CRUISE_OBS_HZ), SIGMA_BFO_HZ, dtype=np.float64)


class SatelliteEphemeris:
    """Inmarsat 3F1 Hermite-spline ECEF position/velocity and AFC interpolator."""

    def __init__(self) -> None:
        t = SAT_TABLE4[:, 0]
        self._hermite = CubicHermiteSpline(t, SAT_TABLE4[:, 1:4], SAT_TABLE4[:, 4:7], axis=0)
        self._vel_spline = self._hermite.derivative(1)
        self._afc_t = SAT_AFC_TABLE[:, 0]
        self._afc_v = SAT_AFC_TABLE[:, 1]

    def pos_vel_km(self, t_sec: float) -> Tuple[np.ndarray, np.ndarray]:
        p = np.asarray(self._hermite(t_sec), dtype=np.float64)
        v = np.asarray(self._vel_spline(t_sec), dtype=np.float64)
        return p, v

    def afc_hz(self, t_sec: float) -> float:
        return float(np.interp(t_sec, self._afc_t, self._afc_v))

    def downlink_doppler_hz(self, t_sec: float) -> float:
        pos_s, vel_s = self.pos_vel_km(t_sec)
        diff = GES_PERTH_ECEF_KM - pos_s
        radial_v = float(np.dot(vel_s, diff) / np.linalg.norm(diff))
        return float((F_DOWN_HZ / C_LIGHT_KM_S) * radial_v)


SAT_EPHEM = SatelliteEphemeris()


class IGRF2014Declination:
    """Fast bilinear IGRF-2014 magnetic declination (degrees East positive) on 2014-03-08."""

    def __init__(self, npz_path: Path | None = None):
        if npz_path is None:
            npz_path = Path(__file__).resolve().parent / "data" / "igrf_decl_2014-03-08.npz"
        d = np.load(npz_path)
        lat = np.asarray(d["lat"], dtype=np.float64)
        lon = np.asarray(d["lon"], dtype=np.float64)
        decl = np.asarray(d["D"], dtype=np.float64)
        if lat[0] > lat[-1]:
            lat = lat[::-1].copy()
            decl = decl[::-1, :].copy()
        self._lat0 = float(lat[0])
        self._dlat = float(lat[1] - lat[0])
        self._nlat = len(lat)
        self._lon0 = float(lon[0])
        self._dlon = float(lon[1] - lon[0])
        self._nlon = len(lon)
        self._decl = decl

    def decl_deg(self, lat_deg: float, lon_deg: float) -> float:
        fi = (lat_deg - self._lat0) / self._dlat
        if fi <= 0.0:
            i0, wi = 0, 0.0
        elif fi >= self._nlat - 1:
            i0, wi = self._nlat - 2, 1.0
        else:
            i0 = int(fi)
            wi = fi - i0
        fj = (lon_deg - self._lon0) / self._dlon
        if fj <= 0.0:
            j0, wj = 0, 0.0
        elif fj >= self._nlon - 1:
            j0, wj = self._nlon - 2, 1.0
        else:
            j0 = int(fj)
            wj = fj - j0
        d = self._decl
        return float(
            (1.0 - wi) * ((1.0 - wj) * d[i0, j0] + wj * d[i0, j0 + 1])
            + wi * ((1.0 - wj) * d[i0 + 1, j0] + wj * d[i0 + 1, j0 + 1])
        )


def geodetic_to_ecef_km(lat_deg: float, lon_deg: float, alt_km: float) -> np.ndarray:
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    sin_lat, cos_lat = np.sin(lat), np.cos(lat)
    N = WGS84_A_KM / np.sqrt(1.0 - WGS84_E2 * sin_lat * sin_lat)
    x = (N + alt_km) * cos_lat * np.cos(lon)
    y = (N + alt_km) * cos_lat * np.sin(lon)
    z = (N * (1.0 - WGS84_E2) + alt_km) * sin_lat
    return np.array([x, y, z], dtype=np.float64)


def enu_to_ecef_vel_kms(lat_deg: float, lon_deg: float, ve_kms: float, vn_kms: float, vu_kms: float = 0.0) -> np.ndarray:
    lat = np.deg2rad(lat_deg)
    lon = np.deg2rad(lon_deg)
    slat, clat = np.sin(lat), np.cos(lat)
    slon, clon = np.sin(lon), np.cos(lon)
    vx = -slon * ve_kms - slat * clon * vn_kms + clat * clon * vu_kms
    vy = clon * ve_kms - slat * slon * vn_kms + clat * slon * vu_kms
    vz = clat * vn_kms + slat * vu_kms
    return np.array([vx, vy, vz], dtype=np.float64)


def predict_bto_us(t_sec: float, lat_deg: float, lon_deg: float, alt_ft: float) -> float:
    sat_pos, _ = SAT_EPHEM.pos_vel_km(t_sec)
    ac_pos = geodetic_to_ecef_km(lat_deg, lon_deg, alt_ft * FT_TO_M / 1000.0)
    r_ges_sat = float(np.linalg.norm(sat_pos - GES_PERTH_ECEF_KM))
    r_sat_ac = float(np.linalg.norm(sat_pos - ac_pos))
    return 2.0 * (r_ges_sat + r_sat_ac) / C_LIGHT_KM_S * 1e6 + NOMINAL_BTO_BIAS_US


def predict_bfo_hz(
    t_sec: float,
    lat_deg: float,
    lon_deg: float,
    alt_ft: float,
    ve_ms: float,
    vn_ms: float,
    vu_ms: float = 0.0,
) -> float:
    """Ashton (2015) / Holland (2017) BFO forward model (Hz)."""
    sat_pos, sat_vel = SAT_EPHEM.pos_vel_km(t_sec)
    ac_pos = geodetic_to_ecef_km(lat_deg, lon_deg, alt_ft * FT_TO_M / 1000.0)
    ac_vel = enu_to_ecef_vel_kms(lat_deg, lon_deg, ve_ms / 1000.0, vn_ms / 1000.0, vu_ms / 1000.0)

    # True uplink Doppler (aircraft -> satellite)
    los = sat_pos - ac_pos
    los_unit = los / np.linalg.norm(los)
    v_rel = ac_vel - sat_vel  # closing velocity if positive along los_unit
    df_up = (F_UP_HZ / C_LIGHT_KM_S) * float(np.dot(v_rel, los_unit))

    # AES Doppler pre-compensation assuming sea level, vu=0, nominal geostationary sat at (0, 64.5E)
    nom_lon = np.deg2rad(NOMINAL_SAT_LON_DEG)
    nom_sat = np.array([NOMINAL_SAT_R_KM * np.cos(nom_lon), NOMINAL_SAT_R_KM * np.sin(nom_lon), 0.0])
    ac_pos0 = geodetic_to_ecef_km(lat_deg, lon_deg, 0.0)
    nom_los = nom_sat - ac_pos0
    nom_unit = nom_los / np.linalg.norm(nom_los)
    ac_vel_horiz = enu_to_ecef_vel_kms(lat_deg, lon_deg, ve_ms / 1000.0, vn_ms / 1000.0, 0.0)
    df_comp = -(F_UP_HZ / C_LIGHT_KM_S) * float(np.dot(ac_vel_horiz, nom_unit))
    df_down = SAT_EPHEM.downlink_doppler_hz(t_sec)

    return float(df_up + df_comp + df_down + SAT_EPHEM.afc_hz(t_sec) + NOMINAL_BFO_BIAS_HZ)


def arc_lon_for_lat(arc_index: int, lat_deg: float, alt_ft: float = 35000.0) -> float:
    """Solve for exact eastern-branch longitude (deg E) on BTO Arc `arc_index` at `lat_deg`."""
    t_sec = float(BTO_ARC_TIMES_SEC[arc_index])
    target_bto = float(BTO_ARC_OBS_US[arc_index])

    def f(lon: float) -> float:
        return predict_bto_us(t_sec, lat_deg, lon, alt_ft) - target_bto

    # Eastern Indian Ocean branch lies between 65E and 125E
    return float(brentq(f, 65.0, 125.0, xtol=1e-7))


def haversine_nm(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = np.deg2rad(lat1), np.deg2rad(lat2)
    dp = p2 - p1
    dl = np.deg2rad(lon2 - lon1)
    a = np.sin(0.5 * dp) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(0.5 * dl) ** 2
    return float(2.0 * R_EARTH_MEAN_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0))) / NM_TO_KM)


@dataclass
class TrajectoryResult:
    mode: str
    speed_mode: str
    mach_cmd: float
    fl_cmd: float
    steer_deg: float
    t_fmt_sec: float
    lat_arc7: float
    lon_arc7: float
    fuel_burned_kg: float
    fuel_margin_kg: float          # usable_fuel_1825 - fuel_burned (positive = excess, negative = deficit)
    fuel_exhaustion_t_sec: Optional[float]
    mean_tas_kt: float
    mean_gs_kt: float
    mean_tailwind_kt: float
    mean_disa_c: float
    air_dist_nm: float
    gnd_dist_nm: float
    bto_pred_us: np.ndarray
    bto_res_us: np.ndarray
    bto_rms_us: float
    bto_chi2: float
    bfo_pred_hz: np.ndarray
    bfo_res_hz: np.ndarray
    bfo_rms_hz: float
    bfo_chi2: float
    end_u_kt: float
    end_v_kt: float


def _ground_vel_from_steering(
    mode: str,
    steer_deg: float,
    tas_ms: float,
    u_ms: float,
    v_ms: float,
    decl_deg: float,
) -> Tuple[float, float, float]:
    """Compute (ve_ms, vn_ms, tailwind_ms) for given autopilot steering mode.

    Modes:
      - const_true_track: maintain constant true track = steer_deg
      - const_mag_track: maintain constant magnetic track = steer_deg (true track = steer + decl)
      - const_true_heading: maintain constant true heading = steer_deg (wind-drifted)
      - const_mag_heading: maintain constant magnetic heading = steer_deg (true hdg = steer + decl)
    """
    if mode in ("const_true_heading", "const_mag_heading"):
        hdg_deg = steer_deg + (decl_deg if mode == "const_mag_heading" else 0.0)
        hdg = np.deg2rad(hdg_deg)
        ve_air = tas_ms * np.sin(hdg)
        vn_air = tas_ms * np.cos(hdg)
        ve = ve_air + u_ms
        vn = vn_air + v_ms
        gs = np.hypot(ve, vn)
        tw = gs - tas_ms
        return float(ve), float(vn), float(tw)

    # Track-holding mode (solve wind triangle for ground speed along track)
    trk_deg = steer_deg + (decl_deg if mode == "const_mag_track" else 0.0)
    trk = np.deg2rad(trk_deg)
    tx, ty = np.sin(trk), np.cos(trk)
    w_along = u_ms * tx + v_ms * ty
    w_cross = -u_ms * ty + v_ms * tx
    radicand = tas_ms * tas_ms - w_cross * w_cross
    if radicand <= 0.0:
        gs = max(10.0, w_along)
    else:
        gs = w_along + np.sqrt(radicand)
    return float(gs * tx), float(gs * ty), float(gs - tas_ms)


def integrate_trajectory(
    atm: RealAtmosphere2014,
    igrf: IGRF2014Declination,
    mode: str,
    steer_deg: float,
    fl_cmd: float,
    speed_mode: str = "const_mach",
    mach_cmd: float = 0.84,
    t_fmt_sec: float = hms_to_sec(18, 28, 0),
    step_climb: bool = False,
    params: B777_200ER_Params = DEFAULT_B777,
    dt_sec: float = 30.0,
) -> TrajectoryResult:
    """Integrate 9M-MRO from radar fix (18:22:12Z) to Arc 7 (00:19:29Z) under real 2014 winds/T."""
    t_start = RADAR_T_SEC
    t_arc1 = float(BTO_ARC_TIMES_SEC[0])   # 18:25:27Z (fuel budget reference epoch)
    t_end = float(BTO_ARC_TIMES_SEC[-1])   # 00:19:29Z

    # Build sorted event grid including all BTO and BFO observation timestamps
    base_times = np.arange(t_start, t_end, dt_sec, dtype=np.float64)
    all_times = np.unique(np.concatenate([
        base_times,
        np.array([t_fmt_sec, t_end]),
        BTO_ARC_TIMES_SEC,
        BFO_CRUISE_TIMES_SEC,
    ]))
    all_times = all_times[(all_times >= t_start) & (all_times <= t_end)]

    lat = RADAR_LAT_DEG
    lon = RADAR_LON_DEG
    # Start mass slightly higher at 18:22:12 so mass at 18:25:27 equals params.mass_1825_kg
    # (~3.25 min at ~6500 kg/hr = ~352 kg)
    mass_kg = params.mass_1825_kg + 352.0
    fuel_burned_since_1825 = 0.0
    usable_fuel = params.usable_fuel_1825_kg
    exhaustion_t: Optional[float] = None

    bto_pred = np.zeros(len(BTO_ARC_TIMES_SEC), dtype=np.float64)
    bfo_pred = np.zeros(len(BFO_CRUISE_TIMES_SEC), dtype=np.float64)
    bto_map = {float(t): i for i, t in enumerate(BTO_ARC_TIMES_SEC)}
    bfo_map = {float(t): i for i, t in enumerate(BFO_CRUISE_TIMES_SEC)}

    sum_tas = 0.0
    sum_gs = 0.0
    sum_tw = 0.0
    sum_disa = 0.0
    sum_dt_cruise = 0.0
    air_dist_nm = 0.0
    gnd_dist_nm = 0.0

    # Pre-radar leg (18:22:12 -> t_fmt): flown at FL350, M0.84, track 300 deg
    def current_fl(t_s: float, m_kg: float) -> float:
        if t_s < t_fmt_sec:
            return 350.0
        if not step_climb:
            return fl_cmd
        # Standard B777-200ER step-climb schedule: FL350 -> FL370 (<202t) -> FL390 (<188t)
        if m_kg < 188000.0:
            return 390.0
        if m_kg < 202000.0:
            return 370.0
        return 350.0

    def current_mach(t_s: float, fl: float, m_kg: float, T_k: float) -> float:
        if t_s < t_fmt_sec:
            return 0.84
        if speed_mode == "const_mach":
            return mach_cmd
        mrc, lrc = compute_mrc_lrc_mach(m_kg, fl, T_k, params)
        if speed_mode == "MRC":
            return mrc
        if speed_mode == "LRC":
            return lrc
        raise ValueError(f"Unknown speed_mode: {speed_mode}")

    end_u_kt = 0.0
    end_v_kt = 0.0

    for idx in range(len(all_times)):
        t_cur = float(all_times[idx])
        fl_cur = current_fl(t_cur, mass_kg)
        u_ms, v_ms, T_k, disa_c = atm.sample(t_cur, fl_cur, lat, lon)
        m_cur = current_mach(t_cur, fl_cur, mass_kg, T_k)
        aero = fuel_flow_kg_s(mass_kg, fl_cur, m_cur, T_k, params)
        tas_ms = aero["tas_ms"]
        decl = igrf.decl_deg(lat, lon)

        if t_cur < t_fmt_sec:
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                "const_true_track", RADAR_INIT_TRACK_DEG, tas_ms, u_ms, v_ms, decl
            )
        else:
            ve_ms, vn_ms, tw_ms = _ground_vel_from_steering(
                mode, steer_deg, tas_ms, u_ms, v_ms, decl
            )

        if t_cur in bto_map:
            bto_pred[bto_map[t_cur]] = predict_bto_us(t_cur, lat, lon, fl_cur * 100.0)
        if t_cur in bfo_map:
            bfo_pred[bfo_map[t_cur]] = predict_bfo_hz(t_cur, lat, lon, fl_cur * 100.0, ve_ms, vn_ms, 0.0)

        if idx == len(all_times) - 1:
            end_u_kt = u_ms * MS_TO_KT
            end_v_kt = v_ms * MS_TO_KT
            break

        dt = float(all_times[idx + 1] - t_cur)
        # Midpoint step on sphere (WGS84 local radii)
        dlat_rad = (vn_ms * dt) / (R_EARTH_MEAN_KM * 1000.0)
        lat_mid = lat + 0.5 * np.rad2deg(dlat_rad)
        dlon_rad = (ve_ms * dt) / (R_EARTH_MEAN_KM * 1000.0 * max(np.cos(np.deg2rad(lat_mid)), 1e-6))

        lat += np.rad2deg(dlat_rad)
        lon += np.rad2deg(dlon_rad)

        dfuel = aero["ff_kg_s"] * dt
        mass_kg = max(params.zfw_kg + params.unusable_fuel_kg, mass_kg - dfuel)

        if t_cur >= t_arc1 - 1e-6:
            fuel_burned_since_1825 += dfuel
            if exhaustion_t is None and fuel_burned_since_1825 >= usable_fuel:
                # Linear interpolation for exact exhaustion second
                overshoot = fuel_burned_since_1825 - usable_fuel
                exhaustion_t = t_cur + dt - overshoot / max(aero["ff_kg_s"], 1e-9)
            gs_ms = float(np.hypot(ve_ms, vn_ms))
            sum_tas += tas_ms * dt
            sum_gs += gs_ms * dt
            sum_tw += tw_ms * dt
            sum_disa += disa_c * dt
            sum_dt_cruise += dt
            air_dist_nm += (tas_ms * dt) / NM_TO_M
            gnd_dist_nm += (gs_ms * dt) / NM_TO_M

    bto_res = bto_pred - BTO_ARC_OBS_US
    bfo_res = bfo_pred - BFO_CRUISE_OBS_HZ
    # Use Arcs 2..7 for cruise BTO fit (Arc 1 is pre-FMT radar anchor)
    bto_chi2 = float(np.sum((bto_res[1:] / BTO_ARC_SIGMAS_US[1:]) ** 2))
    bto_rms = float(np.sqrt(np.mean(bto_res[1:] ** 2)))
    bfo_chi2 = float(np.sum((bfo_res / BFO_CRUISE_SIGMAS_HZ) ** 2))
    bfo_rms = float(np.sqrt(np.mean(bfo_res ** 2)))

    return TrajectoryResult(
        mode=mode,
        speed_mode=speed_mode,
        mach_cmd=float(mach_cmd),
        fl_cmd=float(fl_cmd),
        steer_deg=float(steer_deg),
        t_fmt_sec=float(t_fmt_sec),
        lat_arc7=float(lat),
        lon_arc7=float(lon),
        fuel_burned_kg=float(fuel_burned_since_1825),
        fuel_margin_kg=float(usable_fuel - fuel_burned_since_1825),
        fuel_exhaustion_t_sec=exhaustion_t,
        mean_tas_kt=float((sum_tas / sum_dt_cruise) * MS_TO_KT),
        mean_gs_kt=float((sum_gs / sum_dt_cruise) * MS_TO_KT),
        mean_tailwind_kt=float((sum_tw / sum_dt_cruise) * MS_TO_KT),
        mean_disa_c=float(sum_disa / sum_dt_cruise),
        air_dist_nm=float(air_dist_nm),
        gnd_dist_nm=float(gnd_dist_nm),
        bto_pred_us=bto_pred,
        bto_res_us=bto_res,
        bto_rms_us=bto_rms,
        bto_chi2=bto_chi2,
        bfo_pred_hz=bfo_pred,
        bfo_res_hz=bfo_res,
        bfo_rms_hz=bfo_rms,
        bfo_chi2=bfo_chi2,
        end_u_kt=float(end_u_kt),
        end_v_kt=float(end_v_kt),
    )


if __name__ == "__main__":
    atm = RealAtmosphere2014()
    igrf = IGRF2014Declination()
    print("Arc 7 coordinates (00:19:29Z, BTO=18400 us, FL350):")
    for lat7 in [-29.0, -31.8, -32.0, -32.2, -34.5, -35.0, -35.6, -37.36, -38.5]:
        lon7 = arc_lon_for_lat(6, lat7, 35000.0)
        print(f"  lat={lat7:6.2f} -> lon={lon7:7.3f} E")
    # Quick test trajectory toward ~35S
    res = integrate_trajectory(atm, igrf, "const_true_track", 186.5, 350.0, "const_mach", 0.84, hms_to_sec(18, 35, 0))
    print(
        f"\nTest track 186.5 deg, FL350, M0.84, FMT 18:35Z -> Arc7 ({res.lat_arc7:.2f}S, {res.lon_arc7:.2f}E), "
        f"burn={res.fuel_burned_kg:.0f} kg, margin={res.fuel_margin_kg:+.0f} kg, "
        f"mean_tw={res.mean_tailwind_kt:+.1f} kt, dISA={res.mean_disa_c:+.1f} C, "
        f"BTO_rms={res.bto_rms_us:.1f} us, BFO_rms={res.bfo_rms_hz:.1f} Hz"
    )
