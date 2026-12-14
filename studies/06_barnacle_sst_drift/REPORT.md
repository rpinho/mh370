# REPORT.md — Joint MH370 Debris-Drift + *Lepas* Barnacle SST/Isotope Calibration (NOAA OISST v2.1)

---

## 1. Provenance & Verification

- **Real SST Data (zero synthetic SSTs):** NOAA/NCEI 1/4° Daily & Monthly Optimum Interpolation Sea Surface Temperature (**OISST v2.1**), downloaded directly from NOAA PSL THREDDS (`psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/`) for **2014-03-01 to 2015-07-31** across the Indian Ocean (`45°S–10°S`, `40°E–115°E`).
  - `data/oisst_v21_io_monthly_201403_201507.nc` (`2.88 MB`, shape `17 × 140 × 300`, verified in `data/oisst_provenance.json`)
  - `data/oisst_v21_io_daily_201403_201507.nc` (`87.05 MB`, shape `518 × 140 × 300`, exact crash day `2014-03-08` at index 7)
- **Published Barnacle Paleothermometry Reference:** Al-Qattan, N., Herbert, G. S., Spero, H. J., McCarthy, S., McGeady, R., Tao, R., & Power, A.-M. (2023), *"A Stable Isotope Sclerochronology-Based Forensic Method for Reconstructing Debris Drift Paths With Application to the MH370 Crash"*, *AGU Advances*, 4(4), `doi:10.1029/2023AV000915`.
  - *Methodological note:* Al-Qattan et al. (2023) established the laboratory $\delta^{18}\text{O}_{\text{calcite}}$–SST calibration for *Lepas anatifera* and reconstructed the final ~3–5 months of the Réunion flaperon drift (approaching tropical Réunion waters, `~24–27°C`), while recommending isotopic sampling of the **oldest/largest** barnacles (held by French authorities) to pin down earliest post-impact colonization SSTs (expected `~18–22°C` along the mid-latitude 7th Arc, bounded below by the `~18°C` *L. anatifera* ecological colonization threshold).
- **Drift Likelihood Source:** Local unblinded multi-model Bayesian drift posteriors from `<LOCAL_DATA_DIR>` (exact 31-point 7th-Arc grid from `-25.0°` to `-40.0°` in `0.5°` steps).
- **Reproducibility & Tests:** `fetch_oisst.py`, `barnacle_sst_analysis.py`, `results.json`, and `tests/test_barnacle_sst_drift.py` (**`8/8 pytest` passing**).

---

## 2. Real NOAA OISST v2.1 Profile Along the 7th Arc (March–May 2014)

Bilinearly interpolated from real 0.25° NOAA OISST v2.1 along the exact Inmarsat-3F1 00:19 UTC 7th Arc (`SAT = 1.58°N, 64.53°E`, central angle `45.60°`). For `Adv14 / Adv30 / Adv60`, `N = 500` `high_flaperon` particles per latitude are propagated from `2014-03-08` using real **SODA 3.3.1 synoptic surface currents + ASCAT 2014 winds + SH left-of-wind leeway + GDP eddy diffusivity** and sampled against real daily OISST v2.1 at each particle's advected `(lat(t), lon(t))`.

