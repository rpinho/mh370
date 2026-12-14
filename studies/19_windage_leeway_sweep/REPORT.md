# MH370 Wave 3 Worker 5: 2D CSIRO Windage × Leeway Sensitivity Sweep (Flaperon vs. Flat Panels)

**Status:** COMPLETE (`6/6` pytest passing, `100%` real public oceanographic & meteorological data)  
**Directory:** ``  
**Code:** [windage_leeway_sweep.py](windage_leeway_sweep.py) | **Data Output:** [results.json](results.json) | **Tests:** [test_windage_leeway_sweep.py](tests/test_windage_leeway_sweep.py)

---

## 1. Executive Verdict

**Fork A (`34.5°S–35.6°S`) beats Zero-Loiter (`37.36°S`) in `100/100 (100.0%)` of the physically measured CSIRO Griffin et al. (2017) windage × leeway parameter space on the full joint likelihood — ZERO physically valid CSIRO parameter points allow `37.36°S` to beat Fork A.**

- **Full Joint Likelihood (`WIO multi-item arrival + WA zero-find effort-weighted + NOAA OISST v2.1 barnacle SST`):**
  - **Primary (`stokes = 1.2%`, `N = 10` WIO items, `lag = 14 d`):** Fork A wins **`100/100 (100.0%)`** by equal-width `1.5°` band (`[-35.5°, -34.5°]` vs `[-38.0°, -37.0°]`) AND **`100/100 (100.0%)`** by exact point (`-35.0°S` vs `-37.36°S`).
    - Band Bayes factor `log10 BF(Fork A / 37.36°S)`: **`+0.256` to `+1.931`** (median **`+1.098` = `12.5×`**, minimum **`1.80×`**, maximum **`85.3×`**).
  - **Strict `N = 7` subset** (Réunion, Mozambique Dec 2015 & Feb 2016, South Africa Mar 2016, Rodrigues Mar 2016, Mauritius May 2016, Pemba Jun 2016): Fork A wins **`100/100 (100.0%)`** band & point (`log10 BF_band = +0.112` to `+1.865`, median **`+0.803` = `6.4×`**).
  - **30-day barnacle colonization lag (`lag = 30 d`, `N = 10`):** Fork A wins **`100/100 (100.0%)`** band & point (`log10 BF_band = +0.256` to `+1.931`, median **`+1.103` = `12.7×`**).
  - **No-Extra-Stokes Ablation (`stokes = 0.0%`, total wind+Stokes = CSIRO `windage_pct`):** Fork A wins **`100/100 (100.0%)`** band & point for BOTH `N = 10` (`log10 BF_band = +0.924` to `+4.572`, median **`+2.294` = `197×`**) and `N = 7` (`+0.773` to `+5.040`, median **`+1.955` = `90×`**).
  - **Across all 5 configurations (`500/500` total grid evaluations): `0/500` points let `37.36°S` beat Fork A.**

---

## 2. Physics, Real Datasets & Parameter Envelope

- **Currents & Diffusivity:** SODA 3.3.1 synoptic surface currents (`2014-03` to `2015-12`) with NOAA GDP monthly climatology fallback (`2016+`) and spatially varying NOAA GDP eddy diffusivity (`tau_L = 3 d`, `K_H in [500, 15000] m²/s`).
- **Winds (Critical Data Fix — `LEADS #92`):** Uses Claude's **gap-filled ASCAT + NCEP R1** wind dataset (`<LOCAL_DATA_DIR>`), replacing the corrupt `mh370_drift_bayesian/data/ascat_wind_2014_2016.nc` (which had `0` valid cells in May 2014 and corrupted April 2014 winds).
- **Lagrangian Integrator:** Heun/RK2 spherical advection + Euler-Maruyama eddy diffusion (`N_p = 2,000` particles per 7th-Arc latitude across all `31` latitudes `-25.0°` to `-40.0°` in `0.5°` steps; `62,000` particles per parameter point; `1,100` days; `60` total ensembles = `3.72M` particle trajectories).
- **2D × 1D CSIRO Parameter Grid (`100` combinations):**
  - **Flaperon (`D01`, Réunion Jul 2015):** `windage_pct ∈ {0.8%, 1.2%, 1.6%, 2.0%, 2.5%}` × `leeway_deg ∈ {-25°, -20°, -15°, -10°, 0°}` (negative = **left of wind** in Southern Hemisphere, implemented as positive CCW rotation `theta_ccw = -leeway_deg` in `(u=East, v=North)`, regression-tested in pytest).
  - **Flat honeycomb panels (`D02..D10`):** `windage_pct ∈ {0.0%, 0.3%, 0.6%, 1.0%}` × `leeway_deg = 0°`.
