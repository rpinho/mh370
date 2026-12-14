"""Channel A: Public IRIS/EarthScope Microbarograph Infrasound & Stratospheric Wind Audit.

Downloads real 2014-03-08 (plus placebo 2014-03-07) microbarograph waveforms from
EarthScope FDSN (service.earthscope.org) and 2014-03-08 00Z stratospheric wind
profiles from NOAA/NCEP Reanalysis 1 OPeNDAP, computes exact stratospheric and
thermospheric travel-time windows from the 7th Arc, and evaluates STA/LTA,
bandpass RMS, and acoustic overpressure detection limits.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import requests
from obspy import Stream, UTCDateTime, read
from scipy import signal

EARTHSCOPE_DATASELECT = "https://service.earthscope.org/fdsnws/dataselect/1/query"
NCEP_UWND_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/uwnd.2014.nc.ascii"
NCEP_VWND_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/vwnd.2014.nc.ascii"
NCEP_AIR_URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/air.2014.nc.ascii"

# Reference 7th Arc points (00:19:29 UTC, 2014-03-08)
IMPACT_TIME_UTC = UTCDateTime("2014-03-08T00:19:29")
SEVENTH_ARC_POINTS = {
    "arc_25S": (-25.0, 100.3),
    "arc_30S": (-30.0, 97.4),
    "arc_34.4S": (-34.4, 93.8),  # Consensus / ATSB-Ocean Infinity core
    "arc_35.6S": (-35.6, 92.8),  # Broken Ridge / 35.6S
    "arc_38S": (-38.0, 88.5),    # Southernmost 7th Arc
}

# Publicly available EarthScope microbarograph channels (confirmed HTTP 200)
PUBLIC_PRESSURE_CHANNELS = [
    # (net, sta, loc, cha, lat, lon, scale_counts_per_pa, description)
    ("IU", "NWAO", "31", "LDO", -32.9277, 117.2390, 1.0, "Narrogin, WA (CI/PAS 1 Hz)"),
    ("IU", "NWAO", "30", "LDO", -32.9277, 117.2390, 1.0, "Narrogin, WA (Setra 1 Hz)"),
    ("IU", "MBWA", "31", "LDO", -21.1590, 119.7313, 1.0, "Marble Bar, WA (1 Hz)"),
    ("II", "COCO", "00", "LDI", -12.1901, 96.8349, 69.9108, "Cocos Islands (Setra 270 1 Hz)"),
    ("II", "DGAR", "00", "LDI", -7.4121, 72.4525, 0.433317, "Diego Garcia (Setra 270 1 Hz)"),
    ("G", "RER", "00", "LDI", -21.1712, 55.7399, 1.0, "La Reunion (Vaisala PTB110 1 Hz)"),
    ("IU", "CASY", "31", "LDO", -66.2792, 110.5354, 1.0, "Casey, Antarctica (CI/PAS 1 Hz)"),
    ("II", "KAPI", "00", "LDI", -5.0142, 119.7517, 0.433317, "Kappang, Sulawesi (Setra 270 1 Hz)"),
    ("II", "PALK", "00", "LDO", 7.2728, 80.7022, 69.9108, "Pallekele, Sri Lanka (Setra 270 1 Hz)"),
]

# Restricted CTBTO IMS 20 Hz infrasound arrays (metadata-only / HTTP 204 on EarthScope)
RESTRICTED_IMS_ARRAYS = [
    ("AU/IM", "IS04 (I04H1-H8)", "BDF", -34.5976, 116.3567, 20.0, "Shannon, WA (CTBTO IMS, 8-elem MB2005)"),
    ("AU/IM", "IS06 (I06H1-H8)", "BDF", -12.1465, 96.8203, 20.0, "Cocos Islands (CTBTO IMS, 8-elem MB2005)"),
    ("AU/IM", "IS07 (I07H1-H8)", "BDF", -19.9349, 134.3295, 20.0, "Warramunga, NT (CTBTO IMS, 8-elem MB2000)"),
    ("IM", "IS52 (I52H1-H7)", "BDF", -7.3778, 72.4842, 20.0, "Diego Garcia (CTBTO IMS, 7-elem MB2000)"),
]


def haversine_km_and_azimuth(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[float, float]:
    """Return great-circle distance (km) and forward azimuth (deg CW from N) from 1 to 2."""
    r_earth = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    dp = p2 - p1
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    dist = 2.0 * r_earth * math.asin(min(1.0, math.sqrt(a)))
    y = math.sin(dl) * math.cos(p2)
    x = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    az = (math.degrees(math.atan2(y, x)) + 360.0) % 360.0
    return dist, az


def parse_opendap_ascii_1d(text: str) -> np.ndarray:
    """Parse a 1D OPeNDAP ASCII response into a float numpy array."""
    for line in text.splitlines():
        if line.strip() and not line.startswith(("Dataset", "Float", "Grid", "ARRAY", "MAPS", "}", "-", "level", "lat", "lon")):
            vals = [float(x.strip()) for x in line.split(",") if x.strip()]
            if vals:
                return np.array(vals, dtype=float)
    raise ValueError("Could not parse 1D OPeNDAP ASCII")


def fetch_ncep_stratospheric_winds(out_dir: Path) -> Dict:
    """Fetch exact 2014-03-08 00Z NCEP Reanalysis 1 vertical wind & temp profile.

    2014-03-08 is DOY 67 (0-indexed day 66). At 6-hourly steps (4/day),
    2014-03-08 00:00 UTC is time index 66 * 4 = 264.
    Grid: lat[0]=90, step -2.5 -> -35S is index (90 - (-35))/2.5 = 50;
          -10S is index 40, -50S is index 56.
          lon[0]=0, step +2.5 -> 60E is index 24, 95E is index 38, 120E is index 48.
    Levels (17): 1000, 925, 850, 700, 600, 500, 400, 300, 250, 200, 150, 100, 70, 50, 30, 20, 10 hPa.
    """
    cache_path = out_dir / "ncep_20140308_00z_winds.json"
    if cache_path.exists():
        return json.loads(cache_path.read_text())

    # Day 67 (Mar 8): Jan=31, Feb=28 -> Mar 1 is day 60 (idx 59), Mar 8 is day 67 (idx 66) -> 66*4 = 264
    t_idx = 66 * 4
    # Fetch levels, lats, lons, and uwnd/vwnd/air at t=264, levels 0..16, lat 40..56 (-10S to -50S), lon 24..48 (60E to 120E)
    def fetch_grid(base_url: str, var: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        q = f"{var}[{t_idx}:1:{t_idx}][0:1:16][40:1:56][24:1:48]"
        r = requests.get(f"{base_url}?{q}", timeout=30)
        r.raise_for_status()
        lines = r.text.splitlines()
        # Parse data rows like [0][lvl][lat_i], v0, v1, ...
        arr = np.full((17, 17, 25), np.nan, dtype=float)
        levels = None
        lats = None
        lons = None
        section = None
        for line in lines:
            s = line.strip()
            if s.startswith(f"{var}.{var}"):
                section = "data"
                continue
            elif s.startswith(f"{var}.level"):
                section = "level"
                continue
            elif s.startswith(f"{var}.lat"):
                section = "lat"
                continue
            elif s.startswith(f"{var}.lon"):
                section = "lon"
                continue
            elif s.startswith(f"{var}.time"):
                section = "time"
                continue
            if not s or s.startswith("---"):
                continue
            if section == "data" and s.startswith("["):
                # format: [0][lvl][ilat], val0, val1, ...
                head, rest = s.split("]", 2)[0:2], s.split(",", 1)[1]
                brackets = s.split(",", 1)[0]
                idxs = [int(p.strip("[]")) for p in brackets.split("][")]
                _, ilvl, ilat = idxs
                vals = [float(x.strip()) for x in rest.split(",")]
                arr[ilvl, ilat, :] = vals
            elif section == "level":
                levels = np.array([float(x.strip()) for x in s.split(",")])
                section = None
            elif section == "lat":
                lats = np.array([float(x.strip()) for x in s.split(",")])
                section = None
            elif section == "lon":
                lons = np.array([float(x.strip()) for x in s.split(",")])
                section = None
        return arr, levels, lats, lons

    uwnd, levels, lats, lons = fetch_grid(NCEP_UWND_URL, "uwnd")
    vwnd, _, _, _ = fetch_grid(NCEP_VWND_URL, "vwnd")
    air, _, _, _ = fetch_grid(NCEP_AIR_URL, "air")

    # Convert Kelvin if air > 150 else Celsius -> Kelvin
    air_k = air if np.nanmean(air) > 150.0 else air + 273.15

    # Extract profile near 35S, 95E (lat idx for -35.0, lon idx for 95.0) and regional mean (25S-40S, 85E-115E)
    ilat_35 = int(np.argmin(np.abs(lats - (-35.0))))
    ilon_95 = int(np.argmin(np.abs(lons - 95.0)))
    lat_mask = (lats <= -25.0) & (lats >= -40.0)
    lon_mask = (lons >= 85.0) & (lons <= 115.0)

    profile = []
    for k, p_hpa in enumerate(levels):
        # Approximate standard atmosphere altitude in km from pressure
        z_km = 44.33 * (1.0 - (p_hpa / 1013.25) ** 0.1903) if p_hpa >= 226.3 else 11.0 + 6.34 * math.log(226.3 / p_hpa)
        u_pt = float(uwnd[k, ilat_35, ilon_95])
        v_pt = float(vwnd[k, ilat_35, ilon_95])
        t_pt = float(air_k[k, ilat_35, ilon_95])
        c_sound = math.sqrt(1.4 * 287.05 * t_pt)
        u_reg = float(np.nanmean(uwnd[k][np.ix_(lat_mask, lon_mask)]))
        v_reg = float(np.nanmean(vwnd[k][np.ix_(lat_mask, lon_mask)]))
        profile.append({
            "pressure_hpa": float(p_hpa),
            "approx_alt_km": round(z_km, 2),
            "u_35S_95E_ms": round(u_pt, 2),
            "v_35S_95E_ms": round(v_pt, 2),
            "temp_K_35S_95E": round(t_pt, 2),
            "sound_speed_ms": round(c_sound, 2),
            "u_regional_25S_40S_ms": round(u_reg, 2),
            "v_regional_25S_40S_ms": round(v_reg, 2),
            "c_eff_east_ms": round(c_sound + u_reg, 2),
            "c_eff_west_ms": round(c_sound - u_reg, 2),
        })

    # Determine stratospheric ducting direction (30-10 hPa, ~24-31 km, and standard 50 km stratopause extrapolation)
    # In early March (austral autumn transition), mid-latitude SH (30-40S) stratosphere shifts from summer easterlies to winter westerlies!
    u_10hpa_35s = profile[-1]["u_35S_95E_ms"]
    u_10hpa_reg = profile[-1]["u_regional_25S_40S_ms"]
    u_10hpa_tropics = float(np.nanmean(uwnd[-1][(lats >= -20.0) & (lats <= -10.0), :]))
    u_10hpa_45s = float(np.nanmean(uwnd[-1][(lats >= -50.0) & (lats <= -40.0), :]))

    result = {
        "source": "NOAA/NCEP Reanalysis 1 (OPeNDAP, 2014-03-08T00:00:00Z)",
        "time_index": t_idx,
        "profile_35S_95E_and_regional": profile,
        "stratosphere_10hpa_summary": {
            "u_10hpa_35S_95E_ms": u_10hpa_35s,
            "u_10hpa_regional_25S_40S_ms": u_10hpa_reg,
            "u_10hpa_tropics_10S_20S_ms": round(u_10hpa_tropics, 2),
            "u_10hpa_highlat_40S_50S_ms": round(u_10hpa_45s, 2),
            "ducting_verdict": (
                "EASTWARD (westerly jet u > 0 -> favorable ducting toward WA IS04/NWAO)"
                if u_10hpa_reg > 5.0
                else (
                    "WESTWARD (easterly jet u < 0 -> favorable ducting toward Kerguelen/Reunion/Diego Garcia)"
                    if u_10hpa_reg < -5.0
                    else "EQUINOX TRANSITION / WEAK ZONAL JET (|u| < 5 m/s at 10 hPa -> weak/marginal stratospheric ducting in both directions)"
                )
            ),
        },
    }
    cache_path.write_text(json.dumps(result, indent=2))
    return result


def download_mseed(net: str, sta: str, loc: str, cha: str, t0: UTCDateTime, t1: UTCDateTime, out_path: Path) -> bool:
    """Download MiniSEED from EarthScope FDSN dataselect if not already cached."""
    if out_path.exists() and out_path.stat().st_size > 0:
        return True
    params = {
        "net": net,
        "sta": sta,
        "loc": loc,
        "cha": cha,
        "starttime": t0.strftime("%Y-%m-%dT%H:%M:%S"),
        "endtime": t1.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    r = requests.get(EARTHSCOPE_DATASELECT, params=params, timeout=30)
    if r.status_code == 200 and len(r.content) > 0:
        out_path.write_bytes(r.content)
        return True
    return False


def analyze_microbarograph_trace(
    mseed_path: Path,
    scale_counts_per_pa: float,
    t_impact: UTCDateTime,
    dist_km: float,
    band: Tuple[float, float] = (0.02, 0.25),
) -> Dict:
    """Analyze a 1 Hz microbarograph trace for stratospheric & thermospheric arrivals.

    - Stratospheric window: c_eff in [0.27, 0.32] km/s
    - Thermospheric window: c_eff in [0.21, 0.27] km/s
    - Pre-impact baseline: [t_impact - 3600s, t_impact]
    """
    st = read(str(mseed_path))
    st.merge(method=1, fill_value="interpolate")
    tr = st[0]
    fs = float(tr.stats.sampling_rate)
    data = tr.data.astype(float)
    # Remove mean and linear trend
    data = signal.detrend(data, type="linear")
    # Convert to Pa (approximate if scale is nominal 1.0)
    data_pa = data / scale_counts_per_pa

    # Zero-phase Butterworth bandpass within Nyquist
    nyq = 0.5 * fs
    f_lo, f_hi = band[0], min(band[1], 0.85 * nyq)
    sos = signal.butter(4, [f_lo / nyq, f_hi / nyq], btype="bandpass", output="sos")
    filt = signal.sosfiltfilt(sos, data_pa)

    # Time vector in seconds relative to t_impact
    n = len(filt)
    t_start_rel = float(tr.stats.starttime - t_impact)
    t_rel = t_start_rel + np.arange(n) / fs

    # Define windows
    t_strat_start = dist_km / 0.32
    t_strat_end = dist_km / 0.27
    t_therm_start = dist_km / 0.27
    t_therm_end = dist_km / 0.21

    base_mask = (t_rel >= -3600.0) & (t_rel <= -60.0)
    strat_mask = (t_rel >= t_strat_start) & (t_rel <= t_strat_end)
    therm_mask = (t_rel >= t_therm_start) & (t_rel <= t_therm_end)

    def window_stats(mask: np.ndarray) -> Dict:
        if not np.any(mask):
            return {"n_samples": 0, "rms": None, "peak_abs": None, "peak_t_rel_s": None}
        seg = filt[mask]
        t_seg = t_rel[mask]
        rms = float(np.sqrt(np.mean(seg ** 2)))
        idx_max = int(np.argmax(np.abs(seg)))
        return {
            "n_samples": int(len(seg)),
            "rms": rms,
            "peak_abs": float(np.abs(seg[idx_max])),
            "peak_t_rel_s": float(t_seg[idx_max]),
            "peak_utc": (t_impact + float(t_seg[idx_max])).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

    base_s = window_stats(base_mask)
    strat_s = window_stats(strat_mask)
    therm_s = window_stats(therm_mask)

    # Compute rolling 60s RMS envelope Z-score vs baseline
    win_n = max(10, int(round(60.0 * fs)))
    sq = filt ** 2
    env = np.sqrt(np.convolve(sq, np.ones(win_n) / win_n, mode="same"))
    base_env = env[base_mask] if np.any(base_mask) else env
    base_med = float(np.median(base_env))
    base_mad = float(np.median(np.abs(base_env - base_med))) * 1.4826 + 1e-12

    def max_z(mask: np.ndarray) -> Tuple[Optional[float], Optional[str]]:
        if not np.any(mask):
            return None, None
        sub = env[mask]
        t_sub = t_rel[mask]
        i = int(np.argmax(sub))
        z = float((sub[i] - base_med) / base_mad)
        return round(z, 2), (t_impact + float(t_sub[i])).strftime("%Y-%m-%dT%H:%M:%SZ")

    strat_max_z, strat_z_utc = max_z(strat_mask)
    therm_max_z, therm_z_utc = max_z(therm_mask)

    # Acoustic yield upper limit (AFTAC / Whitaker scaling: P_p2p [Pa] = 0.01 * (W [kt])^0.5 * (R [km]/1000)^(-1.36) * 10^(0.018*V_s))
    # Inverted for 5-sigma detection floor P_det = 5 * base_rms (when calibrated in Pa)
    base_rms = base_s["rms"]
    yield_upper_limit_t_tnt = None
    if base_rms is not None and scale_counts_per_pa != 1.0:
        # Calibrated Setra 270 Pa floor: P_p2p_det ~ 2 * 5 * base_rms = 10 * base_rms
        p_det_pa = 10.0 * base_rms
        # Whitaker et al. (2003) wind-corrected empirical infrasound scaling:
        # log10(P_pa) = 3.37 + 0.68 * log10(W_kt) - 1.36 * log10(R_km) (for 0 m/s strat wind)
        # => W_kt = 10^((log10(P_pa) + 1.36*log10(R_km) - 3.37) / 0.68)
        log10_w_kt = (math.log10(max(p_det_pa, 1e-6)) + 1.36 * math.log10(dist_km) - 3.37) / 0.68
        yield_upper_limit_t_tnt = round(1000.0 * (10.0 ** log10_w_kt), 1)

    return {
        "sampling_rate_hz": fs,
        "n_samples_total": n,
        "band_hz": list(band),
        "dist_km_from_34.4S_93.8E": round(dist_km, 1),
        "strat_window_utc": [
            (t_impact + t_strat_start).strftime("%H:%M:%SZ"),
            (t_impact + t_strat_end).strftime("%H:%M:%SZ"),
        ],
        "therm_window_utc": [
            (t_impact + t_therm_start).strftime("%H:%M:%SZ"),
            (t_impact + t_therm_end).strftime("%H:%M:%SZ"),
        ],
        "baseline_stats": base_s,
        "strat_stats": strat_s,
        "therm_stats": therm_s,
        "strat_60s_rms_max_z": strat_max_z,
        "strat_60s_rms_peak_utc": strat_z_utc,
        "therm_60s_rms_max_z": therm_max_z,
        "therm_60s_rms_peak_utc": therm_z_utc,
        "calibrated_pa": scale_counts_per_pa != 1.0,
        "whitaker_5sigma_yield_upper_limit_t_tnt": yield_upper_limit_t_tnt,
    }


def run_channel_a(base_dir: Path) -> Dict:
    data_dir = base_dir / "data" / "infrasound"
    data_dir.mkdir(parents=True, exist_ok=True)

    winds = fetch_ncep_stratospheric_winds(data_dir)

    t0 = IMPACT_TIME_UTC - 3600.0  # 2014-03-07T23:19:29Z
    t1 = IMPACT_TIME_UTC + 6.5 * 3600.0  # 2014-03-08T06:49:29Z (covers up to 5,000 km thermospheric)

    t0_placebo = t0 - 86400.0
    t1_placebo = t1 - 86400.0
    t_impact_placebo = IMPACT_TIME_UTC - 86400.0

    ref_lat, ref_lon = SEVENTH_ARC_POINTS["arc_34.4S"]
    station_results = []

    for net, sta, loc, cha, lat, lon, scale, desc in PUBLIC_PRESSURE_CHANNELS:
        dist_km, az_deg = haversine_km_and_azimuth(ref_lat, ref_lon, lat, lon)
        mseed_evt = data_dir / f"{net}.{sta}.{loc}.{cha}_20140308.mseed"
        mseed_plc = data_dir / f"{net}.{sta}.{loc}.{cha}_20140307.mseed"
        ok_evt = download_mseed(net, sta, loc, cha, t0, t1, mseed_evt)
        ok_plc = download_mseed(net, sta, loc, cha, t0_placebo, t1_placebo, mseed_plc)

        entry = {
            "channel_id": f"{net}.{sta}.{loc}.{cha}",
            "description": desc,
            "lat": lat,
            "lon": lon,
            "dist_km_from_34.4S_93.8E": round(dist_km, 1),
            "azimuth_from_arc_deg": round(az_deg, 1),
            "scale_counts_per_pa": scale,
            "event_downloaded": ok_evt,
            "placebo_downloaded": ok_plc,
        }
        if ok_evt:
            entry["event_20140308"] = analyze_microbarograph_trace(mseed_evt, scale, IMPACT_TIME_UTC, dist_km)
        if ok_plc:
            entry["placebo_20140307"] = analyze_microbarograph_trace(mseed_plc, scale, t_impact_placebo, dist_km)
        station_results.append(entry)

    # Also compute exact travel-time table for restricted IMS arrays
    ims_table = []
    for net, name, cha, lat, lon, fs, desc in RESTRICTED_IMS_ARRAYS:
        dist_km, az_deg = haversine_km_and_azimuth(ref_lat, ref_lon, lat, lon)
        ims_table.append({
            "network": net,
            "station": name,
            "channel": cha,
            "lat": lat,
            "lon": lon,
            "fs_hz": fs,
            "description": desc,
            "public_dataselect_status": "HTTP 204 (restricted CTBTO IMS data on EarthScope)",
            "dist_km_from_34.4S_93.8E": round(dist_km, 1),
            "azimuth_from_arc_deg": round(az_deg, 1),
            "strat_arrival_utc_0.27_0.32_kms": [
                (IMPACT_TIME_UTC + dist_km / 0.32).strftime("%H:%M:%SZ"),
                (IMPACT_TIME_UTC + dist_km / 0.27).strftime("%H:%M:%SZ"),
            ],
        })

    out = {
        "stratospheric_winds_20140308_00Z": winds,
        "public_microbarograph_channels": station_results,
        "restricted_ctbto_ims_arrays": ims_table,
    }
    (base_dir / "data" / "channel_a_results.json").write_text(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    base = Path("../26_infrasound_gpstec_audit")
    res = run_channel_a(base)
    print("=== STRATOSPHERIC WINDS (10 hPa, 2014-03-08 00Z) ===")
    print(json.dumps(res["stratospheric_winds_20140308_00Z"]["stratosphere_10hpa_summary"], indent=2))
    print("\n=== PUBLIC MICROBAROGRAPH CHANNELS ===")
    for s in res["public_microbarograph_channels"]:
        ev = s.get("event_20140308", {})
        pl = s.get("placebo_20140307", {})
        print(
            f"{s['channel_id']:15s} | d={s['dist_km_from_34.4S_93.8E']:6.1f} km az={s['azimuth_from_arc_deg']:5.1f}° | "
            f"stratZ={ev.get('strat_60s_rms_max_z')} (plc {pl.get('strat_60s_rms_max_z')}) | "
            f"thermZ={ev.get('therm_60s_rms_max_z')} (plc {pl.get('therm_60s_rms_max_z')}) | "
            f"5sig_lim={ev.get('whitaker_5sigma_yield_upper_limit_t_tnt')} t TNT"
        )
