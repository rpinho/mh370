# MH370 Wave 2 Worker 6: Master Multi-Physics 2D Bayesian Posterior (`25.0°S–40.0°S × ±40 NM`)

## 1. Executive Summary

This integrator synthesizes all verified numerical likelihoods from Wave 1 Workers **04, 05, 06, and 08** onto a unified **960-cell 2D 7th-Arc grid** (`latitude: 25.0°S–40.0°S` in `0.25°` bins [`60` rows] × `signed cross-arc offset: -40 to +40 NM` in `5 NM` bins [`16` columns]; negative = NW/inside toward Inmarsat-3F1 at `1.58°N, 64.53°E`, positive = SE/outside beyond the 7th Arc).

Every cell's terrain-degraded effective detection probability $\overline{\text{POD}}_{\text{eff}}(i, j)$ is computed directly from Worker 4's **15 real GMRT ~200 m bathymetry tiles** (`bathy_S25_26.tif`–`bathy_S39_40.tif`), the **ATSB 2014–2016 4-layer 5 m sonar coverage**, and the **Ocean Infinity 2018 traced accepted AUV coverage** (`area diff = 0.000%`, `eff_cleared diff = 0.000%` against Worker 4 across `25.0°S–39.5°S`).

### Executive Regime Comparison

| Regime | Flight / FMT Prior | Cross-Arc Prior (`00:19 UTC`) | Cleared by 2014–2018 (`P_cleared`) | **Remaining (`P_unfound` in `±40 NM`)** | Out-of-Corridor Tail (`|x|>40 NM`) | Posterior Mean Lat | Primary Residual Focus |
|---|---|---|---:|---:|---:|---:|---|
| **Regime 1** *(Zero-Loiter Autopilot)* | Straight `const_true_track`, FMT `18:25–18:40Z` | Steep dive (`σ = 10 NM`, `log10 BF = +428.4`) | `77.27%` | **`22.73%`** | `0.006%` | **`37.83°S`** | **`37°S–38°S` (`69.26%`)** — ATSB Diamantina terrain holidays (`97.3%` in searched territory) |
| **Regime 2** *(Late-FMT / Delay-Allowed)* | `0–35 min` hold/late FMT before `19:41Z` | Steep dive (`σ = 10 NM`) | `76.57%` | **`23.43%`** | `0.006%` | **`35.09°S`** | **`34°S–36°S` (`60.30%`)**, Fork A (`34.5°S–35.75°S = 37.43%`) — holidays + gaps |
| **Regime 3** *(Glide / BER-Corruption Edge Case)* | `0–35 min` hold/late FMT (Regime 2 lat prior) | Controlled glide (`σ = 45 NM`) | `63.85%` | **`36.15%`** *(60.04% incl. `|x|>40 NM`)* | **`37.41%`** | **`35.02°S`** | **Unsearched `±30–40 NM` Class A flanks (`34.6%` unsearched + `21.6%` partial)** |
| *Regime 3b (Cross-Check)* | Zero-Loiter (Regime 1 lat prior) | Controlled glide (`σ = 45 NM`) | `69.10%` | `30.90%` *(56.75% incl. tail)* | `37.41%` | `37.84°S` | `37°S–38°S` (`66.47%`) + outer flanks |
| *Sensitivity (3-Model Drift)* | Regime 2 + `(A_soda + B_undrog + A_gdp)/3` | Steep dive (`σ = 10 NM`) | `76.71%` | `23.29%` | `0.006%` | `35.39°S` | `34°S–36°S` (`53.33%`), Fork A (`35.94%`) |

