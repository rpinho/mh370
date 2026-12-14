# MH370 7th Arc Geostationary IR, Water-Vapor & Visible Cloud-Top Audit (NOAA GridSat-B1)

**Date:** 2026-12-14  
**Worker:** MH370 Swarm Worker 1 (`01_geostationary_ir`)  
**Dataset:** Real public NOAA NCEI GridSat-B1 v02r01 (`irwin_cdr` 11 μm, `irwvp` 6.7 μm, `vschn` 0.6 μm; `0.07°` ~ 7.8 km pixels; 17 verified NetCDF4 files totaling 592.9 MB, HTTP 200, SHA-256 manifest in `data/manifest.json`)  
**Domain:** `22°S–42°S, 84°E–106°E` (`286 × 314` = 89,804 pixels; 100.0% valid IR & WV coverage). Primary geostationary coverage at `00:00 UTC`: **Meteosat-7 (57.5°E)** over 77.4% of the box (69,547 px, covering the 7th Arc from `29°S–40°S`) and **MTSAT-1R (140°E)** over 22.6% (20,257 px). Satellite seam pixels are explicitly dilated and masked out of all gradient and linear-contrail detectors.

---

## Executive Verdict

1. **Zero post-`00:00 UTC` anomalous cold-top contrails, plumes, or `ΔT_B` cooling events survived placebo control** across the 7th Arc (`25°S–40°S`) or any target corridor (`29°S–30°S`, `31.8°S–32.2°S` Fork B, `34.5°S–35.6°S` Fork A, `37.36°S`). Against the 7 placebo control days (`2014-03-01` through `2014-03-07`, `00:00Z → 03:00Z`), every post-`00:00Z` cooling, high-pass cold-plume, and oriented linear-contrail metric is null (`p_t ≥ 0.08`, `p_emp ≥ 0.125`; `0/40` post-event tests survive Bonferroni `α = 0.001`).
2. **Pre-event causality falsification of the sole `00:00Z` Bonferroni hit (`29°S–30°S`):** `grad_ir00_p99` (`10.89 K/px`, `z = +9.71`, `p_t = 0.0001`, `p_emp = 0.125`) and `linear_contrail_00Z` (`-6.74 K`, `z = -2.75`, `p_t = 0.0211`) in `29°S–30°S` were **already stronger 3 hours BEFORE MH370 reached the 7th Arc**, at `2014-03-07 21:00 UTC` (`grad_ir21_p99 = 12.48 K/px`, `ir_min = 258.29 K`, `linear_contrail_21Z = -7.57 K`), and monotonically weakened from `21:00Z → 00:00Z → 03:00Z` (`12.48 → 10.89 → 4.10 K/px`). This is unequivocally a pre-existing, dissipating mid-level convective cloud edge drifting NNE.
3. **Critical Optical / VIIRS / Contrail Visibility Constraint at `00:19 UTC`:**
   - **Central 7th Arc (`29°S–37.6°S`) was 81%–100% covered by a low marine stratocumulus deck** (`T_B ≈ 281.6–284.2 K`, cloud tops ~1.5–2.5 km) at `00:19 UTC`: Fork B (`31.8°S–32.2°S`) was **8.0% clear (92% overcast)**, Fork A (`34.5°S–35.6°S`) was **19.2% clear (81% cloudy)**, `29°S–30°S` was **6.5%–12.9% clear**, and `37.36°S` was **0.0% clear at `00:00Z–00:19Z`** (rapidly clearing to **78.0% clear by `03:00Z`**).
   - **High-altitude cloud (`T_B < 260 K`) was 0.0% across Fork B, Fork A, and `37.36°S`**: low marine stratus blocked sea-surface optical/VIIRS visibility at `00:19 UTC`, but did **not** obscure upper-tropospheric contrails (~10–12 km).
   - **Truly cloud-free windows at `00:19 UTC`** were restricted to the **north (`25°S–28°S`: 58%–82% clear, peaking at 81.7% in `27°S–28°S`)** and the **far south (`38°S–40°S`: 97.8% clear in `38°S–39°S`, 83.8% clear in `39°S–40°S`)**.

---

## 1. Corridor Cloud-Top Brightness Temperature & Clear-Sky Fraction (`2014-03-08`)

