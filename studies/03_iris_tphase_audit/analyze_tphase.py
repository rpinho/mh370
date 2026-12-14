#!/usr/bin/env python3
"""IRIS/FDSN Broadband Seismic & T-Phase Audit for MH370 (2014-03-08 00:00-01:30 UTC).

Processes real downloaded MiniSEED waveforms and StationXML responses from 14 Western
Australia and Indian Ocean broadband stations, cross-checks all detections against
USGS ComCat earthquakes via IASP91 + SOFAR travel times, runs multi-station 7th-Arc
coherence stacking, and computes quantitative TNT-equivalent impact-energy upper bounds.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from scipy import signal
from obspy import UTCDateTime, read, read_inventory
from obspy.geodetics import gps2dist_azimuth, kilometers2degrees
from obspy.signal.trigger import recursive_sta_lta, trigger_onset
from obspy.taup import TauPyModel

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
FIG_DIR = BASE_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Reference times
BASELINE_START = UTCDateTime("2014-03-07T23:30:00")
BASELINE_END = UTCDateTime("2014-03-08T00:00:00")
SEARCH_START = UTCDateTime("2014-03-08T00:00:00")
SEARCH_END = UTCDateTime("2014-03-08T01:30:00")
T0_ARC7 = UTCDateTime("2014-03-08T00:19:37")  # Final 7th Arc handshake

# Physical constants
V_P_KMS = 8.0          # Regional Pn/P mantle-lid speed (km/s)
V_T_KMS = 1.48         # Indian Ocean SOFAR sound-channel speed (km/s)
TNT_J_PER_KG = 4.184e6 # 1 kg TNT = 4.184 MJ
B777_MASS_KG = 2.2e5   # ~220 metric tons near fuel exhaustion
B777_KE_200MS_J = 0.5 * B777_MASS_KG * (200.0 ** 2)  # 4.4 GJ (~1.05 tons TNT)
B777_KE_300MS_J = 0.5 * B777_MASS_KG * (300.0 ** 2)  # 9.9 GJ (~2.37 tons TNT)

# Inmarsat 3F1 sub-satellite point at 00:19:37 UTC & 7th Arc geocentric radius
SAT_LAT = -1.64
SAT_LON = 64.53
ARC7_RADIUS_DEG = 42.91  # Matches ATSB 7th Arc at (-35.6S, 92.8E)


def generate_7th_arc_waypoints(lat_min: float = -40.0, lat_max: float = -25.0, step: float = 0.5) -> list[dict[str, float]]:
    """Generate eastern Indian Ocean 7th Arc waypoints from 25S to 40S."""
    waypoints = []
    phi_s = math.radians(SAT_LAT)
    cos_d = math.cos(math.radians(ARC7_RADIUS_DEG))
    lats = np.arange(lat_max, lat_min - 1e-6, -step)
    for lat in lats:
        phi = math.radians(float(lat))
        cos_dlon = (cos_d - math.sin(phi_s) * math.sin(phi)) / (math.cos(phi_s) * math.cos(phi))
        cos_dlon = max(-1.0, min(1.0, cos_dlon))
        dlon_deg = math.degrees(math.acos(cos_dlon))
        lon = SAT_LON + dlon_deg
        waypoints.append({"lat": round(float(lat), 3), "lon": round(float(lon), 3)})
    return waypoints


def compute_station_arc7_windows(sta_lat: float, sta_lon: float, waypoints: list[dict[str, float]]) -> dict[str, Any]:
    """Compute exact geodesic distance range and P-wave / T-phase arrival windows from 7th Arc."""
    dists_km = []
    for wp in waypoints:
        d_m, _, _ = gps2dist_azimuth(wp["lat"], wp["lon"], sta_lat, sta_lon)
        dists_km.append(d_m / 1000.0)
    d_min = float(min(dists_km))
    d_max = float(max(dists_km))
    # Distance to canonical 35.6S hotspot
    d_ref_m, az_ref, _ = gps2dist_azimuth(-35.6, 92.8, sta_lat, sta_lon)
    d_ref_km = d_ref_m / 1000.0

    # Ballistic P-wave (8.0 km/s) and T-phase (1.48 km/s) arrival windows from T0_ARC7
    # Include +0 to +180 s descent-to-impact uncertainty on the upper bound, +/-30 s velocity margin
    p_start = T0_ARC7 + (d_min / V_P_KMS) - 30.0
    p_end = T0_ARC7 + (d_max / V_P_KMS) + 180.0 + 30.0
    t_start = T0_ARC7 + (d_min / V_T_KMS) - 60.0
    t_end = T0_ARC7 + (d_max / V_T_KMS) + 180.0 + 60.0

    return {
        "dist_min_km": round(d_min, 1),
        "dist_max_km": round(d_max, 1),
        "dist_ref_35p6S_km": round(d_ref_km, 1),
        "dist_ref_35p6S_deg": round(kilometers2degrees(d_ref_km), 2),
        "az_from_35p6S_deg": round(float(az_ref), 1),
        "p_tt_min_s": round(d_min / V_P_KMS, 1),
        "p_tt_max_s": round(d_max / V_P_KMS, 1),
        "t_tt_min_s": round(d_min / V_T_KMS, 1),
        "t_tt_max_s": round(d_max / V_T_KMS, 1),
        "p_window_utc": [str(p_start), str(p_end)],
        "t_window_utc": [str(t_start), str(t_end)],
        "p_window_epoch": [float(p_start.timestamp), float(p_end.timestamp)],
        "t_window_epoch": [float(t_start.timestamp), float(t_end.timestamp)],
    }


def load_usgs_catalog(csv_path: Path) -> list[dict[str, Any]]:
    events = []
    with csv_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            try:
                events.append(
                    {
                        "id": row["id"],
                        "time_utc": row["time"],
                        "origin_time": UTCDateTime(row["time"]),
                        "lat": float(row["latitude"]),
                        "lon": float(row["longitude"]),
                        "depth_km": max(0.0, float(row["depth"])) if row["depth"] else 10.0,
                        "mag": float(row["mag"]),
                        "mag_type": row["magType"],
                        "place": row["place"],
                    }
                )
            except Exception:
                continue
    return events


def predict_usgs_arrivals_at_station(
    events: list[dict[str, Any]],
    sta_lat: float,
    sta_lon: float,
    taup_model: TauPyModel,
) -> list[dict[str, Any]]:
    """Compute predicted P, PKP, S, and oceanic T-phase arrivals at a station for all USGS events."""
    arrivals = []
    for ev in events:
        d_m, _, _ = gps2dist_azimuth(ev["lat"], ev["lon"], sta_lat, sta_lon)
        d_km = d_m / 1000.0
        d_deg = kilometers2degrees(d_km)
        # Body-wave arrivals via IASP91
        try:
            taup_arrs = taup_model.get_travel_times(
                source_depth_in_km=min(ev["depth_km"], 700.0),
                distance_in_degree=d_deg,
                phase_list=["P", "Pn", "PKP", "PKIKP", "S", "Sn"],
            )
            seen_phases = set()
            for a in taup_arrs:
                if a.name in seen_phases:
                    continue
                seen_phases.add(a.name)
                arr_t = ev["origin_time"] + a.time
                if BASELINE_START - 60 <= arr_t <= SEARCH_END + 60:
                    arrivals.append(
                        {
                            "event_id": ev["id"],
                            "mag": ev["mag"],
                            "place": ev["place"],
                            "phase": a.name,
                            "dist_km": round(d_km, 1),
                            "arrival_utc": str(arr_t),
                            "arrival_epoch": float(arr_t.timestamp),
                        }
                    )
        except Exception:
            pass

        # Oceanic T-phase arrival for Indian Ocean / Indonesian / Southern Ocean earthquakes (d < 8500 km)
        if d_km < 8500.0:
            t_arr = ev["origin_time"] + (d_km / V_T_KMS)
            if BASELINE_START - 120 <= t_arr <= SEARCH_END + 120:
                arrivals.append(
                    {
                        "event_id": ev["id"],
                        "mag": ev["mag"],
                        "place": ev["place"],
                        "phase": "T_phase",
                        "dist_km": round(d_km, 1),
                        "arrival_utc": str(t_arr),
                        "arrival_epoch": float(t_arr.timestamp),
                    }
                )
    return arrivals


def match_trigger_to_usgs(
    trig_epoch: float,
    usgs_arrivals: list[dict[str, Any]],
    tol_body_s: float = 90.0,
    tol_tphase_s: float = 180.0,
) -> dict[str, Any] | None:
    """Return closest USGS arrival within tolerance, or None if uncatalogued."""
    best = None
    best_dt = 1e9
    for arr in usgs_arrivals:
        tol = tol_tphase_s if arr["phase"] == "T_phase" else tol_body_s
        dt = abs(trig_epoch - arr["arrival_epoch"])
        if dt <= tol and dt < best_dt:
            best_dt = dt
            best = dict(arr)
            best["dt_s"] = round(trig_epoch - arr["arrival_epoch"], 1)
    return best


def gutenberg_richter_Q(dist_deg: float) -> float:
    """Approximate IASPEI/Gutenberg-Richter surface-focus Q(Delta) attenuation for mb (15-90 deg)."""
    # Piecewise linear interpolation of standard Veith-Clawson / GR Q(Delta, h=0)
    deltas = np.array([5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0])
    q_vals = np.array([5.4, 5.9, 6.2, 6.0, 6.4, 6.6, 6.5, 6.7, 6.8, 6.8, 6.7, 7.0])
    return float(np.interp(dist_deg, deltas, q_vals))


def compute_energy_upper_limits(
    dist_km: float,
    dist_deg: float,
    v_rms_body: float,
    v_rms_tphase: float,
    snr_thresh: float = 5.0,
) -> dict[str, Any]:
    """Compute quantitative P-wave and T-phase TNT-equivalent impact-energy upper bounds."""
    # 1. Body-wave (P-wave, 0.5-2 Hz, nominal f0=1.0 Hz)
    v_min_body = snr_thresh * v_rms_body  # m/s
    disp_m = v_min_body / (2.0 * math.pi * 1.0)
    disp_nm = disp_m * 1e9
    q_val = gutenberg_richter_Q(dist_deg)
    # IASPEI mb = log10(A_nm / T) + Q(Delta) - 3.0  (since GR uses microns: A_um = A_nm * 1e-3)
    mb_min = math.log10(max(disp_nm, 1e-6) / 1.0) + q_val - 3.0

    # Underwater explosion mb-yield relation: mb = 4.0 + 0.75 * log10(W_kt)
    # => W_tons = 1000 * 10^((mb - 4.0) / 0.75)
    w_tnt_underwater_tons = 1000.0 * (10.0 ** ((mb_min - 4.0) / 0.75))
    # Surface water-impact couples ~1-5% as efficiently into seismic P-waves as a fully tamped underwater charge
    # (conservative factor of 20x higher surface impact kinetic energy required)
    w_tnt_surface_impact_tons = w_tnt_underwater_tons * 20.0

    # 2. Ocean T-phase (1-5 Hz, nominal f0=3.0 Hz)
    v_min_t = snr_thresh * v_rms_tphase  # m/s
    # Acoustic-to-seismic transfer function at volcanic island / continental slope:
    # C_pv ~ 3e-8 (m/s)/Pa (typical range 1e-8 to 1e-7; Talandier & Okal 1998, de Groot-Hedlin & Orcutt 1999)
    c_pv = 3.0e-8
    p_rx_pa = v_min_t / c_pv  # Required RMS acoustic pressure in water at receiver slope (Pa)
    p_rx_upa = p_rx_pa * 1e6
    rl_db = 20.0 * math.log10(max(p_rx_upa, 1e-12))  # Received level dB re 1 uPa

    # Cylindrical SOFAR transmission loss: TL = 20*log10(r0) + 10*log10(r/r0) + alpha*r_km
    # r0 = 5000 m (ocean depth scale), alpha(3 Hz) ~ 1e-4 dB/km (negligible at 3 Hz)
    r_m = dist_km * 1000.0
    r0_m = 5000.0
    alpha_db_per_km = 1.0e-4
    tl_db = 20.0 * math.log10(r0_m) + 10.0 * math.log10(max(r_m / r0_m, 1.0)) + alpha_db_per_km * dist_km
    sl_min_db = rl_db + tl_db  # Required source level dB re 1 uPa @ 1 m

    # Radiated in-water acoustic energy for a 5-s broadband pulse:
    # E_ac = (4*pi * (1 m)^2) * (p_1m^2 / (rho * c)) * tau
    rho_c = 1025.0 * 1480.0  # Pa*s/m
    p_1m_pa = (10.0 ** (sl_min_db / 20.0)) * 1e-6
    tau_s = 5.0
    e_ac_j = (4.0 * math.pi) * (p_1m_pa ** 2 / rho_c) * tau_s

    # Underwater TNT acoustic efficiency into SOFAR ~ 5% (0.05) -> underwater TNT equivalent
    # Surface aircraft impact acoustic efficiency into SOFAR ~ 0.1% (1e-3, conservative; Kadri et al.)
    w_tphase_underwater_kg = (e_ac_j / 0.05) / TNT_J_PER_KG
    w_tphase_surface_kg = (e_ac_j / 1.0e-3) / TNT_J_PER_KG

    return {
        "body_wave_0p5_2hz": {
            "v_rms_mps": float(f"{v_rms_body:.3e}"),
            "v_min_5sigma_mps": float(f"{v_min_body:.3e}"),
            "disp_min_nm": round(disp_nm, 2),
            "q_attenuation": round(q_val, 2),
            "mb_min": round(mb_min, 2),
            "tnt_underwater_tons": round(w_tnt_underwater_tons, 3),
            "tnt_underwater_kg": round(w_tnt_underwater_tons * 1000.0, 1),
            "tnt_surface_impact_tons": round(w_tnt_surface_impact_tons, 2),
        },
        "t_phase_1_5hz": {
            "v_rms_mps": float(f"{v_rms_tphase:.3e}"),
            "v_min_5sigma_mps": float(f"{v_min_t:.3e}"),
            "tl_sofar_db": round(tl_db, 1),
            "sl_min_db_re_1uPa_1m": round(sl_min_db, 1),
            "radiated_acoustic_energy_j": float(f"{e_ac_j:.3e}"),
            "tnt_underwater_kg": round(w_tphase_underwater_kg, 2),
            "tnt_underwater_tons": round(w_tphase_underwater_kg / 1000.0, 4),
            "tnt_surface_impact_kg": round(w_tphase_surface_kg, 1),
            "tnt_surface_impact_tons": round(w_tphase_surface_kg / 1000.0, 3),
        },
    }


def preprocess_trace(mseed_path: Path, xml_path: Path):
    """Read MiniSEED + StationXML, merge, detrend, remove instrument response to VEL (m/s)."""
    st = read(str(mseed_path))
    st.merge(method=1, fill_value="interpolate")
    tr = st[0]
    inv = read_inventory(str(xml_path))
    tr.detrend("demean")
    tr.detrend("linear")
    tr.taper(max_percentage=0.01, type="hann")
    fn = 0.5 * tr.stats.sampling_rate
    pre_filt = (0.05, 0.1, min(fn * 0.85, 16.0), min(fn * 0.95, 19.0))
    tr.remove_response(inventory=inv, output="VEL", pre_filt=pre_filt, zero_mean=True)
    return tr


def robust_rms(x: np.ndarray) -> float:
    """MAD-based robust RMS estimator (immune to earthquake spikes in baseline)."""
    med = np.median(x)
    mad = np.median(np.abs(x - med))
    return float(1.4826 * mad)


def scan_band(
    tr,
    fmin: float,
    fmax: float,
    sta_s: float,
    lta_s: float,
    trig_on: float,
    trig_off: float,
    window_epoch: list[float],
    usgs_arrivals: list[dict[str, Any]],
) -> dict[str, Any]:
    """Bandpass filter, compute baseline robust RMS, recursive STA/LTA, and spectrogram excess."""
    fs = float(tr.stats.sampling_rate)
    fn = 0.5 * fs
    fmax_eff = min(fmax, fn * 0.85)
    tr_f = tr.copy()
    tr_f.filter("bandpass", freqmin=fmin, freqmax=fmax_eff, corners=4, zerophase=True)

    times = tr_f.times("timestamp")
    data = tr_f.data.astype(np.float64)

    # Baseline noise floor (23:30 - 00:00 UTC)
    base_mask = (times >= BASELINE_START.timestamp) & (times < BASELINE_END.timestamp)
    base_rms = robust_rms(data[base_mask]) if np.any(base_mask) else robust_rms(data)

    # Recursive STA/LTA
    nsta = max(1, int(round(sta_s * fs)))
    nlta = max(nsta + 1, int(round(lta_s * fs)))
    cft = recursive_sta_lta(data, nsta, nlta)

    # Search window mask (00:00 - 01:30 UTC) and target arrival window mask
    search_mask = (times >= SEARCH_START.timestamp) & (times <= SEARCH_END.timestamp)
    win_mask = (times >= window_epoch[0]) & (times <= window_epoch[1])

    # Triggers across full search window (00:00 - 01:30 UTC)
    on_off = trigger_onset(cft, trig_on, trig_off)
    triggers = []
    for i_on, i_off in on_off:
        t_on = float(times[i_on])
        t_off = float(times[i_off])
        if t_off < SEARCH_START.timestamp or t_on > SEARCH_END.timestamp:
            continue
        seg_cft = cft[i_on : i_off + 1]
        i_peak = i_on + int(np.argmax(seg_cft))
        t_peak = float(times[i_peak])
        peak_ratio = float(cft[i_peak])
        peak_vel = float(np.max(np.abs(data[i_on : i_off + 1])))
        snr_vel = peak_vel / max(base_rms, 1e-30)
        in_target_win = bool(window_epoch[0] <= t_peak <= window_epoch[1])
        usgs_match = match_trigger_to_usgs(t_peak, usgs_arrivals)
        triggers.append(
            {
                "onset_utc": str(UTCDateTime(t_on)),
                "peak_utc": str(UTCDateTime(t_peak)),
                "peak_epoch": t_peak,
                "duration_s": round(t_off - t_on, 1),
                "peak_stalta": round(peak_ratio, 2),
                "peak_vel_mps": float(f"{peak_vel:.3e}"),
                "snr_vs_baseline": round(snr_vel, 2),
                "in_arc7_window": in_target_win,
                "usgs_match": usgs_match,
                "classification": (
                    f"USGS_EQ ({usgs_match['event_id']} M{usgs_match['mag']} {usgs_match['phase']})"
                    if usgs_match
                    else "UNCATALOGUED"
                ),
            }
        )

    # Spectrogram excess-power scan (10 s windows, 50% overlap)
    nperseg = int(round(10.0 * fs))
    noverlap = nperseg // 2
    f_spec, t_spec_rel, sxx = signal.spectrogram(
        data, fs=fs, window="hann", nperseg=nperseg, noverlap=noverlap, scaling="density"
    )
    t_spec_epoch = float(tr_f.stats.starttime.timestamp) + t_spec_rel
    f_mask = (f_spec >= fmin) & (f_spec <= fmax_eff)
    band_power = np.mean(sxx[f_mask, :], axis=0)
    spec_base_mask = (t_spec_epoch >= BASELINE_START.timestamp) & (t_spec_epoch < BASELINE_END.timestamp)
    base_psd = float(np.median(band_power[spec_base_mask])) if np.any(spec_base_mask) else float(np.median(band_power))
    excess_db = 10.0 * np.log10(np.maximum(band_power, 1e-40) / max(base_psd, 1e-40))

    spec_win_mask = (t_spec_epoch >= window_epoch[0]) & (t_spec_epoch <= window_epoch[1])
    max_excess_db_win = float(np.max(excess_db[spec_win_mask])) if np.any(spec_win_mask) else 0.0
    max_stalta_win = float(np.max(cft[win_mask])) if np.any(win_mask) else 0.0
    i_max_win = int(np.argmax(cft[win_mask])) if np.any(win_mask) else 0
    t_max_win = str(UTCDateTime(float(times[win_mask][i_max_win]))) if np.any(win_mask) else ""

    return {
        "band_hz": [fmin, round(fmax_eff, 2)],
        "baseline_robust_rms_mps": float(f"{base_rms:.3e}"),
        "max_stalta_in_arc7_window": round(max_stalta_win, 2),
        "max_stalta_time_utc": t_max_win,
        "max_spec_excess_db_in_arc7_window": round(max_excess_db_win, 2),
        "triggers_0000_0130": triggers,
        "n_uncatalogued_in_arc7_window": sum(
            1 for t in triggers if t["in_arc7_window"] and t["classification"] == "UNCATALOGUED"
        ),
        "_cft": cft,
        "_times": times,
        "_data": data,
    }


def run_multistation_coherence_stack(
    station_cfts: list[dict[str, Any]],
    waypoints: list[dict[str, float]],
    velocity_kms: float,
    phase_label: str,
) -> dict[str, Any]:
    """Grid-search over 7th Arc latitude (25S-40S) and origin time (00:19:00-00:25:00 UTC)
    stacking normalized STA/LTA envelopes across all stations to test for sub-threshold coherent arrivals.
    Also computes a pre-impact null stack distribution (23:35:00-23:50:00 UTC) for calibration.
    """
    # Downsample each station's CFT onto a 1-second uniform grid
    grid_t0 = BASELINE_START.timestamp
    grid_t1 = SEARCH_END.timestamp
    t_grid = np.arange(grid_t0, grid_t1, 1.0)
    cft_matrix = []
    sta_coords = []
    for sc in station_cfts:
        interp_cft = np.interp(t_grid, sc["times"], sc["cft"])
        # Clip extreme local glitches (>10) so a single noisy station cannot dominate the network stack
        cft_matrix.append(np.clip(interp_cft, 0.0, 10.0))
        sta_coords.append((sc["lat"], sc["lon"], sc["id"]))
    cft_mat = np.array(cft_matrix)  # (N_sta, N_t)
    n_sta = cft_mat.shape[0]

    # Search grid: 31 latitudes x origin times every 5 s from 00:19:00 to 00:25:00 UTC
    orig_times = np.arange(
        UTCDateTime("2014-03-08T00:19:00").timestamp,
        UTCDateTime("2014-03-08T00:25:01").timestamp,
        5.0,
    )
    # Pre-impact null origin times (for empirical null calibration, avoiding 23:52 Java EQ)
    null_orig_times = np.arange(
        UTCDateTime("2014-03-07T23:35:00").timestamp,
        UTCDateTime("2014-03-07T23:45:01").timestamp,
        10.0,
    )

    def eval_grid(o_times: np.ndarray):
        best_score = -1.0
        best_info = {}
        all_scores = []
        for wp in waypoints:
            tts = np.array(
                [gps2dist_azimuth(wp["lat"], wp["lon"], slat, slon)[0] / 1000.0 / velocity_kms for slat, slon, _ in sta_coords]
            )
            for ot in o_times:
                arr_idx = np.round((ot + tts) - grid_t0).astype(int)
                valid = (arr_idx >= 0) & (arr_idx < len(t_grid))
                if np.sum(valid) < max(4, n_sta // 2):
                    continue
                vals = cft_mat[valid, arr_idx[valid]]
                score = float(np.mean(vals))
                all_scores.append(score)
                if score > best_score:
                    best_score = score
                    n_above_2 = int(np.sum(vals >= 2.0))
                    n_above_3 = int(np.sum(vals >= 3.0))
                    best_info = {
                        "lat": wp["lat"],
                        "lon": wp["lon"],
                        "origin_utc": str(UTCDateTime(float(ot))),
                        "mean_stalta_stack": round(score, 3),
                        "n_valid_stations": int(np.sum(valid)),
                        "n_stations_stalta_ge_2": n_above_2,
                        "n_stations_stalta_ge_3": n_above_3,
                    }
        arr_scores = np.array(all_scores) if all_scores else np.array([1.0])
        return best_info, float(np.mean(arr_scores)), float(np.std(arr_scores)), float(np.max(arr_scores))

    best_search, s_mean, s_std, s_max = eval_grid(orig_times)
    _, n_mean, n_std, n_max = eval_grid(null_orig_times)
    z_vs_null = (s_max - n_mean) / max(n_std, 1e-6)

    return {
        "phase": phase_label,
        "velocity_kms": velocity_kms,
        "n_stations_in_stack": n_sta,
        "best_grid_point": best_search,
        "search_stack_mean": round(s_mean, 3),
        "search_stack_max": round(s_max, 3),
        "null_baseline_stack_mean": round(n_mean, 3),
        "null_baseline_stack_std": round(n_std, 3),
        "null_baseline_stack_max": round(n_max, 3),
        "peak_z_vs_null": round(z_vs_null, 2),
        "coherent_detection": bool(
            best_search.get("n_stations_stalta_ge_3", 0) >= 3 and s_max > max(2.2, n_max * 1.15)
        ),
    }


def make_summary_figure(
    station_results: list[dict[str, Any]],
    tphase_traces: list[dict[str, Any]],
    usgs_events: list[dict[str, Any]],
) -> Path:
    """Create a multi-station 1-5 Hz T-phase record section ordered by distance from 35.6S, 92.8E."""
    # Sort by distance from 35.6S, 92.8E
    order = sorted(range(len(station_results)), key=lambda i: station_results[i]["arc7_geometry"]["dist_ref_35p6S_km"])

    fig, ax = plt.subplots(figsize=(14, 9.5), dpi=160)
    t0_dt = SEARCH_START.datetime

    for rank, idx in enumerate(order):
        res = station_results[idx]
        tr_info = tphase_traces[idx]
        times = tr_info["times"]
        data = tr_info["data"]
        mask = (times >= SEARCH_START.timestamp) & (times <= SEARCH_END.timestamp)
        t_min = (times[mask] - SEARCH_START.timestamp) / 60.0
        d = data[mask]
        # Normalize by robust RMS so all stations are visually comparable
        scale = max(robust_rms(d) * 8.0, 1e-12)
        y = np.clip(d / scale, -0.45, 0.45) + rank
        ax.plot(t_min[::4], y[::4], color="#1f4e79", lw=0.45, alpha=0.9)

        # Shade P-wave and T-phase 7th-Arc arrival windows
        p_w = [(ep - SEARCH_START.timestamp) / 60.0 for ep in res["arc7_geometry"]["p_window_epoch"]]
        t_w = [(ep - SEARCH_START.timestamp) / 60.0 for ep in res["arc7_geometry"]["t_window_epoch"]]
        ax.axvspan(max(0, p_w[0]), min(90, p_w[1]), ymin=(rank + 0.08) / (len(order) + 0.5), ymax=(rank + 0.92) / (len(order) + 0.5), color="#d95f02", alpha=0.18, lw=0)
        ax.axvspan(max(0, t_w[0]), min(90, t_w[1]), ymin=(rank + 0.08) / (len(order) + 0.5), ymax=(rank + 0.92) / (len(order) + 0.5), color="#1b9e77", alpha=0.18, lw=0)

        # Mark any triggers
        for trig in res["bands"]["t_phase_1_5hz"]["triggers_0000_0130"]:
            tm = (trig["peak_epoch"] - SEARCH_START.timestamp) / 60.0
            col = "#7570b3" if trig["usgs_match"] else "#e7298a"
            ax.plot(tm, rank, marker="v", color=col, markersize=5, zorder=5)

    # Vertical reference line for 00:19:37 UTC
    t_arc7_min = (T0_ARC7.timestamp - SEARCH_START.timestamp) / 60.0
    ax.axvline(t_arc7_min, color="crimson", ls="--", lw=1.3, label="7th Arc Handshake (00:19:37 UTC)")

    # Legend proxies
    ax.axvspan(-10, -9, color="#d95f02", alpha=0.3, label="7th Arc P-wave window (8.0 km/s)")
    ax.axvspan(-10, -9, color="#1b9e77", alpha=0.3, label="7th Arc Ocean T-phase window (1.48 km/s)")
    ax.plot([], [], marker="v", ls="none", color="#7570b3", label="STA/LTA trigger matched to USGS EQ")
    ax.plot([], [], marker="v", ls="none", color="#e7298a", label="Uncatalogued local/single-station trigger")

    ylabels = [
        f"{station_results[i]['id']} ({station_results[i]['arc7_geometry']['dist_ref_35p6S_km']:.0f} km)"
        for i in order
    ]
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(ylabels, fontsize=8.5, family="monospace")
    ax.set_xlim(0, 90)
    ax.set_ylim(-0.7, len(order) - 0.3)
    ax.set_xlabel("Minutes after 2014-03-08 00:00:00 UTC", fontsize=11)
    ax.set_title(
        "MH370 IRIS/FDSN Broadband Seismic & T-Phase Record Section (1–5 Hz, 2014-03-08 00:00–01:30 UTC)\n"
        "14 Western Australia & Indian Ocean Stations Ordered by Distance from 7th Arc (35.6°S, 92.8°E)",
        fontsize=11.5,
        pad=10,
    )
    ax.grid(axis="x", ls=":", alpha=0.5)
    ax.legend(loc="upper right", fontsize=8.5, framealpha=0.92)
    plt.tight_layout()
    out_fig = FIG_DIR / "fig1_iris_tphase_record_section.png"
    fig.savefig(out_fig)
    plt.close(fig)
    return out_fig


def make_upper_limit_figure(station_results: list[dict[str, Any]]) -> Path:
    """Plot P-wave (body) and T-phase TNT-equivalent 5-sigma upper bounds across all 14 stations."""
    order = sorted(range(len(station_results)), key=lambda i: station_results[i]["arc7_geometry"]["dist_ref_35p6S_km"])
    names = [station_results[i]["id"] for i in order]
    dists = [station_results[i]["arc7_geometry"]["dist_ref_35p6S_km"] for i in order]
    body_uw = [station_results[i]["upper_limits"]["body_wave_0p5_2hz"]["tnt_underwater_tons"] for i in order]
    tph_uw = [station_results[i]["upper_limits"]["t_phase_1_5hz"]["tnt_underwater_tons"] for i in order]
    tph_surf = [station_results[i]["upper_limits"]["t_phase_1_5hz"]["tnt_surface_impact_tons"] for i in order]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.5), dpi=160)
    x = np.arange(len(names))

    ax1.bar(x, body_uw, color="#d95f02", alpha=0.85, label="Underwater TNT equiv. (5σ P-wave)")
    ax1.axhline(B777_KE_200MS_J / (TNT_J_PER_KG * 1000.0), color="crimson", ls="--", lw=1.4, label="B777 KE @ 200 m/s (~1.05 t TNT)")
    ax1.set_yscale("log")
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, rotation=45, ha="right", fontsize=8)
    ax1.set_ylabel("Minimum Detectable Yield (metric tons TNT)")
    ax1.set_title("Body-Wave (0.5–2 Hz P-wave) 5σ Upper Bounds")
    ax1.grid(axis="y", ls=":", alpha=0.5)
    ax1.legend(fontsize=8)

    ax2.bar(x - 0.18, tph_uw, width=0.36, color="#1b9e77", alpha=0.88, label="Underwater TNT equiv. (5% SOFAR eff.)")
    ax2.bar(x + 0.18, tph_surf, width=0.36, color="#7570b3", alpha=0.85, label="Surface-impact TNT equiv. (0.1% SOFAR eff.)")
    ax2.axhline(B777_KE_200MS_J / (TNT_J_PER_KG * 1000.0), color="crimson", ls="--", lw=1.4, label="B777 KE @ 200 m/s (~1.05 t TNT)")
    ax2.set_yscale("log")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=45, ha="right", fontsize=8)
    ax2.set_ylabel("Minimum Detectable Yield (metric tons TNT)")
    ax2.set_title("Ocean T-Phase (1–5 Hz) 5σ Upper Bounds")
    ax2.grid(axis="y", ls=":", alpha=0.5)
    ax2.legend(fontsize=8)

    fig.suptitle(
        "MH370 Quantitative 5σ Impact-Energy Upper Bounds at 14 IRIS/FDSN Stations (2014-03-08)",
        fontsize=12,
    )
    plt.tight_layout()
    out_fig = FIG_DIR / "fig2_impact_energy_upper_limits.png"
    fig.savefig(out_fig)
    plt.close(fig)
    return out_fig


def main() -> dict[str, Any]:
    manifest = json.loads((DATA_DIR / "station_manifest.json").read_text(encoding="utf-8"))
    ok_stations = [m for m in manifest if m["status"] == "ok"]
    usgs_events = load_usgs_catalog(DATA_DIR / "usgs_comcat.csv")
    taup_model = TauPyModel(model="iasp91")
    waypoints = generate_7th_arc_waypoints(-40.0, -25.0, 0.5)

    station_results = []
    p_cfts = []
    t_cfts = []
    tphase_traces = []

    for sta in ok_stations:
        mseed_path = DATA_DIR / sta["mseed_file"]
        xml_path = DATA_DIR / sta["xml_file"]
        tr = preprocess_trace(mseed_path, xml_path)

        geom = compute_station_arc7_windows(sta["latitude"], sta["longitude"], waypoints)
        usgs_arrs = predict_usgs_arrivals_at_station(usgs_events, sta["latitude"], sta["longitude"], taup_model)

        # Three primary bands: 0.5-2 Hz (body), 1-5 Hz (primary T-phase), 2-10 Hz (high-freq T-phase)
        # Plus microseism-free 1.0-2.5 Hz short-period P-wave band for accurate teleseismic mb upper limit
        b_body = scan_band(
            tr, 0.5, 2.0, sta_s=5.0, lta_s=60.0, trig_on=3.5, trig_off=1.5,
            window_epoch=geom["p_window_epoch"], usgs_arrivals=usgs_arrs,
        )
        b_body_sp = scan_band(
            tr, 1.0, 2.5, sta_s=5.0, lta_s=60.0, trig_on=3.5, trig_off=1.5,
            window_epoch=geom["p_window_epoch"], usgs_arrivals=usgs_arrs,
        )
        b_t1 = scan_band(
            tr, 1.0, 5.0, sta_s=10.0, lta_s=120.0, trig_on=3.5, trig_off=1.5,
            window_epoch=geom["t_window_epoch"], usgs_arrivals=usgs_arrs,
        )
        b_t2 = scan_band(
            tr, 2.0, 10.0, sta_s=10.0, lta_s=120.0, trig_on=3.5, trig_off=1.5,
            window_epoch=geom["t_window_epoch"], usgs_arrivals=usgs_arrs,
        )

        p_cfts.append({"id": sta["id"], "lat": sta["latitude"], "lon": sta["longitude"], "times": b_body_sp["_times"], "cft": b_body_sp["_cft"]})
        t_cfts.append({"id": sta["id"], "lat": sta["latitude"], "lon": sta["longitude"], "times": b_t1["_times"], "cft": b_t1["_cft"]})
        tphase_traces.append({"id": sta["id"], "times": b_t1["_times"], "data": b_t1["_data"]})

        upper_limits = compute_energy_upper_limits(
            dist_km=geom["dist_ref_35p6S_km"],
            dist_deg=geom["dist_ref_35p6S_deg"],
            v_rms_body=b_body_sp["baseline_robust_rms_mps"],
            v_rms_tphase=b_t1["baseline_robust_rms_mps"],
            snr_thresh=5.0,
        )

        # Strip raw arrays before JSON serialization
        for b in (b_body, b_body_sp, b_t1, b_t2):
            b.pop("_cft", None)
            b.pop("_times", None)
            b.pop("_data", None)

        station_results.append(
            {
                "id": sta["id"],
                "region": sta["region"],
                "latitude": sta["latitude"],
                "longitude": sta["longitude"],
                "sampling_rate_hz": sta["sampling_rate_hz"],
                "coverage_frac": sta["coverage_frac"],
                "arc7_geometry": geom,
                "bands": {
                    "body_0p5_2hz": b_body,
                    "body_1p0_2p5hz": b_body_sp,
                    "t_phase_1_5hz": b_t1,
                    "t_phase_2_10hz": b_t2,
                },
                "upper_limits": upper_limits,
            }
        )
        print(
            f"[AUDIT] {sta['id']:16s} | d35.6={geom['dist_ref_35p6S_km']:6.0f} km | "
            f"P_max={b_body['max_stalta_in_arc7_window']:4.2f} | "
            f"T(1-5)_max={b_t1['max_stalta_in_arc7_window']:4.2f} (uncat={b_t1['n_uncatalogued_in_arc7_window']}) | "
            f"T(2-10)_max={b_t2['max_stalta_in_arc7_window']:4.2f} (uncat={b_t2['n_uncatalogued_in_arc7_window']}) | "
            f"mb_min={upper_limits['body_wave_0p5_2hz']['mb_min']:.2f} | "
            f"T_uw={upper_limits['t_phase_1_5hz']['tnt_underwater_kg']:.1f} kg"
        )

    # Multi-station coherent stacking across the 7th Arc
    stack_p = run_multistation_coherence_stack(p_cfts, waypoints, V_P_KMS, "P_wave_0p5_2hz")
    stack_t = run_multistation_coherence_stack(t_cfts, waypoints, V_T_KMS, "T_phase_1_5hz")
    print(f"\n[STACK P-wave] max={stack_p['search_stack_max']} (null max={stack_p['null_baseline_stack_max']}, z={stack_p['peak_z_vs_null']}) | coherent={stack_p['coherent_detection']}")
    print(f"[STACK T-phase] max={stack_t['search_stack_max']} (null max={stack_t['null_baseline_stack_max']}, z={stack_t['peak_z_vs_null']}) | coherent={stack_t['coherent_detection']}")

    # Figures
    fig1 = make_summary_figure(station_results, tphase_traces, usgs_events)
    fig2 = make_upper_limit_figure(station_results)

    # Network-best upper bounds
    best_body = min(station_results, key=lambda r: r["upper_limits"]["body_wave_0p5_2hz"]["tnt_underwater_tons"])
    best_tph = min(station_results, key=lambda r: r["upper_limits"]["t_phase_1_5hz"]["tnt_underwater_kg"])
    # Island-only best T-phase (since islands have direct oceanic slope coupling)
    island_stations = [r for r in station_results if r["region"].startswith("IO-")]
    best_island_tph = min(island_stations, key=lambda r: r["upper_limits"]["t_phase_1_5hz"]["tnt_underwater_kg"])

    results = {
        "audit_metadata": {
            "event": "MH370 7th Arc Seismic & T-Phase Audit",
            "baseline_window_utc": [str(BASELINE_START), str(BASELINE_END)],
            "search_window_utc": [str(SEARCH_START), str(SEARCH_END)],
            "arc7_reference_utc": str(T0_ARC7),
            "stations_attempted": len(manifest),
            "stations_retrieved": len(ok_stations),
            "usgs_events_checked": len(usgs_events),
            "b777_reference_ke_200ms_tnt_tons": round(B777_KE_200MS_J / (TNT_J_PER_KG * 1000.0), 2),
            "b777_reference_ke_300ms_tnt_tons": round(B777_KE_300MS_J / (TNT_J_PER_KG * 1000.0), 2),
        },
        "multistation_coherence": {
            "p_wave": stack_p,
            "t_phase": stack_t,
        },
        "network_upper_limits": {
            "tightest_body_wave_station": best_body["id"],
            "tightest_body_wave_mb": best_body["upper_limits"]["body_wave_0p5_2hz"]["mb_min"],
            "tightest_body_wave_tnt_underwater_tons": best_body["upper_limits"]["body_wave_0p5_2hz"]["tnt_underwater_tons"],
            "tightest_body_wave_tnt_surface_impact_tons": best_body["upper_limits"]["body_wave_0p5_2hz"]["tnt_surface_impact_tons"],
            "tightest_tphase_any_station": best_tph["id"],
            "tightest_tphase_any_tnt_underwater_kg": best_tph["upper_limits"]["t_phase_1_5hz"]["tnt_underwater_kg"],
            "tightest_tphase_any_tnt_surface_impact_tons": best_tph["upper_limits"]["t_phase_1_5hz"]["tnt_surface_impact_tons"],
            "tightest_tphase_island_station": best_island_tph["id"],
            "tightest_tphase_island_tnt_underwater_kg": best_island_tph["upper_limits"]["t_phase_1_5hz"]["tnt_underwater_kg"],
            "tightest_tphase_island_tnt_surface_impact_tons": best_island_tph["upper_limits"]["t_phase_1_5hz"]["tnt_surface_impact_tons"],
        },
        "usgs_regional_events": [
            {
                "id": e["id"],
                "time_utc": e["time_utc"],
                "lat": e["lat"],
                "lon": e["lon"],
                "depth_km": e["depth_km"],
                "mag": e["mag"],
                "place": e["place"],
            }
            for e in usgs_events
            if e["mag"] >= 4.0
        ],
        "figures": [str(fig1.name), str(fig2.name)],
        "stations": station_results,
    }

    out_json = BASE_DIR / "results.json"
    out_json.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\n[DONE] Saved {out_json.name}, {fig1.name}, {fig2.name}")
    return results


if __name__ == "__main__":
    main()
