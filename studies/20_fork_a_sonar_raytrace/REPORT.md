# MH370 Wave 3 Worker 6 — 3D Geometric Side-Scan Sonar Ray-Tracing Over Real `50 m / 100 m` GMRT & `150 m` AusSeabed Micro-Relief (`MH370-H01..H04`)

**Workspace:** ``  
**Machine-Readable Outputs:** [results.json](results.json) | [blind_pockets.geojson](blind_pockets.geojson)  
**Reproducible Code & Verification:** [sonar_raytrace.py](src/sonar_raytrace.py) | [run_fork_a_raytrace.py](src/run_fork_a_raytrace.py) | [test_sonar_raytrace.py](tests/test_sonar_raytrace.py) (`7/7 pytest PASSED in 1.09s`)

---

## 1. Executive Summary

Wave 2 Worker 3 ranked the Top 4 Fork A (`34.0°S–36.0°S`) targets (`MH370-H01` through `MH370-H04`) using a scalar slope-based Koopman POD proxy. Here we replace that scalar proxy with **exact 3D geometric side-scan sonar (SSS) line-of-sight (LOS) ray-tracing** over real **GMRT v4.5.1 max-resolution multibeam bathymetry (`~50 m` native, `99.5%–99.9%` valid, plus `100 m` resampled)** cross-verified against the local **AusSeabed Phase 1 GeoTIFFs (`bathy_S34_35.tif`, `bathy_S35_36.tif`, `~150–200 m`)**, simulating ATSB Phase 2 Deep Tow **EdgeTech DT-1 / Klein SSS** geometry (`100 m` altitude above `400 m` cable-smoothed nadir seabed, `±1,000 m` swath, `±60 m` nadir blind zone, `1,400 m` line spacing, `~30%` overlap, averaged across 4 lateral track phases `0, 350, 700, 1050 m`).

### Core Physical Findings
1. **Substantial `100%-Blind` Geometric Acoustic Shadows Inside `MH370-H01` & `MH370-H02`:**
   - Under **strict pure-LOS occlusion** (conservative lower bound, allowing omnidirectional vertical beams), a single-pass `040°/220°T` survey leaves **`14.88%` (`8.28 km²`)** of `MH370-H01` (`6.29%` / `3.50 km²` pure terrain occlusion + `8.60%` / `4.78 km²` nadir blind) and **`11.74%` (`4.35 km²`)** of `MH370-H02` (`3.18%` terrain + `8.57%` nadir) **100% geometrically blind**.
   - Even after **dual-look opposite-heading passes (`040°/220°T`, `700 m` shifted 200% coverage)** that completely eliminate nadir gaps and one-sided shadows, **`2.09%` (`1.16 km²`)** of `MH370-H01` and **`1.04%` (`0.39 km²`)** of `MH370-H02` remain **100%-blind double-sided terrain traps**!
   - When enforcing the **realistic downward-looking EdgeTech DT-1 / Klein transducer horizon** (`z_target <= z_fish`, `0°` upper beam edge), upslope cliff walls climbing above the `100 m` towfish altitude expand the 100%-blind fraction of `MH370-H01` to **`33.59%` (`18.68 km²`)** in 1-pass and **`13.26%` (`7.38 km²`)** surviving dual-look, and `MH370-H02` to **`24.31%` (`9.00 km²`)** in 1-pass and **`6.31%` (`2.34 km²`)** surviving dual-look!
2. **Contiguous Blind Pockets Are 3×–16× Larger Than a Widebody Debris Core:**
   - The largest contiguous dual-look surviving pure-LOS pockets in **`MH370-H01`** (`0.0850 km²` at `-34.52470, 93.81942`; `0.0800 km²` at `-34.51328, 93.88479`) and **`MH370-H02`** (`0.0850 km²` at `-35.24139, 92.36907`) are each `~85,000 m²` (`~300 m × 280 m`), **3.8× larger** than the AF447 core debris field (`~150 m × 150 m = 22,500 m²`), while single-pass terrain-shadow pockets reach **`0.3675 km²`** (`H02`) and **`0.2650 km²`** (`H01`).