| 7th-Arc Lat | Lon (°E) | Mar 2014 (°C) | Apr 2014 (°C) | May 2014 (°C) | Static Lag 0d (Mar 8) | Advected Lag 14d (°C) | Advected Lag 30d (°C) | Advected Lag 60d (°C) | Match to `18–22°C` (0–30d) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `-25.0°` | `102.80` | `23.85` | `23.55` | `22.33` | `23.87` | `24.76` | `25.45` | `23.10` | Too warm (`>22°C`) |
| **`-28.0°`** | `100.69` | `23.33` | `23.27` | `21.39` | `23.46` | `22.69` | `23.31` | `20.55` | Warm (`>22°C` at 0–30d) |
| **`-30.0°`** | `99.03` | `21.40` | `21.50` | `19.95` | `21.48` | `21.91` | `22.39` | `19.95` | Upper edge of `[18–22°C]` |
| **`-32.0°`** | `97.12` | **`20.41`** | `20.06` | `19.51` | **`20.74`** | **`21.49`** | **`21.39`** | `19.32` | **Dead center** |
| **`-33.5°`** | `95.48` | **`21.04`** | `20.19` | `18.41` | **`21.01`** | **`20.74`** | **`20.46`** | `19.05` | **Dead center** (warm eddy) |
| **`-34.5°`** | `94.27` | **`19.91`** | `19.19` | `17.66` | **`19.68`** | **`20.16`** | **`20.01`** | `18.92` | **Dead center** |
| **`-35.0°`** | `93.63` | **`19.08`** | `18.14` | `16.53` | **`19.01`** | **`19.58`** | **`19.70`** | `18.87` | **Inside `[18–22°C]`** |
| **`-35.5°`** | `92.96` | **`18.25`** | `17.25` | `16.21` | **`18.07`** | **`18.91`** | **`19.31`** | `18.83` | Lower edge (warms under drift) |
| **`-37.5°`** | `89.92` | **`17.24`** | `16.69` | `15.41` | **`16.88`** | `17.67` | `17.87` | `18.49` | **Below `18°C`** at 0–30d |
| **`-39.0°`** | `87.17` | **`16.11`** | `15.16` | `13.92` | **`15.79`** | `16.89` | `17.35` | `19.42` | **2–4°C too cold** at 0–30d |
| `-40.0°` | `85.00` | `15.03` | `15.21` | `14.21` | `15.08` | `16.60` | `17.08` | `19.38` | **3°C too cold** at 0–30d |

**Réunion Approach Verification (Feb–July 2015, real NOAA OISST v2.1):**
- Offshore Réunion (`21.5°S–20.5°S, 55.0°E–56.25°E`): cools smoothly from **`28.05°C`** (Feb 2015) → `27.87°C` (Mar) → `27.77°C` (Apr) → `26.82°C` (May) → `24.91°C` (Jun) → **`24.07°C`** (Jul 2015).
- WIO Approach Corridor (`24°S–20°S, 55°E–70°E`): **`26.91°C`** (Feb 2015) → **`23.91°C`** (Jul 2015), consistent with the `~24–27°C` late-stage *Lepas* shell temperatures reported by Al-Qattan et al. (2023).

---

## 3. Joint Posterior Shift (Drift × Barnacle `[18–22°C]` SST)

Combining the exact unblinded drift log-likelihoods with the flat-top interval barnacle SST likelihood $T_{\text{col}} \in [18, 22]^\circ\text{C}$ convolved with $\sigma_{\text{eff}} = \sqrt{\sigma_{\text{cal}}^2 + \sigma_{\text{adv}}^2}$ (reference: **14-day advected colonization lag, $\sigma_{\text{cal}} = 1.0^\circ\text{C}$**, plus static-arc comparison). All candidate bands are **equal-width 1.5° (3-bin)** intervals for fair probability comparison.

