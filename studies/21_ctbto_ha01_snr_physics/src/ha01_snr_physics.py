"""
MH370 Wave 3 Worker 7: Exact CTBTO HA01 (Cape Leeuwin) & HA08s (Diego Garcia)
Detection-Threshold & Real 2014-03-08 Sea-State Noise Audit.

No social-media posts about MH370 until the owner's go-ahead.

Computes:
1. Exact frequency-dependent PE Transmission Loss (TL at 5 Hz, 10 Hz, 20 Hz)
   using the bug-fixed GMRT v4.5.1 + WOA18 March CompositeOceanEnv from
   02_sofar_318s_deepdive/src/acoustic_stresstest.py, with an analytically
   calibrated un-renormalized Greene starter (preserving exact free-space
   20*log10(R) normalization AND physical Lloyd's-mirror surface dipole
   cancellation at z_s = 10 m) plus Thorp seawater volume attenuation.
2. Real 2014-03-08 00:00-01:00 UTC 10 m wind speed / sea state from archived
   ERA5 (Open-Meteo Historical Archive) and NOAA PSL NCEP Reanalysis 1 at
   HA01 (34.893°S, 114.154°E) and HA08s (7.645°S, 72.474°E), mapped to Wenz
   (1962) / Coates (1989) ambient ocean noise spectral levels (dB re 1 µPa²/Hz)
   and cross-checked against published CTBTO HA01/HA08s empirical baselines.
3. Exact received SNR (dB) at HA01 and HA08s across B777 impact physics:
   - High-speed steep impact (250 m/s, 1.5 t & 2.4 t TNT, z_s = 10 m)
   - Controlled ditching (75 m/s, 0.135 t TNT, z_s = 10 m)
   - Deep pressure-vessel / fuselage implosion (z_s = 500 m & 1,000 m, inside SOFAR)
   across acoustic coupling efficiencies eta_ac in {1e-5, 1e-4, 1e-3, 1e-2}.
"""

from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from scipy.fft import dst, idst

SWARM_ROOT = Path("<LOCAL_DATA_DIR>")
DEEPDIVE_SRC = SWARM_ROOT / "02_sofar_318s_deepdive/src"
if str(DEEPDIVE_SRC) not in sys.path:
    sys.path.insert(0, str(DEEPDIVE_SRC))

from acoustic_stresstest import CompositeOceanEnv, STATIONS, run_pe_tl  # noqa: E402
from terrain_and_coverage import seventh_arc_point  # noqa: E402

PROJECT_DIR = SWARM_ROOT / "21_ctbto_ha01_snr_physics"
DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"

GMRT_MED_PATH = SWARM_ROOT / "02_sofar_318s_deepdive/data/gmrt_sio_ha01_ha08s_med.nc"
GMRT_HIGH_PATH = SWARM_ROOT / "02_sofar_318s_deepdive/data/gmrt_314s_326s_high.nc"
WOA_PATH = Path("<LOCAL_DATA_DIR>")

TNT_J_PER_TON = 4.184e9
SEAWATER_RHO = 1025.0
SEAWATER_C0 = 1490.0
SEAWATER_Z = SEAWATER_RHO * SEAWATER_C0  # 1.52725e6 Pa*s/m
TRIAD_ARRAY_GAIN_DB = 10.0 * math.log10(3.0)  # +4.77 dB for CTBTO 3-hydrophone triad

FREQUENCIES_HZ = (5.0, 10.0, 20.0)
COUPLING_ETAS = (1e-5, 1e-4, 1e-3, 1e-2)


def get_targets() -> list[dict[str, Any]]:
    lat_3736, lon_3736 = seventh_arc_point(-37.36, 0.0)
    return [
        {"id": "MH370-H01", "group": "Fork A (North)", "lat": -34.5151, "lon": 93.8486},
        {"id": "MH370-H02", "group": "Fork A (South/Primary)", "lat": -35.2504, "lon": 92.3898},
        {"id": "MH370-H04", "group": "Fork A (Mid)", "lat": -34.8554, "lon": 92.5000},
        {"id": "S3736_0NM", "group": "37.36°S 0 NM", "lat": round(lat_3736, 4), "lon": round(lon_3736, 4)},
    ]


def thorp_attenuation_dB_per_km(freq_hz: float) -> float:
    """Thorp (1967) empirical seawater acoustic absorption in dB/km."""
    f_khz = freq_hz / 1000.0
    f2 = f_khz * f_khz
    return float(
        0.11 * f2 / (1.0 + f2)
        + 44.0 * f2 / (4100.0 + f2)
        + 2.75e-4 * f2
        + 0.003
    )


