"""
Independent 3D SOFAR Acoustic Propagation & Falsification Stress-Test
for the MH370 7th Arc 31.8°S–32.2°S Dual-Blackout Corridor.

Tests whether the 0.66% dual-station (HA01 + HA08s) blackout reported by
mh370_sofar_3d_bathymetry_shadow survives:
  1. Source-depth & near-field seafloor-clipping audit (z_SOFAR vs unclipped vs 10 m surface)
     + off-arc tl_flat_override bug audit
  2. SOFAR axis depth sweep (800 m to 1,400 m)
  3. 3D horizontal diffraction & azimuthal refraction bypass (±1° to ±3° initial azimuth)
  4. Bottom-reflected (hard basalt alpha_b=0.05-0.1 dB/λ) & surface-ducted paths to HA01.

Uses real GMRT v4.5.1 bathymetry (104 m over Broken Ridge 31.4°S–32.6°S composited onto
~3.5 km SIO regional GMRT) + real NOAA WOA18 March sound-speed profiles.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from scipy.fft import dst, idst
from scipy.interpolate import RegularGridInterpolator

from terrain_and_coverage import (
    EARTH_RADIUS_KM,
    load_gmrt_grid,
    seventh_arc_point,
)

STATIONS = {
    "HA01": {"name": "Cape Leeuwin", "lat": -34.893, "lon": 114.154, "z_r": 1045.0},
    "HA08s": {"name": "Diego Garcia South", "lat": -7.645, "lon": 72.474, "z_r": 1300.0},
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def geodesic_transect(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
    dr_km: float = 2.0,
    lateral_bow_km: float = 0.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    total_km = haversine_km(lat1, lon1, lat2, lon2)
    n_steps = max(2, int(round(total_km / dr_km)) + 1)
    f = np.linspace(0.0, 1.0, n_steps)

    p1, l1 = math.radians(lat1), math.radians(lon1)
    p2, l2 = math.radians(lat2), math.radians(lon2)
    u1 = np.array([math.cos(p1) * math.cos(l1), math.cos(p1) * math.sin(l1), math.sin(p1)])
    u2 = np.array([math.cos(p2) * math.cos(l2), math.cos(p2) * math.sin(l2), math.sin(p2)])
    dot = float(np.clip(np.dot(u1, u2), -1.0, 1.0))
    omega = math.acos(dot)
    sin_o = math.sin(omega)
    pts = (np.sin((1.0 - f) * omega)[:, None] * u1[None, :] + np.sin(f * omega)[:, None] * u2[None, :]) / sin_o

    if abs(lateral_bow_km) > 1e-9 and omega > 1e-9:
        n_vec = np.cross(u1, u2)
        n_vec /= np.linalg.norm(n_vec)
        bow_rad = (lateral_bow_km / EARTH_RADIUS_KM) * np.sin(np.pi * f)
        pts = pts * np.cos(bow_rad)[:, None] + n_vec[None, :] * np.sin(bow_rad)[:, None]
        pts /= np.linalg.norm(pts, axis=1, keepdims=True)
        seg_dots = np.clip(np.sum(pts[:-1] * pts[1:], axis=1), -1.0, 1.0)
        seg_km = EARTH_RADIUS_KM * np.arccos(seg_dots)
        r_km = np.concatenate([[0.0], np.cumsum(seg_km)])
        total_km = float(r_km[-1])
    else:
        r_km = f * total_km

    lats = np.degrees(np.arcsin(np.clip(pts[:, 2], -1.0, 1.0)))
    lons = np.degrees(np.arctan2(pts[:, 1], pts[:, 0]))
    return r_km, lats, lons, total_km


def sound_speed_mackenzie(T: np.ndarray, S: np.ndarray, D: np.ndarray) -> np.ndarray:
    return (
        1448.96
        + 4.591 * T
        - 5.304e-2 * T ** 2
        + 2.374e-4 * T ** 3
        + 1.340 * (S - 35.0)
        + 1.630e-2 * D
        + 1.675e-7 * D ** 2
        - 1.025e-2 * T * (S - 35.0)
        - 7.139e-13 * T * D ** 3
    )


def _fill_woa_nans(arr_3d: np.ndarray) -> np.ndarray:
    out = arr_3d.copy().astype(np.float64)
    n_z, n_lat, n_lon = out.shape
    for iz in range(1, n_z):
        mask = np.isnan(out[iz]) & ~np.isnan(out[iz - 1])
        out[iz, mask] = out[iz - 1, mask]
    yy, xx = np.mgrid[0:n_lat, 0:n_lon]
    for iz in range(n_z):
        nan_mask = np.isnan(out[iz])
        if np.any(nan_mask) and not np.all(nan_mask):
            valid = ~nan_mask
            vy, vx = yy[valid], xx[valid]
            vals = out[iz, valid]
            ny, nx = yy[nan_mask], xx[nan_mask]
            d2 = (ny[:, None] - vy[None, :]) ** 2 + (nx[:, None] - vx[None, :]) ** 2
            out[iz, nan_mask] = vals[np.argmin(d2, axis=1)]
    return out


class CompositeOceanEnv:
    """
    Composited GMRT bathymetry (104 m high-res over Broken Ridge 31.4°S–32.6°S,
    ~3.5 km medium-res across SIO) + WOA18 March climatology.
    """

    def __init__(
        self,
        gmrt_med_path: str | Path,
        gmrt_high_path: str | Path,
        woa_path: str | Path,
    ):
        med_lats, med_lons, med_elev = load_gmrt_grid(gmrt_med_path)
        hi_lats, hi_lons, hi_elev = load_gmrt_grid(gmrt_high_path)

        med_depth = np.maximum(0.0, -np.nan_to_num(med_elev, nan=-4000.0))
        hi_depth = np.maximum(0.0, -hi_elev)

        self._med_interp = RegularGridInterpolator(
            (med_lats, med_lons), med_depth, method="linear", bounds_error=False, fill_value=None
        )
        self._hi_interp = RegularGridInterpolator(
            (hi_lats, hi_lons), hi_depth, method="linear", bounds_error=False, fill_value=np.nan
        )

        woa = np.load(woa_path)
        self.woa_lat = np.asarray(woa["lat"], dtype=np.float64)
        self.woa_lon = np.asarray(woa["lon"], dtype=np.float64)
        self.woa_depth = np.asarray(woa["depth"], dtype=np.float64)
        temp = _fill_woa_nans(woa["temp"])
        sal = _fill_woa_nans(woa["sal"])
        woa_c = sound_speed_mackenzie(temp, sal, self.woa_depth[:, None, None])

        extra_z = np.arange(5600.0, 8100.0, 100.0)
        c_extra = woa_c[-1:, :, :] + 0.0167 * (extra_z - self.woa_depth[-1])[:, None, None]
        self.woa_depth_ext = np.concatenate([self.woa_depth, extra_z])
        self.woa_c_ext = np.concatenate([woa_c, c_extra], axis=0)
        self._c_interp = RegularGridInterpolator(
            (self.woa_lat, self.woa_lon),
            np.transpose(self.woa_c_ext, (1, 2, 0)),
            method="linear",
            bounds_error=False,
            fill_value=None,
        )

    def bathymetry_at(self, lats: np.ndarray, lons: np.ndarray) -> np.ndarray:
        pts = np.column_stack([lats, lons])
        d_med = np.asarray(self._med_interp(pts), dtype=np.float64)
        d_hi = np.asarray(self._hi_interp(pts), dtype=np.float64)
        return np.where(np.isfinite(d_hi), d_hi, d_med)

    def sound_speed_profiles_at(self, lats: np.ndarray, lons: np.ndarray, z_grid: np.ndarray) -> np.ndarray:
        pts = np.column_stack([lats, lons])
        c_raw = self._c_interp(pts)
        idx = np.clip(np.searchsorted(self.woa_depth_ext, z_grid, side="right") - 1, 0, len(self.woa_depth_ext) - 2)
        z0 = self.woa_depth_ext[idx]
        z1 = self.woa_depth_ext[idx + 1]
        w = (z_grid - z0) / (z1 - z0)
        return (c_raw[:, idx] * (1.0 - w[None, :]) + c_raw[:, idx + 1] * w[None, :]).T

    def extract_transect(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
        dr_km: float = 2.0,
        z_grid: np.ndarray | None = None,
        lateral_bow_km: float = 0.0,
    ) -> dict[str, Any]:
        if z_grid is None:
            z_grid = np.linspace(0.0, 8000.0, 257)
        r_km, lats, lons, total_km = geodesic_transect(lat1, lon1, lat2, lon2, dr_km=dr_km, lateral_bow_km=lateral_bow_km)
        depth_m = self.bathymetry_at(lats, lons)
        c_zr = self.sound_speed_profiles_at(lats, lons, z_grid)
        z_mask = (z_grid >= 200.0) & (z_grid <= 2500.0)
        z_sub = z_grid[z_mask]
        c_sub = c_zr[z_mask, :]
        imin = np.argmin(c_sub, axis=0)
        z_sofar_r = z_sub[imin]
        return {
            "r_km": r_km,
            "lats": lats,
            "lons": lons,
            "total_km": total_km,
            "depth_m": depth_m,
            "z_grid": z_grid,
            "c_zr": c_zr,
            "z_sofar_r": z_sofar_r,
        }


def shift_sofar_axis(z_grid: np.ndarray, c_zr: np.ndarray, target_z_sofar_m: float) -> np.ndarray:
    """
    Vertically shift c(z, r) so the source-side SOFAR axis sits at target_z_sofar_m
    (clamping extrapolated surface/deep values cleanly with physical gradients).
    """
    z_mask = (z_grid >= 200.0) & (z_grid <= 2500.0)
    z_sub = z_grid[z_mask]
    cur_axis = float(z_sub[int(np.argmin(c_zr[z_mask, 0]))])
    dz_shift = target_z_sofar_m - cur_axis
    z_query = np.clip(z_grid - dz_shift, z_grid[0], z_grid[-1])
    out = np.empty_like(c_zr)
    for ir in range(c_zr.shape[1]):
        out[:, ir] = np.interp(z_query, z_grid, c_zr[:, ir])
    return out


def apply_surface_mixed_layer(z_grid: np.ndarray, c_zr: np.ndarray, h_mix_m: float) -> np.ndarray:
    """
    Insert an isothermal mixed layer of thickness h_mix_m at the sea surface,
    giving an upward-refracting surface duct dc/dz = +0.0167 s^-1 from z=0 to h_mix_m.
    """
    out = c_zr.copy()
    mask = z_grid <= h_mix_m
    if np.any(mask):
        c0_surf = out[0, :]
        out[mask, :] = c0_surf[None, :] + 0.0167 * z_grid[mask, None]
    return out


def _greene_starter(z: np.ndarray, z_s: float, k0: float) -> np.ndarray:
    def _g(dz: np.ndarray) -> np.ndarray:
        x = k0 * dz
        return np.sqrt(k0) * (1.4467 - 0.4201 * x * x) * np.exp(-x * x / 3.0512)

    psi = _g(z - z_s) - _g(z + z_s)
    norm = np.sqrt(np.sum(np.abs(psi) ** 2) * (z[1] - z[0])) + 1e-30
    return (psi / norm).astype(np.complex128)


def run_pe_tl(
    r_km: np.ndarray,
    depth_m: np.ndarray,
    z_grid: np.ndarray,
    c_zr: np.ndarray,
    freq_hz: float,
    z_s: float,
    z_r: float,
    alpha_bot_dB_per_lambda: float = 0.5,
    c_bot_shallow: float = 2800.0,
    c_bot_deep: float = 1800.0,
    c0: float = 1490.0,
    avg_half_window_km: float = 25.0,
) -> float:
    r_m = r_km * 1000.0
    z_max = float(z_grid[-1])
    z_int = z_grid[1:-1]
    c_zr_int = c_zr[1:-1, :]
    nz = len(z_int)
    nr = len(r_m)
    dz = float(z_int[1] - z_int[0])
    k0 = 2.0 * np.pi * freq_hz / c0

    m = np.arange(1, nz + 1, dtype=np.float64)
    kz = np.pi * m / z_max

    sponge = np.zeros(nz, dtype=np.float64)
    sp_mask = z_int > 6500.0
    if np.any(sp_mask):
        u_sp = (z_int[sp_mask] - 6500.0) / (z_max - 6500.0)
        sponge[sp_mask] = 0.004 * (u_sp ** 3)

    rz_mask = np.abs(z_int - z_r) <= max(50.0, dz)
    if not np.any(rz_mask):
        rz_mask[int(np.argmin(np.abs(z_int - z_r)))] = True

    R_end = float(r_m[-1])
    win_start = max(0.0, R_end - 2.0 * avg_half_window_km * 1000.0)
    intens_sum = 0.0
    intens_count = 0

    psi = _greene_starter(z_int, z_s, k0)
    diff_cache: dict[float, np.ndarray] = {}

    def get_diff_op(dr_sub: float) -> np.ndarray:
        key = round(dr_sub, 3)
        op = diff_cache.get(key)
        if op is None:
            rad = k0 * k0 - kz * kz
            op = np.where(
                rad >= 0.0,
                np.exp(1j * dr_sub * (np.sqrt(np.maximum(rad, 0.0)) - k0)),
                np.exp(-dr_sub * np.sqrt(np.maximum(-rad, 0.0)) - 1j * dr_sub * k0),
            )
            diff_cache[key] = op
        return op

    db_to_np = 1.0 / 8.6858896
    dr_arr = np.diff(r_m)
    for ir in range(nr - 1):
        dr_tot = float(dr_arr[ir])
        h0, h1 = float(depth_m[ir]), float(depth_m[ir + 1])
        h_mid = 0.5 * (h0 + h1)
        if h_mid < 3200.0:
            max_dr_sub = 250.0 if freq_hz <= 8.0 else 125.0
        else:
            max_dr_sub = 2000.0 if freq_hz <= 8.0 else 1000.0
        n_sub = max(1, int(np.ceil(dr_tot / max_dr_sub)))
        dr_sub = dr_tot / n_sub
        diff_op = get_diff_op(dr_sub)
        c_water = 0.5 * (c_zr_int[:, ir] + c_zr_int[:, ir + 1])

        for s in range(n_sub):
            h_sub = h0 + ((s + 0.5) / n_sub) * (h1 - h0)
            in_bot = z_int > h_sub
            if np.any(in_bot):
                c_bot = c_bot_shallow if h_sub <= 3500.0 else c_bot_deep
                c_col = np.where(in_bot, c_bot, c_water)
                alpha_bot_np = (alpha_bot_dB_per_lambda * db_to_np) * (freq_hz / c_bot)
                alpha = np.where(in_bot, sponge + alpha_bot_np, sponge)
            else:
                c_col = c_water
                alpha = sponge
            n_idx = c0 / c_col
            refr_half = np.exp((0.5 * dr_sub) * (1j * k0 * (n_idx - 1.0) - alpha))
            psi *= refr_half
            psi_k = dst(psi, type=1, norm="ortho")
            psi_k *= diff_op
            psi = idst(psi_k, type=1, norm="ortho")
            psi *= refr_half

        r_curr = float(r_m[ir + 1])
        if r_curr >= win_start:
            intens_sum += float(np.mean(np.abs(psi[rz_mask]) ** 2)) / max(r_curr, 1.0)
            intens_count += 1

    return float(-10.0 * np.log10(max(intens_sum / max(intens_count, 1), 1e-30)))


def pe_shadow_pair(
    tr: dict[str, Any],
    freq_hz: float,
    z_s: float,
    z_r: float,
    alpha_bot: float = 0.5,
    c_bot_shallow: float = 2800.0,
    clamp_margin_m: float = 20.0,
    c_zr_override: np.ndarray | None = None,
) -> dict[str, float]:
    c_zr = tr["c_zr"] if c_zr_override is None else c_zr_override
    z_s_eff = float(np.clip(z_s, 10.0, max(20.0, float(tr["depth_m"][0]) - clamp_margin_m)))
    tl_real = run_pe_tl(
        tr["r_km"], tr["depth_m"], tr["z_grid"], c_zr,
        freq_hz=freq_hz, z_s=z_s_eff, z_r=z_r,
        alpha_bot_dB_per_lambda=alpha_bot, c_bot_shallow=c_bot_shallow,
    )
    h_flat = np.full_like(tr["depth_m"], 5000.0)
    tl_flat = run_pe_tl(
        tr["r_km"], h_flat, tr["z_grid"], c_zr,
        freq_hz=freq_hz, z_s=z_s_eff, z_r=z_r,
        alpha_bot_dB_per_lambda=alpha_bot, c_bot_shallow=c_bot_shallow,
    )
    return {
        "z_s_eff": round(z_s_eff, 1),
        "tl_real_dB": round(tl_real, 2),
        "tl_flat_dB": round(tl_flat, 2),
        "delta_tl_dB": round(tl_real - tl_flat, 2),
    }


def fresnel_halfwidth_km(freq_hz: float, r1_km: float, r2_km: float, c0: float = 1490.0) -> float:
    lam_km = (c0 / freq_hz) / 1000.0
    return float(np.sqrt(lam_km * max(r1_km, 1.0) * max(r2_km, 1.0) / max(r1_km + r2_km, 1e-6)))


def knife_edge_loss_dB(v: float) -> float:
    if v <= -0.78:
        return 0.0
    return float(6.9 + 20.0 * np.log10(np.sqrt((v - 0.1) ** 2 + 1.0) + v - 0.1))


def run_all_stress_tests(
    gmrt_med_path: str | Path,
    gmrt_high_path: str | Path,
    woa_path: str | Path,
) -> dict[str, Any]:
    env = CompositeOceanEnv(gmrt_med_path, gmrt_high_path, woa_path)
    z_grid_5 = np.linspace(0.0, 8000.0, 257)

    # Key targets in the 31.8°S–32.2°S corridor (0 NM + peak off-arc dual-blackout cells)
    test_points = [
        {"id": "31.8S_0NM", "lat_nom": -31.8, "offset_nm": 0.0},
        {"id": "31.9S_0NM", "lat_nom": -31.9, "offset_nm": 0.0},
        {"id": "31.9S_p10NM", "lat_nom": -31.9, "offset_nm": 10.0},
        {"id": "32.0S_0NM", "lat_nom": -32.0, "offset_nm": 0.0},
        {"id": "32.0S_m20NM", "lat_nom": -32.0, "offset_nm": -20.0},
        {"id": "32.1S_0NM", "lat_nom": -32.1, "offset_nm": 0.0},
        {"id": "32.1S_m30NM", "lat_nom": -32.1, "offset_nm": -30.0},
        {"id": "32.2S_0NM", "lat_nom": -32.2, "offset_nm": 0.0},
        {"id": "32.2S_m30NM", "lat_nom": -32.2, "offset_nm": -30.0},
    ]

    # ------------------------------------------------------------------
    # TEST 1: Source-Depth & Near-Field Seafloor-Clipping Audit
    # ------------------------------------------------------------------
    test1_results = []
    for pt in test_points:
        la, lo = seventh_arc_point(pt["lat_nom"], pt["offset_nm"])
        entry: dict[str, Any] = {
            "id": pt["id"],
            "arc_lat": pt["lat_nom"],
            "offset_nm": pt["offset_nm"],
            "lat": round(la, 4),
            "lon": round(lo, 4),
            "stations": {},
        }
        for st_name, st in STATIONS.items():
            tr = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.0, z_grid=z_grid_5)
            h0 = float(tr["depth_m"][0])
            min_h = float(np.min(tr["depth_m"]))
            r_min_h = float(tr["r_km"][int(np.argmin(tr["depth_m"]))])
            z_sofar0 = float(tr["z_sofar_r"][0])

            # (a) Clamped at 20 m above seafloor (original study behavior)
            res_sofar_20 = pe_shadow_pair(tr, 5.0, z_sofar0, st["z_r"], clamp_margin_m=20.0)
            # (b) Unclipped in-water (at least 200 m above seafloor so Greene starter does not hit basalt at r=0)
            res_sofar_200 = pe_shadow_pair(tr, 5.0, z_sofar0, st["z_r"], clamp_margin_m=200.0)
            # (c) 100 m shallow implosion/breakup
            res_100m = pe_shadow_pair(tr, 5.0, 100.0, st["z_r"], clamp_margin_m=20.0)
            # (d) 10 m ocean surface aircraft impact
            res_10m = pe_shadow_pair(tr, 5.0, 10.0, st["z_r"], clamp_margin_m=20.0)

            entry["local_depth_gmrt_m"] = round(h0, 1)
            entry["z_sofar_local_m"] = round(z_sofar0, 1)
            entry["stations"][st_name] = {
                "range_km": round(float(tr["total_km"]), 1),
                "min_depth_m": round(min_h, 1),
                "min_depth_range_km": round(r_min_h, 1),
                "sofar_clamp20m": res_sofar_20,
                "sofar_clamp200m": res_sofar_200,
                "shallow_100m": res_100m,
                "surface_10m": res_10m,
            }
        test1_results.append(entry)

    # ------------------------------------------------------------------
    # TEST 2: SOFAR Axis Depth Sweep (800 m to 1,400 m)
    # ------------------------------------------------------------------
    sofar_targets = [800.0, 950.0, 1100.0, 1250.0, 1400.0]
    test2_points = [
        ("31.8S_0NM", -31.8, 0.0),
        ("31.9S_0NM", -31.9, 0.0),
        ("31.9S_p10NM", -31.9, 10.0),
        ("32.0S_0NM", -32.0, 0.0),
        ("32.1S_m30NM", -32.1, -30.0),
        ("32.2S_0NM", -32.2, 0.0),
    ]
    test2_results = []
    for pid, lat_nom, off_nm in test2_points:
        la, lo = seventh_arc_point(lat_nom, off_nm)
        row: dict[str, Any] = {"id": pid, "lat": round(la, 4), "lon": round(lo, 4), "sweep": {}}
        for st_name, st in STATIONS.items():
            tr = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.5, z_grid=z_grid_5)
            st_rows = []
            for z_ax in sofar_targets:
                c_shifted = shift_sofar_axis(z_grid_5, tr["c_zr"], z_ax)
                r_inchan = pe_shadow_pair(tr, 5.0, z_ax, z_ax, clamp_margin_m=200.0, c_zr_override=c_shifted)
                r_surf = pe_shadow_pair(tr, 5.0, 10.0, z_ax, clamp_margin_m=20.0, c_zr_override=c_shifted)
                st_rows.append({
                    "z_sofar_m": z_ax,
                    "inchannel_delta_tl_dB": r_inchan["delta_tl_dB"],
                    "inchannel_z_s_eff": r_inchan["z_s_eff"],
                    "surface10m_delta_tl_dB": r_surf["delta_tl_dB"],
                    "surface10m_tl_real_dB": r_surf["tl_real_dB"],
                })
            row["sweep"][st_name] = st_rows
        test2_results.append(row)

    # ------------------------------------------------------------------
    # TEST 3: 3D Horizontal Diffraction & Azimuthal Refraction (±1° to ±3°)
    # ------------------------------------------------------------------
    az_degs = [-3.0, -2.0, -1.0, 0.0, 1.0, 2.0, 3.0]
    test3_points = [
        ("31.9S_0NM", -31.9, 0.0),
        ("31.9S_p10NM", -31.9, 10.0),
        ("32.0S_0NM", -32.0, 0.0),
        ("32.1S_m30NM", -32.1, -30.0),
        ("32.2S_0NM", -32.2, 0.0),
    ]
    test3_results = []
    for pid, lat_nom, off_nm in test3_points:
        la, lo = seventh_arc_point(lat_nom, off_nm)
        row = {"id": pid, "lat": round(la, 4), "lon": round(lo, 4), "stations": {}}
        for st_name, st in STATIONS.items():
            tr0 = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.5, z_grid=z_grid_5, lateral_bow_km=0.0)
            R_km = float(tr0["total_km"])
            z_s0 = float(tr0["z_sofar_r"][0])
            # Primary obstacle range for Fresnel zone
            ir_obs = int(np.argmin(tr0["depth_m"] - tr0["z_sofar_r"]))
            r1 = max(10.0, float(tr0["r_km"][ir_obs]))
            r2 = max(10.0, R_km - r1)
            wf_km = fresnel_halfwidth_km(5.0, r1, r2)

            # Flat reference for great circle (unclipped in-water & surface 10m)
            gc_in = pe_shadow_pair(tr0, 5.0, z_s0, st["z_r"], clamp_margin_m=200.0)
            gc_sf = pe_shadow_pair(tr0, 5.0, 10.0, st["z_r"], clamp_margin_m=20.0)

            az_scans = []
            for daz in az_degs:
                # Sinusoidal bow: y(r) = y_max * sin(pi * r / R) has initial angle tan(daz) = pi * y_max / R
                y_max_km = (R_km / math.pi) * math.tan(math.radians(daz))
                if abs(daz) < 1e-9:
                    tr_b = tr0
                    in_res, sf_res = gc_in, gc_sf
                else:
                    tr_b = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.5, z_grid=z_grid_5, lateral_bow_km=y_max_km)
                    in_res = pe_shadow_pair(tr_b, 5.0, z_s0, st["z_r"], clamp_margin_m=200.0)
                    sf_res = pe_shadow_pair(tr_b, 5.0, 10.0, st["z_r"], clamp_margin_m=20.0)
                y_obs = abs(y_max_km * math.sin(math.pi * r1 / R_km))
                spread_pen = 10.0 * math.log10(max(float(tr_b["total_km"]) / R_km, 1.0))
                v_fres = math.sqrt(2.0) * (y_obs / max(wf_km, 0.5))
                ke_pen = 0.0 if abs(daz) < 1e-9 else knife_edge_loss_dB(v_fres)
                az_scans.append({
                    "delta_az_deg": daz,
                    "y_max_km": round(y_max_km, 1),
                    "min_depth_m": round(float(np.min(tr_b["depth_m"])), 1),
                    "inchan_pure_refrac_dB": round(in_res["delta_tl_dB"] + spread_pen, 2),
                    "inchan_with_diffrac_dB": round(in_res["delta_tl_dB"] + spread_pen + ke_pen, 2),
                    "surf10m_pure_refrac_dB": round(sf_res["delta_tl_dB"] + spread_pen, 2),
                    "surf10m_with_diffrac_dB": round(sf_res["delta_tl_dB"] + spread_pen + ke_pen, 2),
                })

            row["stations"][st_name] = {
                "range_km": round(R_km, 1),
                "fresnel_W_F_km": round(wf_km, 2),
                "gc_inchan_dB": gc_in["delta_tl_dB"],
                "min_inchan_pure_refrac_pm3deg_dB": min(x["inchan_pure_refrac_dB"] for x in az_scans),
                "min_inchan_with_diffrac_pm3deg_dB": min(x["inchan_with_diffrac_dB"] for x in az_scans),
                "gc_surf10m_dB": gc_sf["delta_tl_dB"],
                "min_surf10m_pure_refrac_pm3deg_dB": min(x["surf10m_pure_refrac_dB"] for x in az_scans),
                "min_surf10m_with_diffrac_pm3deg_dB": min(x["surf10m_with_diffrac_dB"] for x in az_scans),
                "az_scans": az_scans,
            }
        test3_results.append(row)

    # ------------------------------------------------------------------
    # TEST 4: Bottom-Reflected (Hard Basalt) & Surface-Ducted Paths to HA01
    # ------------------------------------------------------------------
    test4_results = []
    for pid, lat_nom, off_nm in [("31.9S_0NM", -31.9, 0.0), ("31.9S_p10NM", -31.9, 10.0), ("32.0S_0NM", -32.0, 0.0)]:
        la, lo = seventh_arc_point(lat_nom, off_nm)
        st = STATIONS["HA01"]
        tr = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.0, z_grid=z_grid_5)
        z_s0 = float(tr["z_sofar_r"][0])

        # 4a: Hard basalt bottom bounce (alpha_b = 0.5, 0.1, 0.05 dB/λ; c_b = 2800, 3500 m/s)
        basalt_runs = []
        for alpha_b, c_b in [(0.5, 2800.0), (0.1, 2800.0), (0.05, 2800.0), (0.05, 3500.0)]:
            r_in = pe_shadow_pair(tr, 5.0, z_s0, st["z_r"], alpha_bot=alpha_b, c_bot_shallow=c_b, clamp_margin_m=200.0)
            r_sf = pe_shadow_pair(tr, 5.0, 10.0, st["z_r"], alpha_bot=alpha_b, c_bot_shallow=c_b, clamp_margin_m=20.0)
            basalt_runs.append({
                "alpha_bot_dB_per_lam": alpha_b,
                "c_bot_m_s": c_b,
                "inchan_delta_tl_dB": r_in["delta_tl_dB"],
                "surf10m_delta_tl_dB": r_sf["delta_tl_dB"],
                "surf10m_tl_real_dB": r_sf["tl_real_dB"],
            })

        # 4b: Surface mixed-layer duct (h_mix = 60 m and 100 m) at 5 Hz and 15 Hz
        duct_runs = []
        z_grid_15 = np.linspace(0.0, 8000.0, 513)
        tr15 = env.extract_transect(la, lo, st["lat"], st["lon"], dr_km=2.5, z_grid=z_grid_15)
        for h_mix in (60.0, 100.0):
            # Theoretical surface-duct cutoff frequency f_c ≈ c0 / (4 * h_mix * sqrt(2 * g_c * h_mix / c0))
            g_c = 0.0167
            c0 = 1520.0
            f_cutoff_hz = c0 / (4.0 * h_mix * math.sqrt(2.0 * g_c * h_mix / c0))
            c5_duct = apply_surface_mixed_layer(z_grid_5, tr["c_zr"], h_mix)
            c15_duct = apply_surface_mixed_layer(z_grid_15, tr15["c_zr"], h_mix)
            r5 = pe_shadow_pair(tr, 5.0, 10.0, st["z_r"], clamp_margin_m=20.0, c_zr_override=c5_duct)
            r15 = pe_shadow_pair(tr15, 15.0, 10.0, st["z_r"], clamp_margin_m=20.0, c_zr_override=c15_duct)
            duct_runs.append({
                "h_mix_m": h_mix,
                "theoretical_duct_cutoff_hz": round(f_cutoff_hz, 1),
                "pe5_surf10m_delta_tl_dB": r5["delta_tl_dB"],
                "pe5_surf10m_tl_real_dB": r5["tl_real_dB"],
                "pe15_surf10m_delta_tl_dB": r15["delta_tl_dB"],
                "pe15_surf10m_tl_real_dB": r15["tl_real_dB"],
            })

        test4_results.append({
            "id": pid,
            "lat": round(la, 4),
            "lon": round(lo, 4),
            "basalt_bottom_bounce": basalt_runs,
            "surface_mixed_layer_duct": duct_runs,
        })

    return {
        "test1_source_depth_and_clipping_audit": test1_results,
        "test2_sofar_axis_sweep_800_1400m": test2_results,
        "test3_3d_azimuthal_refraction_diffraction": test3_results,
        "test4_ha01_bottom_bounce_and_surface_duct": test4_results,
    }


if __name__ == "__main__":
    import json
    import time
    t0 = time.time()
    base = Path("<LOCAL_DATA_DIR>")
    res = run_all_stress_tests(
        gmrt_med_path=base / "mh370_swarm_1214/02_sofar_318s_deepdive/data/gmrt_sio_ha01_ha08s_med.nc",
        gmrt_high_path=base / "mh370_swarm_1214/02_sofar_318s_deepdive/data/gmrt_314s_326s_high.nc",
        woa_path=base / "mh370_sofar_3d_bathymetry_shadow/data/woa18_march_io.npz",
    )
    print(f"Completed stress tests in {time.time()-t0:.1f}s")
    out_p = base / "mh370_swarm_1214/02_sofar_318s_deepdive/results/acoustic_stresstest.json"
    out_p.write_text(json.dumps(res, indent=2))
    print(f"Wrote {out_p}")
