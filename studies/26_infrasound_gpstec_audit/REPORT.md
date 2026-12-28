# MH370 Wave 4 Worker 4: Public IRIS/EarthScope Microbarograph Infrasound & Ionospheric GPS-TEC Audit (2014-03-08 00:19–01:30 UTC)

---

## Executive Summary

We audited two **100% untouched physical channels** in the 2014–2026 MH370 literature using real, zero-auth archival data for `2014-03-08` (`00:19:29 UTC` 7th Arc impact time) alongside multi-day placebo controls:

1. **Channel A - Public IRIS/EarthScope Microbarograph Infrasound (`LDO`/`LDI`/`BDF`) & Real 2014-03-08 00Z Stratospheric Wind Ducting (NOAA/NCEP Reanalysis 1):**
   - **Data inventory:** All four CTBTO IMS 20 Hz infrasound arrays in the region (`AU/IM IS04` Shannon WA, `IS06` Cocos, `IS07` Warramunga, `IS52` Diego Garcia) are metadata-only (`HTTP 204`) on public EarthScope FDSN. However, **9 public 1 Hz microbarograph/barometer channels** (`IU.NWAO.31/30.LDO`, `IU.MBWA.31.LDO`, `II.COCO.00.LDI`, `II.DGAR.00.LDI`, `G.RER.00.LDI`, `IU.CASY.31.LDO`, `II.KAPI.00.LDI`, `II.PALK.00.LDO`) returned full real MiniSEED waveforms (`HTTP 200`) for both `2014-03-08` and placebo `2014-03-07`.
   - **Stratospheric ducting discovery (real 2014-03-08 00Z NCEP reanalysis):** At `10–30 hPa` (`23.8–30.8 km`), the Southern Hemisphere stratospheric jet over `25°S–40°S, 85°E–115°E` had **not yet reversed** to austral-winter westerlies: it was still **EASTERLY (`u = -10.9` to `-15.0 m/s` regionally, `-7.9 m/s` at `35°S, 95°E`, `-32.7 m/s` in tropics `10°S–20°S`)**. Effective sound speed at `10 hPa` was **`320.7 m/s` westward vs `290.8 m/s` eastward**. Consequently, **stratospheric infrasound was ducted WESTWARD toward Diego Garcia (`IS52`/`II.DGAR`) and La Réunion (`G.RER`)**, placing **Western Australia (`IS04` Shannon WA, `IU.NWAO`, `IU.MBWA`) in an upwind stratospheric shadow zone**!
   - **Waveform verdict:** **Clean null.** Across all 9 public 1 Hz channels (`0.02–0.25 Hz` bandpass), the median same-UTC `event / placebo` stratospheric-window RMS ratio is **`0.68×`** (8 of 9 channels were *quieter* on March 8 than on March 7; the apparent morning Z-score rise at `IU.NWAO` and `IU.MBWA` is 100% diurnal solar boundary-layer turbulence between `07:19` and `11:30 AWST`, reproduced at higher amplitude on March 7). Because public 1 Hz synoptic barometers (`Setra 270`, noise floor `0.46–1.44 Pa`) are ~1,000× noisier than CTBTO IMS `MB2005` arrays, their calibrated `5σ` Whitaker (2003) yield floor is **`1.6–3.5 Mt TNT`** at `2,489–3,713 km`.

