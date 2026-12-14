"""Complete published Inmarsat / ATSB 9M-MRO BTO & BFO data log (16:00 - 00:19:37 UTC).

Primary sources:
- Ashton, C., Shuster Bruce, A., Colledge, G., & Dickinson, M. (2015).
  "The Search for MH370." Journal of Navigation, 68(1), 1-22 (Tables 1-9).
- Holland, I. D. (2018). "MH370 Burst Frequency Offset Analysis and Implications
  on Descent Rate at End-of-Flight." IEEE Aerospace & Electronic Systems Magazine /
  arXiv:1702.02432v3 (Tables I-VII, Sec. III-VI).

Time convention: seconds since 2014-03-07 00:00:00 UTC.
"""

from __future__ import annotations

import numpy as np


def hms_to_sec(h: int, m: int, s: float, next_day: bool = False) -> float:
    return (86400.0 if next_day else 0.0) + h * 3600.0 + m * 60.0 + float(s)


# Physical & Inmarsat-3F1 system constants
C_LIGHT_KM_S = 299792.458
F_UP_HZ = 1646.6525e6          # L-band uplink carrier (Hz)
F_DOWN_HZ = 3615.1525e6        # C-band downlink carrier (Hz)
BTO_BIAS_US = -495679.0        # KLIA tarmac mean BTO bias (Ashton Table 3)
BTO_LOGON_OFFSET_US = 4600.0   # Fixed R600 0x10 Log-on Request offset (Ashton Sec 3.3)
BFO_BIAS_NOMINAL_HZ = 150.0    # Nominal fixed AES/sat oscillator bias (Ashton Table 5)
BFO_NOISE_SIGMA_HZ = 4.3       # 9M-MRO historical BFO error std dev (Holland 2018, 20 flights)
BFO_ASHTON_TOL_HZ = 7.0        # Conservative validation tolerance (Ashton Sec 5.4)
BFO_EMPIRICAL_BOUNDS_HZ = (-28.0, 18.0)  # Holland (2018) all 2501 valid in-flight errors
HOLLAND_OCXO_T1_RANGE_HZ = (17.0, 136.0)  # Holland Sec V-B 00:19:29 warm-up bounds
HOLLAND_OCXO_T2_RANGE_HZ = (17.0, 130.0)  # Holland Sec V-B 00:19:37 warm-up bounds

G_ACCEL_M_S2 = 9.80665
FPM_TO_M_S = 0.00508           # 1 fpm = 0.3048 / 60 m/s
KT_TO_M_S = 1852.0 / 3600.0
KPH_TO_M_S = 1000.0 / 3600.0

# Nominal equatorial satellite slot assumed by Honeywell MCS-6000 open-loop Doppler pre-comp
SAT_NOMINAL_LON_DEG = 64.5
SAT_NOMINAL_RADIUS_KM = 42164.0

# Ashton Table 2: Ground & Airport ECEF positions (km)
GES_PERTH_ECEF_KM = np.array([-2368.8, 4881.1, -3342.0], dtype=float)
AES_KLIA_ECEF_KM = np.array([-1293.0, 6238.3, 303.5], dtype=float)
AES_KLIA_LAT_LON = (2.75, 101.71)  # Ashton Table 5

# Ashton Table 2: Early satellite ECEF positions (16:00 - 16:30 UTC)
SAT_TABLE2_T = np.array([
    hms_to_sec(16, 0, 0),
    hms_to_sec(16, 5, 0),
    hms_to_sec(16, 10, 0),
    hms_to_sec(16, 15, 0),
    hms_to_sec(16, 20, 0),
    hms_to_sec(16, 25, 0),
    hms_to_sec(16, 30, 0),
], dtype=float)

SAT_TABLE2_POS_KM = np.array([
    [18118.9, 38081.8, 706.7],
    [18119.6, 38081.5, 727.9],
    [18120.3, 38081.2, 748.7],
    [18120.9, 38080.9, 769.2],
    [18121.6, 38080.6, 789.4],
    [18122.2, 38080.3, 809.1],
    [18122.9, 38080.0, 828.5],
], dtype=float)