3. **Orthogonal Infill (`130°/310°T`) Eliminates `~90%` of Surviving Dual-Look Shadow:**
   - Adding orthogonal `130°/310°T` cross-lines cuts surviving dual-look pure-LOS shadow by **`89.5%`** in `MH370-H01` (`1.163 km² → 0.123 km²`), **`91.6%`** in `MH370-H02` (`0.385 km² → 0.033 km²`), **`97.9%`** in `MH370-H03`, and **`89.8%`** in `MH370-H04`. Any future AUV/ROV re-search of `H01` and `H02` **must** run orthogonal cross-lines over the pocket coordinates below.
4. **Severe Resolution Cliff (`150 m` AusSeabed → `100 m` GMRT → `50 m` GMRT):**
   - Although GMRT and AusSeabed elevations agree tightly (`r = 0.989–0.9997`, `RMSE = 5.8–35.2 m`), `150 m` AusSeabed smears out micro-scarps so dual-look pure-LOS shadow in `MH370-H01` collapses by **10×** (`2.09%` at `50 m` GMRT → `0.84%` at `100 m` GMRT → `0.2%` at `150 m` AusSeabed). Therefore, our `50 m` GMRT shadow areas are a **strict geometric lower bound** on true `5–20 m` seabed micro-relief occlusion.
5. **Operational Distinction Between `H01/H02` (Searched Steep Traps) and `H03/H04` (Unsearched Flat OI Gaps):**
   - `MH370-H03` (`246.84 km²`) and `MH370-H04` (`83.84 km²`) were **never searched by ATSB Phase 2** (`cov_atsb_phase2 = 0%`; `H04` is 100% unsearched by all campaigns). Their gentler terrain (`0.10%–0.23%` dual-look shadow) means an AUV or dual-look SSS can clear `>99.7%` of `H03/H04` cleanly, whereas `H01/H02` require targeted orthogonal / high-altitude AUV infill over steep `35°–69°` escarpment pockets.

---

## 2. Exact `100%-Blind` Geometric Shadow Summary (`GMRT 50 m`, UTM 46S)

