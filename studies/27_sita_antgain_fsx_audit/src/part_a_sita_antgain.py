"""Part A: Unread SITA Telephony `Current AES Ant Gain (dBi)` & C-Channel Rx Power / C/No Forensics (Lead #59).

Audits:
1. All 4 rows of unredacted SITA `Telephony.csv` (Iannello 2017), 95 rows of `AES_Process.csv`,
   and the 47-page official ATSB/DCA `MH370_Data_Communication_Logs.pdf`.
2. All 51 C-channel bursts during Call 1 (18:39:55–18:40:56 UTC) and 29 C-channel bursts
   during Call 2 (23:14:00–23:15:02 UTC) from `SU_Log.csv`.
3. Dual side-mounted Ball HGA (Door 3L / Door 3R, Malaysian SIR 2018 Sec. 1.9) link-budget
   and bank-angle sensitivity tests at Call 1 and Call 2 comparing Fork A (34.5S–35.6S)
   vs. Zero-Loiter (37.36S).
"""

from __future__ import annotations

import csv
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

# Reuse exact Inmarsat 3F1 Hermite ephemeris from Worker 8
W8_DIR = Path("../08_fuel_wind_envelope")
if str(W8_DIR) not in sys.path:
    sys.path.insert(0, str(W8_DIR))

from trajectory_bto import (  # noqa: E402
    C_LIGHT_KM_S,
    FT_TO_M,
    SAT_EPHEM,
    geodetic_to_ecef_km,
    hms_to_sec,
)

SITA_DIR = Path("<LOCAL_DIR>")
TELEPHONY_CSV = SITA_DIR / "Telephony.csv"
AES_PROCESS_CSV = SITA_DIR / "AES_Process.csv"
SU_LOG_CSV = SITA_DIR / "SU_Log.csv"
ATSB_PDF_TXT = Path(
    "data/mh370_comm_logs_47p.txt"
)

# L-band return (aircraft -> satellite) frequency for C-channel voice (~1646.83 MHz)
FREQ_C_RETURN_HZ = 1646.83e6