def greene_starter_calibrated(z: np.ndarray, z_s: float, k0: float) -> tuple[np.ndarray, float]:
    """
    Physically calibrated Greene wide-angle PE starter for a unit monopole
    (p(R) = exp(i k0 R) / R in free space, so |p(1 m)| = 1 and TL = 20 log10(R)).

    Returns (psi0, dipole_loss_dB) where dipole_loss_dB = 10*log10(E_free / E_image)
    quantifies the exact Lloyd's mirror surface-image cancellation loss.
    """
    def _g(dz: np.ndarray) -> np.ndarray:
        x = k0 * dz
        return np.sqrt(k0) * (1.4467 - 0.4201 * x * x) * np.exp(-x * x / 3.0512)

    dz = float(z[1] - z[0])
    g_minus = _g(z - z_s)
    g_plus = _g(z + z_s)
    psi = (g_minus - g_plus).astype(np.complex128)

    # Free-space energy of a single un-clipped Greene starter (analytical integral = 3.227)
    z_ref = np.linspace(-2000.0, 2000.0, 4001)
    g_free = _g(z_ref)
    e_free = float(np.sum(np.abs(g_free) ** 2) * (z_ref[1] - z_ref[0]))
    e_img = float(np.sum(np.abs(psi) ** 2) * dz)
    dipole_loss_dB = float(10.0 * math.log10(max(e_free, 1e-30) / max(e_img, 1e-30)))
    return psi, dipole_loss_dB


def run_pe_tl_calibrated(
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
    c0: float = SEAWATER_C0,
    avg_half_window_km: float = 25.0,
) -> dict[str, float]:
    """
    Split-step Fourier PE transmission loss (dB re 1 m) using the exact
    un-renormalized Greene monopole starter + Thorp seawater absorption.
    Also reports the unit-normalized starter TL (matching acoustic_stresstest.py)
    so the exact calibration and Lloyd's-mirror offset is transparent.
    """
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

    psi, dipole_loss_dB = greene_starter_calibrated(z_int, z_s, k0)
    starter_energy = float(np.sum(np.abs(psi) ** 2) * dz)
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

    mean_intens = max(intens_sum / max(intens_count, 1), 1e-30)
    tl_pe_only = float(-10.0 * math.log10(mean_intens))
    thorp_dB = thorp_attenuation_dB_per_km(freq_hz) * float(r_km[-1])
    tl_calibrated = tl_pe_only + thorp_dB
    # Because PE is linear, dividing starter by sqrt(starter_energy) shifts TL by +10*log10(starter_energy)
    tl_unit_norm = tl_pe_only + 10.0 * math.log10(max(starter_energy, 1e-30))
    return {
        "tl_calibrated_dB": round(tl_calibrated, 2),
        "tl_pe_no_thorp_dB": round(tl_pe_only, 2),
        "thorp_loss_dB": round(thorp_dB, 2),
        "tl_unit_norm_dB": round(tl_unit_norm, 2),
        "lloyds_mirror_dipole_loss_dB": round(dipole_loss_dB, 2),
    }


def wenz_ambient_noise_dB(
    freq_hz: float,
    wind_ms: float,
    shipping_factor: float = 0.4,
) -> dict[str, float]:
    """
    Wenz (1962) / Coates (1989) parametric underwater ambient noise spectral level
    in dB re 1 µPa²/Hz at low frequency (5-20 Hz).

    Components:
      - Turbulence / double-frequency microseisms: 17 - 30*log10(f_kHz)
      - Distant shipping (s in [0, 1]): 40 + 20*(s - 0.5) + 26*log10(f_kHz) - 60*log10(f_kHz + 0.03)
      - Wind-driven surface agitation (v in m/s): 50 + 7.5*sqrt(v) + 20*log10(f_kHz) - 40*log10(f_kHz + 0.4)
    """
    f_khz = freq_hz / 1000.0
    nl_turb = 17.0 - 30.0 * math.log10(f_khz)
    nl_ship = (
        40.0
        + 20.0 * (shipping_factor - 0.5)
        + 26.0 * math.log10(f_khz)
        - 60.0 * math.log10(f_khz + 0.03)
    )
    nl_wind = (
        50.0
        + 7.5 * math.sqrt(max(wind_ms, 0.0))
        + 20.0 * math.log10(f_khz)
        - 40.0 * math.log10(f_khz + 0.4)
    )
    nl_total = 10.0 * math.log10(
        10.0 ** (nl_turb / 10.0) + 10.0 ** (nl_ship / 10.0) + 10.0 ** (nl_wind / 10.0)
    )
    return {
        "nl_turb_microseism_dB": round(nl_turb, 2),
        "nl_shipping_dB": round(nl_ship, 2),
        "nl_wind_dB": round(nl_wind, 2),
        "nl_wenz_total_dB": round(nl_total, 2),
    }