# Ashton Table 4: Satellite ECEF Position (km) and Velocity (km/s)
SAT_TABLE4_T = np.array([
    hms_to_sec(16, 30, 0),
    hms_to_sec(16, 45, 0),
    hms_to_sec(16, 55, 0),
    hms_to_sec(17, 5, 0),
    hms_to_sec(18, 25, 0),
    hms_to_sec(19, 40, 0),
    hms_to_sec(20, 40, 0),
    hms_to_sec(21, 40, 0),
    hms_to_sec(22, 40, 0),
    hms_to_sec(0, 10, 0, next_day=True),
    hms_to_sec(0, 20, 0, next_day=True),
], dtype=float)

SAT_TABLE4_POS_KM = np.array([
    [18122.9, 38080.0, 828.5],
    [18124.8, 38079.0, 884.2],
    [18126.1, 38078.3, 919.2],
    [18127.3, 38077.6, 952.5],
    [18136.7, 38071.8, 1148.5],
    [18145.1, 38067.0, 1206.3],
    [18152.1, 38064.0, 1159.7],
    [18159.5, 38061.3, 1033.8],
    [18167.2, 38058.3, 837.2],
    [18177.5, 38051.7, 440.0],
    [18178.4, 38050.8, 390.5],
], dtype=float)

SAT_TABLE4_VEL_KM_S = np.array([
    [0.00216, -0.00107, 0.06390],
    [0.00212, -0.00114, 0.05980],
    [0.00209, -0.00118, 0.05693],
    [0.00206, -0.00120, 0.05395],
    [0.00188, -0.00117, 0.02690],
    [0.00189, -0.00092, -0.00148],
    [0.00200, -0.00077, -0.02422],
    [0.00212, -0.00076, -0.04531],
    [0.00211, -0.00096, -0.06331],
    [0.00160, -0.00151, -0.08188],
    [0.00150, -0.00158, -0.08321],
], dtype=float)

# Ashton Table 5, 7, 9: Deterministic (delta_f_sat + delta_f_AFC) via Burum Pilot (Hz).
# Note: -1.0 Hz at BOTH 19:41:03 and 20:41:05 is exact from Ashton Table 9 due to the
# 19:19-20:26 UTC satellite eclipse thermal kink (Ashton Sec 5.2).
SAT_AFC_T = np.array([
    hms_to_sec(16, 30, 0),
    hms_to_sec(16, 42, 31),
    hms_to_sec(16, 55, 53),
    hms_to_sec(17, 7, 19),
    hms_to_sec(18, 25, 27),
    hms_to_sec(18, 39, 58),
    hms_to_sec(19, 41, 3),
    hms_to_sec(20, 41, 5),
    hms_to_sec(21, 41, 27),
    hms_to_sec(22, 41, 22),
    hms_to_sec(23, 14, 0),
    hms_to_sec(0, 11, 0, next_day=True),
    hms_to_sec(0, 19, 29, next_day=True),
], dtype=float)

SAT_AFC_HZ = np.array([
    29.0, 27.0, 26.0, 24.2, 11.0, 8.0, -1.0, -1.0, -18.0, -29.0, -33.0, -38.0, -38.0
], dtype=float)

# Ashton Table 3: KLIA tarmac BTO calibration (17 measurements, 16:00-16:30 UTC)
KLIA_BTO_CALIB = [
    (hms_to_sec(16, 0, 13), 14820.0),
    (hms_to_sec(16, 0, 17), 14740.0),
    (hms_to_sec(16, 0, 18), 14780.0),
    (hms_to_sec(16, 0, 18), 14820.0),
    (hms_to_sec(16, 0, 23), 14740.0),
    (hms_to_sec(16, 0, 23), 14820.0),
    (hms_to_sec(16, 0, 32), 14820.0),
    (hms_to_sec(16, 9, 37), 14840.0),
    (hms_to_sec(16, 9, 47), 14840.0),
    (hms_to_sec(16, 11, 4), 14840.0),
    (hms_to_sec(16, 11, 13), 14860.0),
    (hms_to_sec(16, 27, 59), 14920.0),
    (hms_to_sec(16, 28, 16), 14860.0),
    (hms_to_sec(16, 29, 17), 14860.0),
    (hms_to_sec(16, 29, 42), 14920.0),
    (hms_to_sec(16, 29, 50), 14940.0),
    (hms_to_sec(16, 29, 52), 14920.0),
]

