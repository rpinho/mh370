# REPORT.md — Forensic Deep-Dive on the MH370 7th Arc `31.8°S–32.2°S` 3D SOFAR Corridor

**Worker:** MH370 Swarm Worker 2 (`02_sofar_318s_deepdive`)  
**Timestamp (UTC):** 2026-12-14  
**Data Sources:** GMRT v4.5.1 high-resolution multibeam bathymetry (`103.8 × 103.6 m` native spacing over `31.4°S–32.6°S, 94.8°E–97.5°E`; `~3.6 km` regional SIO), AusSeabed 150 m multibeam (`bathy_S32_33.tif` cross-check), NOAA WOA18 March sound-speed climatology, and official ATSB 2014–2017 / Ocean Infinity 2018 / OI 2024 / Armada 2025–2026 KML search footprints.  
**Verification:** `6 passed in 0.37s` (`python -m pytest -q`), reproducible via `src/run_deepdive.py` → `results/results.json`.

---

## 1. Executive Verdict

**The claimed `31.8°S–32.2°S` dual-station (`HA01` + `HA08s`) `>= 20 dB` 3D acoustic blackout (`34–41 dB` HA01 / `28–49 dB` HA08s in `mh370_sofar_3d_bathymetry_shadow`) is FALSIFIED as a genuine dual-station blackout under real multibeam bathymetry and realistic source physics.**

- **`0 / 9`** tested corridor points (`31.8°S–32.2°S`, `0 NM` and peak off-arc cells) achieve `>= 20 dB` dual-station shadow when evaluated on **GMRT `104 m` multibeam bathymetry** with either an **unclipped in-water SOFAR source** (`>= 200 m` above seafloor) or a **realistic `10 m` ocean-surface B777 impact**.
- **Three independent artifacts inflated the original study's `34–49 dB` numbers:**
  1. **ETOPO1 depth error (`-175 m` too shallow at `31.9°S, 0 NM`):** ETOPO1 1' reported `h0 = 1,119.7 m` at `31.9°S, 0 NM` (`-31.900°, 96.228°E`), whereas real multibeam GMRT (`104 m`, cross-checked against AusSeabed 150 m with `RMSE = 12.72 m` over `195,563` pixels) measures **`1,295.0 m`**. Switching to GMRT alone collapses `31.9°S, 0 NM` from **`36.0 / 27.8 dB`** to **`11.9 / 12.9 dB`** (`-24.1 dB` HA01, `-14.9 dB` HA08s).
  2. **Near-field seafloor-clipping artifact (`model_b_pe.py:188`):** Clamping a `5 Hz` (`λ ≈ 300 m`) Greene starter `20 m` (`0.067 λ`) above the seafloor on shallow Broken Ridge crest cells (`h0 = 1,031–1,119 m`) injects half the initial wavefield directly into viscoelastic basalt (`c_b = 2,800 m/s`) at `r = 0`. At **`31.9°S, +10 NM`** (`h0 = 1,031 m`), lifting the source off the rocks drops HA01 from **`24.0 dB`** (`clamp=20 m`) → **`11.9 dB`** (`clamp=200 m`) → **`3.4 dB`** (`10 m` surface impact), and HA08s from **`24.8 dB`** → **`11.1 dB`** → **`2.2 dB`** (wide open to both stations!).
  3. **Off-arc `tl_flat_override` reference mismatch (`run_unblind_7th_arc.py:103–109`):** Off-arc cells reused `tl_flat` from `0 NM` (`z_s = z_SOFAR`) even when `z_s_eff` was clamped far shallower than `z_SOFAR` on the crest (`-32.1°S/-32.2°S, -30 to -40 NM`), mixing shallow-source coupling loss into the reported bathymetric shadow.