def ctbto_empirical_noise_20140308_dB(station: str, freq_hz: float, wind_ms: float) -> dict[str, float]:
    """
    Published CTBTO HA01 (Cape Leeuwin) & HA08s (Diego Garcia South) median March
    ambient noise spectral density (dB re 1 µPa²/Hz) from Gavrilov & Duncan (2014),
    Duncan et al. (2014), Erbe et al. (2015), Miksis-Olds et al. (2013), Prior et al. (2014),
    adjusted for the real 2014-03-08 00:00-01:00 UTC ERA5 10 m wind anomaly
    relative to regional climatological median wind (~7.0 m/s at HA01, ~5.0 m/s at HA08s).
    """
    # Median March spectral levels (dB re 1 µPa²/Hz) at 5, 10, 20 Hz
    baselines = {
        "HA01": {5.0: 79.0, 10.0: 76.0, 20.0: 79.5},   # Southern Ocean swell + Perth shipping + March fin/blue whales
        "HA08s": {5.0: 75.0, 10.0: 74.0, 20.0: 78.0},  # Tropical IO, lower microseism, East-West shipping
    }
    clim_wind_ms = {"HA01": 7.0, "HA08s": 5.0}
    # Empirical low-frequency wind/swell sensitivity (~1.5-2.0 dB per doubling of wind speed at 5-20 Hz)
    base = baselines[station][freq_hz]
    v_clim = clim_wind_ms[station]
    delta_wind = 5.0 * math.log10(max(wind_ms, 1.0) / v_clim)
    delta_wind = max(-2.5, min(4.0, delta_wind))
    return {
        "ctbto_march_median_dB": base,
        "sea_state_wind_adjustment_dB": round(delta_wind, 2),
        "ctbto_20140308_dB": round(base + delta_wind, 2),
    }


def source_esd_1m_dB(energy_j: float, eta_ac: float, bandwidth_hz: float = 20.0) -> float:
    """
    Source Energy Spectral Density at 1 m (dB re 1 µPa²·m²·s/Hz) for an impulsive
    acoustic source releasing E_ac = eta_ac * energy_j uniformly over bandwidth_hz:
      ESD_1m = (Z / (4 * pi)) * (E_ac / bandwidth_hz) * 1e12  [µPa²·m²·s/Hz]
    """
    e_ac = eta_ac * energy_j
    esd_upa2 = (SEAWATER_Z / (4.0 * math.pi)) * (e_ac / bandwidth_hz) * 1e12
    return float(10.0 * math.log10(max(esd_upa2, 1e-30)))


def received_snr_dB(
    energy_j: float,
    eta_ac: float,
    tl_dB: float,
    nl_dB: float,
    bandwidth_hz: float = 20.0,
    t_int_s: float = 10.0,
    array_gain_dB: float = TRIAD_ARRAY_GAIN_DB,
) -> dict[str, float]:
    """
    Compute received single-hydrophone and CTBTO 3-element triad SNR (dB)
    in a dispersed SOFAR arrival window of duration t_int_s.
    """
    esd = source_esd_1m_dB(energy_j, eta_ac, bandwidth_hz=bandwidth_hz)
    # Mean-square received PSD over integration window t_int_s
    rx_psd = esd - 10.0 * math.log10(t_int_s) - tl_dB
    snr_single = rx_psd - nl_dB
    snr_triad = snr_single + array_gain_dB
    return {
        "esd_1m_dB": round(esd, 2),
        "rx_psd_dB": round(rx_psd, 2),
        "snr_single_dB": round(snr_single, 2),
        "snr_triad_dB": round(snr_triad, 2),
    }