**Bottom-Line Forensic Verdict:**
1. **The 2014–2018 searches cleared `76.6%–77.3%` of the steep-dive probability mass**, leaving a substantial **`22.7%–23.4%`** chance that MH370 still rests **within `±20 NM` of the 7th Arc** inside terrain-degraded sonar holidays and partial search gaps — even *without* invoking a controlled glide!
2. **Which latitude band dominates depends cleanly on ONE physical fork:**
   - If the turn south occurred immediately (`18:25–18:40Z`, **Regime 1**), **`98.0%`** of residual probability lies in **`37°S–39°S`** (`69.26%` in `37°S–38°S`), peaking right on the steep Diamantina Fracture Zone terrain holidays (`POD = 0.66–0.68`).
   - If a **`0–35 min` hold / late FMT** occurred before `19:41Z` (**Regime 2**), **`60.30%`** of residual probability locks onto **`34°S–36°S`** (`42.58%` in `34°S–35°S`, `17.72%` in `35°S–36°S`; Fork A `34.5°S–35.75°S` rises from `30.83%` prior → **`37.43%` residual**).
   - **Northern corridors (`25°S–31.75°S` and `31.75°S–32.25°S` SOFAR)** carry **`<0.06%`** residual probability under BOTH Regime 1 and Regime 2 (`~50–72 min` loiter required).
3. **If the `00:19:37` `-2 Hz` burst were corrupted (Regime 3, `σ_cross = 45 NM`):** Total unfound probability jumps to **`36.15%`** inside `±40 NM` (**`60.04%`** including the `37.41%` tail beyond `±40 NM`), and all Top 5 cells flip to **Class A Unsearched (`POD = 0.000–0.005`)** outer flanks at `±30 to ±40 NM` along `34.0°S–34.75°S`.

---

## 2. Exact Mathematical Formulation & Verified Inputs

For each 2D cell $(i, j)$ with $i \in \{0,\dots,59\}$ (`0.25°` latitude) and $j \in \{0,\dots,15\}$ (`5 NM` signed cross-arc offset):

$$P_{\text{prior}}^{(R)}(i, j) \propto L_{\text{drift+SST}}(\text{lat}_i) \times L_{\text{flight}}^{(R)}(\text{lat}_i) \times L_{\text{cross-arc}}^{(R)}(\text{off}_j), \qquad \sum_{i,j} P_{\text{prior}}^{(R)}(i, j) = 1$$

$$P_{\text{unfound}}^{(R)} = \sum_{i,j} P_{\text{prior}}^{(R)}(i, j)\bigl(1 - \overline{\text{POD}}_{\text{eff}}(i, j)\bigr), \qquad P_{\text{post}}^{(R)}(i, j) = \frac{P_{\text{prior}}^{(R)}(i, j)\bigl(1 - \overline{\text{POD}}_{\text{eff}}(i, j)\bigr)}{P_{\text{unfound}}^{(R)}}$$

- **Worker 4 (`04_oi2018_holidays`):** Exact pixel-area-weighted $\overline{\text{POD}}_{\text{eff}}(i, j)$ from `compute_effective_pod(slope_deg, sigma_z_m, sensor)` (`atsb_towfish`: $\text{POD}_0 = 0.90, \theta_c = 15^\circ, \sigma_c = 150\text{ m}$; `hugin_auv`: $\text{POD}_0 = 0.92, \theta_c = 25^\circ, \sigma_c = 220\text{ m}$; dual-pass $1 - (1-P_{\text{ATSB}})(1-P_{\text{OI}})$).
- **Worker 5 (`05_bfo_ocxo_bayesian`):** Steep accelerating dive (`H1b`/`H3`) beats controlled glide (`H2`) by $\log_{10}\text{BF} = +428.4$ (`+147.6` at $\sigma_{\Delta f_0} = 30\text{ Hz}$) → $\sigma_{\text{cross}} = 10\text{ NM}$ for Regimes 1 & 2; $\sigma_{\text{cross}} = 45\text{ NM}$ for Regime 3 BER-corruption sensitivity check.
- **Worker 6 (`06_barnacle_sst_drift`):** Primary synoptic `A_soda_synoptic` × NOAA OISST v2.1 `[18–22°C]` Barnacle SST (`advected_soda`, 14-day lag, $\sigma_{\text{cal}} = 1.0^\circ\text{C}$), log-linearly interpolated from the 31 `0.5°` nodes onto the 60 `0.25°` bin centers.
- **Worker 8 (`08_fuel_wind_envelope`):**
  - *Regime 1:* `const_true_track` (`18:25–18:40Z` FMT) marginalized uniformly over `FL290–FL400` using exact `bto_chi2`, `bfo_chi2`, and `(fuel_margin_kg / 1000 kg)^2`.
  - *Regime 2:* Exact `est_loiter_min_if_m084(lat)` from `target_latitude_audit` (`FL350`): flat prior for required delay $t_{\text{delay}} \in [0, 35]\text{ min}$ (reaching north to `33.93°S`), Gaussian roll-off ($\sigma = 5\text{ min}$) above `35 min`, and Regime 1's exact southern fuel/BTO cutoff south of `37.4°S`.

