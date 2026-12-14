# MH370 Swarm Worker 8: Real 2014-03-07/08 Upper-Air Wind Field + Boeing 777-200ER (Trent 892) Fuel-Endurance & 7th-Arc Reachability Audit

## Executive Summary

Using **real 2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind and temperature fields** (`150–400 hPa`, 6-hourly) coupled to a Boeing 777-200ER / Rolls-Royce Trent 892B-17 (`9M-MRO`) aerodynamic & specific-fuel-consumption integrator and exact Inmarsat 3F1 BTO/BFO geometry (Ashton et al. 2015, Tables 2–9):

1. **Physically Reachable 7th-Arc Band (Straight Autopilot, FMT `18:25–18:40 UTC`, No Loiter):**
   - **BTO-valid (`RMS <= 60 µs` across Arcs 2–7):** **`36.73°S – 39.62°S`** (`const_true_track`; magnetic-track and heading modes fail intermediate BTO rings by `86–848 µs` due to `-25°` IGRF declination curvature and the `+40–55 kt` subtropical westerly jet).
   - **BTO-valid + Fuel-Exhaustion at `00:19 UTC` (`±1,500 kg` margin around `37,500 kg` nominal usable fuel at `18:25 UTC`):** **`36.79°S – 39.55°S`**.
   - **Strict BTO (`<= 60 µs`) + BFO (`<= 12 Hz`) + Fuel-Exhaustion (`±1,000 kg`):** **`38.41°S – 39.55°S`** (`FL320 M0.82` -> `38.41°S, -755 kg`; `FL350 M0.84/LRC` -> `39.15°S–39.24°S, +699 to +772 kg`; `FL390–FL400 M0.86` -> `39.31°S–39.55°S, -336 to -382 kg`), extending north to **`37.18°S–37.36°S`** at `FL320–FL330 M0.81–0.82` (`~0 kg` margin) or `FL350 M0.82` (`+1,738 to +1,817 kg` excess).
2. **Northern Latitudes (`29°S` and `31.8°S–32.2°S` SOFAR Corridor) Are Physically Unreachable Without Loiter/Maneuver:**
   - Under straight cruise from an `18:25–18:40 UTC` FMT, reaching `29.0°S` requires `M0.661` (`FL350`) with **`+5,456 kg` excess fuel** (`+4,437 kg` even at `FL290`) and `670 µs` BTO RMS error.
   - Reaching the **SOFAR corridor (`31.8°S–32.2°S`)** requires `M0.712–0.720` (`FL350`) — far below the Boeing 777-200ER cruise envelope (`M0.78–0.86`) — leaves **`+4,750 to +4,888 kg` excess fuel** at `FL350` (`+2,626 to +2,913 kg` even at `FL290`), and produces a `459–488 µs` BTO ring mismatch. Reaching `32°S` at nominal `M0.84` requires **`~50 minutes` of holding/loiter** (`~72 minutes` for `29°S`).
   - Reaching **Fork A (`34.5°S–35.6°S`)** without a loiter requires slow cruise (`M0.765–0.787` at `FL350`), leaving **`+2,994 to +3,688 kg` excess fuel** at `FL350` (near `0 kg` only if flown down at `FL290–FL300`: `+141 to +1,237 kg` at `FL300`, `-551 to +635 kg` at `FL290`), while still producing `171–280 µs` intermediate BTO mismatch unless paired with a **`~21–30 minute` delay/loiter** or late FMT (`~18:55–19:05 UTC`).
3. **Maximum Post-Flameout Glide Radius Beyond the 7th Arc:**
   - From `FL350` with clean `L/D = 17–19`: **`97.9–109.4 NM` still-air**, expanding to **`109.1–123.8 NM` downwind** (roughly east-northeast, `056°–077°T`, **outward across the 7th Arc**) under the real `32–37 kt` 2014-03-08 descent-averaged westerly jet, or **`85.1–97.0 NM` upwind**. With RAT deployed + windmilling engines (`L/D ≈ 15`), glide radius is **`86.4 NM` still-air** (`96.2–97.7 NM` downwind).

---

## 1. Real 2014-03-07/08 Atmospheric Data Provenance

