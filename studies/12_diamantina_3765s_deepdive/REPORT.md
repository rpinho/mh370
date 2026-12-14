# REPORT.md — Deep Forensic Audit of Hypothesis B (`37.18°S–37.75°S` Zero-Loiter Envelope & `#1` Diamantina Cluster `-37.650, 88.529`)

**Worker:** MH370 Wave 2 Worker 4 (`12_diamantina_3765s_deepdive`)  
**Timestamp (UTC):** 2026-12-14  
**Data Sources:** GMRT v4.5.1 high-resolution multibeam bathymetry (`96.9 × 97.1 m` native spacing over `36.9°S–38.1°S, 87.6°E–91.2°E`; `~3.5 km` regional SIO), AusSeabed `bathy_S37_38.tif` + WFS Phase 1/2 layers + Geoscience Australia 4-layer 5 m sonar mosaic (`mosaic5m_z10_S36_37..S38_39.tif`), NOAA OISST v2.1 daily/monthly SST (`2014-03` to `2015-07`), SODA 3.3.1 synoptic ocean currents + ASCAT 2014 winds (`mh370_drift_bayesian`), and NOAA WOA18 March sound-speed climatology.  
**Verification:** `5/5 pytest` passing (`pytest -q tests/test_diamantina_deepdive.py`), unified machine-readable output in `results.json`.

---

## 1. Executive Verdict

**Hypothesis B (`37.18°S–37.75°S` zero-loiter envelope & `#1` Diamantina escarpment cluster at `-37.650, 88.529`) PARTIALLY SURVIVES — it passes the terrain/sonar-holiday audit with flying colors, fails any acoustic-shadowing claim (wide open to both `HA01` and `HA08s`), and survives the barnacle SST constraint ONLY if *Lepas* colonization lagged `≥ 14–21 days` during northward SODA drift (while remaining `4.3×–6.6×` disfavored vs Fork A `34.5°S` in joint drift + SST likelihood).**

| Forensic Pillar | Verdict | Decisive Quantitative Finding |
|---|---|---|
| **1. High-Res Terrain, Koopman POD & ATSB Provenance** | **SURVIVES STRONGLY** | `-37.650, 88.529` sits **`-17.85 NM` (`-33.06 km`) inside/west** of the 7th Arc (nearest arc point `-37.886°S, 88.757°E`). At `97 m` GMRT (`RMSE = 11.79 m` vs AusSeabed over `2.31M` px), the connected Diamantina escarpment spans **`388.08 km²`** with **`1,233 m` relief**, **`max slope = 61.2°`**, **`109.6 km² > 25°`**, and **`45.1 km² > 35°`**. Deep Tow SSS `POD = 0.186` (`100% < 0.50`, `57.0% < 0.20`); even with HUGIN 6000 AUV infill `POD = 0.438` (`52.9% < 0.50`). **`6.68%` (`25.9 km²`)** is unimaged even in the 4-layer 5 m mosaic (only **`0.10%`** AUV-only infill beyond Deep Tow); **0%** OI 2018 / OI 2024 / Armada coverage. |
| **2. Barnacle SST & SODA Drift Lag (`0–45d`)** | **CONDITIONAL / PENALIZED** | On March 8 (`lag 0d`), `37.36°S` is **`16.48°C`** (`Δ ln L = -2.664`, **`14.3×`** SST penalty vs `34.5°S`) and `Diamantina #1` sits in a **`15.50°C`** cold filament (`Δ ln L = -5.001`, **`148.6×`** SST penalty!). However, SODA 3.3.1 northward drift (`+0.34°` at `14d` → `+2.16°` at `45d`) warms particles into **`17.5°C–18.8°C`**, shrinking the pure SST penalty to **`1.96×–2.43×`** (`14d`) and **`1.29×–1.36×`** (`45d`). Including SODA drift (`Δ ln L_drift = -1.208`), `34.5°S` still beats `37.36°S` by **`6.6×` (`14d`)** to **`4.3×` (`45d`)**. |
| **3. 3D Acoustic Propagation (`HA01` & `HA08s`)** | **OPEN TO BOTH (NO SHADOW)** | **`0 / 6`** Hypothesis B targets have `≥ 20 dB` bathymetric shadow at either `HA01` or `HA08s`. `Diamantina #1` is wide open: **`+0.30 dB` SOFAR / `+8.38 dB` 10 m** to `HA01` (`min_h = 1,646 m` at Cape Leeuwin slope) and **`+0.14 dB` SOFAR / `+4.49 dB` 10 m** to `HA08s` (`min_h = 1,620 m` at Chagos, passing west of Broken Ridge). Non-detection at CTBTO cannot be explained by bathymetry here — only by weak air-to-water surface-impact coupling (consistent with Wave 1 Worker 3). |