def load_20140308_weather() -> dict[str, Any]:
    era5_path = DATA_DIR / "era5_openmeteo_20140308.json"
    ncep_path = DATA_DIR / "ncep_reanalysis1_20140308.json"
    era5_raw = json.loads(era5_path.read_text())
    ncep_raw = json.loads(ncep_path.read_text())

    summary: dict[str, Any] = {}
    for st in ("HA01", "HA08s"):
        h = era5_raw[st]["hourly"]
        idx0 = h["time"].index("2014-03-08T00:00")
        idx1 = h["time"].index("2014-03-08T01:00")
        w0 = float(h["wind_speed_10m"][idx0])
        w1 = float(h["wind_speed_10m"][idx1])
        w_mean = 0.5 * (w0 + w1)
        g0 = float(h["wind_gusts_10m"][idx0])
        g1 = float(h["wind_gusts_10m"][idx1])
        p0 = float(h["surface_pressure"][idx0])
        ncep_00 = ncep_raw[st][0]
        ship_s = 0.45 if st == "HA01" else 0.35

        noise_by_freq: dict[str, Any] = {}
        for f in FREQUENCIES_HZ:
            wenz = wenz_ambient_noise_dB(f, w_mean, shipping_factor=ship_s)
            ctbto = ctbto_empirical_noise_20140308_dB(st, f, w_mean)
            noise_by_freq[f"{int(f)}Hz"] = {
                **wenz,
                **ctbto,
            }

        summary[st] = {
            "era5_20140308_00z_wind_ms": round(w0, 2),
            "era5_20140308_01z_wind_ms": round(w1, 2),
            "era5_00_01z_mean_wind_ms": round(w_mean, 2),
            "era5_00_01z_mean_wind_kt": round(w_mean * 1.94384, 1),
            "era5_00_01z_max_gust_ms": round(max(g0, g1), 2),
            "era5_00z_pressure_hpa": round(p0, 1),
            "ncep_reanalysis1_00z_wind_ms": ncep_00["wind_speed_10m_ms"],
            "shipping_factor_wenz": ship_s,
            "noise_by_freq": noise_by_freq,
        }
    return summary


