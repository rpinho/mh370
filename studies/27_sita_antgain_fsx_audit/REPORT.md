# MH370 Wave 4 Worker 5: SITA Telephony `AES Ant Gain (dBi)` Audit (`Lead #59`) + Captain Zaharie's Deleted `FSX` 6-Waypoint Track Kinematic & Fuel Audit

## Executive Summary

We audited two previously untouched forensic stones using the unredacted SITA/Inmarsat GES logs (`Telephony.csv`, `AES_Process.csv`, `SU_Log.csv`), the official 47-page ATSB/DCA `MH370_Data_Communication_Logs.pdf`, the RMP/FBI/ATSB/Guillaume–Iannello (2016) 6-waypoint `FSX/FS9` dataset, and Worker 8's real **2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind/temperature fields** (`ncep_20140307_08.npz`) coupled with calibrated **B777-200ER** aerodynamics/fuel burn and **Ashton (2015)** Inmarsat-3F1 BTO/BFO physics.

### Bottom-Line Verdicts

1. **Part A — SITA Telephony `Current AES Ant Gain (dBi)` (`Lead #59`) & Unread C-Channel `Rx Power`/`C/No` (`80 bursts`):**
   - **`Lead #59` (`Current AES Ant Gain (dBi)` / `Current AES EIRP (dBW)`) is CONCLUSIVELY DEAD on public SITA records:** All 4 rows of unredacted SITA `Telephony.csv` (Calls 1 & 2) have `Current AES Ant Gain (dBi)`, `Initial AES Ant Gain (dBi)`, `Current AES EIRP (dBW)`, and `Initial AES EIRP (dBW)` **100% BLANK (`""`)**. `Initial C-Channel AES EIRP (dBW) = 21.5` and `Initial C-Channel GES EIRP (dBW) = 22.5` are static nominal constants across all 4 rows. The 47-page ATSB PDF redacts `Rx Power`, `C/No`, `BER`, and the `Telephony` sheet completely.
   - **Unread C-Channel `Rx Power (dBm)` & `C/No` Time Series (`51` bursts in Call 1 `18:39:55–18:40:56Z`; `29` bursts in Call 2 `23:14:00–23:15:02Z`):**
     - **Cannot distinguish Fork A (`34.5°S–35.6°S`) from Zero-Loiter (`37.36°S`):** At `23:14 UTC`, both regimes lie on the same range ring (`El = 45.05°–45.16°`, `ΔFSPL = 0.002 dB`) and nearly identical starboard broadside body azimuth (`128.9°–129.7°`) on 9M-MRO's dual side-mounted Ball HGA (Door 3L/3R, Malaysian SIR 2018 Sec. 1.9). The net predicted link difference is **`+0.026 dB`**, far below the `0.3–1.0 dB` block/power-control floor.
     - **Independently confirms steady, wings-level autopilot flight at Call 2 (`23:14:00–23:15:02Z`):** Call 2's initial plateau 2 (`10 bursts`) has `Rx Power SD = 0.037 dB` (`-41.90 dBm`), final steady state (`7 bursts`) has `SD = 0.136 dB` (`-52.41 dBm`), and the 6 closed-loop 10-second power-control steps match `Telephony.csv`'s `Total GES Adjustments Applied = 6` (`-1.82, -2.16, -1.77, -2.19, -1.79, -0.93 dB`, total `-11.23 dB`). A `+25°` to `+35°` right bank would drop starboard HGA gain by `-0.90` to `-1.65 dB`; no such fade occurs.
     - **Call 1 Dual-Carrier Discovery (`18:39:56.2–18:39:59.9Z`):** Simultaneous overlap of the second call setup (`Ref 336006`, `IOR-373E-21000`) with `IOR-3730-21000` (`Ref 336005`) produces a transient `~0.7–1.3 dB` multi-carrier HPA dip (`-41.3 → -42.0 dBm`) before settling at `-51.37 ± 0.06 dBm` after 4 GES adjustments (`-10.05 dB` total drop).

