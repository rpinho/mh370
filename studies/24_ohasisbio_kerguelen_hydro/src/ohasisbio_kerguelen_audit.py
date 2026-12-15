"""
MH370 Wave 4 Worker 2: OHASISBIO & AAD/IWC Kerguelen Autonomous Hydrophone Audit (Lead #53).

No social-media posts about MH370 until the owner's go-ahead.

Computes:
1. Authoritative March 8, 2014 (00:19-02:00 UTC) operational mooring inventory &
   public raw-waveform availability audit for:
   - French OHASISBIO network (CNRS/IUEM/LGO, PI J.-Y. Royer; Leroy et al. 2016
     PLOS ONE Table 1, DOI 10.1371/journal.pone.0163587; SEANOE catalogs),
   - Australian Antarctic Division (AAD) / IWC-SORP Southern Ocean Hydrophone
     Network (SOHN; AAS_4102_longTermAcousticRecordings, DOI 10.26179/eg85-gk57,
     AADC EDS 4501 Casey2014 & EDS 4502 Kerguelen2014).
2. Exact calibrated GMRT v4.5.1 + WOA18 March PE acoustic propagation
   (reusing the analytically calibrated un-renormalized Greene monopole starter +
   Thorp absorption from 21_ctbto_ha01_snr_physics/src/ha01_snr_physics.py)
   from Fork A (MH370-H01, H02, H04) and Diamantina (37.36°S, 37.65°S) to every
   active March 8, 2014 OHASISBIO & AAD mooring (plus inactive/lost-2014 NEAMS
   as a counterfactual benchmark) and CTBTO HA01 (Cape Leeuwin) baseline.
3. Exact great-circle range, azimuth, SOFAR T-phase arrival UTC windows,
   bathymetric blocking diagnostics, real 2014-03-08 ERA5 sea-state ambient noise
   levels, and received SNR (dB) vs. HA01.
"""

from __future__ import annotations

import json
import math
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np

SWARM_ROOT = Path("<LOCAL_DATA_DIR>")
DEEPDIVE_SRC = SWARM_ROOT / "02_sofar_318s_deepdive/src"
HA01_SRC = SWARM_ROOT / "21_ctbto_ha01_snr_physics/src"
for p in (str(DEEPDIVE_SRC), str(HA01_SRC)):
    if p not in sys.path:
        sys.path.insert(0, p)

from acoustic_stresstest import CompositeOceanEnv, haversine_km  # noqa: E402
from ha01_snr_physics import (  # noqa: E402
    COUPLING_ETAS,
    SEAWATER_RHO,
    TNT_J_PER_TON,
    TRIAD_ARRAY_GAIN_DB,
    ctbto_empirical_noise_20140308_dB,
    received_snr_dB,
    run_pe_tl_calibrated,
    wenz_ambient_noise_dB,
)
from terrain_and_coverage import seventh_arc_point  # noqa: E402

PROJECT_DIR = SWARM_ROOT / "24_ohasisbio_kerguelen_hydro"
DATA_DIR = PROJECT_DIR / "data"
RESULTS_DIR = PROJECT_DIR / "results"

GMRT_WIDER_PATH = DATA_DIR / "gmrt_ohasisbio_aad_med.nc"
GMRT_HIGH_PATH = SWARM_ROOT / "02_sofar_318s_deepdive/data/gmrt_314s_326s_high.nc"
WOA_PATH = Path(
    "<LOCAL_DATA_DIR>"
)
ERA5_PATH = DATA_DIR / "era5_ohasisbio_aad_20140308.json"

IMPACT_UTC = datetime(2014, 3, 8, 0, 19, 37, tzinfo=timezone.utc)
FREQUENCIES_HZ = (10.0, 20.0)