| Drift Model | Variant | MAP (°) | Mean ± SD (°) | 90% CI (°) | Width (°) | `29–30°S` | `31.8–32.2°S` | `33.5°S` | **`34.5–35.6°S`** | `37.36°S` | `39°S` |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| **Model A (SODA synoptic)** | Drift-only | `-36.5` | `-35.13 ± 3.18` | `[-39.96, -29.79]` | `10.16` | `6.0%` | `9.9%` | `14.9%` | `17.3%` | `9.1%` | `12.3%` |
| **Model A (SODA synoptic)** | **+SST (Adv 14d, 1.0°C)** | **`-34.5`** | **`-34.31 ± 2.43`** | `[-38.66, -30.02]` | `8.64 (-15.0%)` | `5.3%` | `12.4%` | `22.7%` | **`26.0%`** | `6.9%` | **`3.8%`** |
| **Model A (SODA synoptic)** | +SST (Adv 14d, 1.5°C) | `-34.5` | `-34.48 ± 2.62` | `[-39.31, -29.97]` | `9.34 (-8.1%)` | `5.5%` | `11.9%` | `20.9%` | **`24.0%`** | `7.5%` | `5.6%` |
| **Model A (SODA synoptic)** | +SST (Static 14d, 1.0°C) | `-36.5` | `-33.93 ± 2.27` | `[-37.08, -29.95]` | `7.13 (-29.8%)` | `7.2%` | `14.9%` | `21.5%` | **`23.8%`** | `6.4%` | **`1.4%`** |
| **Model B (Undrogued GDP)** | Drift-only | `-36.5` | `-35.02 ± 3.37` | `[-39.70, -28.79]` | `10.91` | `5.2%` | `9.9%` | `12.6%` | `15.4%` | `16.3%` | `15.1%` |
| **Model B (Undrogued GDP)** | **+SST (Adv 14d, 1.0°C)** | **`-34.5`** | **`-34.40 ± 2.60`** | `[-38.56, -29.84]` | `8.72 (-20.1%)` | `4.6%` | `12.7%` | `20.2%` | **`23.7%`** | `12.5%` | **`5.4%`** |
| **Model A (GDP clim)** | Drift-only | `-39.0` | `-37.05 ± 2.66` | `[-40.01, -31.61]` | `8.40` | `0.9%` | `7.9%` | `5.2%` | `8.7%` | `17.9%` | `34.3%` |
| **Model A (GDP clim)** | **+SST (Adv 14d, 1.0°C)** | **`-36.0`** | **`-35.70 ± 2.61`** | `[-39.49, -31.30]` | `8.19 (-2.5%)` | `1.1%` | `13.4%` | `11.1%` | **`17.2%`** | `16.3%` | `16.5%` |
| **Model C (Gyre-IG)** | Drift-only | `-32.0` | `-30.37 ± 2.55` | `[-34.26, -25.85]` | `8.41` | `17.9%` | `22.7%` | `12.8%` | `4.1%` | `0.3%` | `0.0%` |
| **Model C (Gyre-IG)** | **+SST (Adv 14d, 1.0°C)** | **`-32.0`** | **`-31.50 ± 2.03`** | `[-34.63, -27.88]` | `6.75 (-19.8%)` | `15.7%` | **`29.5%`** | `20.7%` | `6.5%` | `0.2%` | `0.0%` |

### Key Scientific Takeaways
1. **Cross-Model Convergence:** Adding the barnacle `[18–22°C]` SST constraint simultaneously pulls the southern-leaning surface-drift models (`A_soda_synoptic`, `A_gdp_clim`, `B_undrogued`) **northward** out of the cold `<18°C` waters south of `36.5°S` AND pulls the northern-leaning `C_gyre_ig` **southward** (`-30.37° → -31.50°`) out of warm `>22°C` waters north of `29.5°S`. Total 4-model mean spread shrinks from **`6.68°`** down to **`4.20°`** (`3.44°` static).
2. **Joint Latitude Ranking (Primary Synoptic Model A & Empirical Model B):**
   - **#1 `34.5°S–35.6°S`** (`26.0%` in A-SODA, `23.7%` in B-undrogued; MAP shifts from `-36.5°` to **`-34.5°`** in both models!)
   - **#2 `33.5°S`** (`22.7%` in A-SODA, `20.2%` in B-undrogued — boosted by a real March 2014 `21.0°C` warm eddy filament along the 7th Arc)
   - **#3 `31.8°S–32.2°S`** (`12.4%` in A-SODA, `12.7%` in B-undrogued; `#1` at `29.5%` in Model C)
   - **#4 `37.36°S`** (`6.9%` in A-SODA, `12.5%` in B-undrogued — penalized by `16.9–17.2°C` March SST)
   - **#5 `29°S–30°S`** (`5.3%` in A-SODA, `4.6%` in B-undrogued)
   - **#6 `39°S`** (`3.8%` advected / `1.4%` static in A-SODA — **3.2× to 9.1× suppression** vs drift-only!)