2. **Part B — Captain Zaharie's Deleted `FSX/FS9` 6-Waypoint Track (`Feb 2, 2014`) Kinematic & Fuel Audit:**
   - **McMurdo (`NZPG`) Great-Circle Alignment is Statistically Real (`p = 0.0011`):** `10N (10.1831°N, 90.2245°E)` → `45S1 (-45.0852°S, 104.1455°E)` has initial bearing `168.271°T` vs `10N → NZPG (-77.9633°S, 166.5250°E)` bearing `168.218°T` (`Δ = +0.053°`, cross-track miss **`2.66 NM`** over `3,395 NM`; Monte Carlo `N = 10,000` random southern bearings `[120°, 240°]` gives **`p = 0.0011`**). FSX departed KLIA with `68,424 kg` fuel (`62,700 kg` at `10N`, matching KLIA→Jeddah MH150, **`+25,200 kg` more** than real MH370's `37,500 kg` at `18:25Z`), explaining why FSX reached `45.1°S`.
   - **Literal FSX Track (`10N → 45S1`) & LNAV to `45S1` or `NZPG` are FALSIFIED on March 8, 2014:** Under real March 8 NCEP winds and B777-200ER fuel burn, ALL literal `45S1`/`NZPG` trajectories cross the 7th Arc **`410–567 NM` too far northeast (`27.3°S–29.4°S, 98.9°–100.7°E`)** and fail both BTO (`44.1–597.3 µs` RMS, or `3,212.7 µs` from `IGOGU`) and BFO (`6.32–9.34 Hz` RMS; `+60+ Hz` at `18:39Z` if flying NW to `10N`).
   - **Near-Meridional South Pole Rule (`180.0°T` / `45S1`'s `178.2°T` heading) Lands Squarely on Fork A (`34.39°S–34.50°S`):** Applying LNAV due south (`NZSP`, `180°T`) from optimal `19:41Z` Arc-2 (reached via the `~37 min` `IGOGU` hold) crosses the 7th Arc at **`34.39°S, 93.74°E` (`8.7 NM` from Fork A MAP `34.50°S, 93.62°E`)** with **`BTO RMS = 30.1 µs`, `BFO6 RMS = 3.96 Hz`, `Fuel Margin = +1 kg`**.
   - **Terminal Descent (`45S1 → 45S2`) Does NOT Match Real `00:19Z` BFO:** Real MH370 `00:19:29Z` (`182 Hz`) and `00:19:37Z` (`-2 Hz`) imply a steep accelerating dive (`-4,219 fpm` → `-14,730 fpm`, sensitivity `-17.51 Hz / 1,000 fpm`). By contrast, FSX `45S1` (`+663 fpm`) and `45S2` (`+2,029 fpm`, `Alt = 4,000 ft` while `AGL = 37,654 ft` — a manual FS9 Map-window teleport) have positive vertical velocity (`+267` / `+291 Hz` predicted BFO).

---

## Part A: SITA Telephony `Current AES Ant Gain (dBi)` & C-Channel `Rx Power`/`C/No` Forensics

### A.1. Direct Audit of `Telephony.csv`, `AES_Process.csv`, and 47-Page ATSB PDF

| Source | Rows Audited | `Current AES Ant Gain (dBi)` | `Current AES EIRP (dBW)` | `Initial C-Ch AES / GES EIRP (dBW)` | `GES / AES BER` | `AES Adj Req / GES Applied` |
|---|---:|---|---|---|---|---|
| **SITA `Telephony.csv` Call 1 (`336006`, `373E`)** | 1 | **BLANK (`""`)** | **BLANK (`""`)** | `21.5 / 22.5` | `None / None` | `None / None` |
| **SITA `Telephony.csv` Call 1 (`336005`, `3730`)** | 1 | **BLANK (`""`)** | **BLANK (`""`)** | `21.5 / 22.5` | `81 / 92` | `5 / 4` |
| **SITA `Telephony.csv` Call 2 (`336590`, `3729`)** | 1 | **BLANK (`""`)** | **BLANK (`""`)** | `21.5 / 22.5` | `None / None` | `None / None` |
| **SITA `Telephony.csv` Call 2 (`336589`, `3737`)** | 1 | **BLANK (`""`)** | **BLANK (`""`)** | `21.5 / 22.5` | `75 / 74` | `6 / 6` |
| **SITA `AES_Process.csv`** | 95 | Class only (`High-gain`/`Low-gain`) | Not present | R-Ch nominal: `10.5` (HGA) / `9.0` (LGA) | — | — |
| **ATSB 47-Page PDF** | 47 pp | **Omitted** | **Omitted** | **Omitted** (`Rx Power`/`C/No` dropped) | **Omitted** | **Omitted** |

### A.2. Unread C-Channel `Rx Power (dBm)` & `C/No` Time Series (`SU_Log.csv`)

| Call / Phase | Bursts (`n`) | Mean `Rx Power` (`dBm`) | `Rx Power` SD (`dB`) | Mean `C/No` (`dB-Hz`) | Mean `BFO` (`Hz`) | Notes |
|---|---:|---:|---:|---:|---:|---|
| **Call 1 (`3730`) Init Single-Carrier** (`18:39:55.3–56.2Z`) | 5 | `-41.26` | `0.357` | `56.02` | `87.2` | Before `373E` starts |
| **Call 1 (`3730`) Init Pre-Dip** (`18:39:55.3–57.6Z`) | 12 | `-41.32` | `0.234` | `56.02` | `87.8` | Nominal `21.5 dBW` EIRP |
| **Call 1 (`3730`) Dual-Carrier Overlap Dip** (`18:39:57.6–59.9Z`) | 5 | `-42.03` | `0.131` | `55.24` | `88.6` | Overlaps `373E` (`Ref 336006`) |
| **Call 1 (`3730`) 10s Power-Control Steps** (`18:40:03–53Z`) | 6 | `-42.70 → -51.41` | — | `54.41 → 46.43` | `87.3` | Steps: `-2.18, -1.91, -3.16, -2.11, +0.65 dB` |
| **Call 1 (`3730`) Final Steady State** (`18:40:53–56.4Z`) | 7 | `-51.37` | `0.057` | `46.52` | `88.9` | Total ramp drop: **`-10.05 dB`** |
| **Call 2 (`3737`) Init Plateau 1** (`23:14:00.9–02.0Z`) | 7 | `-41.18` | `0.075` | `56.23` | `216.1` | `+0.139 dB` vs Call 1 init |
| **Call 2 (`3737`) Init Plateau 2** (`23:14:02.2–03.7Z`) | 10 | `-41.90` | **`0.037`** | `55.58` | `216.1` | Ultra-flat wings-level |
| **Call 2 (`3737`) 10s Power-Control Steps** (`23:14:08–58Z`) | 6 | `-43.72 → -52.56` | — | `53.68 → 45.54` | `219.7` | Steps: `-1.82, -2.16, -1.77, -2.19, -1.79, -0.93 dB` |
| **Call 2 (`3737`) Final Steady State** (`23:14:58–15:02Z`) | 7 | `-52.41` | **`0.136`** | `45.66` | `218.1` | Total ramp drop: **`-11.23 dB`** |

### A.3. Dual Side-Mounted Ball HGA Link Budget & Bank-Angle Sensitivity

| Epoch & Scenario | Sat `El` (`°`) | Sat `Az` (`°`) | Slant Range (`km`) | `FSPL` (`dB`) | Body `Az` (`°`) | Active Array | Side HGA Gain (`dBi`) |
|---|---:|---:|---:|---:|---:|---|---:|
| **Call 1 (`18:40Z`) `IGOGU` Hold Southbound (`210°T`)** | `55.16` | `262.01` | `36,786.1` | `188.094` | `52.01` | `starboard_3R` | `11.397` |
| **Call 1 (`18:40Z`) NW along `N571` (`300°T`)** | `54.63` | `259.87` | `36,815.7` | `188.101` | `319.87` | `port_3L` | `11.018` |
| **Call 2 (`23:14Z`) Fork A `34.5°S` (`180.1°T`)** | `45.05` | `308.97` | `37,411.3` | `188.241` | `128.87` | `starboard_3R` | `11.338` |
| **Call 2 (`23:14Z`) Fork A `35.6°S` (`182.1°T`)** | `45.11` | `311.30` | `37,406.4` | `188.240` | `129.20` | `starboard_3R` | `11.328` |
| **Call 2 (`23:14Z`) Zero-Loiter `37.36°S` (`185.9°T`)** | `45.16` | `315.61` | `37,402.7` | `188.239` | `129.71` | `starboard_3R` | `11.310` |

- **Fork A `34.5°S` minus Zero-Loiter `37.36°S` link delta:** **`+0.026 dB`** (unresolvable; both lie on the identical `23:14Z` range ring and starboard broadside geometry).
- **Bank-Angle Sensitivity at Call 2 (`23:14Z`, Fork A `35.0°S`):** Level (`0°`) = `11.334 dBi`; `+15°` right bank = `-0.391 dB`; `+25°` right bank = `-0.900 dB`; `+35°` right bank = `-1.651 dB`; `-45°` left bank = `-1.282 dB`. Call 2's observed `0.037–0.136 dB` SD confirms wings-level cruise.

---

## Part B: Captain Zaharie's Deleted `FSX/FS9` 6-Waypoint Track (`Feb 2, 2014`) Audit

### B.1. Exact 6 Recovered Simulator Data Points (RMP / Guillaume & Iannello 2016 Tables 1–3)

| ID | Coord # | Latitude (`°`) | Longitude (`°`) | Altitude (`ft`) | AGL (`ft`) | Heading (`°`) | Bank (`°`, `>0`=L) | GS (`kt`) | VS (`fpm`) | Fuel Rem (`kg`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **2N** | 6 | `+2.7480` | `101.7223` | `70` | `70` | `326.2` | `0.00` | `0.0` | `0` | `68,424` |
| **3N** | 1 | `+3.4151` | `100.8856` | `23,247` | `23,244` | `305.3` | `+0.03` | `403.1` | `+3,507` | `65,129` |
| **5N** | 2 | `+5.1116` | `98.5879` | `32,246` | `32,245` | `314.8` | `+0.01` | `433.6` | `+1,456` | `64,440` |
| **10N** | 3 | `+10.1831` | `90.2245` | `40,003` | `40,003` | `255.5` | `+20.09` | `469.5` | `+3,570` | `62,700` |
| **45S1** | 4 | `-45.0852` | `104.1455` | `37,651` | `37,653` | `178.2` | `-10.92` | `363.8` | `+663` | `0` |
| **45S2** | 5 | `-45.1277` | `104.1408` | `4,000` | `37,654` | `193.0` | `-2.87` | `195.1` | `+2,029` | `0` |

- **Great-circle geometry:** Total KLIA → `45S1` route = `4,160.1 NM` (`10N → 45S1` = `3,394.6 NM`). Bearing `10N → 45S1` = **`168.271°T`** vs `10N → NZPG` (McMurdo Pegasus Field) = **`168.218°T`** (`Δ = +0.053°`, cross-track error **`2.66 NM`**, Monte Carlo `p = 0.0011`).

### B.2. March 8, 2014 NCEP Wind-Coupled Propagation vs. Fork A & Zero-Loiter

| Trajectory Scenario | `19:41Z` Arc-2 Crossing | `00:19Z` Arc-7 Crossing | **BTO RMS 2–7 (`µs`)** | **BFO6 RMS (`Hz`)** | **Fuel Margin (`kg`)** | Dist to Fork A `34.5°S` (`NM`) | Verdict |
|---|---|---|---:|---:|---:|---:|:---:|
| **FSX-1: Literal `18:22Z → 10N → 45S1` (`FL350/M0.82`)** | `(+7.28°N, 90.81°E)` | `(-29.36°S, 98.92°E)` | **`597.3`** | `6.32` (`+60+` at `18:39Z`) | `+1,484` | `410.1` | **FALSIFIED** |
| **FSX-2a: Arc-2 → LNAV `45S1` (`FL350 / LRC`)** | `(+7.81°N, 93.14°E)` | `(-28.62°S, 99.72°E)` | **`110.2`** | **`8.32`** | `+680` | `470.7` | **FALSIFIED** |
| **FSX-2b: Arc-2 → LNAV `45S1` (Free `FL/Mach`)** | `(+8.02°N, 93.10°E)` | `(-28.34°S, 99.67°E)` | **`44.1`** | **`7.00`** | `+2` | `482.2` | **FAIL (BTO+BFO)** |
| **FSX-3: Arc-2 → LNAV `NZPG` McMurdo (`FL350 / LRC`)** | `(+9.00°N, 92.89°E)` | `(-27.29°S, 100.74°E)` | **`122.2`** | **`9.34`** | `+680` | `567.0` | **FALSIFIED** |
| **FSX-4: Zero-Loiter `IGOGU (18:39Z)` → LNAV `45S1`** | `(-0.27°S, 95.87°E)` | `(-37.88°S, 102.21°E)` | **`3,212.7`** | `4.22` | `-84` | `462.8` | **FALSIFIED** |
| **FSX-5a: Arc-2 → LNAV `NZSP` `180°T` (`FL350 / LRC`)** | `(+2.63°N, 93.70°E)` | `(-34.50°S, 93.72°E)` | `51.0` | `4.44` | `+711` | **`5.0`** | Fuel/BTO (FL350) |
| **FSX-5b: Arc-2 → LNAV `NZSP` `180°T` (Free `FL/Mach`)** | `(+2.74°N, 93.70°E)` | **`(-34.39°S, 93.74°E)`** | **`30.1`** | **`3.96`** | **`+1`** | **`8.7`** | **MATCHES FORK A** |
| **Benchmark: Fork A `34.5°S` (`IGOGU` Hold `37.9m`)** | `(+2.85°N, 93.69°E)` | `(-34.50°S, 93.62°E)` | **`29.3`** | `4.4` (All-7) | **`-30`** | `0.0` | **PASS (Ref)** |
| **Benchmark: Fork A `35.6°S` (`IGOGU` Hold `27.5m`)** | `(+1.78°N, 93.74°E)` | `(-35.60°S, 92.16°E)` | **`27.0`** | `3.7` (All-7) | **`+11`** | `97.9` | **PASS (Ref)** |
| **Benchmark: Zero-Loiter `37.36°S`** | `(-0.63°S, 93.56°E)` | `(-37.36°S, 89.46°E)` | **`27.5`** | `4.6` (All-7) | **`+11`** | `265.1` | **PASS (Ref)** |

### B.3. Terminal Fuel Exhaustion (`45S1 → 45S2`) vs. Real `00:19:29Z / 00:19:37Z` BFO

- Level-flight `00:19:29Z` BFO at `35.0°S`: `255.8 Hz`, vertical-speed sensitivity **`-17.51 Hz / 1,000 fpm` descent**.
- Real `00:19:29Z` (`182 Hz`) → **`-4,219 fpm`**; real `00:19:37Z` (`-2 Hz`) → **`-14,730 fpm`** (steep uncontrolled spiral dive).
- FSX `45S1` (`VS = +663 fpm` → `267.4 Hz`) and `45S2` (`VS = +2,029 fpm` → `291.4 Hz`, `Altitude = 4,000 ft` while `AGL = 37,654 ft` proving a manual FS9 Map-window edit) are kinematically incompatible with MH370's actual `00:19 UTC` dive.

---

## Reproducibility

- Code: [part_a_sita_antgain.py](src/part_a_sita_antgain.py), [part_b_fsx_audit.py](src/part_b_fsx_audit.py), [run_all.py](src/run_all.py)
- Results: [results.json](results.json)
- Tests: [test_audit.py](tests/test_audit.py) (`pytest -q`)