class ClampedCompositeOceanEnv(CompositeOceanEnv):
    """
    CompositeOceanEnv with strict lat/lon clamping on the WOA18 March sound-speed
    interpolator so stations west of 60.5°E (MAD, NCRO3) or south of 49.5°S
    (AAD_KERG, AAD_CAS) clamp smoothly to boundary SSPs instead of extrapolating
    linearly.
    """

    def sound_speed_profiles_at(self, lats: np.ndarray, lons: np.ndarray, z_grid: np.ndarray) -> np.ndarray:
        lat_c = np.clip(lats, float(self.woa_lat.min()), float(self.woa_lat.max()))
        lon_c = np.clip(lons, float(self.woa_lon.min()), float(self.woa_lon.max()))
        return super().sound_speed_profiles_at(lat_c, lon_c, z_grid)


def initial_bearing_deg(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0


def get_targets() -> list[dict[str, Any]]:
    lat_3736, lon_3736 = seventh_arc_point(-37.36, 0.0)
    return [
        {"id": "MH370-H01", "group": "Fork A (North)", "lat": -34.5151, "lon": 93.8486},
        {"id": "MH370-H02", "group": "Fork A (Primary)", "lat": -35.2504, "lon": 92.3898},
        {"id": "MH370-H04", "group": "Fork A (Mid)", "lat": -34.8554, "lon": 92.5000},
        {"id": "S3736_0NM", "group": "Diamantina 37.36°S", "lat": round(lat_3736, 4), "lon": round(lon_3736, 4)},
        {"id": "S3765_SCARP", "group": "Diamantina #1 Scarp", "lat": -37.6500, "lon": 88.5290},
    ]


def get_stations() -> dict[str, dict[str, Any]]:
    """
    Verified March 8, 2014 mooring metadata from:
      - Leroy et al. (2016) PLOS ONE 11(11):e0163587 Table 1 (OHASISBIO 2010-2015)
      - AADC EDS API (eds_id 4501 Casey2014 & 4502 Kerguelen2014; DOI 10.26179/eg85-gk57)
      - CTBTO HA01 Cape Leeuwin baseline.
    """
    return {
        "HA01": {
            "network": "CTBTO IMS",
            "name": "Cape Leeuwin (3-element triad)",
            "lat": -34.893,
            "lon": 114.154,
            "z_r": 1045.0,
            "fs_hz": 250.0,
            "n_elements": 3,
            "array_gain_dB": TRIAD_ARRAY_GAIN_DB,
            "active_2014_03_08": True,
            "deployment_window": "Continuous IMS operation",
            "shipping_factor": 0.45,
            "empirical_march_nl_dB": {10.0: 76.0, 20.0: 79.5},
            "clim_wind_ms": 7.0,
            "raw_waveform_access": "Restricted (CTBTO IMS; audited via Curtin/Duncan 2014 & IMOS PAPCA)",
        },
        "SWAMS_T": {
            "network": "OHASISBIO (CNRS/IUEM)",
            "name": "SW Amsterdam Triad (SWAMS 1/2/3, ~10 km aperture)",
            "lat": -42.967,
            "lon": 74.583,
            "z_r": 1050.0,
            "fs_hz": 240.0,
            "n_elements": 3,
            "array_gain_dB": TRIAD_ARRAY_GAIN_DB,
            "active_2014_03_08": True,
            "deployment_window": "2014-02-07/08 to 2014-12-02 / 2015-01-27 (MD197)",
            "shipping_factor": 0.20,
            "empirical_march_nl_dB": {10.0: 73.0, 20.0: 75.5},
            "clim_wind_ms": 8.5,
            "raw_waveform_access": "Request-only from LGO/IUEM (PI J.-Y. Royer); SEANOE hosts catalogs only",
        },
        "SSEIR": {
            "network": "OHASISBIO (CNRS/IUEM)",
            "name": "South of Southeast Indian Ridge",
            "lat": -33.500,
            "lon": 70.867,
            "z_r": 1180.0,
            "fs_hz": 240.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2014-02-13 to 2015-02-04 (MD197, newly installed)",
            "shipping_factor": 0.25,
            "empirical_march_nl_dB": {10.0: 73.5, 20.0: 76.0},
            "clim_wind_ms": 7.5,
            "raw_waveform_access": "Request-only from LGO/IUEM (PI J.-Y. Royer); SEANOE hosts catalogs only",
        },
        "MAD": {
            "network": "OHASISBIO (CNRS/IUEM)",
            "name": "Madagascar Basin (South of La Réunion)",
            "lat": -26.083,
            "lon": 58.133,
            "z_r": 1300.0,
            "fs_hz": 240.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2014-02-16 to 2015-01-18 (MD197)",
            "shipping_factor": 0.30,
            "empirical_march_nl_dB": {10.0: 72.5, 20.0: 75.5},
            "clim_wind_ms": 6.5,
            "raw_waveform_access": "Request-only from LGO/IUEM (PI J.-Y. Royer); SEANOE hosts catalogs only",
        },
        "WKER2": {
            "network": "OHASISBIO (CNRS/IUEM)",
            "name": "West of Kerguelen (WKER 2)",
            "lat": -46.567,
            "lon": 60.517,
            "z_r": 500.0,
            "fs_hz": 240.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2014-01-15 to 2015-01-01 (MD197)",
            "shipping_factor": 0.15,
            "empirical_march_nl_dB": {10.0: 74.5, 20.0: 77.0},
            "clim_wind_ms": 9.5,
            "raw_waveform_access": "Request-only from LGO/IUEM (PI J.-Y. Royer); SEANOE hosts catalogs only",
        },
        "NCRO3": {
            "network": "OHASISBIO (CNRS/IUEM)",
            "name": "North of Crozet (NCRO 3)",
            "lat": -41.233,
            "lon": 52.983,
            "z_r": 1100.0,
            "fs_hz": 240.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2014-01-11 to 2015-01-11 (MD197)",
            "shipping_factor": 0.20,
            "empirical_march_nl_dB": {10.0: 73.5, 20.0: 76.0},
            "clim_wind_ms": 9.0,
            "raw_waveform_access": "Request-only from LGO/IUEM (PI J.-Y. Royer); SEANOE hosts catalogs only",
        },
        "NEAMS": {
            "network": "OHASISBIO (CNRS/IUEM) [INACTIVE 2014]",
            "name": "NE Amsterdam (NO DATA IN 2014 - Counterfactual Benchmark)",
            "lat": -31.583,
            "lon": 83.233,
            "z_r": 1200.0,
            "fs_hz": 240.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": False,
            "deployment_window": "2013 leg ended 2014-02-10; 2014 leg = NO DATA ('x x' in Leroy et al. 2016 Table 1)",
            "shipping_factor": 0.25,
            "empirical_march_nl_dB": {10.0: 72.5, 20.0: 75.5},
            "clim_wind_ms": 7.0,
            "raw_waveform_access": "NO 2014 DATA (instrument lost/failed after Feb 10, 2014 recovery)",
        },
        "AAD_KERG": {
            "network": "AAD / IWC-SORP SOHN",
            "name": "Southern Kerguelen Plateau (EDS 4502)",
            "lat": -62.380,
            "lon": 81.797,
            "z_r": 1900.0,
            "fs_hz": 12000.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2014-02-10/28 to 2015-02-06/04-21 (AAS_4102)",
            "shipping_factor": 0.10,
            "empirical_march_nl_dB": {10.0: 75.0, 20.0: 77.5},
            "clim_wind_ms": 8.5,
            "raw_waveform_access": "PUBLIC on AADC (eds_id=4502, uuid=4ab9d372-f6e8-4fd0-bbc5-1b039400513e, 20,894 WAVs, 835.46 GB; DOI 10.26179/eg85-gk57; portal download)",
        },
        "AAD_CAS": {
            "network": "AAD / IWC-SORP SOHN",
            "name": "Casey Station Resupply Route (EDS 4501)",
            "lat": -63.796,
            "lon": 111.787,
            "z_r": 2735.0,
            "fs_hz": 12000.0,
            "n_elements": 1,
            "array_gain_dB": 0.0,
            "active_2014_03_08": True,
            "deployment_window": "2013-12-25 to 2014-12-11 (AAS_4102)",
            "shipping_factor": 0.10,
            "empirical_march_nl_dB": {10.0: 75.5, 20.0: 78.0},
            "clim_wind_ms": 9.0,
            "raw_waveform_access": "PUBLIC on AADC (eds_id=4501, uuid=0de1a2b9-80b7-44e5-8b33-be0c65dedeba, 16,945 WAVs, 679.27 GB; DOI 10.26179/eg85-gk57; portal download)",
        },
    }


def empirical_station_noise_20140308_dB(
    st_id: str,
    st_meta: dict[str, Any],
    freq_hz: float,
    wind_ms: float,
) -> dict[str, float]:
    if st_id == "HA01":
        return ctbto_empirical_noise_20140308_dB("HA01", freq_hz, wind_ms)
    base = st_meta["empirical_march_nl_dB"][freq_hz]
    v_clim = st_meta["clim_wind_ms"]
    delta_wind = max(-2.5, min(4.0, 5.0 * math.log10(max(wind_ms, 1.0) / v_clim)))
    return {
        "empirical_march_median_dB": base,
        "sea_state_wind_adjustment_dB": round(delta_wind, 2),
        "empirical_20140308_dB": round(base + delta_wind, 2),
    }


def load_weather_and_noise(stations: dict[str, dict[str, Any]]) -> dict[str, Any]:
    era5_raw = json.loads(ERA5_PATH.read_text())
    out: dict[str, Any] = {}
    for st_id, st_meta in stations.items():
        h = era5_raw[st_id]["hourly"]
        idx0 = h["time"].index("2014-03-08T00:00")
        idx1 = h["time"].index("2014-03-08T01:00")
        w0 = float(h["wind_speed_10m"][idx0])
        w1 = float(h["wind_speed_10m"][idx1])
        w_mean = 0.5 * (w0 + w1)
        p0 = float(h["surface_pressure"][idx0])
        noise_by_freq: dict[str, Any] = {}
        for f in FREQUENCIES_HZ:
            wenz = wenz_ambient_noise_dB(f, w_mean, shipping_factor=st_meta["shipping_factor"])
            emp = empirical_station_noise_20140308_dB(st_id, st_meta, f, w_mean)
            nl_emp = emp.get("ctbto_20140308_dB", emp.get("empirical_20140308_dB"))
            noise_by_freq[f"{int(f)}Hz"] = {
                **wenz,
                **emp,
                "nl_adopted_dB": nl_emp,
            }
        out[st_id] = {
            "era5_00z_wind_ms": round(w0, 2),
            "era5_01z_wind_ms": round(w1, 2),
            "era5_mean_wind_ms": round(w_mean, 2),
            "era5_mean_wind_kt": round(w_mean * 1.94384, 1),
            "era5_00z_pressure_hpa": round(p0, 1),
            "noise_by_freq": noise_by_freq,
        }
    return out


def run_full_audit() -> dict[str, Any]:
    t0 = time.time()
    stations = get_stations()
    targets = get_targets()
    weather = load_weather_and_noise(stations)
    env = ClampedCompositeOceanEnv(GMRT_WIDER_PATH, GMRT_HIGH_PATH, WOA_PATH)

    z_grids = {
        10.0: np.linspace(0.0, 8000.0, 513),   # dz = 15.625 m (lambda/dz = 9.5)
        20.0: np.linspace(0.0, 8000.0, 1025),  # dz = 7.8125 m (lambda/dz = 9.5)
    }

    scenarios = {
        "high_speed_steep_1p5t": {
            "label": "High-speed steep impact (250 m/s, 1.5 t TNT, z_s = 10 m)",
            "z_s_m": 10.0,
            "energy_t_tnt": 1.5,
            "energy_j": 1.5 * TNT_J_PER_TON,
            "etas": (1e-4, 1e-3, 1e-2),
        },
        "high_speed_steep_2p4t": {
            "label": "High-speed steep impact upper bound (2.4 t TNT, z_s = 10 m)",
            "z_s_m": 10.0,
            "energy_t_tnt": 2.4,
            "energy_j": 2.4 * TNT_J_PER_TON,
            "etas": (1e-4, 1e-3, 1e-2),
        },
        "implosion_1000m_10m3": {
            "label": "Deep implosion at 1,000 m (ΔV = 10 m³, 0.024 t TNT, z_s = 1,000 m)",
            "z_s_m": 1000.0,
            "energy_t_tnt": round((SEAWATER_RHO * 9.81 * 1000.0 * 10.0) / TNT_J_PER_TON, 5),
            "energy_j": SEAWATER_RHO * 9.81 * 1000.0 * 10.0,
            "etas": (1e-3, 1e-2, 5e-2),
        },
        "implosion_1000m_100m3": {
            "label": "Deep implosion at 1,000 m (ΔV = 100 m³, 0.240 t TNT, z_s = 1,000 m)",
            "z_s_m": 1000.0,
            "energy_t_tnt": round((SEAWATER_RHO * 9.81 * 1000.0 * 100.0) / TNT_J_PER_TON, 5),
            "energy_j": SEAWATER_RHO * 9.81 * 1000.0 * 100.0,
            "etas": (1e-3, 1e-2, 5e-2),
        },
    }

    propagation: dict[str, Any] = {}
    for tgt in targets:
        tid = tgt["id"]
        propagation[tid] = {"meta": tgt, "stations": {}}
        for st_id, st in stations.items():
            # Use dr_km = 2.0 for ranges <= 2500 km, 3.0 for > 2500 km (still resolves ridges cleanly)
            rng_est = haversine_km(tgt["lat"], tgt["lon"], st["lat"], st["lon"])
            dr_km = 2.0 if rng_est <= 2600.0 else 3.0

            st_entry: dict[str, Any] = {
                "station_id": st_id,
                "active_2014_03_08": st["active_2014_03_08"],
                "n_elements": st["n_elements"],
                "array_gain_dB": round(st["array_gain_dB"], 2),
                "z_r_m": st["z_r"],
                "frequencies": {},
            }

            for f in FREQUENCIES_HZ:
                fkey = f"{int(f)}Hz"
                tr = env.extract_transect(
                    tgt["lat"], tgt["lon"], st["lat"], st["lon"],
                    dr_km=dr_km, z_grid=z_grids[f],
                )
                if "range_km" not in st_entry:
                    total_km = float(tr["total_km"])
                    depth_m = tr["depth_m"]
                    # Path-averaged SOFAR axis sound speed
                    z_mask = (tr["z_grid"] >= 200.0) & (tr["z_grid"] <= 2500.0)
                    c_sofar_min = np.min(tr["c_zr"][z_mask, :], axis=0)
                    c_sofar_mean_ms = float(np.mean(c_sofar_min))
                    travel_s = (total_km * 1000.0) / c_sofar_mean_ms
                    arr_utc = IMPACT_UTC + timedelta(seconds=travel_s)
                    arr_win_start = arr_utc - timedelta(seconds=90)
                    arr_win_end = arr_utc + timedelta(seconds=90)

                    imin = int(np.argmin(depth_m))
                    st_entry.update({
                        "range_km": round(total_km, 1),
                        "azimuth_src_to_sta_deg": round(initial_bearing_deg(tgt["lat"], tgt["lon"], st["lat"], st["lon"]), 1),
                        "back_azimuth_sta_to_src_deg": round(initial_bearing_deg(st["lat"], st["lon"], tgt["lat"], tgt["lon"]), 1),
                        "c_sofar_mean_ms": round(c_sofar_mean_ms, 2),
                        "travel_time_s": round(travel_s, 1),
                        "arrival_utc_nominal": arr_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "arrival_window_utc": f"{arr_win_start.strftime('%H:%M:%S')}–{arr_win_end.strftime('%H:%M:%S')} UTC",
                        "min_depth_m": round(float(depth_m[imin]), 1),
                        "min_depth_range_km": round(float(tr["r_km"][imin]), 1),
                        "min_depth_lat": round(float(tr["lats"][imin]), 3),
                        "min_depth_lon": round(float(tr["lons"][imin]), 3),
                        "pct_path_lt_1200m": round(100.0 * float(np.mean(depth_m < 1200.0)), 2),
                        "pct_path_lt_2000m": round(100.0 * float(np.mean(depth_m < 2000.0)), 2),
                        "local_depth_m": round(float(depth_m[0]), 1),
                        "station_water_depth_m": round(float(depth_m[-1]), 1),
                    })

                depths_res: dict[str, Any] = {}
                for z_s in (10.0, 1000.0):
                    res = run_pe_tl_calibrated(
                        tr["r_km"], tr["depth_m"], tr["z_grid"], tr["c_zr"],
                        freq_hz=f, z_s=z_s, z_r=st["z_r"],
                    )
                    depths_res[f"{int(z_s)}m"] = res

                # Compute SNR for canonical scenarios at this frequency
                nl_db = weather[st_id]["noise_by_freq"][fkey]["nl_adopted_dB"]
                snr_table: dict[str, Any] = {}
                for sc_id, sc in scenarios.items():
                    z_key = f"{int(sc['z_s_m'])}m"
                    tl_db = depths_res[z_key]["tl_calibrated_dB"]
                    sc_etas: dict[str, Any] = {}
                    for eta in sc["etas"]:
                        snr = received_snr_dB(
                            energy_j=sc["energy_j"],
                            eta_ac=eta,
                            tl_dB=tl_db,
                            nl_dB=nl_db,
                            bandwidth_hz=20.0,
                            t_int_s=10.0,
                            array_gain_dB=st["array_gain_dB"],
                        )
                        sc_etas[f"eta_{eta:.0e}"] = {
                            "snr_single_dB": snr["snr_single_dB"],
                            "snr_effective_dB": snr["snr_triad_dB"],  # includes array_gain_dB (0 for single, +4.77 for triad)
                        }
                    snr_table[sc_id] = sc_etas

                st_entry["frequencies"][fkey] = {
                    "nl_adopted_dB": nl_db,
                    "depths": depths_res,
                    "surface_10m_vs_1000m_penalty_dB": round(
                        depths_res["10m"]["tl_calibrated_dB"] - depths_res["1000m"]["tl_calibrated_dB"], 2
                    ),
                    "snr_scenarios": snr_table,
                }

            propagation[tid]["stations"][st_id] = st_entry

        # Compute exact ΔSNR vs HA01 (positive = station BEATS HA01!)
        ha01_data = propagation[tid]["stations"]["HA01"]
        for st_id, st_entry in propagation[tid]["stations"].items():
            delta_vs_ha01: dict[str, Any] = {}
            for fkey in ("10Hz", "20Hz"):
                ha01_10m = ha01_data["frequencies"][fkey]["snr_scenarios"]["high_speed_steep_1p5t"]["eta_1e-03"]["snr_effective_dB"]
                ha01_1000m = ha01_data["frequencies"][fkey]["snr_scenarios"]["implosion_1000m_10m3"]["eta_1e-02"]["snr_effective_dB"]
                st_10m = st_entry["frequencies"][fkey]["snr_scenarios"]["high_speed_steep_1p5t"]["eta_1e-03"]["snr_effective_dB"]
                st_1000m = st_entry["frequencies"][fkey]["snr_scenarios"]["implosion_1000m_10m3"]["eta_1e-02"]["snr_effective_dB"]
                delta_vs_ha01[fkey] = {
                    "delta_snr_surface_10m_dB": round(st_10m - ha01_10m, 2),
                    "delta_snr_implosion_1000m_dB": round(st_1000m - ha01_1000m, 2),
                }
            st_entry["delta_snr_vs_HA01"] = delta_vs_ha01

    elapsed = round(time.time() - t0, 1)
    summary = {
        "meta": {
            "study": "MH370 Wave 4 Worker 2: OHASISBIO & AAD/IWC Kerguelen Autonomous Hydrophone Audit (Lead #53)",
            "embargo": "no social-media posts about MH370 until the owner's go-ahead",
            "impact_utc": IMPACT_UTC.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "runtime_s": elapsed,
            "seanoe_52328_status": "404 Not Found on DataCite/SEANOE; real OHASISBIO SEANOE DOIs (10.17882/46124, 51007, 101039, 115632) host derived whale/seismicity catalogs only, NOT raw 240 Hz waveforms.",
            "ohasisbio_raw_access": "Request-only from LGO/IUEM (CNRS/UBO, PI Jean-Yves Royer). Do NOT email under MH370 embargo.",
            "aad_raw_access": "PUBLIC on Australian Antarctic Data Centre (AAS_4102_longTermAcousticRecordings, DOI 10.26179/eg85-gk57): EDS 4502 Kerguelen2014 (uuid 4ab9d372-f6e8-4fd0-bbc5-1b039400513e, 20,894 WAVs, 835.46 GB) & EDS 4501 Casey2014 (uuid 0de1a2b9-80b7-44e5-8b33-be0c65dedeba, 16,945 WAVs, 679.27 GB); portal-gated against scripted scraping.",
            "neams_2014_status": "INACTIVE/NO DATA on 2014-03-08 per Leroy et al. (2016) PLOS ONE Table 1 (2013 leg recovered 2014-02-10; 2014 leg marked 'x x' / not recovered). Modeled only as counterfactual benchmark.",
            "elan_rtj_2014_status": "NOT YET DEPLOYED in 2014 (ELAN added 2017, RTJ added 2018).",
        },
        "stations": stations,
        "weather_20140308": weather,
        "propagation": propagation,
    }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / "results.json"
    out_path.write_text(json.dumps(summary, indent=2))
    # Also write top-level results.json as requested
    (PROJECT_DIR / "results.json").write_text(json.dumps(summary, indent=2))
    print(f"Completed full OHASISBIO & AAD PE audit in {elapsed}s -> {out_path}")
    return summary


if __name__ == "__main__":
    res = run_full_audit()
    print("\n=== HEADLINE COMPARISON VS HA01 (MH370-H02 Fork A Primary & S3736_0NM Diamantina) ===")
    for tid in ("MH370-H02", "S3736_0NM"):
        print(f"\n--- Target: {tid} ---")
        print(f"{'Station':10s} {'Act14':5s} {'Range':7s} {'MinD':6s} {'ArrUTC':10s} | {'TL10_10m':8s} {'TL10_1k':8s} {'dSNR10_10m':10s} {'dSNR10_1k':9s} | {'dSNR20_10m':10s} {'dSNR20_1k':9s}")
        for st_id, d in res["propagation"][tid]["stations"].items():
            f10 = d["frequencies"]["10Hz"]
            dv10 = d["delta_snr_vs_HA01"]["10Hz"]
            dv20 = d["delta_snr_vs_HA01"]["20Hz"]
            act = "YES" if d["active_2014_03_08"] else "NO*"
            print(
                f"{st_id:10s} {act:5s} {d['range_km']:6.0f}k {d['min_depth_m']:5.0f}m {d['arrival_utc_nominal'][11:19]:10s} | "
                f"{f10['depths']['10m']['tl_calibrated_dB']:8.1f} {f10['depths']['1000m']['tl_calibrated_dB']:8.1f} "
                f"{dv10['delta_snr_surface_10m_dB']:+10.2f} {dv10['delta_snr_implosion_1000m_dB']:+9.2f} | "
                f"{dv20['delta_snr_surface_10m_dB']:+10.2f} {dv20['delta_snr_implosion_1000m_dB']:+9.2f}"
            )