# Known-position early flight segment (16:30 - 17:07 UTC, Ashton Tables 1, 5, 7, 9)
# Includes tarmac stationary point (16:30), two climb points (16:42, 16:55), and level FL350 cruise (17:07).
KNOWN_EARLY_SEGMENT = [
    {
        "label": "16:30:00",
        "t": hms_to_sec(16, 30, 0),
        "lat": 2.75,
        "lon": 101.71,
        "alt_km": 0.02,
        "gs_kph": 0.0,
        "track_deg": 0.0,
        "bfo_obs": 88.0,
        "bto_corr": 14920.0,
        "phase": "tarmac_level",
        "level_flight": True,
    },
    {
        "label": "16:42:32",
        "t": hms_to_sec(16, 42, 32),
        "lat": 2.80,
        "lon": 101.70,
        "alt_km": 1.0,
        "gs_kph": 435.0,
        "track_deg": 333.0,
        "bfo_obs": 125.0,
        "bto_corr": 14900.0,
        "phase": "initial_climb",
        "level_flight": False,
    },
    {
        "label": "16:55:53",
        "t": hms_to_sec(16, 55, 53),
        "lat": 4.00,
        "lon": 102.20,
        "alt_km": 7.5,
        "gs_kph": 848.0,
        "track_deg": 25.0,
        "bfo_obs": 159.0,
        "bto_corr": 15240.0,
        "phase": "climb_to_fl350",
        "level_flight": False,
    },
    {
        "label": "17:07:19",
        "t": hms_to_sec(17, 7, 19),
        "lat": 5.27,
        "lon": 102.79,
        "alt_km": 10.668,
        "gs_kph": 867.0,
        "track_deg": 25.0,
        "bfo_obs": 132.0,
        "bto_corr": 15660.0,
        "phase": "cruise_fl350_level",
        "level_flight": True,
    },
]

# 18:25 UTC SDU power-up log-on sequence (Ashton Table 1; Holland Sec V-A, Log-on 7)
# Preceded by ~63 min SDU outage (17:22 to 18:25 UTC); open-loop Doppler compensation mode.
LOGON_1825_SEQUENCE = [
    {
        "label": "18:25:27",
        "t": hms_to_sec(18, 25, 27),
        "bfo_obs": 142.0,
        "bto_raw": 17120.0,
        "bto_corr": 12520.0,
        "channel": "IOR-R600-0-36E1",
        "su_type": "0x10_logon_req",
        "rx_power_dbm": -52.3,
        "flagged_ber": True,  # Non-zero BER & low C/N0 per Holland (2018) Sec V-A
    },
    {
        "label": "18:25:34",
        "t": hms_to_sec(18, 25, 34),
        "bfo_obs": 273.0,
        "bto_raw": 51700.0,
        "bto_corr": None,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "0x15_logon_ack",
        "rx_power_dbm": -54.6,
        "flagged_ber": False,
    },
    {
        "label": "18:27:04a",
        "t": hms_to_sec(18, 27, 4),
        "bfo_obs": 176.0,
        "bto_raw": 12560.0,
        "bto_corr": 12560.0,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "user_data_11",
        "rx_power_dbm": -54.2,
        "flagged_ber": False,
    },
    {
        "label": "18:27:04b",
        "t": hms_to_sec(18, 27, 4),
        "bfo_obs": 175.0,
        "bto_raw": 12520.0,
        "bto_corr": 12520.0,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "user_data_4",
        "rx_power_dbm": -54.7,
        "flagged_ber": False,
    },
    {
        "label": "18:27:08",
        "t": hms_to_sec(18, 27, 8),
        "bfo_obs": 172.0,
        "bto_raw": 12520.0,
        "bto_corr": 12520.0,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "0x62_ack",
        "rx_power_dbm": -54.9,
        "flagged_ber": False,
    },
    {
        "label": "18:28:06",
        "t": hms_to_sec(18, 28, 6),
        "bfo_obs": 144.0,
        "bto_raw": 12500.0,
        "bto_corr": 12500.0,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "0x22_access_req",
        "rx_power_dbm": -54.5,
        "flagged_ber": False,
    },
    {
        "label": "18:28:15",
        "t": hms_to_sec(18, 28, 15),
        "bfo_obs": 143.0,
        "bto_raw": 12480.0,
        "bto_corr": 12480.0,
        "channel": "IOR-R1200-0-36ED",
        "su_type": "0x62_ack",
        "rx_power_dbm": -54.5,
        "flagged_ber": False,
    },
]