- **What DOES survive stress-testing:**
  - **Asymmetric single-station `HA08s` shadowing at `32.1°S–32.2°S` (`0 NM`):** At **`32.2°S, 0 NM`** (`-32.200°, 95.939°E`, `h0 = 2,584 m`), `HA01` is open (`-0.1 dB` in-channel / `12.3 dB` surface), while **`HA08s` suffers a genuine downrange Broken Ridge shadow (`25.1 dB` in-channel, `26.5 dB` surface, `14.4–30.9 dB` across `z_SOFAR = 800–1,400 m`, `25.7–30.9 dB` with 3D diffraction, and `15.8–18.6 dB` even under `±3°` pure horizontal refraction)**.
  - **Moderate partial dual shadow at `32.0°S, 0 NM`** (`-32.000°, 96.132°E`, `h0 = 2,319 m`): real downrange ridges (`min_h = 934 m` at `16 km` toward HA01; `1,209 m` at `28 km` toward HA08s) produce **`13.8 dB` (in-channel) / `19.1 dB` (surface)** at HA01 and **`16.1 dB` / `11.1 dB`** at HA08s — a partial shadow, not a `>= 20 dB` dual blackout.

---

## 2. Exact Coordinates, Bathymetric Terrain & Sonar Searchability (`31.5°S–32.5°S × ±40 NM`)

GMRT v4.5.1 (`103.8 × 103.6 m`) agrees with AusSeabed 150 m (`bathy_S32_33.tif`, `195,563` overlapping pixels in `32.0°S–32.5°S`) to `mean_bias = +3.34 m`, `RMSE = 12.72 m`, `P95 |diff| = 26.79 m`.

### 2.1 Terrain & Sonar POD Metrics

| Sub-Region | Depth Min / Med / Max (m) | Slope Mean / P95 / Max (°) | `> 10°` / `> 15°` / `> 20°` | TRI Mean / P95 (m) | `σ_z` Mean / P95 (m) | Mean Koopman POD | `POD < 0.50` |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Full `31.5°S–32.5°S` (`±40 NM`)** | `716.8 / 2,011.6 / 5,179.9` | `4.01 / 15.65 / 48.19` | `10.4% / 5.7% / 2.4%` | `6.8 / 26.0` | `10.5 / 40.9` | `0.796` | `9.1%` |
| **Core `31.8°S–32.2°S` (`±40 NM`)** | `716.8 / 1,732.5 / 4,718.4` | `3.95 / 15.51 / 48.19` | `9.9% / 5.8% / 2.9%` | `6.8 / 27.3` | `10.4 / 38.1` | `0.801` | `9.2%` |
| — Inner `±20 NM` (OI 2018 100%) | `716.8 / 1,806.3 / 4,551.7` | `4.37 / 15.51 / 48.19` | `10.0% / 5.9% / 3.6%` | `7.6 / 26.1` | `11.6 / 43.2` | `0.791` | `8.8%` |
| — West Flank (`-40` to `-22 NM`) | `964.8 / 1,296.1 / 1,875.9` | `1.19 / 2.46 / 3.81` | `0.0% / 0.0% / 0.0%` | `1.9 / 4.1` | `3.1 / 6.0` | `0.892` | `0.0%` |
| — East Flank (`+22` to `+40 NM`) | `1,292.8 / 2,731.6 / 4,718.4` | `5.81 / 18.27 / 38.62` | `19.8% / 11.6% / 4.4%` | `10.2 / 32.6` | `15.1 / 50.2` | `0.729` | `19.3%` |

- **Broken Ridge South Escarpment:** Cuts diagonally across `31.94°S–32.10°S`, dropping **`~4,000 m`** from the flat northern plateau (`717–1,876 m`) into the Ob Trench / Diamantina floor (`4,500–5,180 m`).
- **Extreme Cliff Walls (Sonar Blind Spots Inside OI 2018):** Peak slopes hit **`48.19°`** at `(-32.0660°, 96.3726°E)` (`31.94°S, +12 NM`, `TRI = 102.9 m`, `σ_z = 136.0 m`, Koopman `POD = 0.000`) and **`38.88°`** directly on the 7th Arc at `(-31.9800°, 96.1515°E)` (`31.98°S, 0 NM`, `POD = 0.001`). Even though Ocean Infinity 2018 passed over this escarpment, **`8.8%–19.3%`** of the inner/eastern corridor suffers severe terrain-degraded sonar POD (`< 0.50`).