- **Joint Likelihood Components:**
  1. **WIO Multi-Item Arrival-Time + Location (`ll_wio`):** `conditional_wio` Poisson likelihood with hierarchical beaching-discovery delay (`sigma_log_beta = 0.6`) and outlier contamination floor (`pi_bg = 0.08`), matching `mh370_drift_bayesian`.
  2. **Zero-Find Western Australia Beach Constraint (`ll_wa`):** Real `CoastMask` (`0.25°` GDP grid + 2-cell coastal buffer) with WA subregion effort weighting (`Perth/SW = 2.50`, `Gascoyne/Mid-West = 0.80`, `South Coast/Esperance = 0.70`, `Kimberley/Pilbara = 0.25`) marginalized over `LogNormal(log(R_eff), 0.97)` and Jeffreys `Dirichlet(0.5, 0.5, 0.5)`, evaluated separately for flaperon (`k_wa=0, k_wio=1`) and flat panels (`k_wa=0, k_wio=N-1`).
  3. **NOAA OISST v2.1 Barnacle SST (`ll_sst`):** Daily `0.25°` OISST v2.1 interpolated directly along each `(windage_f, leeway_f)` flaperon ensemble at `day 14` (and `day 30`), evaluated with the conservative `[18°C, 22°C]` *Lepas* interval likelihood (`sigma_cal = 1.5°C` combined in quadrature with ensemble dispersion).

---

## 3. Master Win-Rate Table Across All 5 Configurations

| Configuration | Component | Fork A Wins (Band) | Fork A Wins (Point) | `log10 BF_band` `[min, med, max]` | `BF_band` Median | Median MAP |
|---|---|---:|---:|---|---:|---:|
| **Primary (`stokes=1.2%`, `N=10`, `lag=14d`)** | `wio_only` | `46/100 (46.0%)` | `38/100 (38.0%)` | `[-0.989, -0.111, +0.639]` | `0.77×` | `-38.5°S` |
| | `wio_plus_wa` | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | `[+0.058, +0.848, +1.660]` | `7.05×` | `-34.0°S` |
| | `wio_plus_sst` | `53/100 (53.0%)` | `56/100 (56.0%)` | `[-0.769, +0.115, +0.912]` | `1.30×` | `-38.0°S` |
| | **`full_joint`** | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | **`[+0.256, +1.098, +1.931]`** | **`12.53×`** | **`-34.0°S`** |
| **Primary (`stokes=1.2%`, `N=7`, `lag=14d`)** | `wio_only` | `36/100 (36.0%)` | `32/100 (32.0%)` | `[-0.959, -0.242, +0.729]` | `0.57×` | `-38.5°S` |
| | `wio_plus_wa` | `98/100 (98.0%)` | `98/100 (98.0%)` | `[-0.087, +0.596, +1.596]` | `3.94×` | `-32.0°S` |
| | `wio_plus_sst` | `49/100 (49.0%)` | `46/100 (46.0%)` | `[-0.740, -0.028, +1.000]` | `0.94×` | `-37.5°S` |
| | **`full_joint`** | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | **`[+0.112, +0.803, +1.865]`** | **`6.35×`** | **`-32.0°S`** |
| **Primary (`stokes=1.2%`, `N=10`, `lag=30d`)** | **`full_joint`** | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | **`[+0.256, +1.103, +1.931]`** | **`12.68×`** | **`-34.0°S`** |
| **No-Extra-Stokes (`stokes=0.0%`, `N=10`)** | `wio_only` | `99/100 (99.0%)` | `82/100 (82.0%)` | `[-0.038, +0.934, +1.788]` | `8.59×` | `-29.0°S` |
| | **`full_joint`** | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | **`[+0.924, +2.294, +4.572]`** | **`196.8×`** | **`-25.5°S`** |
| **No-Extra-Stokes (`stokes=0.0%`, `N=7`)** | **`full_joint`** | **`100/100 (100.0%)`** | **`100/100 (100.0%)`** | **`[+0.773, +1.955, +5.040]`** | **`90.2×`** | **`-25.5°S`** |

---

## 4. 2D Flaperon Windage × Leeway Matrix (Primary `N=10`, Nominal Flat Panel `0.3%`)

### Full Joint `log10 BF_band(Fork A / 37.36°S)` (positive = Fork A wins; `25/25` positive)