# Steady southern cruise segment (18:39:58 - 00:11:00 UTC, Ashton Tables 6 & 9)
# Includes Ashton Table 9 reconstructed positions/tracks for independent Δf_0 calibration check.
CRUISE_SEGMENT = [
    {
        "label": "18:39:58",
        "t": hms_to_sec(18, 39, 58),
        "lat": 7.5,
        "lon": 94.4,
        "alt_km": 10.668,
        "gs_kph": 800.0,
        "track_deg": 200.0,
        "bfo_obs": 88.0,
        "bto_corr": None,
        "n_bursts": 51,
        "in_1941_0011_cruise": False,
    },
    {
        "label": "19:41:03",
        "t": hms_to_sec(19, 41, 3),
        "lat": 0.0,
        "lon": 93.7,
        "alt_km": 10.668,
        "gs_kph": 800.0,
        "track_deg": 186.0,
        "bfo_obs": 111.0,
        "bto_corr": 11500.0,
        "n_bursts": 1,
        "in_1941_0011_cruise": True,
    },
    {
        "label": "20:41:05",
        "t": hms_to_sec(20, 41, 5),
        "lat": -7.5,
        "lon": 92.9,
        "alt_km": 10.668,
        "gs_kph": 829.0,
        "track_deg": 182.0,
        "bfo_obs": 141.0,
        "bto_corr": 11740.0,
        "n_bursts": 1,
        "in_1941_0011_cruise": True,
    },
    {
        "label": "21:41:27",
        "t": hms_to_sec(21, 41, 27),
        "lat": -15.0,
        "lon": 92.7,
        "alt_km": 10.668,
        "gs_kph": 829.0,
        "track_deg": 180.0,
        "bfo_obs": 168.0,
        "bto_corr": 12780.0,
        "n_bursts": 1,
        "in_1941_0011_cruise": True,
    },
    {
        "label": "22:41:22",
        "t": hms_to_sec(22, 41, 22),
        "lat": -22.5,
        "lon": 92.9,
        "alt_km": 10.668,
        "gs_kph": 829.0,
        "track_deg": 179.0,
        "bfo_obs": 204.0,
        "bto_corr": 14540.0,
        "n_bursts": 1,
        "in_1941_0011_cruise": True,
    },
    {
        "label": "23:14:03",
        "t": hms_to_sec(23, 14, 3),
        "lat": -26.6,
        "lon": 93.0,
        "alt_km": 10.668,
        "gs_kph": 829.0,
        "track_deg": 179.0,
        "bfo_obs": 217.0,
        "bto_corr": None,
        "n_bursts": 29,
        "in_1941_0011_cruise": True,
    },
    {
        "label": "00:11:00",
        "t": hms_to_sec(0, 11, 0, next_day=True),
        "lat": -33.7,
        "lon": 93.0,
        "alt_km": 10.668,
        "gs_kph": 829.0,
        "track_deg": 180.0,
        "bfo_obs": 252.0,
        "bto_corr": 18040.0,
        "n_bursts": 1,
        "in_1941_0011_cruise": True,
    },
]

# Final 00:19 UTC partial log-on sequence (Ashton Table 1; Holland Sec V-VI)
FINAL_0019_PAIR = [
    {
        "label": "00:19:29",
        "t": hms_to_sec(0, 19, 29, next_day=True),
        "bfo_obs": 182.0,
        "bto_raw": 23000.0,
        "bto_corr": 18400.0,
        "channel": "IOR-R600-0-36F8",
        "su_type": "0x10_logon_req",
        "rx_power_dbm": -51.0,
    },
    {
        "label": "00:19:37",
        "t": hms_to_sec(0, 19, 37, next_day=True),
        "bfo_obs": -2.0,
        "bto_raw": 49660.0,
        "bto_corr": None,
        "channel": "IOR-R1200-0-36F6",
        "su_type": "0x15_logon_ack",
        "rx_power_dbm": -53.7,
    },
]