---

## 2. Pillar 1 — High-Resolution Terrain (`97 m` GMRT), Koopman POD & ATSB Search Provenance

GMRT v4.5.1 (`96.9 m × 97.1 m` native spacing) cross-checked against local `bathy_S37_38.tif` over **`2,313,510`** overlapping pixels yields **`mean_bias = -0.17 m`**, **`RMSE = 11.79 m`**, **`P95 |diff| = 24.32 m`** (`6,560` edge/gap NaN pixels filled cleanly via nearest-neighbor EDT before derivative filtering).

### 2.1 Exact 7th-Arc Distance & Local Geometry

| Target | Lat, Lon | Nearest 7th-Arc Point | Signed Offset (NM / km) | Side of Arc | Depth (m) |
|---|---|---|---|---|---:|
| **`#1` Diamantina Cluster Centroid** | `-37.650, 88.529` | `-37.8863, 88.7573` | **`-17.852 NM` (`-33.06 km`)** | Inside (West) | `4,334.9` |
| `#7` Diamantina Ridge Centroid | `-37.375, 89.119` | `-37.5538, 89.2971` | `-13.684 NM` (`-25.34 km`) | Inside (West) | `3,645.5` |
| `#10` Diamantina Fracture Centroid | `-37.124, 88.898` | `-37.5432, 89.3139` | `-32.058 NM` (`-59.37 km`) | Inside (West) | `3,819.7` |
| `37.18°S, 0 NM` (Hyp B North Edge) | `-37.180, 89.8805` | `-37.1800, 89.8805` | `0.000 NM` | On Arc | `3,844.3` |
| `37.36°S, 0 NM` (Zero-Loiter Core) | `-37.360, 89.6025` | `-37.3600, 89.6025` | `0.000 NM` | On Arc | `3,915.5` |
| `37.65°S, 0 NM` | `-37.650, 89.1430` | `-37.6500, 89.1430` | `0.000 NM` | On Arc | `3,699.8` |
| `37.75°S, 0 NM` (Hyp B South Edge) | `-37.750, 88.9810` | `-37.7500, 88.9810` | `0.000 NM` | On Arc | `3,481.1` |

### 2.2 Terrain Severity & Koopman POD (`97 m` GMRT)