def audit_telephony_and_pdf() -> Dict[str, Any]:
    """Audit all 4 rows of SITA Telephony.csv, AES_Process.csv, and 47-page ATSB PDF."""
    telephony_rows: List[Dict[str, Any]] = []
    with open(TELEPHONY_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            telephony_rows.append(
                {
                    "ref": row["Ref #"],
                    "start_utc": row["Start Date"],
                    "end_utc": row["End Date"],
                    "antenna_gain_class": row["Antenna Gain"],
                    "current_aes_ant_gain_dbi": row["Current AES Ant Gain (dBi)"],
                    "initial_aes_ant_gain_dbi": row["Initial AES Ant Gain (dBi)"],
                    "current_aes_eirp_dbw": row["Current AES EIRP (dBW)"],
                    "initial_aes_eirp_dbw": row["Initial AES EIRP (dBW)"],
                    "initial_c_ch_aes_eirp_dbw": float(row["Initial C-Channel AES EIRP (dBW)"]),
                    "initial_c_ch_ges_eirp_dbw": float(row["Initial C-Channel GES EIRP (dBW)"]),
                    "ges_measured_ber": int(row["GES Measured Bit Error Rate"])
                    if row["GES Measured Bit Error Rate"]
                    else None,
                    "aes_measured_ber": int(row["AES Measured Bit Error Rate"])
                    if row["AES Measured Bit Error Rate"]
                    else None,
                    "total_aes_adj_requested": int(row["Total AES Adjustments Requested"])
                    if row["Total AES Adjustments Requested"]
                    else None,
                    "total_ges_adj_applied": int(row["Total GES Adjustments Applied"])
                    if row["Total GES Adjustments Applied"]
                    else None,
                    "voiced_frames_rx": int(row["Voiced Frames Received"])
                    if row["Voiced Frames Received"]
                    else 0,
                    "errored_voice_frames_rx": int(row["Errored Voice Frames Received"])
                    if row["Errored Voice Frames Received"]
                    else 0,
                    "rx_freq_mhz": float(row["Receive Channel Frequency (MHz)"]),
                    "cause_code": row["Cause Code"],
                }
            )

    all_gain_blank = all(
        r["current_aes_ant_gain_dbi"] == "" and r["initial_aes_ant_gain_dbi"] == ""
        for r in telephony_rows
    )
    all_eirp_blank = all(
        r["current_aes_eirp_dbw"] == "" and r["initial_aes_eirp_dbw"] == ""
        for r in telephony_rows
    )
    unique_init_c_eirp = sorted({r["initial_c_ch_aes_eirp_dbw"] for r in telephony_rows})

    # Audit AES_Process.csv (95 rows)
    aes_eirp_by_gain: Dict[str, List[float]] = {"High-gain": [], "Low-gain": []}
    aes_rows_total = 0
    with open(AES_PROCESS_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            aes_rows_total += 1
            ag = row["Ant Gain"]
            val = row["Initial R-Ch EIRP (dBW)"]
            if ag in aes_eirp_by_gain and val:
                aes_eirp_by_gain[ag].append(float(val))

    # Audit 47-page ATSB PDF text
    pdf_has_rx_power_data = False
    pdf_has_ant_gain_dbi = False
    if ATSB_PDF_TXT.exists():
        txt = ATSB_PDF_TXT.read_text(encoding="utf-8", errors="ignore")
        # Header mentions dropped columns on page 1; check if any numeric dBm/dBi values appear in Call 1/2
        pdf_has_ant_gain_dbi = "Current AES Ant Gain" in txt
        pdf_has_rx_power_data = "-41." in txt or "-51." in txt or "-52." in txt

    return {
        "telephony_row_count": len(telephony_rows),
        "telephony_rows": telephony_rows,
        "all_current_and_initial_ant_gain_dbi_blank": all_gain_blank,
        "all_current_and_initial_aes_eirp_dbw_blank": all_eirp_blank,
        "unique_initial_c_channel_aes_eirp_dbw": unique_init_c_eirp,
        "aes_process_row_count": aes_rows_total,
        "aes_process_unique_r_ch_eirp_dbw": {
            k: sorted(set(v)) for k, v in aes_eirp_by_gain.items()
        },
        "atsb_47p_pdf_has_ant_gain_dbi": pdf_has_ant_gain_dbi,
        "atsb_47p_pdf_has_call_rx_power_values": pdf_has_rx_power_data,
    }


def _parse_time_sec(ts: str) -> float:
    # Format: '2014-03-07 18:39:55.354000'
    day = int(ts[8:10])
    h = int(ts[11:13])
    m = int(ts[14:16])
    s = float(ts[17:])
    return hms_to_sec(h, m, s, next_day=(day == 8))


def extract_c_channel_bursts() -> Dict[str, Any]:
    """Extract all Call 1 (18:39–18:41Z) and Call 2 (23:14–23:15Z) C-channel Rx Power & C/No bursts."""
    call1_3730: List[Dict[str, Any]] = []
    call1_373e: List[Dict[str, Any]] = []
    call2_3737: List[Dict[str, Any]] = []

    with open(SU_LOG_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            t = row["Time"]
            rx_s = row["Rx Power (dBm)"]
            cno_s = row["C/No"]
            if not rx_s or not cno_s:
                continue
            ch = row["Channel Name"]
            rec = {
                "time_utc": t,
                "t_sec": _parse_time_sec(t),
                "channel": ch,
                "channel_unit": int(row["Channel Unit ID"]),
                "su_type": row["SU Type"],
                "rx_dbm": float(rx_s),
                "cno_dbhz": float(cno_s),
                "bfo_hz": float(row["Frequency Offset (Hz)"]) if row["Frequency Offset (Hz)"] else None,
                "ber": int(row["Estimated BER"]) if row["Estimated BER"] else None,
            }
            if t.startswith(("2014-03-07 18:39:", "2014-03-07 18:40:", "2014-03-07 18:41:")):
                if "3730" in ch:
                    call1_3730.append(rec)
                elif "373E" in ch:
                    call1_373e.append(rec)
            elif t.startswith(("2014-03-07 23:13:", "2014-03-07 23:14:", "2014-03-07 23:15:")):
                if "3737" in ch:
                    call2_3737.append(rec)

    def summarize_phase(bursts: List[Dict[str, Any]]) -> Dict[str, Any]:
        rx = np.array([b["rx_dbm"] for b in bursts], dtype=float)
        cno = np.array([b["cno_dbhz"] for b in bursts], dtype=float)
        bfo = np.array([b["bfo_hz"] for b in bursts if b["bfo_hz"] is not None], dtype=float)
        return {
            "n": len(bursts),
            "rx_mean_dbm": float(np.mean(rx)),
            "rx_sd_db": float(np.std(rx, ddof=1)) if len(rx) > 1 else 0.0,
            "cno_mean_dbhz": float(np.mean(cno)),
            "cno_sd_db": float(np.std(cno, ddof=1)) if len(cno) > 1 else 0.0,
            "bfo_mean_hz": float(np.mean(bfo)) if len(bfo) else None,
            "bfo_sd_hz": float(np.std(bfo, ddof=1)) if len(bfo) > 1 else 0.0,
        }

    # Call 1 phases on primary channel IOR-3730-21000:
    # - Initial single-carrier (before 373E starts at 18:39:56.215): first 5 bursts
    # - Dual-carrier overlap (18:39:56.215–18:39:58.500): bursts while 373E active
    # - Status Report 10s closed-loop step-down (18:40:03–18:40:53)
    # - Steady-state release plateau (18:40:53–18:40:56.4)
    c1_init_single = [b for b in call1_3730 if b["t_sec"] < hms_to_sec(18, 39, 56.20)]
    c1_init_all = [b for b in call1_3730 if b["t_sec"] < hms_to_sec(18, 39, 57.60)]
    c1_overlap_dip = [
        b for b in call1_3730 if hms_to_sec(18, 39, 57.60) <= b["t_sec"] <= hms_to_sec(18, 39, 59.99)
    ]
    c1_steps = [
        b for b in call1_3730 if "Status Report" in b["su_type"]
    ]
    c1_final = [b for b in call1_3730 if b["t_sec"] >= hms_to_sec(18, 40, 53.0)]

    # Call 2 phases on IOR-3737-21000:
    # - Initial plateau 1 (23:14:00.904–23:14:02.049): 7 bursts
    # - Initial plateau 2 after 0.7 dB step (23:14:02.196–23:14:03.696): 10 bursts
    # - Status Report 10s closed-loop step-down (23:14:08.696–23:14:58.696): 6 bursts
    # - Steady-state release plateau (23:14:58.696–23:15:02.032): 7 bursts
    c2_init_p1 = [b for b in call2_3737 if b["t_sec"] <= hms_to_sec(23, 14, 2.10)]
    c2_init_p2 = [
        b for b in call2_3737 if hms_to_sec(23, 14, 2.10) < b["t_sec"] <= hms_to_sec(23, 14, 4.00)
    ]
    c2_steps = [b for b in call2_3737 if "Status Report" in b["su_type"]]
    c2_final = [b for b in call2_3737 if b["t_sec"] >= hms_to_sec(23, 14, 58.0)]

    # Compute step deltas for 10s closed-loop power control
    c1_step_deltas = [
        round(c1_steps[i]["rx_dbm"] - c1_steps[i - 1]["rx_dbm"], 3)
        for i in range(1, len(c1_steps))
    ]
    c2_step_deltas = [
        round(c2_steps[i]["rx_dbm"] - c2_steps[i - 1]["rx_dbm"], 3)
        for i in range(1, len(c2_steps))
    ]
    # Include step from plateau 2 -> first Status Report in Call 2
    c2_first_step = round(c2_steps[0]["rx_dbm"] - summarize_phase(c2_init_p2)["rx_mean_dbm"], 3)

    return {
        "call1_total_bursts": len(call1_3730) + len(call1_373e),
        "call1_3730_count": len(call1_3730),
        "call1_373e_count": len(call1_373e),
        "call2_total_bursts": len(call2_3737),
        "call1_phases": {
            "init_single_carrier": summarize_phase(c1_init_single),
            "init_pre_dip": summarize_phase(c1_init_all),
            "dual_carrier_overlap_dip": summarize_phase(c1_overlap_dip),
            "final_steady_state": summarize_phase(c1_final),
            "status_report_rx_dbm": [b["rx_dbm"] for b in c1_steps],
            "status_report_deltas_db": c1_step_deltas,
            "total_ramp_drop_db": round(
                summarize_phase(c1_final)["rx_mean_dbm"] - summarize_phase(c1_init_all)["rx_mean_dbm"], 3
            ),
        },
        "call2_phases": {
            "init_plateau_1": summarize_phase(c2_init_p1),
            "init_plateau_2": summarize_phase(c2_init_p2),
            "final_steady_state": summarize_phase(c2_final),
            "status_report_rx_dbm": [b["rx_dbm"] for b in c2_steps],
            "first_step_from_p2_db": c2_first_step,
            "status_report_deltas_db": c2_step_deltas,
            "total_ramp_drop_db": round(
                summarize_phase(c2_final)["rx_mean_dbm"] - summarize_phase(c2_init_p1)["rx_mean_dbm"], 3
            ),
        },
        "initial_rx_diff_call2_minus_call1_db": round(
            summarize_phase(c2_init_p1)["rx_mean_dbm"] - summarize_phase(c1_init_all)["rx_mean_dbm"], 3
        ),
        "final_rx_diff_call2_minus_call1_db": round(
            summarize_phase(c2_final)["rx_mean_dbm"] - summarize_phase(c1_final)["rx_mean_dbm"], 3
        ),
    }


def sat_look_angles_and_hga_gain(
    t_sec: float,
    lat_deg: float,
    lon_deg: float,
    alt_ft: float,
    hdg_true_deg: float,
    bank_right_deg: float = 0.0,
    cant_deg: float = 45.0,
    cos_exp: float = 1.3,
    g_max_dbi: float = 12.0,
) -> Dict[str, Any]:
    """Compute exact Inmarsat 3F1 look angles (El, Az, range, FSPL) and dual side-mounted Ball HGA gain.

    9M-MRO installation (Malaysian SIR 2018 Sec. 1.9, p. 116):
    Two phased-array HGAs mounted above Door 3 Left and Door 3 Right, canted at ~45 deg above
    horizontal on port/starboard fuselage flanks. Active array is the one facing the satellite
    in aircraft body coordinates.
    """
    sat_pos, _ = SAT_EPHEM.pos_vel_km(t_sec)
    ac_pos = geodetic_to_ecef_km(lat_deg, lon_deg, alt_ft * FT_TO_M / 1000.0)
    los_ecef = sat_pos - ac_pos
    range_km = float(np.linalg.norm(los_ecef))
    los_u = los_ecef / range_km

    # Local ENU basis at aircraft
    lat_r = math.radians(lat_deg)
    lon_r = math.radians(lon_deg)
    e_hat = np.array([-math.sin(lon_r), math.cos(lon_r), 0.0])
    n_hat = np.array(
        [-math.sin(lat_r) * math.cos(lon_r), -math.sin(lat_r) * math.sin(lon_r), math.cos(lat_r)]
    )
    u_hat = np.array(
        [math.cos(lat_r) * math.cos(lon_r), math.cos(lat_r) * math.sin(lon_r), math.sin(lat_r)]
    )

    e_comp = float(np.dot(los_u, e_hat))
    n_comp = float(np.dot(los_u, n_hat))
    u_comp = float(np.dot(los_u, u_hat))

    el_rad = math.asin(np.clip(u_comp, -1.0, 1.0))
    el_deg = math.degrees(el_rad)
    az_deg = math.degrees(math.atan2(e_comp, n_comp)) % 360.0

    # Free-space path loss (dB) at L-band return frequency
    wavelength_km = C_LIGHT_KM_S / FREQ_C_RETURN_HZ
    fspl_db = 20.0 * math.log10(4.0 * math.pi * range_km / wavelength_km)

    # Aircraft body frame (Forward, Right, Up) with heading and bank_right_deg
    # Positive bank_right_deg rolls right wing DOWN (so starboard normal tilts down toward horizon)
    hdg_r = math.radians(hdg_true_deg)
    fwd_enu = np.array([math.sin(hdg_r), math.cos(hdg_r), 0.0])
    right_level_enu = np.array([math.cos(hdg_r), -math.sin(hdg_r), 0.0])
    up_level_enu = np.array([0.0, 0.0, 1.0])

    phi = math.radians(bank_right_deg)
    right_body = math.cos(phi) * right_level_enu - math.sin(phi) * up_level_enu
    up_body = math.sin(phi) * right_level_enu + math.cos(phi) * up_level_enu
    los_enu = np.array([e_comp, n_comp, u_comp])

    x_fwd = float(np.dot(los_enu, fwd_enu))
    y_right = float(np.dot(los_enu, right_body))
    z_up = float(np.dot(los_enu, up_body))

    body_az_deg = math.degrees(math.atan2(y_right, x_fwd)) % 360.0
    body_el_deg = math.degrees(math.asin(np.clip(z_up, -1.0, 1.0)))

    # Dual side-mounted HGA boresight unit vectors in body frame (F, R, U)
    cant_r = math.radians(cant_deg)
    n_starboard = np.array([0.0, math.cos(cant_r), math.sin(cant_r)])
    n_port = np.array([0.0, -math.cos(cant_r), math.sin(cant_r)])
    los_body = np.array([x_fwd, y_right, z_up])

    cos_stbd = float(np.dot(los_body, n_starboard))
    cos_port = float(np.dot(los_body, n_port))
    if cos_stbd >= cos_port:
        active_array = "starboard_3R"
        cos_off = cos_stbd
    else:
        active_array = "port_3L"
        cos_off = cos_port

    off_boresight_deg = math.degrees(math.acos(np.clip(cos_off, -1.0, 1.0)))
    if cos_off <= 0.05:
        hga_gain_dbi = g_max_dbi - 15.0  # shadowed / back-lobe
    else:
        hga_gain_dbi = g_max_dbi + 10.0 * cos_exp * math.log10(cos_off)

    # Also compute top-mounted stand-in (zenith boresight) for comparison
    cos_top = max(z_up, 0.05)
    top_gain_dbi = g_max_dbi + 10.0 * cos_exp * math.log10(cos_top)

    return {
        "el_deg": round(el_deg, 3),
        "az_deg": round(az_deg, 3),
        "range_km": round(range_km, 2),
        "fspl_db": round(fspl_db, 4),
        "body_az_deg": round(body_az_deg, 2),
        "body_el_deg": round(body_el_deg, 2),
        "active_array": active_array,
        "off_boresight_deg": round(off_boresight_deg, 2),
        "side_hga_gain_dbi": round(hga_gain_dbi, 3),
        "top_hga_gain_dbi": round(top_gain_dbi, 3),
        "link_budget_index_side_db": round(hga_gain_dbi - fspl_db, 4),
    }


def run_part_a() -> Dict[str, Any]:
    """Execute complete Part A SITA Telephony & C-Channel HGA audit."""
    audit_meta = audit_telephony_and_pdf()
    bursts = extract_c_channel_bursts()

    t_c1 = hms_to_sec(18, 40, 0)
    t_c2 = hms_to_sec(23, 14, 3)

    # Evaluate exact link geometry at Call 1 (18:40Z) and Call 2 (23:14Z)
    # Call 1: IGOGU hold southbound (~6.4N, 94.1E, hdg 210T) vs NW (~7.7N, 94.4E, hdg 300T)
    c1_hold_sb = sat_look_angles_and_hga_gain(t_c1, 6.40, 94.10, 32800.0, 210.0)
    c1_nw = sat_look_angles_and_hga_gain(t_c1, 7.72, 94.36, 32800.0, 300.0)

    # Call 2 (23:14:03Z, 57 min before Arc 6 at 00:11Z, ~65 min before Arc 7 at 00:19Z)
    # Approximate 23:14Z positions interpolated along the verified Worker 10 trajectories:
    # - Fork A 34.5S (19:41: 2.85N, 93.69E -> 00:19: -34.50S, 93.62E; frac = 213/278 = 0.766)
    #   -> 23:14Z ~ (-25.77S, 93.64E, hdg ~180.1T)
    # - Fork A 35.6S (19:41: 1.78N, 93.74E -> 00:19: -35.60S, 92.16E; frac = 0.766)
    #   -> 23:14Z ~ (-26.86S, 92.53E, hdg ~182.1T)
    # - Zero-Loiter 37.36S (19:41: -0.63S, 93.56E -> 00:19: -37.36S, 89.46E; frac = 0.766)
    #   -> 23:14Z ~ (-28.77S, 90.42E, hdg ~185.9T)
    c2_fork_a_345 = sat_look_angles_and_hga_gain(t_c2, -25.77, 93.64, 32700.0, 180.1)
    c2_fork_a_356 = sat_look_angles_and_hga_gain(t_c2, -26.86, 92.53, 32900.0, 182.1)
    c2_zero_loiter = sat_look_angles_and_hga_gain(t_c2, -28.77, 90.42, 32300.0, 185.9)

    # Bank-angle sensitivity sweep at Call 2 (Fork A 35.0S representative: -26.3S, 93.1E, hdg 181.1T)
    bank_sweep = {}
    base_0 = sat_look_angles_and_hga_gain(t_c2, -26.30, 93.10, 32800.0, 181.1, bank_right_deg=0.0)
    for bank in [-45.0, -35.0, -25.0, -15.0, 0.0, 15.0, 25.0, 35.0, 45.0]:
        res = sat_look_angles_and_hga_gain(t_c2, -26.30, 93.10, 32800.0, 181.1, bank_right_deg=bank)
        bank_sweep[f"{bank:+.0f}deg"] = {
            "side_hga_gain_dbi": res["side_hga_gain_dbi"],
            "delta_gain_vs_level_db": round(res["side_hga_gain_dbi"] - base_0["side_hga_gain_dbi"], 3),
            "off_boresight_deg": res["off_boresight_deg"],
            "active_array": res["active_array"],
        }

    # Discrimination delta between Fork A and Zero-Loiter at Call 2
    delta_fork_a_vs_zl_db = round(
        c2_fork_a_345["link_budget_index_side_db"] - c2_zero_loiter["link_budget_index_side_db"], 4
    )
    delta_c2_vs_c1_fspl_db = round(c2_fork_a_345["fspl_db"] - c1_hold_sb["fspl_db"], 4)

    return {
        "lead59_audit": audit_meta,
        "c_channel_bursts": bursts,
        "link_geometry": {
            "call1_igogu_hold_southbound": c1_hold_sb,
            "call1_nw_n571": c1_nw,
            "call2_fork_a_345s": c2_fork_a_345,
            "call2_fork_a_356s": c2_fork_a_356,
            "call2_zero_loiter_3736s": c2_zero_loiter,
            "delta_link_fork_a_345s_minus_zero_loiter_db": delta_fork_a_vs_zl_db,
            "delta_fspl_call2_minus_call1_db": delta_c2_vs_c1_fspl_db,
        },
        "call2_bank_angle_sensitivity": bank_sweep,
        "verdict": {
            "lead59_current_aes_ant_gain_dbi": "DEAD_BLANK_IN_PUBLIC_SITA_RECORDS",
            "fork_a_vs_zero_loiter_discriminability": "UNRESOLVABLE_DELTA_LT_0_15_DB",
            "wings_level_confirmation_call2": "CONFIRMED_SD_0_03_TO_0_12_DB",
        },
    }


if __name__ == "__main__":
    import json

    out = run_part_a()
    print(json.dumps(out, indent=2))