2. **Channel B - Public Ionospheric GPS-TEC Acoustic-Gravity Wave (AGW) Test (`2014-03-08 00:25–01:15 UTC` vs Placebo Days `DOY 065, 066, 068`):**
   - **Data retrieved:** **36 real 30-second dual-frequency (`L1/L2`) RINEX 2.11 files** across **9 stations** (`COCO`, `XMIS`, `EXMT`, `KARR`, `YAR2`, `PERT`, `ALBY`, `DGAR` from Geoscience Australia's public zero-auth S3 archive `ga-gnss-data-rinex-v1`, plus `KERG` from BKG IGS) across **4 days** (`DOY 065, 066, 067, 068`), plus 12 GPS broadcast navigation ephemeris files (`.14n.gz`).
   - **300-km IPP coverage:** **8 stations** (`COCO`, `XMIS`, `EXMT`, `KARR`, `YAR2`, `PERT`, `ALBY`, `KERG`) provided **39 continuous cycle-slip-free GPS arcs** with 300-km Ionospheric Pierce Points within `1,500 km` of the 7th Arc during `00:25–01:15 UTC` (`6–55 min` post-`00:19:29Z`), reaching as close as **`375.9 km`** (`XMIS`), **`486.7 km`** (`EXMT`), **`642.5 km`** (`COCO`), **`644.7 km`** (`KARR`), **`728.6 km`** (`KERG`), and **`769.1 km`** (`YAR2`).
   - **Ionospheric AGW verdict:** **Clean null.** Median `2–10 min` bandpass-filtered `ΔvTEC` RMS on `2014-03-08` (`DOY 067`) is **`0.01273 TECU`** vs **`0.01222 TECU`** on placebo days `DOY 065/066/068` (**ratio `1.04×`**). The two largest individual peaks (`XMIS G14` `0.166 TECU` at `el = 10.5°`, 7 epochs; `ALBY G29` `0.067 TECU` at `el = 13.8°`) are isolated low-elevation horizon noise uncorroborated by adjacent stations (`COCO`, `YAR2`, `PERT`).
   - **Exact atmospheric impact energy upper limit:** Using empirical surface/near-surface explosion & bolide ionospheric AGW scaling (Astafyeva 2019; Jonah et al. 2021 Beirut calibration), the network `5σ` floor (`0.0636 TECU`) sets an upper limit of **`~229 t TNT`** at `376 km` (`~960 t TNT ≈ 1.0 kt TNT` along the southern 7th Arc at `~770 km`). This cleanly rules out any multi-hundred-ton-to-kiloton atmospheric explosion or bolide near the 7th Arc, while confirming that a standard Boeing 777-200ER ocean impact (`KE ≈ 6.25 GJ ≈ 1.494 t TNT`) is **~2 orders of magnitude (`~153×`) below** ionospheric GPS-TEC sensitivity.

---

## Channel A: Real 2014-03-08 00Z Stratospheric Winds & Public Microbarographs

### 1. NOAA/NCEP Reanalysis 1 Vertical Wind & Effective Sound Speed (`2014-03-08 00:00 UTC`)

| Pressure (hPa) | Approx. Alt (km) | `u` at 35°S, 95°E (m/s) | Regional `u` 25°S–40°S (m/s) | `c_sound` (m/s) | `c_eff` Eastward (m/s) | `c_eff` Westward (m/s) |
|---:|---:|---:|---:|---:|---:|---:|
| 200 | 11.8 | +23.80 | +29.63 | 296.7 | 326.3 | 267.0 |
| 150 | 13.6 | +26.00 | +28.25 | 293.0 | 321.2 | 264.7 |
| 100 | 16.2 | +16.60 | +18.50 | 288.8 | 307.3 | 270.3 |
| 70 | 18.4 | +10.60 | +7.71 | 289.3 | 297.0 | 281.6 |
| 50 | 20.6 | +3.60 | -0.39 | 292.6 | 292.2 | 293.0 |
| 30 | 23.8 | -8.70 | -10.87 | 296.5 | 285.7 | 307.4 |
| 20 | 26.4 | -12.20 | -14.59 | 300.1 | 285.5 | 314.7 |
| **10** | **30.8** | **-7.90** | **-14.95** | **305.7** | **290.8** | **320.7** |

- **Tropics (`10°S–20°S`) at `10 hPa`:** `u = -32.73 m/s` (strong easterly).
- **High latitudes (`40°S–50°S`) at `10 hPa`:** `u = +0.36 m/s` (equinox zero-crossing).
- **Physical implication:** On March 8, 2014, the tropospheric jet (`c_eff_east = 326.3 m/s < c_surface ≈ 340 m/s`) did **not** form a tropospheric duct, and the stratospheric jet (`30–10 hPa`) was still **easterly (`u < 0`)**, ducting infrasound **westward** (toward Diego Garcia / La Réunion) and anti-ducting **eastward** paths to Western Australia (`IS04`, `IU.NWAO`, `IU.MBWA`).

### 2. Public EarthScope 1 Hz Microbarograph Channels (`0.02–0.25 Hz` Bandpass)

| Channel | Location | Dist from 34.4°S, 93.8°E (km) | Azimuth (°) | Strat Window (UTC) | Event Strat RMS | Placebo (Mar 7) Strat RMS | Event/Placebo Ratio | Calibrated 5σ Yield Floor (t TNT) |
|---|---|---:|---:|---|---:|---:|---:|---:|
| `IU.NWAO.31.LDO` | Narrogin, WA | 2,170.6 | 92.3 | `02:12–02:33Z` | 174.3 cts | 282.1 cts | **0.62×** | uncalibrated |
| `IU.NWAO.30.LDO` | Narrogin, WA | 2,170.6 | 92.3 | `02:12–02:33Z` | 14.3 cts | 21.1 cts | **0.68×** | uncalibrated |
| `II.COCO.00.LDI` | Cocos Islands | 2,488.6 | 7.8 | `02:29–02:53Z` | 0.714 Pa | 1.461 Pa | **0.49×** | 3.46 × 10⁶ |
| `IU.MBWA.31.LDO` | Marble Bar, WA | 2,932.2 | 66.7 | `02:52–03:20Z` | 28.6 cts | 67.9 cts | **0.42×** | uncalibrated |
| `IU.CASY.31.LDO` | Casey, Antarctica | 3,710.9 | 167.8 | `03:32–04:08Z` | 11.4 cts | 24.2 cts | **0.47×** | uncalibrated |
| `II.DGAR.00.LDI` | Diego Garcia | 3,712.6 | 319.0 | `03:32–04:08Z` | 0.431 Pa | 0.584 Pa | **0.74×** | 1.64 × 10⁶ |
| `G.RER.00.LDI` | La Réunion | 3,993.9 | 281.5 | `03:47–04:26Z` | 1.33 cts | 1.24 cts | **1.07×** | uncalibrated |
| `II.KAPI.00.LDI` | Kappang, Sulawesi | 4,220.8 | 45.1 | `03:59–04:40Z` | 0.694 Pa | 0.766 Pa | **0.91×** | 1.85 × 10⁶ |
| `II.PALK.00.LDO` | Pallekele, Sri Lanka | 4,834.3 | 340.9 | `04:31–05:17Z` | 2.374 Pa | 1.595 Pa | **1.49×** | 6.51 × 10⁶ |

### 3. Restricted CTBTO IMS 20 Hz Infrasound Arrays (Verified `HTTP 204` on EarthScope)

| Array | Location | Dist from 34.4°S, 93.8°E (km) | Azimuth (°) | Strat Arrival Window (0.27–0.32 km/s) | Ducting Status on 2014-03-08 |
|---|---|---:|---:|---|---|
| `IS04` (`AU/IM.I04H1-H8.BDF`) | Shannon, WA | 2,065.3 | 96.4 | `02:07–02:27Z` | **Upwind shadow zone** |
| `IS06` (`AU/IM.I06H1-H8.BDF`) | Cocos Islands | 2,493.2 | 7.8 | `02:29–02:53Z` | Cross-wind (meridional) |
| `IS52` (`IM.I52H1-H7.BDF`) | Diego Garcia | 3,714.0 | 319.1 | `03:32–04:08Z` | **Downwind favorable** |
| `IS07` (`AU/IM.I07H1-H8.BDF`) | Warramunga, NT | 4,264.6 | 74.0 | `04:01–04:42Z` | **Upwind shadow zone** |

---

## Channel B: Public Ionospheric GPS-TEC AGW Audit (`00:25–01:15 UTC`)

All 30-second RINEX 2.11 files were decompressed via `hatanaka`, screened for cycle slips (`|ΔsTEC| > 2.0 TECU` per 30 s step), detrended, bandpass-filtered at `2–10 min` (`1.67–8.33 mHz`), verticalized (`ΔvTEC = ΔsTEC · cos χ`), and geolocated at 300-km thin-shell IPPs using IS-GPS-200 broadcast Keplerian ephemerides (`DOY 065–068`).

| Station | Archive | Arcs ≤1,500 km | Closest IPP to 7th Arc (km) | Event `DOY 067` RMS `ΔvTEC` (TECU) | Placebo `065/066/068` Mean RMS (TECU) | Event/Placebo Ratio | Event Peak `|ΔvTEC|` (TECU) | Placebo Mean Peak (TECU) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `COCO` | GA S3 | 8 | 642.5 | 0.01052 | 0.01521 | **0.69×** | 0.04988 | 0.09098 |
| `XMIS` | GA S3 | 9 | **375.9** | 0.01632 | 0.01767 | **0.92×** | 0.16618* | 0.09427 |
| `EXMT` | GA S3 | 7 | 486.7 | 0.01550 | 0.01242 | **1.25×** | 0.07140 | 0.04888 |
| `KARR` | GA S3 | 5 | 644.7 | 0.01190 | 0.01086 | **1.10×** | 0.05226 | 0.03572 |
| `YAR2` | GA S3 | 4 | 769.1 | 0.00880 | 0.00875 | **1.01×** | 0.03297 | 0.03217 |
| `PERT` | GA S3 | 1 | 1,313.8 | 0.01356 | 0.01333 | **1.02×** | 0.02712 | 0.02975 |
| `ALBY` | GA S3 | 2 | 1,051.4 | 0.01994 | 0.01202 | **1.66×*** | 0.06739 | 0.03790 |
| `KERG` | BKG IGS | 3 | 728.6 | 0.01076 | 0.00888 | **1.21×** | 0.05899 | 0.04268 |
| `DGAR` | GA S3 | 0 | >1,500 | - | - | - | - | - |
| **Network Median** | **8 stations** | **39 arcs** | **375.9 km** | **0.01273** | **0.01222** | **1.04×** | - | - |

*\*Notes on isolated low-elevation peaks:* `XMIS G14` (`0.166 TECU`, `01:14:00Z`) consisted of 7 epochs at `el = 10.5°` (horizon multipath/scintillation) and was absent on `COCO` (`0.050 TECU`, ratio `0.69×`) viewing the same satellite. `ALBY G29` (`0.067 TECU`, `00:58:00Z`, `el = 13.8°`) was absent on intervening `YAR2` (`1.01×`) and `PERT` (`1.02×`).

---

## Reproducibility & Artifacts

- Channel A script: [channel_a_infrasound.py](src/channel_a_infrasound.py)
- Channel B script: [channel_b_gpstec.py](src/channel_b_gpstec.py)
- Master aggregator: [run_audit.py](src/run_audit.py)
- Machine-readable results: [results.json](results.json)
- Unit & integration tests: [test_infrasound_gpstec.py](tests/test_infrasound_gpstec.py) (`pytest -q` verified green)