---

## 4. Sensitivity to Colonization Lag (`0, 14, 30, 60d`) & $\delta^{18}\text{O}$ Uncertainty (`±1.0°C, ±1.5°C`)

Shown for **Model A (SODA 3.3.1 synoptic + ASCAT + beach)** (`Drift-only: Mean = -35.13°, W = 10.16°`):

| Mode | Lag (days) | $\sigma_{\text{cal}}$ (°C) | MAP (°) | Mean ± SD (°) | 90% CI (°) | CI Width Reduction |
|---|---:|---:|---:|---:|---|---:|
| **Static 7th-Arc** | `0` | `1.0` | `-36.5` | `-33.89 ± 2.08` | `[-36.71, -30.07]` | **`-34.7%`** |
| Static 7th-Arc | `0` | `1.5` | `-36.5` | `-33.99 ± 2.25` | `[-36.98, -30.00]` | `-31.4%` |
| Static 7th-Arc | `14` | `1.0` | `-36.5` | `-33.93 ± 2.27` | `[-37.08, -29.95]` | `-29.8%` |
| Static 7th-Arc | `30` | `1.0` | `-34.5` | `-33.70 ± 2.04` | `[-36.74, -30.06]` | `-34.3%` |
| Static 7th-Arc | `60` | `1.0` | `-34.0` | `-32.42 ± 2.03` | `[-35.21, -28.99]` | **`-38.8%`** (seasonal cooling) |
| **Advected (SODA)** | `0` | `1.0` | `-36.5` | `-33.74 ± 2.03` | `[-36.66, -30.04]` | **`-34.9%`** |
| **Advected (SODA)** | `14` | `1.0` | **`-34.5`** | `-34.31 ± 2.43` | `[-38.66, -30.02]` | `-15.0%` |
| Advected (SODA) | `14` | `1.5` | `-34.5` | `-34.48 ± 2.62` | `[-39.31, -29.97]` | `-8.1%` |
| Advected (SODA) | `30` | `1.0` | `-36.5` | `-34.77 ± 2.52` | `[-39.46, -30.27]` | `-9.6%` |
| **Advected (SODA)** | **`60`** | `1.0` | `-36.5` | `-34.90 ± 3.15` | `[-39.93, -29.79]` | **`-0.3%` (washed out!)** |

**Crucial Physical Finding (Advection vs Seasonal Cooling):**
- A naive *static* 7th-Arc calculation predicts that a 60-day colonization lag (May 2014) *strengthens* the northward shift (pushing the mean to `-32.42°`) because fixed-latitude waters cool by `~1.5–2.5°C` in austral autumn.
- However, our **Lagrangian-advected SODA 3.3.1 + ASCAT ensemble** reveals the opposite: flaperon particles released at `37.5°S–40.0°S` drift **`+3.0°` to `+5.3°` northward** over 60 days into warmer subtropical waters (`~18.5–19.4°C`), **completely offsetting seasonal cooling** and washing out the earliest-colonization SST constraint by day 60 (`CI width reduction: +34.9% at lag 0d → +15.0% at lag 14d → +9.6% at lag 30d → +0.3% at lag 60d`).
- **Implication for future forensic sampling:** Isotopic $\delta^{18}\text{O}$ thermometry of the oldest Réunion flaperon *Lepas* shells is maximally informative ONLY if the sampled shell colonized within **`0–30 days`** of impact (consistent with typical pelagic *Lepas* cyprid settlement times of ~1–3 weeks). If the oldest preserved shell yields a precise earliest SST of `21–22°C`, the joint posterior shifts cleanly toward **`31.8°S–33.5°S`** (`Mean = -32.2°` to `-33.0°`); if it yields `19–20°C`, the joint posterior locks tightly onto **`34.5°S–35.6°S`** (`Mean = -34.0°` to `-35.2°`).