---

## 3. Pre-Search Prior vs. Post-Search Residual Posterior by `1°` Latitude Band

*(Bands with `<0.05%` probability in all three regimes — `25°S–32°S` — are omitted from the main table for readability and preserved in full in `results.json`.)*

| `1°` Band | R1 Prior | R1 `POD` | **R1 Residual** | R2 Prior | R2 `POD` | **R2 Residual** | R3 Prior | R3 `POD` | **R3 Residual** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `32°S–33°S` | `0.00%` | — | `0.00%` | `2.52%` | `80.3%` | `2.12%` | `2.52%` | `62.9%` | `2.59%` |
| `33°S–34°S` | `0.00%` | — | `0.00%` | `13.61%` | `78.0%` | `12.75%` | `13.61%` | `62.4%` | `14.14%` |
| **`34°S–35°S`** | `0.00%` | — | `0.00%` | `40.13%` | `75.1%` | **`42.58%`** | `40.13%` | `60.9%` | **`43.38%`** |
| **`35°S–36°S`** | `0.00%` | — | `0.00%` | `14.93%` | `72.2%` | **`17.72%`** | `14.93%` | `61.8%` | **`15.78%`** |
| `36°S–37°S` | `0.00%` | — | `0.00%` | `21.30%` | `80.7%` | `17.55%` | `21.30%` | `70.5%` | `17.39%` |
| **`37°S–38°S`** | `66.91%` | `76.5%` | **`69.26%`** | `5.83%` | `76.8%` | `5.78%` | `5.83%` | `67.3%` | `5.27%` |
| **`38°S–39°S`** | `31.45%` | `79.2%` | **`28.74%`** | `1.58%` | `79.2%` | `1.40%` | `1.58%` | `69.3%` | `1.34%` |
| `39°S–40°S` | `1.64%` | `72.3%` | `2.00%` | `0.07%` | `74.4%` | `0.07%` | `0.07%` | `56.6%` | `0.08%` |

---

## 4. Top 5 Highest-Posterior `0.25° × 5 NM` Residual Cells

### Regime 1: Zero-Loiter Autopilot (`σ_cross = 10 NM`, `P_unfound = 22.73%`)

| Rank | Center `(Lat, Lon)` | Offset Bin (`NM`) | Search Status | `POD_eff` | Mean / Max Slope | Prior | **Residual Share** | Cumulative |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| **#1** | **`-37.375°, 89.092°E`** | `-10 to -5` (`-7.5`) | **Searched w/ Terrain Holidays (ATSB, holiday 23%)** | **`0.661`** | `7.3° / 47.7°` | `4.77%` | **`7.11%`** | `7.11%` |
| **#2** | **`-37.375°, 89.266°E`** | `-5 to 0` (`-2.5`) | Cleanly Searched (ATSB) | `0.803` | `3.9° / 47.8°` | `6.09%` | **`5.28%`** | `12.39%` |
| **#3** | **`-37.375°, 89.440°E`** | `0 to +5` (`+2.5`) | Cleanly Searched (ATSB) | `0.805` | `3.8° / 29.1°` | `6.09%` | **`5.23%`** | `17.63%` |
| **#4** | **`-37.375°, 89.612°E`** | `+5 to +10` (`+7.5`) | Cleanly Searched (ATSB) | `0.786` | `4.4° / 25.0°` | `4.77%` | **`4.50%`** | `22.12%` |
| **#5** | **`-37.625°, 88.665°E`** | `-10 to -5` (`-7.5`) | **Searched w/ Terrain Holidays (ATSB, holiday 22%)** | **`0.682`** | `6.7° / 48.0°` | `3.14%` | **`4.38%`** | **`26.51%`** |