Clear-sky fraction is defined per pixel against the empirical 7-day warmest-pixel composite `T_clear(lat, lon)` (95th percentile of `irwin_cdr` across all 14 control frames, Mar 1–7 `00Z` & `03Z`) as `T_B ≥ T_clear − 4.0 K`. Corridors are `±0.5°` longitude (~55 km half-width) around the Inmarsat-3F1 7th Arc.

| Corridor (7th Arc `±0.5°`) | Arc Center | `00:00Z` Med `T_B` (K) | `00:00Z` Clear % | `00:19Z` Est Clear % | `03:00Z` Med `T_B` (K) | `03:00Z` Clear % | High Cloud `<260K` (`00Z`) |
|---|---|---:|---:|---:|---:|---:|---:|
| **`29.0°S–30.0°S`** | `29.5°S, 98.5°E` | 284.22 | 9.0% | 6.5% | 286.06 | 45.2% | 0.0% |
| **`31.8°S–32.2°S` (Fork B SOFAR)** | `32.0°S, 96.2°E` | 281.68 | 8.0% | 8.0% | 282.19 | 14.7% | 0.0% |
| **`34.5°S–35.6°S` (Fork A)** | `35.05°S, 92.8°E` | 281.68 | 16.2% | 19.2% | 282.09 | 42.8% | 0.0% |
| **`37.36°S` (`±0.25°`)** | `37.36°S, 89.5°E` | 282.91 | 0.0% | 0.0% | 285.07 | 78.0% | 0.0% |
| **Full 7th Arc (`25°S–40°S`)** | — | 282.50 | 36.1% | 34.7% | 283.27 | 38.9% | 0.1% |

---

## 2. 1°-Latitude Clear-Sky Visibility Profile Along the 7th Arc (`00:19 UTC`)

| Lat Band | Arc Lon | `00Z` Med `T_B` | `T_clear` | `00Z` Clear | `03Z` Clear | `00:19Z` Est Clear | Sky Regime at `00:19 UTC` |
|---|---:|---:|---:|---:|---:|---:|---|
| `25°S–26°S` | 101.37°E | 288.52 K | 291.61 K | 64.5% | 6.5% | **58.4%** | PARTLY CLOUDY |
| `26°S–27°S` | 100.72°E | 287.48 K | 290.96 K | 72.6% | 51.7% | **70.4%** | PARTLY CLOUDY |
| `27°S–28°S` | 100.03°E | 287.97 K | 290.24 K | 85.9% | 46.0% | **81.7%** | **MOSTLY CLEAR** |
| `28°S–29°S` | 99.28°E | 285.17 K | 289.70 K | 34.6% | 47.2% | **35.9%** | MOSTLY CLOUDY |
| `29°S–30°S` | 98.48°E | 284.22 K | 289.20 K | 9.0% | 45.2% | **12.9%** | OVERCAST |
| `30°S–31°S` | 97.62°E | 282.99 K | 289.03 K | 10.4% | 7.0% | **10.1%** | OVERCAST |
| `31°S–32°S` | 96.70°E | 281.68 K | 288.52 K | 29.5% | 34.6% | **30.0%** | MOSTLY CLOUDY |
| `32°S–33°S` | 95.70°E | 282.19 K | 288.78 K | 2.0% | 2.0% | **2.0%** | OVERCAST |
| `33°S–34°S` | 94.61°E | 282.19 K | 288.45 K | 6.5% | 12.9% | **7.2%** | OVERCAST |
| `34°S–35°S` | 93.43°E | 282.19 K | 287.50 K | 13.6% | 53.3% | **17.7%** | MOSTLY CLOUDY |
| `35°S–36°S` | 92.15°E | 281.58 K | 287.58 K | 10.2% | 14.0% | **10.6%** | OVERCAST |
| `36°S–37°S` | 90.73°E | 282.08 K | 287.64 K | 1.5% | 32.0% | **4.7%** | OVERCAST |
| `37°S–38°S` | 89.16°E | 282.91 K | 287.17 K | 16.0% | 84.5% | **23.2%** | MOSTLY CLOUDY (clears by 03Z) |
| `38°S–39°S` | 87.40°E | 283.72 K | 285.91 K | 97.7% | 98.6% | **97.8%** | **MOSTLY CLEAR** |
| `39°S–40°S` | 85.40°E | 282.37 K | 284.99 K | 88.3% | 45.2% | **83.8%** | **MOSTLY CLEAR** |