### 2.2 Official Search Coverage Status (`31.8°S–32.2°S`)

- **ATSB 2014–2017 Phase 1/2 (`32.719°S–40.082°S`):** **`0.0%` covered** (ended ~90 km south of `31.9°S`).
- **Ocean Infinity 2018 (*Seabed Constructor*, `24.732°S–35.646°S`):** Covered **`75.6%`** of `31.8°S–32.2°S × ±40 NM` — specifically **`100.0%` of `-22 NM` to `+38 NM`** (including `31.9°S, 0 NM`, `+10 NM`, `32.0°S, 0 NM`, and the steepest escarpment walls). Left **`90.0%` of the flat western plateau flank (`-40` to `-22 NM`)** and **`+39` to `+40 NM` on the eastern edge** unsearched.
- **Ocean Infinity 2024 Proposed Area (`33.183°S–36.082°S`) & Armada 2025–2026 Campaigns:** **`0.0%` searched** (only 16 northbound transit fixes of *Armada 78-06* passed through `31.4°S–32.6°S` en route to Singapore at the end of Phase 2).

---

## 3. Acoustic Falsification Stress-Test Results (`5 Hz` Wide-Angle PE, GMRT + WOA18 March)

### 3.1 Test 1 — Source-Depth & Near-Field Seafloor-Clipping Audit

| Target ID | Lat, Lon | GMRT `h0` (m) | HA01 `min_h` (`r`) | HA01 `c20` / `c200` / `10m` (dB) | HA08s `min_h` (`r`) | HA08s `c20` / `c200` / `10m` (dB) |
|---|---|---:|---:|---:|---:|---:|
| `31.8S_0NM` | `-31.800, 96.322` | `1,724` | `1,295` (`196 km`) | `8.1 / 8.1 / 18.1` | `1,553` (`166 km`) | `5.9 / 5.9 / 22.0` |
| **`31.9S_0NM`** | **`-31.900, 96.228`** | **`1,295`** | **`1,212` (`96 km`)** | **`11.9 / 10.8 / 8.7`** | **`1,284` (`2 km`)** | **`12.9 / 11.8 / 7.4`** |
| **`31.9S_p10NM`** | **`-32.006, 96.378`** | **`1,031`** | **`1,031` (`0 km`)** | **`24.0 / 11.9 / 3.4`** | **`1,024` (`2 km`)** | **`24.8 / 11.1 / 2.2`** |
| **`32.0S_0NM`** | **`-32.000, 96.132`** | **`2,319`** | **`934` (`16 km`)** | **`13.8 / 13.8 / 19.1`** | **`1,209` (`28 km`)** | **`16.1 / 16.1 / 11.1`** |
| `32.0S_m20NM` | `-31.787, 95.833` | `1,366` | `984` (`22 km`) | `13.7 / 13.7 / 11.1` | `1,247` (`30 km`) | `11.7 / 11.7 / 14.7` |
| `32.1S_0NM` | `-32.100, 96.036` | `2,383` | `1,206` (`118 km`) | `15.1 / 15.1 / 9.3` | `1,064` (`66 km`) | `19.0 / 19.0 / 20.9` |
| `32.1S_m30NM` | `-31.780, 95.588` | `1,119` | `1,075` (`70 km`) | `27.4 / 13.8 / 9.7` | `1,030` (`14 km`) | `27.3 / 15.7 / 7.2` |
| **`32.2S_0NM`** | **`-32.200, 95.939`** | **`2,584`** | **`1,646` (`1712 km`)** | **`-0.1 / -0.1 / 12.3`** | **`978` (`76 km`)** | **`25.1 / 25.1 / 26.5`** |
| `32.2S_m30NM` | `-31.879, 95.490` | `1,114` | `1,088` (`154 km`) | `20.7 / 8.9 / 6.2` | `998` (`46 km`) | `33.2 / 21.8 / 12.9` |