### Regime 2: Late-FMT / Delay-Allowed `0–35 min` (`σ_cross = 10 NM`, `P_unfound = 23.43%`)

| Rank | Center `(Lat, Lon)` | Offset Bin (`NM`) | Search Status | `POD_eff` | Mean / Max Slope | Prior | **Residual Share** | Cumulative |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| **#1** | **`-34.625°, 93.549°E`** | `+5 to +10` (`+7.5`) | **Searched w/ Terrain Holidays (ATSB, holiday 26%)** | **`0.620`** | `8.1° / 41.8°` | `1.52%` | **`2.46%`** | `2.46%` |
| **#2** | **`-34.125°, 94.303°E`** | `+10 to +15` (`+12.5`) | **Partially Searched (ATSB 63%, gap 37%)** | **`0.511`** | `4.0° / 25.1°` | `0.98%` | **`2.04%`** | `4.50%` |
| **#3** | **`-34.125°, 94.019°E`** | `0 to +5` (`+2.5`) | Searched w/ Terrain Holidays (ATSB, holiday 8%) | `0.767` | `4.8° / 32.0°` | `2.04%` | **`2.02%`** | `6.52%` |
| **#4** | **`-34.125°, 93.877°E`** | `-5 to 0` (`-2.5`) | Searched w/ Terrain Holidays (ATSB, holiday 6%) | `0.768` | `4.8° / 30.3°` | `2.04%` | **`2.01%`** | `8.54%` |
| **#5** | **`-34.625°, 93.403°E`** | `0 to +5` (`+2.5`) | Searched w/ Terrain Holidays (ATSB, holiday 9%) | `0.760` | `4.9° / 33.0°` | `1.94%` | **`1.98%`** | **`10.52%`** |

### Regime 3: Sensitivity Check — Glide / BER-Corruption Edge Case (`σ_cross = 45 NM`, `P_unfound = 36.15%` in corridor)

| Rank | Center `(Lat, Lon)` | Offset Bin (`NM`) | Search Status | `POD_eff` | Mean / Max Slope | Prior | **Residual Share** | Cumulative |
|---:|---|---:|---|---:|---:|---:|---:|---:|
| **#1** | **`-34.375°, 92.696°E`** | `-35 to -30` (`-32.5`) | **Unsearched (Class A)** | **`0.005`** | `1.9° / 13.9°` | `0.60%` | **`1.64%`** | `1.64%` |
| **#2** | **`-34.125°, 93.014°E`** | `-35 to -30` (`-32.5`) | **Unsearched (Class A)** | **`0.000`** | `1.4° / 3.3°` | `0.58%` | **`1.61%`** | `3.25%` |
| **#3** | **`-34.625°, 92.371°E`** | `-35 to -30` (`-32.5`) | **Unsearched (Class A)** | **`0.001`** | `6.7° / 37.0°` | `0.55%` | **`1.53%`** | `4.77%` |
| **#4** | **`-34.375°, 92.549°E`** | `-40 to -35` (`-37.5`) | **Unsearched (Class A)** | **`0.000`** | `3.7° / 18.2°` | `0.55%` | **`1.51%`** | `6.29%` |
| **#5** | **`-34.374°, 94.713°E`** | `+35 to +40` (`+37.5`) | **Unsearched (Class A)** | **`0.000`** | `5.7° / 34.4°` | `0.55%` | **`1.51%`** | **`7.80%`** |

---

## 5. Reproducibility & Verification

- `src/build_master_posterior.py`: Exact 2D `(60 × 16)` GMRT/ATSB/OI terrain-degraded POD aggregator + multi-physics Bayesian posterior engine.
- `data/grid_2d_coverage_pod.npz` & `data/master_posteriors_2d.npz`: Cached 2D coverage/POD arrays and full 2D prior/posterior arrays.
- `results.json`: Complete structured output for all regimes, `1°` band tables, Top 15 cells per regime, and Worker 4 cross-verification.
- `tests/test_master_posterior.py`: **`pytest -q` → `5 passed in 0.29s`** (probability conservation, non-negativity, strict Bayes-rule monotonicity, Worker 4 `0.000%` grid verification, and physical regime checks).