All upper-air wind `(u, v)` and temperature `T` fields were fetched directly from **NOAA PSL NCEP/NCAR Reanalysis 1** (`https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/`):
- **Variables:** `uwnd.2014.nc`, `vwnd.2014.nc`, `air.2014.nc`
- **Timestamps:** `2014-03-07 12Z, 18Z; 2014-03-08 00Z, 06Z, 12Z`
- **Pressure Levels:** `400, 300, 250, 200, 150 hPa` (exact log-pressure 4D quadrilinear interpolation across `FL240–FL445`)
- **Domain:** `15.0°N` to `50.0°S`, `70.0°E` to `125.0°E` (`2.5° × 2.5°`)
- **Local archive & checksums:** `data/ncep_20140307_08.npz` & `data/provenance.json`

Key synoptic features of the real 2014-03-08 00:00Z Southern Indian Ocean upper troposphere (`250 hPa`, `90°E`):
- **Warm tropical/subtropical upper troposphere:** `ΔISA = +11.0°C to +11.9°C` (`5°N–15°S`), `+7.9°C` (`30°S`), `+4.6°C to +6.1°C` (`32.5°S–40°S`). Route-averaged `ΔISA ≈ +9.7°C to +10.5°C` increases both TAS (`+2.0%`) and Trent 892 TSFC (`+2.0%`).
- **Subtropical westerly jet + southerly headwind component:** At `90°E`, `u = +36.9 to +63.0 kt` westerly and `v = +8.0 to +43.0 kt` southerly across `30°S–40°S`. Tracks heading west of south (`~186°–190°T` toward `37°S–39°S`) face a **`-4.7 to -5.9 kt` route-mean headwind**, whereas tracks heading east of south (`~173°T` toward `29°S`) see a slight **`+1.2 kt` tailwind**.

---

## 2. Boeing 777-200ER / Trent 892B-17 (`9M-MRO`) Calibration

Calibrated to ATSB (2014) / Boeing 9M-MRO FPPM baseline:
- **KLIA Takeoff Mass (`16:41 UTC`):** `223,500 kg` (`FOB = 49,100 kg`, `ZFW = 174,400 kg`).
- **Fuel Remaining at `18:25 UTC`:** `38,000 kg` total (`37,500 kg` usable after `500 kg` unusable/trapped fuel; sensitivity band `37,000–38,000 kg` usable = `±500 kg`).
- **Aerodynamics & Propulsion (`9M-MRO`, `+2.0%` fleet-age factor):** `S = 427.8 m²`, `AR = 8.68`, `e = 0.85`, `C_D0 = 0.0148`, `SFC_ref = 15.60 g/(kN·s)` at `M0.84, FL350, ISA`.
- **Verification checkpoints (`FL350, M0.84, ISA`):**
  - `212.4 t`: `L/D = 18.41`, `FF = 6,480 kg/hr`, `MRC = 0.823`, `LRC = 0.840`
  - `195.0 t`: `L/D = 17.93`, `FF = 6,111 kg/hr`, `MRC = 0.819`, `LRC = 0.842`
  - `180.0 t`: `L/D = 17.36`, `FF = 5,826 kg/hr`, `MRC = 0.793`, `LRC = 0.840`
  - `FL300, 195 t, M0.84`: `L/D = 16.06`, `FF = 6,974 kg/hr` (`+14.1%` penalty vs `FL350`)
  - `FL390, 195 t, M0.84`: `L/D = 18.79`, `FF = 5,800 kg/hr` (`-5.1%` vs `FL350`)

---

## 3. Exact Fuel-Exhaustion Margins at Key 7th-Arc Latitudes (`00:19:29 UTC`)

Convention: **Fuel Margin = `Usable Fuel at 18:25Z (37,500 kg) − Fuel Burned (18:25Z → 00:19:29Z)`**.
- **Positive (`+kg`)** = excess fuel still in tanks at `00:19 UTC` (did NOT run dry by `00:19 UTC`).
- **Near zero (`±1,500 kg`)** = consistent with dual-engine fuel exhaustion right at `00:17–00:19 UTC`.
- **Negative (`-kg`)** = fuel deficit (ran dry BEFORE `00:19 UTC`).