def run_full_audit() -> dict[str, Any]:
    t0 = time.time()
    weather = load_20140308_weather()
    env = CompositeOceanEnv(GMRT_MED_PATH, GMRT_HIGH_PATH, WOA_PATH)
    targets = get_targets()

    z_grids = {
        5.0: np.linspace(0.0, 8000.0, 513),   # dz = 15.625 m (lambda/dz = 19.1)
        10.0: np.linspace(0.0, 8000.0, 513),  # dz = 15.625 m (lambda/dz = 9.5)
        20.0: np.linspace(0.0, 8000.0, 1025), # dz = 7.8125 m (lambda/dz = 9.5)
    }

    # Impact & implosion energy scenarios
    scenarios = {
        "high_speed_steep_1p5t": {
            "label": "High-speed steep impact (250 m/s, 1.5 t TNT)",
            "z_s_m": 10.0,
            "energy_t_tnt": 1.5,
            "energy_j": 1.5 * TNT_J_PER_TON,
            "etas": COUPLING_ETAS,
        },
        "high_speed_steep_2p4t": {
            "label": "High-speed steep impact upper bound (2.4 t TNT)",
            "z_s_m": 10.0,
            "energy_t_tnt": 2.4,
            "energy_j": 2.4 * TNT_J_PER_TON,
            "etas": COUPLING_ETAS,
        },
        "controlled_ditching_75ms": {
            "label": "Controlled ditching (75 m/s, 0.135 t TNT)",
            "z_s_m": 10.0,
            "energy_t_tnt": 0.135,
            "energy_j": 0.135 * TNT_J_PER_TON,
            "etas": COUPLING_ETAS,
        },
        "implosion_500m_10m3": {
            "label": "Deep implosion at 500 m (ΔV = 10 m³, 0.012 t TNT)",
            "z_s_m": 500.0,
            "energy_t_tnt": round((SEAWATER_RHO * 9.81 * 500.0 * 10.0) / TNT_J_PER_TON, 5),
            "energy_j": SEAWATER_RHO * 9.81 * 500.0 * 10.0,
            "etas": (1e-3, 1e-2, 5e-2),
        },
        "implosion_1000m_10m3": {
            "label": "Deep implosion at 1,000 m (ΔV = 10 m³, 0.024 t TNT)",
            "z_s_m": 1000.0,
            "energy_t_tnt": round((SEAWATER_RHO * 9.81 * 1000.0 * 10.0) / TNT_J_PER_TON, 5),
            "energy_j": SEAWATER_RHO * 9.81 * 1000.0 * 10.0,
            "etas": (1e-3, 1e-2, 5e-2),
        },
        "implosion_1000m_100m3": {
            "label": "Deep implosion at 1,000 m (ΔV = 100 m³, 0.240 t TNT)",
            "z_s_m": 1000.0,
            "energy_t_tnt": round((SEAWATER_RHO * 9.81 * 1000.0 * 100.0) / TNT_J_PER_TON, 5),
            "energy_j": SEAWATER_RHO * 9.81 * 1000.0 * 100.0,
            "etas": (1e-3, 1e-2, 5e-2),
        },
    }

    source_depths_m = (10.0, 500.0, 1000.0)
    propagation_results: dict[str, Any] = {}

    for tgt in targets:
        tid = tgt["id"]
        propagation_results[tid] = {
            "meta": tgt,
            "stations": {},
        }
        for st_name, st in STATIONS.items():
            st_entry: dict[str, Any] = {
                "station": st_name,
                "station_lat": st["lat"],
                "station_lon": st["lon"],
                "z_r_m": st["z_r"],
                "frequencies": {},
            }
            for f in FREQUENCIES_HZ:
                fkey = f"{int(f)}Hz"
                tr = env.extract_transect(
                    tgt["lat"], tgt["lon"], st["lat"], st["lon"],
                    dr_km=2.0, z_grid=z_grids[f],
                )
                if "range_km" not in st_entry:
                    st_entry["range_km"] = round(float(tr["total_km"]), 1)
                    st_entry["min_depth_m"] = round(float(np.min(tr["depth_m"])), 1)
                    st_entry["min_depth_range_km"] = round(float(tr["r_km"][int(np.argmin(tr["depth_m"]))]), 1)
                    st_entry["local_depth_m"] = round(float(tr["depth_m"][0]), 1)
                    st_entry["z_sofar_local_m"] = round(float(tr["z_sofar_r"][0]), 1)

                depths_res: dict[str, Any] = {}
                for z_s in source_depths_m:
                    res = run_pe_tl_calibrated(
                        tr["r_km"], tr["depth_m"], tr["z_grid"], tr["c_zr"],
                        freq_hz=f, z_s=z_s, z_r=st["z_r"],
                    )
                    depths_res[f"{int(z_s)}m"] = res

                # Surface-to-SOFAR penalty relative to 1,000 m in-channel source
                surf_pen = round(
                    depths_res["10m"]["tl_calibrated_dB"] - depths_res["1000m"]["tl_calibrated_dB"], 2
                )
                st_entry["frequencies"][fkey] = {
                    "depths": depths_res,
                    "surface_10m_vs_1000m_penalty_dB": surf_pen,
                }
            propagation_results[tid]["stations"][st_name] = st_entry

    # Compute exact received SNR matrix for every target x station x frequency x scenario x eta
    snr_results: dict[str, Any] = {}
    for tid, tdata in propagation_results.items():
        snr_results[tid] = {}
        for st_name, st_data in tdata["stations"].items():
            snr_results[tid][st_name] = {}
            for scen_key, scen in scenarios.items():
                z_key = f"{int(scen['z_s_m'])}m"
                scen_out: dict[str, Any] = {}
                for f in FREQUENCIES_HZ:
                    fkey = f"{int(f)}Hz"
                    tl_cal = st_data["frequencies"][fkey]["depths"][z_key]["tl_calibrated_dB"]
                    nl_ctbto = weather[st_name]["noise_by_freq"][fkey]["ctbto_20140308_dB"]
                    nl_wenz = weather[st_name]["noise_by_freq"][fkey]["nl_wenz_total_dB"]
                    eta_rows: dict[str, Any] = {}
                    for eta in scen["etas"]:
                        ekey = f"{eta:.0e}"
                        r_ctbto = received_snr_dB(scen["energy_j"], eta, tl_cal, nl_ctbto)
                        r_wenz = received_snr_dB(scen["energy_j"], eta, tl_cal, nl_wenz)
                        eta_rows[ekey] = {
                            "tl_calibrated_dB": tl_cal,
                            "nl_ctbto_20140308_dB": nl_ctbto,
                            "nl_wenz_20140308_dB": nl_wenz,
                            "snr_triad_ctbto_dB": r_ctbto["snr_triad_dB"],
                            "snr_single_ctbto_dB": r_ctbto["snr_single_dB"],
                            "snr_triad_wenz_dB": r_wenz["snr_triad_dB"],
                            "esd_1m_dB": r_ctbto["esd_1m_dB"],
                        }
                    scen_out[fkey] = eta_rows
                snr_results[tid][st_name][scen_key] = scen_out

    elapsed = round(time.time() - t0, 2)
    return {
        "metadata": {
            "study": "MH370 Wave 3 Worker 7: Exact CTBTO HA01 & HA08s Detection-Threshold & Real 2014-03-08 Sea-State Noise Audit",
            "embargo": "no social-media posts about MH370 until the owner's go-ahead",
            "elapsed_sec": elapsed,
            "pe_engine": "GMRT v4.5.1 + WOA18 March split-step Fourier PE (calibrated un-renormalized Greene monopole starter + Thorp absorption)",
            "triad_array_gain_dB": round(TRIAD_ARRAY_GAIN_DB, 2),
            "source_bandwidth_hz": 20.0,
            "sofar_integration_window_s": 10.0,
            "detection_threshold_triad_dB": 6.0,
        },
        "weather_and_noise_20140308": weather,
        "scenarios": {k: {kk: vv for kk, vv in v.items() if kk != "etas"} for k, v in scenarios.items()},
        "propagation_tl": propagation_results,
        "snr_matrix": snr_results,
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    res = run_full_audit()
    out_path = RESULTS_DIR / "results.json"
    out_path.write_text(json.dumps(res, indent=2))
    print(f"Wrote {out_path} in {res['metadata']['elapsed_sec']}s")

    # Print compact executive summary to stdout
    print("\n=== REAL 2014-03-08 00:00-01:00 UTC WIND & AMBIENT NOISE ===")
    for st in ("HA01", "HA08s"):
        w = res["weather_and_noise_20140308"][st]
        nf = w["noise_by_freq"]
        print(
            f"{st}: ERA5={w['era5_00_01z_mean_wind_ms']} m/s ({w['era5_00_01z_mean_wind_kt']} kt) "
            f"[NCEP={w['ncep_reanalysis1_00z_wind_ms']} m/s] | "
            f"CTBTO NL(5/10/20 Hz) = {nf['5Hz']['ctbto_20140308_dB']}/{nf['10Hz']['ctbto_20140308_dB']}/{nf['20Hz']['ctbto_20140308_dB']} dB | "
            f"Wenz NL = {nf['5Hz']['nl_wenz_total_dB']}/{nf['10Hz']['nl_wenz_total_dB']}/{nf['20Hz']['nl_wenz_total_dB']} dB"
        )

    print("\n=== CALIBRATED PE TRANSMISSION LOSS (dB re 1 m) ===")
    for tid, tdata in res["propagation_tl"].items():
        for st in ("HA01", "HA08s"):
            sd = tdata["stations"][st]
            t10 = [sd["frequencies"][f"{f}Hz"]["depths"]["10m"]["tl_calibrated_dB"] for f in (5, 10, 20)]
            t1000 = [sd["frequencies"][f"{f}Hz"]["depths"]["1000m"]["tl_calibrated_dB"] for f in (5, 10, 20)]
            print(
                f"{tid:10s} -> {st:5s} ({sd['range_km']:6.1f} km, minH={sd['min_depth_m']:6.1f} m): "
                f"z=10m TL(5/10/20)={t10[0]:5.1f}/{t10[1]:5.1f}/{t10[2]:5.1f} dB | "
                f"z=1000m TL={t1000[0]:5.1f}/{t1000[1]:5.1f}/{t1000[2]:5.1f} dB"
            )

    print("\n=== PREDICTED TRIAD SNR AT HA01 & HA08s (10 Hz, CTBTO 2014-03-08 Noise) ===")
    for tid in res["snr_matrix"]:
        for st in ("HA01", "HA08s"):
            hs = res["snr_matrix"][tid][st]["high_speed_steep_1p5t"]["10Hz"]
            di = res["snr_matrix"][tid][st]["controlled_ditching_75ms"]["10Hz"]
            im = res["snr_matrix"][tid][st]["implosion_1000m_10m3"]["10Hz"]
            print(
                f"{tid:10s} -> {st:5s} | "
                f"Steep 1.5t (1e-5/1e-4/1e-3/1e-2): "
                f"{hs['1e-05']['snr_triad_ctbto_dB']:+5.1f} / {hs['1e-04']['snr_triad_ctbto_dB']:+5.1f} / "
                f"{hs['1e-03']['snr_triad_ctbto_dB']:+5.1f} / {hs['1e-02']['snr_triad_ctbto_dB']:+5.1f} dB | "
                f"Ditch(1e-4): {di['1e-04']['snr_triad_ctbto_dB']:+5.1f} dB | "
                f"Implos 1000m 10m3(1e-2): {im['1e-02']['snr_triad_ctbto_dB']:+5.1f} dB"
            )


if __name__ == "__main__":
    main()