---

## 3. Placebo-Controlled Anomaly Tests (`2014-03-08` vs 7 Control Days `2014-03-01..07`)

For each corridor, we compare `ΔT_B = T_B(03Z) − T_B(00Z)`, 6.7 μm `ΔWV`, spatial gradient `|∇T_B|`, high-pass localized cold anomalies (`7×7` median filter subtracted), and oriented linear cold-contrail line integrals (~80 km segments across 12 orientations, seam-masked) against the 7 control days (`N = 7`, predictive Student-$t$ with `df = 6`, plus empirical rank `p_emp = (1 + k) / 8`, Bonferroni `α = 0.05 / 50 = 0.001`).

| Corridor | Metric | Event (`03-08`) | Controls (`03-01..07`) | $z$-score | $p_t$ (`df=6`) | $p_{\text{emp}}$ | Interpretation |
|---|---|---:|---:|---:|---:|---:|---|
| **`29°S–30°S`** | `ΔT_B` min (K) | −8.18 | −9.89 ± 8.00 | +0.21 | 0.5758 | 0.500 | Null |
| **`29°S–30°S`** | Linear contrail `ΔT_B` (K) | −3.21 | −4.16 ± 3.42 | +0.28 | 0.5984 | 0.500 | Null |
| **`29°S–30°S`** | `grad_ir00_p99` (K/px) | +10.89 | +1.50 ± 0.97 | +9.71 | 0.0001 | 0.125 | **Falsified by 21Z pre-event (`12.48 K/px` at 21Z)** |
| **`31.8°S–32.2°S` (Fork B)** | `ΔT_B` min (K) | −0.81 | −12.62 ± 10.84 | +1.09 | 0.8264 | 1.000 | Null (warmer/quieter than controls) |
| **`31.8°S–32.2°S` (Fork B)** | `ΔWV` mean (K) | +4.17 | −0.19 ± 1.18 | +3.71 | 0.0133 | 0.125 | Synoptic upper-level drying (warming, not plume) |
| **`31.8°S–32.2°S` (Fork B)** | Linear contrail `03Z` (K) | −0.36 | −4.20 ± 3.57 | +1.07 | 0.8232 | 1.000 | Null |
| **`34.5°S–35.6°S` (Fork A)** | `ΔT_B` min (K) | −1.33 | −14.24 ± 14.52 | +0.89 | 0.7813 | 1.000 | Null |
| **`34.5°S–35.6°S` (Fork A)** | Linear contrail `ΔT_B` (K) | −1.08 | −5.21 ± 4.77 | +0.87 | 0.7758 | 1.000 | Null |
| **`37.36°S`** | `ΔT_B` min (K) | +0.37 | −7.45 ± 6.74 | +1.16 | 0.8404 | 1.000 | Null (warming/clearing) |
| **`37.36°S`** | Linear contrail `ΔT_B` (K) | −0.74 | −3.30 ± 2.87 | +0.89 | 0.7820 | 1.000 | Null |
| **Full 7th Arc (`25°S–40°S`)** | `ΔT_B` p01 (K) | −11.08 | −21.11 ± 8.67 | +1.16 | 0.8398 | 0.875 | Null |
| **Full 7th Arc (`25°S–40°S`)** | Linear contrail `00Z` / `03Z` | −11.76 / −8.19 | −9.20±2.01 / −11.78±5.00 | −1.27 / +0.72 | 0.139 / 0.737 | 0.250 / 0.625 | Null |

---

## 4. Reproducibility & Verification

- `download_gridsat.py`: Downloads & verifies all 17 NOAA NCEI GridSat-B1 NetCDF4 files into `data/` with SHA-256 `data/manifest.json`.
- `analyze_gridsat.py`: Computes all cloud-top, clear-sky, 1°-latitude profile, placebo-controlled anomaly, and `21:00 UTC` pre-event causality metrics into `results.json`.
- `test_gridsat.py`: `python -m pytest -q` → **5 passed in 0.86s**.