### Table 1: FL350 No-Loiter Straight Cruise (`FMT 18:25–18:40 UTC`, `const_true_track`)

| 7th-Arc Lat | 7th-Arc Lon | Req. Mach | In `0.78–0.86`? | Mean Wind | Mean `ΔISA` | Burn (`kg`) | **Margin `9M-MRO` (`kg`)** | Margin Book-New (`kg`) | BTO RMS (`µs`) | BFO RMS (`Hz`) | Est. Loiter if `M0.84` |
|---:|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`29.00°S`** | `99.088°E` | `0.661` | **No** | `+1.2 kt` | `+10.5°C` | `32,044` | **`+5,456`** | `+6,033` | `669.8` | `23.5` | `72 min` |
| **`31.80°S`** (SOFAR N) | `96.560°E` | `0.712` | **No** | `-0.8 kt` | `+10.3°C` | `32,612` | **`+4,888`** | `+5,481` | `487.6` | `23.4` | `52 min` |
| **`32.00°S`** (SOFAR C) | `96.359°E` | `0.716` | **No** | `-1.0 kt` | `+10.3°C` | `32,679` | **`+4,821`** | `+5,416` | `473.2` | `23.4` | `50 min` |
| **`32.20°S`** (SOFAR S) | `96.154°E` | `0.720` | **No** | `-1.2 kt` | `+10.3°C` | `32,750` | **`+4,750`** | `+5,347` | `458.7` | `23.3` | `49 min` |
| **`34.50°S`** (Fork A N) | `93.545°E` | `0.765` | **No** | `-2.9 kt` | `+10.1°C` | `33,812` | **`+3,688`** | `+4,310` | `272.2` | `23.4` | `30 min` |
| **`35.00°S`** (Fork A C) | `92.907°E` | `0.775` | **No** | `-3.3 kt` | `+10.0°C` | `34,111` | **`+3,389`** | `+4,017` | `227.3` | `23.4` | `26 min` |
| **`35.60°S`** (Fork A S) | `92.101°E` | `0.787` | Yes (edge) | `-3.8 kt` | `+10.0°C` | `34,506` | **`+2,994`** | `+3,630` | `170.8` | `23.4` | `21 min` |
| **`37.36°S`** (ATSB/DSTG) | `89.446°E` | `0.822` | **Yes** | `-4.7 kt` | `+9.8°C` | `35,762` | **`+1,738`** | `+2,400` | **`27.2`** | **`4.5`** | `7 min` |
| **`38.50°S`** (South) | `87.433°E` | `0.832` | **Yes** | `-4.9 kt` | `+9.7°C` | `36,207` | **`+1,293`** | `+1,964` | **`28.6`** | **`5.4`** | `3 min` |

### Table 2: Fuel Margin (`kg`) Across Flight Levels (`FL290–FL400`, No-Loiter Straight Cruise)

| 7th-Arc Lat | `FL290` | `FL300` | `FL350` | `FL390` | `FL400` |
|---:|---:|---:|---:|---:|---:|
| **`29.00°S`** | `+4,437` (`M0.637`) | `+4,681` (`M0.641`) | `+5,456` (`M0.661`) | `+5,441` (`M0.679`) | `+5,344` (`M0.683`) |
| **`31.80°S`** | `+2,913` (`M0.687`) | `+3,321` (`M0.691`) | `+4,888` (`M0.712`) | `+5,449` (`M0.729`) | `+5,494` (`M0.732`) |
| **`32.00°S`** | `+2,772` (`M0.691`) | `+3,193` (`M0.695`) | `+4,821` (`M0.716`) | `+5,427` (`M0.733`) | `+5,482` (`M0.736`) |
| **`32.20°S`** | `+2,626` (`M0.694`) | `+3,061` (`M0.699`) | `+4,750` (`M0.720`) | `+5,401` (`M0.737`) | `+5,468` (`M0.740`) |
| **`34.50°S`** | `+635` (`M0.740`) | `+1,237` (`M0.744`) | `+3,688` (`M0.765`) | `+4,880` (`M0.781`) | `+5,084` (`M0.784`) |
| **`35.00°S`** | `+115` (`M0.750`) | `+757` (`M0.754`) | `+3,389` (`M0.775`) | `+4,707` (`M0.792`) | `+4,944` (`M0.795`) |
| **`35.60°S`** | `-551` (`M0.762`) | `+141` (`M0.767`) | `+2,994` (`M0.787`) | `+4,469` (`M0.804`) | `+4,740` (`M0.807`) |
| **`37.36°S`** | **`-2,625`** (`M0.798`) | **`-1,776`** (`M0.802`) | **`+1,738`** (`M0.822`) | `+3,167` (`M0.838`) | `+3,247` (`M0.840`) |
| **`38.50°S`** | **`-3,262`** (`M0.807`) | **`-2,365`** (`M0.811`) | **`+1,293`** (`M0.832`) | `+2,133` (`M0.847`) | `+1,982` (`M0.849`) |