| Flaperon Windage \ Leeway (SH left) | `-25°` | `-20°` | `-15°` | `-10°` | `0°` |
|---|---:|---:|---:|---:|---:|
| **`0.8%`** | `+1.391` | `+1.498` | `+1.378` | `+1.602` | `+1.323` |
| **`1.2%`** | `+1.255` | `+1.434` | `+1.431` | `+1.318` | `+1.454` |
| **`1.6%`** | `+1.122` | `+1.290` | `+1.212` | `+1.185` | `+1.227` |
| **`2.0%`** | `+1.033` | `+1.120` | `+1.127` | `+1.165` | `+1.355` |
| **`2.5%`** | `+0.883` | `+1.065` | `+1.042` | `+1.205` | `+1.245` |

### Breakdown by Flat-Panel Windage (`Primary N=10`, across all 25 flaperon points)

| Flat-Panel Windage | `wio_only` Wins | `wio_only` `log10 BF` | `wio_plus_wa` Wins | `wio_plus_wa` `log10 BF` | `full_joint` Wins | `full_joint` `log10 BF` |
|---|---:|---|---:|---|---:|---|
| **`0.0%`** | `25/25` | `[+0.013, +0.277, +0.639]` | **`25/25`** | `[+0.949, +1.310, +1.660]` | **`25/25`** | `[+1.209, +1.571, +1.931]` |
| **`0.3%`** | `21/25` | `[-0.100, +0.118, +0.512]` | **`25/25`** | `[+0.694, +1.020, +1.399]` | **`25/25`** | `[+0.883, +1.245, +1.602]` |
| **`0.6%`** | `0/25` | `[-0.845, -0.530, -0.122]` | **`25/25`** | `[+0.265, +0.588, +0.943]` | **`25/25`** | `[+0.511, +0.848, +1.169]` |
| **`1.0%`** | `0/25` | `[-0.989, -0.746, -0.364]` | **`25/25`** | `[+0.058, +0.437, +0.781]` | **`25/25`** | `[+0.256, +0.653, +0.989]` |

**Physical Mechanism:** On WIO arrival times *alone*, raising flat-panel windage to `0.6%–1.0%` accelerates debris out of `37.36°S` enough for `wio_only` to favor `37.36°S`. **However**, those exact same Southern Ocean westerlies blow **`14.6%–33.4%`** of `37.5°S` particles onto Western Australia (vs **`3.7%–15.1%`** from `35.0°S`), creating a self-cancelling physical trap: any windage high enough to help `37.36°S` on WIO timing simultaneously triggers massive WA beachings that are ruled out by `0` confirmed WA finds. Adding NOAA OISST v2.1 barnacle SST (`19.53–19.68°C` at `35.0°S` vs `17.59–17.72°C` at `37.5°S` at day 14) reinforces Fork A across the entire parameter cube. Even at the absolute worst-case corner for Fork A (`flaperon = 2.5% / -25°`, `flat = 1.0%`), Fork A still wins (`log10 BF_band = +0.256`, `BF = 1.80×`; `log10 BF_point = +0.292`, `BF = 1.96×`).

---

## 5. Diagnostic Impact of the Corrupt April/May 2014 ASCAT Wind Bug (`LEADS #92`)

At the nominal CSIRO point (`flaperon = 1.6% / -20°`, `flat = 0.3% / 0°`, `stokes = 1.2%`, `N = 10`, identical seeds):

| Wind Dataset | Flaperon WA Hits (`35.0°S` vs `37.5°S`) | Flaperon WIO Hits (`35.0°S` vs `37.5°S`) | Full Joint MAP | `P(Fork A)` vs `P(37.36°S)` | Full Joint `log10 BF_band` (`BF`) |
|---|---|---|---|---|---:|
| **Old Corrupt ASCAT** (May 2014 = all NaN) | `101` vs `134` (`5.1%` vs `6.7%`) | `1318` vs `1211` | `-30.5°S` | `21.5%` vs `2.46%` | `+0.942` (`8.8×`) |
| **Gap-Filled ASCAT + NCEP R1** | **`172` vs `484` (`8.6%` vs `24.2%`)** | **`1334` vs `971`** | **`-35.0°S`** | **`42.3%` vs `0.86%`** | **`+1.690` (`49.0×`)** |

Zeroing out the May 2014 Southern Ocean westerlies in the old ASCAT file artificially suppressed `37.5°S` Western Australia beachings by **3.6×** (`484 → 134` out of `2,000` particles). Restoring the real April/May 2014 winds snaps the full-joint MAP directly to **`-35.0°S`** and boosts the nominal Fork A vs `37.36°S` Bayes factor from **`8.8×` → `49.0×`** (`+0.748` decades; exact point `-35.0°S` vs `-37.36°S` reaches **`70.6×`**)!

---

## 6. Reproducibility

```bash
<LOCAL_DATA_DIR> \
  windage_leeway_sweep.py

<LOCAL_DATA_DIR> -q \
  tests/
```