| Sub-Region | Area (`km²`) | Depth Min / Med / Max (m) | Slope Mean / P95 / Max (°) | `>15°` / `>25°` / `>35°` (`km²`) | Deep Tow POD (Mean / `<0.50` / `<0.20`) | HUGIN AUV POD (Mean / `<0.50`) | Eff. Uncleared DT / AUV (`km²`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`#1` Connected Diamantina Scarp** | **388.08** | `3,139 / 3,815 / 4,372` | **`21.93 / 41.31 / 61.20`** | **`286.8 / 109.6 / 45.1`** | **`0.186` / `100.0%` / `57.0%`** | **`0.438` / `52.9%`** | **`315.9` / `218.0`** |
| `#1` Local `20 × 20 km` Box | 402.30 | `3,119 / 3,781 / 4,369` | `8.58 / 26.99 / 59.14` | `74.7 / 23.1 / 11.4` | `0.643` / `27.7%` / `13.2%` | `0.770` / `12.0%` | `143.5` / `92.6` |
| **Hyp B `37.18°S–37.75°S` (`±25 NM`)** | **9,433.22** | `2,844 / 3,785 / 4,286` | `4.73 / 15.30 / 61.52` | **`494.6 / 85.3 / 9.0`** | **`0.779` / `9.3%` / `3.3%`** | **`0.860` / `2.9%`** | **`2,087.7` / `1,316.9`** |
| — Inner `±10 NM` | 3,782.42 | `3,087 / 3,796 / 4,273` | `4.37 / 13.74 / 49.76` | `155.6 / 24.1 / 0.9` | `0.793` / `7.4%` / `2.6%` | `0.869` / `2.3%` | `783.0` / `496.5` |
| — **West Flank (`-25` to `-10 NM`)** | **2,798.05** | `2,844 / 3,710 / 4,286` | **`5.83 / 18.66 / 61.52`** | **`245.1 / 47.0 / 7.2`** | **`0.734` / `15.3%` / `5.6%`** | **`0.835` / `4.9%`** | **`743.2` / `462.4`** |
| — East Flank (`+10` to `+25 NM`) | 2,852.75 | `3,604 / 3,795 / 4,150` | `4.13 / 12.28 / 42.43` | `93.8 / 14.1 / 0.8` | `0.803` / `6.0%` / `2.1%` | `0.875` / `1.8%` | `561.5` / `358.0` |
| Hyp B Extended (`±40 NM`) | 14,019.33 | `2,844 / 3,771 / 4,380` | `4.98 / 16.35 / 61.52` | `850.5 / 160.4 / 24.2` | `0.770` / `10.5%` / `3.9%` | `0.855` / `3.5%` | `3,229.5` / `2,035.6` |

### 2.3 ATSB Phase 1/2 Vessel & HUGIN AUV Infill Provenance

| Sub-Region | Phase 1 Bathy 150 m (*Fugro Equator* / *Zhu Kezhen*) | Phase 2 Deep Tow SSS (*Fugro Discovery* / *Equator* / *Supporter*) | Phase 2 *GO Phoenix* SAS (2014–15) | Phase 2 *Dong Hai Jiu 101* SAS (2016 WFS box*) | Phase 2 4-Layer 5 m Mosaic (incl. *Havila Harmony* / *Equator* AUV) | AUV-Only Infill Beyond Deep Tow | OI 2018 / OI 2024 / Armada 2025–26 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`#1` Connected Diamantina Scarp** | `99.99%` | `97.80%` | **`0.00%`** | `4.14%`* (`0.0%` in 20 km core) | **`93.32%`** (`6.68%` unimaged!) | **`0.10%`** (`0.39 km²`) | **`0.00%`** |
| **Hyp B `37.18°S–37.75°S` (`±25 NM`)** | `100.00%` | `99.40%` | **`0.00%`** | `59.78%`* | **`97.98%`** | **`0.60%`** (`56.6 km²`) | **`0.00%`** |
| — West Flank (`-25` to `-10 NM`) | `100.00%` | `99.97%` | `0.00%` | `30.78%`* | `96.11%` | `0.03%` | `0.00%` |
| — East Flank (`+10` to `+25 NM`) | `100.00%` | `98.04%` | `0.00%` | `64.10%`* | `97.16%` | `1.95%` | `0.00%` |

*\*Note: `mh370_sas_swath_pod_map` proved the public DHJ 101 WFS bounding box overstates real DHJ 5 m SAS pixels by `14.81×` (`46,887 km²` vs `3,165 km²`), and DHJ's real COG western bound (`88.680°E`) lies east of `-37.650, 88.529`. Thus **neither GO Phoenix nor DHJ 101 ever imaged `-37.650, 88.529`**, and **HUGIN AUV infill did NOT clear the steep Diamantina walls**: `6.68%` (`25.9 km²`) of the `#1` scarp remains completely unimaged even in the 4-layer 5 m mosaic, `auv_only_infill_beyond_deeptow` is only `0.10%`, and `109.6 km²` exceeds the HUGIN 6000 `25°` pitch/altitude-tracking limit (`POD_AUV = 0.438`).*

---

## 3. Pillar 2 — Barnacle SST & SODA Northward-Drift Colonization-Lag Stress Test (`0–45d`)

Using Worker 6's real **NOAA OISST v2.1** daily/monthly fields and `mh370_drift_bayesian`'s real **SODA 3.3.1 synoptic currents + ASCAT 2014 winds** (`N = 1,000` `high_flaperon` particles per site, seed `20140308`), we track exact SST trajectories and log-likelihood penalties relative to **Fork A (`34.50°S, 0 NM`)** under the `[18, 22]°C` *Lepas* interval likelihood (`σ_cal = 1.0°C`) and conservative `T ≥ 18°C` ecological floor:

| Lag (d) | Date (2014) | Ref `34.50°S` Adv SST (°C) | `37.36°S` Adv SST (°C) | `37.36°S` `Δ ln L` (SST / LR) | `37.36°S` Joint SODA+SST LR | `37.65°S` Adv SST (°C) | `37.65°S` `Δ ln L` (SST / LR) | **`Diam #1`** Adv SST (°C) | **`Diam #1`** `Δ ln L` (SST / LR) | `Diam #1` Drift (`°N`) / `f≥18°C` |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`0`** | Mar 08 | `19.42` | **`16.48`** | **`-2.664` (`0.070`, 14.3×)** | **`0.021` (47.8×)** | **`16.09`** | **`-3.489` (`0.030`, 32.8×)** | **`15.50`** | **`-5.001` (`0.007`, 148.6×)** | `+0.00°` / `0%` |
| **`7`** | Mar 15 | `20.05` | `17.17` | `-1.311` (`0.270`, 3.7×) | `0.081` (12.4×) | `16.80` | `-1.768` (`0.171`, 5.9×) | `16.72` | `-1.735` (`0.176`, 5.7×) | `+0.18°` / `3%` |
| **`14`** | Mar 22 | `20.11` | `17.81` | `-0.675` (`0.509`, 2.0×) | `0.152` (6.6×) | `17.53` | `-0.888` (`0.411`, 2.4×) | `17.64` | `-0.803` (`0.448`, 2.2×) | `+0.34°` / `35%` |
| **`21`** | Mar 29 | `20.71` | `18.32` | `-0.315` (`0.730`, 1.4×) | `0.218` (4.6×) | `17.91` | `-0.521` (`0.594`, 1.7×) | `17.41` | `-0.799` (`0.450`, 2.2×) | `+0.50°` / `38%` |
| **`30`** | Apr 07 | `20.01` | `18.06` | `-0.474` (`0.623`, 1.6×) | `0.186` (5.4×) | `17.70` | `-0.678` (`0.508`, 2.0×) | `17.79` | `-0.626` (`0.535`, 1.9×) | `+0.94°` / `47%` |
| **`45`** | Apr 22 | `20.15` | `18.79` | `-0.256` (`0.774`, 1.3×) | `0.231` (4.3×) | `18.60` | `-0.310` (`0.733`, 1.4×) | `18.79` | `-0.252` (`0.777`, 1.3×) | `+2.16°` / `74%` |
| `60` | May 07 | `18.99` | `18.54` | `-0.194` (`0.824`, 1.2×) | `0.246` (4.1×) | `18.48` | `-0.227` (`0.797`, 1.3×) | `19.00` | `-0.116` (`0.890`, 1.1×) | `+2.91°` / `84%` |

**Key Takeaway:** Static 7th-Arc SSTs at `37.36°S–37.65°S` cool from `15.9°C–17.0°C` (Mar 8) down to `15.2°C–15.5°C` (May), which would appear to kill Hypothesis B. Under real **SODA 3.3.1 northward advection**, however, debris escapes the subantarctic cold tongue within `14–45 days` (`+0.34°` to `+2.16°` north into `17.6°C–18.8°C` waters). Thus **barnacle SST alone falsifies `0–7d` colonization at `37.36°S–37.65°S` (`14×–149×`), does NOT falsify `14–45d` colonization (`1.3×–2.4×`), yet joint SODA drift (`Δ ln L_drift = -1.208`) + SST still favors Fork A (`34.5°S`) by `4.3×–6.6×` across all realistic lags.**

---

## 4. Pillar 3 — 3D Acoustic Propagation Check (`HA01` Cape Leeuwin & `HA08s` Diego Garcia)

Using Worker 2's bug-fixed `5 Hz` / `10 Hz` wide-angle PE solver (`CompositeOceanEnv` with `97 m` GMRT + regional SIO GMRT + WOA18 March, unclipped `clamp = 200 m` SOFAR source & `10 m` surface impact, verified against `32.2°S, 0 NM` positive control):

| Target ID | Lat, Lon | `h0` (m) | `HA01` `min_h` (`r`) | `HA01` `5 Hz` SOFAR / `10 m` (dB) | `HA08s` `min_h` (`r`) | `HA08s` `5 Hz` SOFAR / `10 m` (dB) | `10 Hz` SOFAR (`HA01` / `HA08s`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `37.18S_0NM` | `-37.180, 89.881` | `3,844` | `1,646 m` (`2,191 km`) | **`+0.22 / +4.99`** | `1,522 m` (`678 km`) | `+8.67 / +16.68` | — |
| `37.36S_0NM` | `-37.360, 89.603` | `3,916` | `1,646 m` (`2,216 km`) | **`+0.01 / +4.80`** | `1,620 m` (`3,729 km`) | **`+2.37 / +13.86`** | `+0.09 / +0.44` |
| `37.65S_0NM` | `-37.650, 89.143` | `3,704` | `1,646 m` (`2,256 km`) | **`+0.14 / +7.29`** | `1,620 m` (`3,735 km`) | **`+1.48 / +6.71`** | `+0.25 / +0.37` |
| `37.75S_0NM` | `-37.750, 88.981` | `3,482` | `1,646 m` (`2,271 km`) | **`+0.46 / +6.00`** | `1,620 m` (`3,737 km`) | **`+1.25 / +4.43`** | — |
| **`diamantina_rank1_centroid`** | **`-37.650, 88.529`** | **`4,335`** | **`1,646 m` (`2,310 km`)** | **`+0.30 / +8.38`** | **`1,620 m` (`3,708 km`)** | **`+0.14 / +4.49`** | **`+0.19 / +0.10`** |
| `diamantina_rank1_scarp_west` | `-37.620, 88.450` | `3,666` | `1,646 m` (`2,317 km`) | **`+0.27 / +5.63`** | `1,620 m` (`3,702 km`) | **`-0.18 / +5.32`** | — |
| *Positive Control: `32.2S_0NM`* | `-32.200, 95.939` | `2,605` | `1,646 m` (`1,712 km`) | `-0.22 / +6.66` | **`1,004 m` (`74 km`)** | **`+23.72 / +27.77`** | — |

**Key Takeaway:** Hypothesis B sits in deep abyssal water (`3,482–4,335 m`) south and west of Broken Ridge. Its acoustic sightlines to **both `HA01` and `HA08s` are completely unblocked** (`min_h > 1,620 m` across the entire open ocean; `ΔTL_SOFAR = -0.18 to +2.37 dB` at `37.36°S–37.75°S` and `Diamantina #1`). Even the faint `+13.86 dB` surface-mode grazing at `37.36°S → HA08s` drops to `+8.53 dB` under a `+2°` azimuthal bypass.

---

## 5. Reproducibility

- `src/terrain_and_provenance.py` → `results/pillar1_terrain_provenance.json`
- `src/barnacle_sst_lag_test.py` → `results/pillar2_barnacle_sst_lag.json`
- `src/acoustic_check.py` → `results/pillar3_acoustic_check.json`
- `src/assemble_results.py` → `results.json`
- `tests/test_diamantina_deepdive.py` → `pytest -q`