*Note:* At `37.36°S`, zero fuel margin (`0 kg`) occurs right at **`FL320–FL330` (`M0.81–0.82`)**, while at **`FL350, M0.84 / LRC`** the straight-autopilot BTO+BFO solution reaches **`39.15°S–39.24°S`** with **`+699 to +772 kg` margin** (`+200 to +272 kg` if usable fuel at `18:25Z` was `37,000 kg`, i.e., flameout within `~2–7 min` of `00:19:29Z`).

---

## 4. Maximum Post-Flameout Glide Radius Beyond the 7th Arc

Using real 2014-03-08 `00:19 UTC` NCEP winds vertically averaged across the descent layer (`32.4–37.3 kt` blowing toward `056°–077°T`, i.e., **east-northeast, outward across the 7th Arc**) and best-glide mean TAS `285 kt` (`~245 KIAS`):

| 7th-Arc Lat | Start FL | `L/D` | Still-Air Glide | **Downwind Max (Outward)** | Upwind Min (Inward) | Glide Time |
|---:|---:|---:|---:|---:|---:|---:|
| `32.00°S` | `FL350` | `15.0` (RAT+wm) | `86.4 NM` | **`96.9 NM`** | `75.9 NM` | `18.2 min` |
| `32.00°S` | `FL350` | `17.0` | `97.9 NM` | **`109.8 NM`** | `86.0 NM` | `20.6 min` |
| `32.00°S` | `FL350` | `18.0` | `103.7 NM` | **`116.3 NM`** | `91.1 NM` | `21.8 min` |
| `32.00°S` | `FL350` | `19.0` | `109.4 NM` | **`122.8 NM`** | `96.1 NM` | `23.0 min` |
| `35.00°S` | `FL350` | `17.0` | `97.9 NM` | **`109.1 NM`** | `86.8 NM` | `20.6 min` |
| `35.00°S` | `FL350` | `18.0` | `103.7 NM` | **`115.5 NM`** | `91.9 NM` | `21.8 min` |
| `35.00°S` | `FL350` | `19.0` | `109.4 NM` | **`121.9 NM`** | `97.0 NM` | `23.0 min` |
| `37.36°S` | `FL350` | `17.0` | `97.9 NM` | **`110.7 NM`** | `85.1 NM` | `20.6 min` |
| `37.36°S` | `FL350` | `18.0` | `103.7 NM` | **`117.3 NM`** | `90.1 NM` | `21.8 min` |
| `37.36°S` | `FL350` | `19.0` | `109.4 NM` | **`123.8 NM`** | `95.1 NM` | `23.0 min` |

---

## 5. Reproducibility & Verification

- `download_ncep_2014.py`: Fetches & verifies real 2014-03-07/08 NCEP Reanalysis 1 (`uwnd`, `vwnd`, `air`).
- `b777_fuel.py`: Boeing 777-200ER / Trent 892B-17 aerodynamics, TSFC, dynamic MRC/LRC solver, 4D real-atmosphere interpolator, and glide model.
- `trajectory_bto.py`: Exact Inmarsat 3F1 Hermite ephemeris, BTO/BFO forward model, IGRF-2014 declination, and spherical-Earth trajectory integrator.
- `run_fuel_wind_audit.py`: Produces `results.json`.
- `test_fuel_wind_audit.py`: `pytest -q` -> **5 passed in 0.24s**.