### 3.2 Test 2 — SOFAR Axis Depth Sensitivity (`800 m` to `1,400 m`, unclipped in-channel / `10 m` surface)

- **`31.9°S, 0 NM`:** HA01 ranges from **`+4.5 dB` (`800 m`)** to **`+13.3 dB` (`1,400 m`)** in-channel (`+3.3` to `+13.5 dB` surface); HA08s ranges from **`+3.5 dB` (`800 m`)** to **`+19.1 dB` (`1,400 m`)** in-channel (`-0.4` to `+6.0 dB` surface). Never reaches `20 dB` at either station!
- **`32.0°S, 0 NM`:** HA01 spans `12.1–19.3 dB` in-channel (`14.2–23.8 dB` surface); HA08s spans `8.4–27.6 dB` in-channel (`7.5–17.6 dB` surface). Only reaches `>= 20 dB` at HA08s if `z_SOFAR >= 1,250 m` (unrealistically deep for `32°S` March).
- **`32.2°S, 0 NM`:** HA01 remains open (`0.7–2.1 dB` in-channel) across all axis depths, while **HA08s stays strongly shadowed (`14.4–30.9 dB` in-channel; `16.5–33.6 dB` surface)**.

### 3.3 Test 3 — 3D Azimuthal Diffraction & Horizontal Refraction (`±1°` to `±3°`)

- With Lee/ITU-R knife-edge diffraction (`W_F = 1.7–5.2 km`), `±3°` bypasses do not reduce `31.9°S–32.2°S` below the great-circle value (except `32.0°S -> HA01` surface, dropping `21.9 → 15.6 dB`), because Broken Ridge is broader than `W_F`.
- Under the **pure horizontal-refraction upper bound** (`0 dB` knife-edge penalty across `±3°` initial azimuth):
  - `31.9°S, 0 NM` drops to **`8.5 dB` (in-channel) / `3.2 dB` (surface)** at HA01 and **`7.8 / 2.1 dB`** at HA08s.
  - `32.0°S, 0 NM` drops to **`9.6 / 6.5 dB`** at HA01 and **`11.6 / 12.0 dB`** at HA08s.
  - Only **`32.2°S, 0 NM -> HA08s`** remains substantially shadowed (**`15.8 dB` in-channel / `18.6 dB` surface**) even under free `±3°` azimuthal refraction.

### 3.4 Test 4 — HA01 Bottom-Reflected & Surface-Ducted Paths

- **Hard Reflective Basalt (`alpha_b = 0.05–0.1 dB/λ`, `c_b = 2,800 m/s`):** Changes `ΔTL` by **`<= 1.0 dB`** (`31.9°S`: `10.8 → 10.6 dB` in-channel, `8.7 → 8.3 dB` surface; `32.0°S`: `13.8 → 13.6 dB`, `19.1 → 18.1 dB`). Increasing `c_b` to `3,500 m/s` *increases* loss by `+3 to +7 dB` via stronger refractive mode stripping.
- **Surface Mixed-Layer Duct (`h_mix = 60–100 m`):** Theoretical waveguide cutoff is **`f_c = 81.1–174.4 Hz`**, so `5–15 Hz` energy cannot stay trapped (`5 Hz` `ΔTL` shifts by `< 1.0 dB`). Thus, neither hard-basalt bounce nor low-frequency surface ducting rescues a true deep ridge shadow — the falsification of the `31.8°S–32.2°S` dual blackout is driven purely by **real multibeam depth (`+175 m` deeper than ETOPO1)** and **removal of the `20 m` near-field seafloor-clipping artifact**.