| Target ID | Total Area (`km²`) | Max Slope (`50 m`) / Relief (`m`) | 1-Pass `040°T` Pure-LOS Blind (`km²` / `%`) | 1-Pass Breakdown: Terrain / Nadir (`%`) | 1-Pass `040°T` Downward Horizon (`km²` / `%`) | Dual-Look `040°T` Surviving Pure-LOS (`km²` / `%`) | Dual-Look `040°T` Downward Horizon (`km²` / `%`) | Quad-Look (`+130°T` Orth) Pure-LOS (`km²` / `%`) | Orth. Reduction (`%`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`MH370-H01`** | `55.62` | `69.2°` / `1,444` | **`8.28`** (`14.88%`) | `6.29%` / `8.60%` | **`18.68`** (`33.59%`) | **`1.163`** (`2.09%`) | **`7.375`** (`13.26%`) | `0.123` (`0.22%`) | `89.5%` |
| **`MH370-H02`** | `37.02` | `57.0°` / `1,076` | **`4.35`** (`11.74%`) | `3.18%` / `8.57%` | **`9.00`** (`24.31%`) | **`0.385`** (`1.04%`) | **`2.337`** (`6.31%`) | `0.033` (`0.09%`) | `91.6%` |
| **`MH370-H03`**\* | `246.84` | `43.2°` / `898` | `21.87` (`8.86%`) | `0.26%` / `8.60%` | `22.58` (`9.15%`) | `0.235` (`0.10%`) | `0.543` (`0.22%`) | `0.005` (`0.00%`) | `97.9%` |
| **`MH370-H04`**\* | `83.84` | `50.4°` / `768` | `7.75` (`9.25%`) | `0.65%` / `8.60%` | `8.39` (`10.01%`) | `0.196` (`0.23%`) | `0.562` (`0.67%`) | `0.020` (`0.02%`) | `89.8%` |
| **Total (H01–H04)** | **`423.32`** | — | **`42.25`** (`9.98%`) | — | **`58.65`** (`13.85%`) | **`1.979`** (`0.47%`) | **`10.817`** (`2.56%`) | **`0.181`** (`0.04%`) | **`90.9%`** |

*\*Note: `MH370-H03` and `MH370-H04` are unsearched OI 2018 Site-Box Gaps (`0%` ATSB Phase 2 coverage; `H04` has `0%` Armada 25/26 coverage). Values above show the simulated SSS shadow fraction if ATSB-style Deep Tow lines were flown across them.*

### Directional Look Asymmetry & Cable-Smoothing Sensitivity
- **Escarpment Look-Direction Asymmetry (`MH370-H01`):** A strictly SE-looking (`130°T`) pass suffers **`21.27%` (`11.83 km²`)** pure-LOS blindness vs **`12.12%` (`6.74 km²`)** for NW-looking (`310°T`) — nearly a `2:1` directional asymmetry caused by the SE-dipping Diamantina escarpment wall. In `MH370-H02`, SE-looking (`13.38%`) exceeds NW-looking (`10.78%`).
- **Cable-Response Smoothing (`300 m` vs `400 m` vs `500 m`):** Highly stable — in `MH370-H01`, dual-look pure-LOS shadow varies only from `2.11%` (`300 m`) → `2.14%` (`400 m`) → `2.23%` (`500 m`); in `MH370-H02`, `1.09%` (`300 m`) → `1.11%` (`400 m`) → `1.12%` (`500 m`).

---

## 3. Resolution Cross-Verification: GMRT `50 m` vs GMRT `100 m` vs AusSeabed `150 m`

| Target ID | GMRT vs AusSeabed Elevation (`Bias`, `RMSE`, `Pearson r`) | `GMRT 50 m` 1-Pass / Dual (`%`) | `GMRT 100 m` 1-Pass / Dual (`%`) | `AusSeabed 150 m` 1-Pass / Dual (`%`) |
|---|---|---:|---:|---:|
| `MH370-H01` | `-9.00 m`, `35.18 m`, `r = 0.9930` | `14.88%` / `2.09%` | `12.02%` / `0.84%` | `9.44%` / `0.21%` |
| `MH370-H02` | `+2.48 m`, `35.24 m`, `r = 0.9894` | `11.74%` / `1.04%` | `9.62%` / `0.38%` | `8.63%` / `0.02%` |
| `MH370-H03` | `-0.42 m`, `5.83 m`, `r = 0.9997` | `8.86%` / `0.10%` | `8.63%` / `0.02%` | `8.60%` / `0.00%` |
| `MH370-H04` | `-0.01 m`, `5.97 m`, `r = 0.9991` | `9.25%` / `0.23%` | `8.72%` / `0.04%` | `8.61%` / `0.00%` |

---

## 4. Exact Coordinates of Largest Contiguous `100%-Blind` Acoustic-Shadow Pockets (`GMRT 50 m`)

These are the exact seabed hiding spots inside `MH370-H01..H04` where a B777 debris field receives **zero direct acoustic energy** under ATSB Phase 2 Deep Tow `040°/220°T` passes (even after dual-look opposite-heading 200% coverage):

### A. Surviving Dual-Look `040°/220°T` Pockets (Hardest-to-Clear True Double-Sided Traps)

| Target | Pocket Rank | Centroid `(Lat, Lon)` | Area (`km²` / `m²`) | Depth Range (`m`) | Local Relief (`m`) | Survives Orth. `130°T`? |
|---|---:|---|---:|---|---:|---:|
| **`MH370-H01`** | **#1** | **`-34.52470, 93.81942`** | **`0.0850`** (`85,000 m²`) | `-3,780` to `-3,938` | `158` | `20.6%` (`0.0175 km²`) |
| **`MH370-H01`** | **#2** | **`-34.51328, 93.88479`** | **`0.0800`** (`80,000 m²`) | `-3,566` to `-3,779` | `213` | `9.4%` (`0.0075 km²`) |
| **`MH370-H01`** | **#3** | **`-34.53039, 93.81377`** | **`0.0600`** (`60,000 m²`) | `-3,919` to `-4,211` | `292` | `0.0%` (cleared by orth.) |
| **`MH370-H02`** | **#1** | **`-35.24139, 92.36907`** | **`0.0850`** (`85,000 m²`) | `-3,205` to `-3,509` | `304` | `2.9%` (`0.0025 km²`) |
| **`MH370-H02`** | **#2** | **`-35.28123, 92.38844`** | `0.0275` (`27,500 m²`) | `-3,324` to `-3,449` | `125` | `36.4%` (`0.0100 km²`) |
| **`MH370-H02`** | **#3** | **`-35.27721, 92.37217`** | `0.0225` (`22,500 m²`) | `-3,509` to `-3,644` | `136` | `0.0%` (cleared by orth.) |
| **`MH370-H03`** | **#1** | **`-35.10353, 92.17395`** | `0.0275` (`27,500 m²`) | `-4,145` to `-4,190` | `45` | `0.0%` (cleared by orth.) |
| **`MH370-H04`** | **#1** | **`-34.93500, 92.36804`** | `0.0275` (`27,500 m²`) | `-3,736` to `-3,897` | `161` | `0.0%` (cleared by orth.) |
| **`MH370-H04`** | **#2** | **`-34.93427, 92.38904`** | `0.0175` (`17,500 m²`) | `-3,859` to `-3,891` | `32` | `14.3%` (`0.0025 km²`) |

### B. Largest Single-Pass `040°/220°T` Pure Terrain-Shadow Pockets (If Only 1 ATSB Pass Covered That Flank)

| Target | Pocket Rank | Centroid `(Lat, Lon)` | Area (`km²` / `m²`) | Depth Range (`m`) | Local Relief (`m`) |
|---|---:|---|---:|---|---:|
| **`MH370-H01`** | **#1** | **`-34.51313, 93.88513`** | **`0.2650`** (`265,000 m²`) | `-3,495` to `-3,972` | `478` |
| **`MH370-H01`** | **#2** | **`-34.52616, 93.82249`** | **`0.2025`** (`202,500 m²`) | `-3,889` to `-4,201` | `312` |
| **`MH370-H02`** | **#1** | **`-35.24219, 92.36939`** | **`0.3675`** (`367,500 m²`) | `-3,202` to `-3,532` | `330` |
| **`MH370-H03`** | **#1** | **`-35.09450, 92.18971`** | `0.1300` (`130,000 m²`) | `-4,161` to `-4,261` | `100` |
| **`MH370-H04`** | **#1** | **`-34.93191, 92.37377`** | `0.0825` (`82,500 m²`) | `-3,733` to `-3,857` | `124` |

---

## 5. Verification & Reproducibility

`pytest -q tests/test_sonar_raytrace.py` — **7/7 PASSED (`1.09s`)**:
1. **Analytical 1D upward ridge shadow length:** $h = 100\text{ m}$, $H = 50\text{ m}$ at $r_0 = 200\text{ m}$ recovers exact $L_{\text{shadow}} = r_0 H / (h - H) = 200.0\text{ m}$ (`±1 m`).
2. **Analytical 1D downward step-cliff shadow length:** $h = 100\text{ m}$, drop $D = 50\text{ m}$ at $r_0 = 200\text{ m}$ recovers exact $L_{\text{shadow}} = r_0 D / h = 100.0\text{ m}$ (`±1 m`).
3. **Tall ridge total occlusion ($H = 120\text{ m} > h = 100\text{ m}$):** 100% occlusion behind crest to swath edge.
4. **Full 2D `trace_parallel_survey` synthetic step-cliff:** Recovers exact `100 m` shadow length (`±10 m` pixel quantization).
5. **Negative control (flat abyssal plain):** `0.00%` terrain shadow, exact `~8.57%` nadir blind in 1-pass, `0.00%` blind in dual-look.
6. **Downward transducer horizon check:** Upslope `30°` ramp rising above $z_{\text{fish}}$ is illuminated in pure-LOS and blocked under `enforce_horizon=True`.
7. **Output integrity & embargo:** Verifies `social_media_policy: true`, `quad <= dual <= single_pass`, `horizon >= pure_LOS`, `r > 0.98` GMRT-vs-AusSeabed correlation, and valid GeoJSON features.
