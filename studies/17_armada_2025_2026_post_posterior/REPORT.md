# MH370 Wave 3 Worker 3: 2025–2026 Ocean Infinity *Armada 78 06* / *86 05* Exact Coverage vs. Top-10 Steep-Slope Holidays & Post-2026 Residual Bayesian Posterior

**Workspace:** ``  
**Reproducible Code & Tests:** [armada_post2026_posterior.py](src/armada_post2026_posterior.py) | [test_post2026_posterior.py](tests/test_post2026_posterior.py) (`5/5 pytest PASSED` in `0.52s`)  
**Machine-Readable Outputs:** [results.json](results.json) | [post2026_posteriors_2d.npz](data/post2026_posteriors_2d.npz)

---

## 1. Executive Summary

This audit updates Wave 2 Worker 6's **960-cell (`0.25° × 5 NM`) Master Bayesian Posterior** (`14_master_bayesian_posterior/data/master_posteriors_2d.npz`, reproduced bit-for-bit to `max_abs_diff = 0.00e+00`) with **all known 2025–2026 Ocean Infinity *Armada 78 06* and *Armada 86 05* search activity**, strictly separating surface-vessel transit fixes from sustained AUV tending/survey dwell fixes, calibrating against the Malaysia Ministry of Transport (MOT) **`7,571 km²`** official clearance report, and cross-checking all 10 steep-slope sonar holidays (`MH370-H01..H10`) plus Claude's independently audited `S34_35` `L1`/`L2` blank lanes (`s34_35_coverage/RESULT.md`, R4 PASS).

### Headline Forensic Findings

1. **Armada 2025–2026 Official Contract Searches (`7,571 km²`, Phases 2 + 3) Tested the Controlled-Glide Flank (`+30 to +65 NM SE`), NOT the Steep-Dive 7th-Arc Core:**
   - **Regime 1 (Zero-Loiter Autopilot, `37°S–39°S`, `σ = 10 NM`):** Armada never went south of `36.525°S`. Armada 2025–2026 removed **`0.000 pp`** (`0.00%` of residual). `P_unfound` remains **`22.73% → 22.73%`** across every scenario.
   - **Regime 2 (Late-FMT / `IGOGU` Hold `0–35 min`, `34°S–36°S`, `σ = 10 NM`):**
     - **Official Contract Phases 2 + 3 (`7,571 km²`):** Removed only **`0.031 pp`** (`0.13%` of residual; `23.43% → 23.40%`), because Phases 2–3 operated at `+30.1 to +64.9 NM SE` (`> 3σ` out in the steep-dive tail!).
     - **Official + Ongoing Phase 4 (Dec 2026, Phases 2 + 3 + 4):** Removed **`0.280 pp`** (`1.19%` of residual; `23.43% → 23.16%`).
     - **All Armada Phases 1–4 incl. Unpublished Pre-Contract Feb 2025 Infill (`r = 5.5 km`):** Removed **`0.960 pp`** (`4.10%` of residual; `23.43% → 22.47%`; or **`0.739 pp` / `3.15%`** after applying Worker 4's empirical OI 2018 `76.91%` AIS-to-accepted-coverage discount). Over **70%** of the steep-dive probability touched by Armada came from the **unpublished 5-day pre-contract Feb 2025 infill (Phase 1)**!
   - **Regime 3 (Controlled Glide / BER-Corruption Edge Case, `σ = 45 NM`):**
     - **Official Phases 2 + 3:** Removed **`2.829 pp`** (`7.83%` of residual; `36.15% → 33.32%`).
     - **Official + Ongoing Phase 4:** Removed **`3.491 pp`** (`9.66%` of residual; `36.15% → 32.66%`).
     - **All Armada Phases 1–4 (`r = 5.5 km`):** Removed **`4.032 pp`** (`11.15%` of residual; `36.15% → 32.12%`; **`3.101 pp` / `8.58%`** AIS-discounted). Official Phase 3 cleared the post-2018 `#5` cell (`-34.374°, 94.713°E`, `+37.5 NM SE`), promoting the unsearched NW flank cell `(-34.125°, 92.868°E`, `-37.5 NM NW`) into the Top 5.
2. **Top-10 Steep-Slope Holidays (`MH370-H01..H10`) Remain Overwhelmingly Untouched After 2026:**
   - **Official Phases 2 + 3 (`7,571 km²`):** **`10 of 10` (`100%`) UNTOUCHED (`0.0%` overlap on every single target)**.
   - **Contract Phases 2 + 3 + Ongoing Phase 4 (Dec 2026):** **`9 of 10` UNTOUCHED (`0.0%` overlap)** — only `MH370-H03` (`44.1%` overlap in Phase 4 Dec 2026, leaving `~138 km²` unsearched) was partially visited.
   - **Including Unpublished Pre-Contract Feb 2025 Infill (Phase 1):** **`6 of 10` (`H02`, `H04`, `H05`, `H06`, `H07`, `H09`) have `0.0%` overlap even at `r = 8.0 km`**; **`H01` (`1.5%`) and `H08` (`0.5%`)** have `0.0%` overlap at `r = 3.0 km` (tiny Phase 1 edge grazes at `r = 5.5 km`); and **`H10` (`50.2%` Phase 1 only)** sits `100%` inside Claude's `L1` (`359 km²`) bounding box.

---

## 2. Local Armada 2025–2026 Inventory, Transit Filtering & MOT `7,571 km²` Calibration

Applying Worker 4's strict OI 2018 audit principle (surface vessel AIS ≠ accepted underwater AUV sonar coverage), every hourly AIS placemark across all 4 local CAPTION KML archives (`3,313` total fixes) was partitioned into four mutually exclusive classes:
1. `out_of_corridor_or_port`: outside `25°S–40°S` / `80°E–105°E` or `|arc_offset| > 65 NM` (port & open-ocean transit).
2. `high_speed_transit`: inside search region, `speed > 4.0 kn` (e.g., *Armada 86 05* steaming `6–8 kn` past `L1` on Dec 5–6, 2026).
3. `isolated_slow_transit`: inside search region & `speed <= 4.0 kn`, but `< 3` slow fixes within `15 km` (catches isolated transit slowdowns such as Dec 3 `26.1°S` & Dec 4 `28.9°S`).
4. `sustained_auv_dwell`: inside search region, `speed <= 4.0 kn`, and `>= 3` slow fixes within `15 km` (actual HUGIN 6000 AUV launch, tending, and recovery).

| Phase | Vessel | Contract Status | Total Fixes | Sustained Dwell (`≤4 kn`) | Transit Rejected | Dwell Dates (UTC) | Dwell Lat Range | Cross-Arc Offset (`NM`) | Total Area (`r=3.0 / 5.5 / 8.0 km`) |
|---|---|---|---:|---:|---:|---|---|---|---:|
| **Phase 1** | *Armada 78 06* | Pre-contract infill *(unpublished)* | `610` | `54` | `91.2%` | `2025-02-23 .. 2025-02-28` | `-35.20° .. -34.49°` | **`-23.6 .. +28.7`** | `830 / 1,889 / 3,220 km²` |
| **Phase 2** | *Armada 78 06* | Official 2025 *(MOT: Mar 25–28)* | `798` | `323` | `59.5%` | `2025-03-11 .. 2025-03-28` | `-36.53° .. -35.23°` | **`+32.2 .. +52.9`** | `3,729 / 6,079 / 7,967 km²` |
| **Phase 3** | *Armada 86 05* | Official 2025–26 *(MOT window)* | `857` | `436` | `49.1%` | `2025-12-30 .. 2026-01-23` | `-35.54° .. -34.02°` | **`+30.1 .. +64.9`** | `3,565 / 6,182 / 8,489 km²` |
| **Phase 4** | *Armada 86 05* | Ongoing Dec 2026 *(contract ext.)* | `1,048` | `336` | `67.9%` | `2026-12-06 .. 2026-12-13` | `-35.87° .. -34.62°` | **`-44.6 .. -8.8`** | `2,121 / 3,789 / 5,387 km²` |

### MOT `7,571 km²` Empirical Calibration
Malaysia's MOT reported **`7,571 km²`** cleared over 28 operational days across the two official contract windows (`25–28 Mar 2025` + `31 Dec 2025 – 23 Jan 2026`; The Star / MOT, 8 Mar 2026):
- **Strict 28-day MOT window (`Phase 2 ≥ Mar 25` + `Phase 3`):** At our baseline **`r = 5.5 km`**, the dwell union is **`7,414.0 km²`** (`ratio = 0.979` vs `7,571 km²` — matching MOT to within **`2.1%`**!).
- **Full Phase 2 (`Mar 11–28`) + Phase 3:** At **`r = 3.2 km`**, the dwell union is **`7,591.7 km²`** (`ratio = 1.003`), while `r = 5.5 km` yields **`11,947.5 km²`** (`1.578×` MOT, providing an upper-bound clearance estimate).

---

## 3. Post-2026 Residual Bayesian Posterior Across All 3 Regimes

Exact pixel-level Koopman terrain-degraded update on all 15 GMRT ~200 m tiles (`HUGIN 6000 AUV`: $\text{POD}_0 = 0.92, \theta_c = 25^\circ, \sigma_c = 220\text{ m}$):
$$\text{POD}_{\text{post2026}}(p) = 1 - \bigl(1 - \text{POD}_{\text{2014–2018}}(p)\bigr)\bigl(1 - f_{\text{accept}} \cdot \text{POD}_{\text{armada}}(p)\bigr)$$

| Regime | Pre-2025 `P_unfound` | Official P2+P3 (`r=5.5`) | Contract P2+P3+P4 (`r=5.5`) | **All P1–P4 (`r=5.5`, upper bound)** | **All P1–P4 AIS-Disc (`76.9%`)** | Prior Mass Removed (Off / All) | Residual Reduction (Off / All) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Regime 1** *(Zero-Loiter, `σ=10 NM`)* | `22.73%` | `22.73%` | `22.73%` | **`22.73%`** | **`22.73%`** | `0.000 / 0.000 pp` | **`0.00% / 0.00%`** |
| **Regime 2** *(Late-FMT `0–35m`, `σ=10 NM`)* | `23.43%` | `23.40%` | `23.16%` | **`22.47%`** | **`22.70%`** | `0.031 / 0.960 pp` | **`0.13% / 4.10%`** |
| **Regime 3** *(Glide Edge Case, `σ=45 NM`)* | `36.15%` | `33.32%` | `32.66%` | **`32.12%`** | **`33.05%`** | `2.829 / 4.032 pp` | **`7.83% / 11.15%`** |

### Per-Phase Standalone Marginal Clearance (`r = 5.5 km`, Applied Individually on Top of 2014–2018)

| Phase | Footprint in `±40 NM` (`km²`) | Regime 1 (`ΔP` / Rel) | Regime 2 (`ΔP` / Rel) | Regime 3 (`ΔP` / Rel) |
|---|---:|---:|---:|---:|
| **Phase 1** *(Pre-contract Feb 2025, unpublished)* | `1,888.9` | `0.000 pp` (`0.00%`) | **`0.680 pp` (`2.90%`)** | `0.543 pp` (`1.50%`) |
| **Phase 2** *(Official Mar 2025)* | `2,128.8` | `0.000 pp` (`0.00%`) | `0.005 pp` (`0.02%`) | `0.782 pp` (`2.16%`) |
| **Phase 3** *(Official Dec 2025–Jan 2026)* | `2,473.6` | `0.000 pp` (`0.00%`) | `0.027 pp` (`0.11%`) | **`2.118 pp` (`5.86%`)** |
| **Phase 4** *(Ongoing Dec 2026)* | `3,358.8` | `0.000 pp` (`0.00%`) | `0.249 pp` (`1.06%`) | `0.661 pp` (`1.83%`) |

---

## 4. Updated Top 5 Post-2026 Residual `0.25° × 5 NM` Cells (`all_1234_r5p5`)

### Regime 1: Zero-Loiter Autopilot (`P_unfound = 22.73%`, Unchanged — `0%` Armada)

| Post-2026 Rank | Post-2018 Rank | Center `(Lat, Lon)` | Offset (`NM`) | Armada Cov | `POD` (`2018 → 2026`) | **Residual Share** | Search Status |
|---:|---:|---|---:|---:|---:|---:|---|
| **#1** | `#1` | **`-37.375°, 89.092°E`** | `-7.5` | `0.0%` | `0.661 → 0.661` | **`7.11%`** | Searched w/ Terrain Holidays (ATSB, holiday 23%) (0% Armada) |
| **#2** | `#2` | **`-37.375°, 89.266°E`** | `-2.5` | `0.0%` | `0.803 → 0.803` | **`5.28%`** | Cleanly Searched (ATSB) (0% Armada) |
| **#3** | `#3` | **`-37.375°, 89.440°E`** | `+2.5` | `0.0%` | `0.805 → 0.805` | **`5.23%`** | Cleanly Searched (ATSB) (0% Armada) |
| **#4** | `#4` | **`-37.375°, 89.612°E`** | `+7.5` | `0.0%` | `0.786 → 0.786` | **`4.50%`** | Cleanly Searched (ATSB) (0% Armada) |
| **#5** | `#5` | **`-37.625°, 88.665°E`** | `-7.5` | `0.0%` | `0.682 → 0.682` | **`4.38%`** | Searched w/ Terrain Holidays (ATSB, holiday 22%) (0% Armada) |

### Regime 2: Late-FMT / `IGOGU` Hold `0–35 min` (`P_unfound = 22.47%` all-phases / `23.40%` official-only)

| Post-2026 Rank | Post-2018 Rank | Center `(Lat, Lon)` | Offset (`NM`) | Armada Cov | `POD` (`2018 → 2026`) | **Residual Share** | Search Status |
|---:|---:|---|---:|---:|---:|---:|---|
| **#1** | `#1` | **`-34.625°, 93.549°E`** | `+7.5` | `24.3%` *(P1 only)* | `0.620 → 0.680` | **`2.16%`** | Searched w/ Terrain Holidays (ATSB, holiday 26%) + Phase 1 (24%) |
| **#2** | `#2` | **`-34.125°, 94.303°E`** | `+12.5` | `0.0%` | `0.511 → 0.511` | **`2.13%`** | Partially Searched (ATSB 63%, gap 37%) (0% Armada) |
| **#3** | `#3` | **`-34.125°, 94.019°E`** | `+2.5` | `0.0%` | `0.767 → 0.767` | **`2.11%`** | Searched w/ Terrain Holidays (ATSB, holiday 8%) (0% Armada) |
| **#4** | `#4` | **`-34.125°, 93.877°E`** | `-2.5` | `0.0%` | `0.768 → 0.768` | **`2.10%`** | Searched w/ Terrain Holidays (ATSB, holiday 6%) (0% Armada) |
| **#5** | `#5` | **`-34.625°, 93.403°E`** | `+2.5` | `0.0%` | `0.760 → 0.760` | **`2.07%`** | Searched w/ Terrain Holidays (ATSB, holiday 9%) (0% Armada) |

### Regime 3: Controlled Glide / BER-Corruption Edge Case (`σ = 45 NM`, `P_unfound = 32.12%` in corridor)

| Post-2026 Rank | Post-2018 Rank | Center `(Lat, Lon)` | Offset (`NM`) | Armada Cov | `POD` (`2018 → 2026`) | **Residual Share** | Search Status |
|---:|---:|---|---:|---:|---:|---:|---|
| **#1** | `#1` | **`-34.375°, 92.696°E`** | `-32.5` | `0.0%` | `0.005 → 0.005` | **`1.85%`** | Unsearched (Class A) (0% Armada) |
| **#2** | `#2` | **`-34.125°, 93.014°E`** | `-32.5` | `0.0%` | `0.000 → 0.000` | **`1.81%`** | Unsearched (Class A) (0% Armada) |
| **#3** | `#3` | **`-34.625°, 92.371°E`** | `-32.5` | `0.0%` | `0.001 → 0.001` | **`1.72%`** | Unsearched (Class A) (0% Armada) |
| **#4** | `#4` | **`-34.375°, 92.549°E`** | `-37.5` | `0.0%` | `0.000 → 0.000` | **`1.70%`** | Unsearched (Class A) (0% Armada) |
| **#5** | **`#6 ↑`** | **`-34.125°, 92.868°E`** | `-37.5` | `0.0%` | `0.000 → 0.000` | **`1.66%`** | Unsearched (Class A) (0% Armada; old `#5` SE flank cleared by Phase 3) |

---

## 5. Cross-Check of Top-10 Steep-Slope Holidays (`MH370-H01..H10`) & Claude's `S34_35` `L1`/`L2` Blank Lanes

| Target ID | Hypothesis | 7th-Arc Offset | Phase 1 (Pre-Contract) | Official P2+P3 (`7,571 km²`) | Phase 4 (Dec 2026) | All P1–P4 (`r=3 / 5.5 / 8 km`) | Min Dist to Official P2+P3 | Claude `L1` BBox Overlap | Post-2026 Status |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **`MH370-H01`** | Fork A | `13.1 NM E` | `1.5%` | **`0.0%`** | `0.0%` | `0.0 / 1.5 / 18.3%` | `22.8 km` | `0.0%` | **Untouched by official/P4** (`1.5%` P1 edge graze at `r=5.5`) |
| **`MH370-H02`** | Fork A | `4.2 NM W` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `64.4 km` | `0.0%` | **100% UNTOUCHED BY ALL ARMADA** |
| **`MH370-H03`** | Fork A | `18.3 NM W` | `0.0%` | **`0.0%`** | `44.1%` | `29.9 / 44.1 / 58.0%` | `91.0 km` | `0.0%` | Partial Phase 4 Dec 2026 (`~138 km²` western gap still open) |
| **`MH370-H04`** | Fork A | `18.0 NM W` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `92.0 km` | `21.3%` | **100% UNTOUCHED BY ALL ARMADA** (abuts SW end of `L1`) |
| **`MH370-H05`** | Diamantina | `9.8 NM W` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `336.9 km` | `0.0%` | **100% UNTOUCHED BY ALL ARMADA** |
| **`MH370-H06`** | Fork A | `13.7 NM E` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `24.4 km` | `0.0%` | **100% UNTOUCHED BY ALL ARMADA** |
| **`MH370-H07`** | Fork A | `0.6 NM W` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `65.4 km` | `0.0%` | **100% UNTOUCHED BY ALL ARMADA** |
| **`MH370-H08`** | Fork A | `8.7 NM E` | `0.5%` | **`0.0%`** | `0.0%` | `0.0 / 0.5 / 16.4%` | `39.4 km` | `0.0%` | **Untouched by official/P4** (`0.5%` P1 edge graze at `r=5.5`) |
| **`MH370-H09`** | Diamantina | `6.3 NM W` | **`0.0%`** | **`0.0%`** | **`0.0%`** | **`0.0 / 0.0 / 0.0%`** | `283.3 km` | `0.0%` | **100% UNTOUCHED BY ALL ARMADA** |
| **`MH370-H10`** | Fork A | `15.7 NM W` | `50.2%` | **`0.0%`** | `0.0%` | `38.4 / 50.2 / 72.0%` | `86.5 km` | **`100.0%`** | Pre-contract Feb 2025 infill only (`0%` official/P4; inside `L1`) |

**Cross-Check with Claude's `s34_35_coverage` (`R4 PASS`):**
- Both `L1` (`359 km²`, `34.60°S, 92.98°E`) and `L2` (`52 km²`, `34.48°S, 93.30°E`) have **`0.0%` overlap** with Official Phases 2 and 3 (closest official dwell is `> 60 km` from the actual diagonal polygons; `43–77 km` from their axis-aligned bounding boxes).
- Only **unpublished pre-contract Phase 1 (Feb 23–28, 2025)** entered `L1` (`23.2%` bbox overlap at `r=5.5 km`, `0.0 km` min dist) and `L2` (`53.5%` bbox overlap, `0.0 km` min dist), directly explaining `MH370-H10`'s `50.2%` Phase 1 overlap, while **`MH370-H04`** (`84.1 km²` unsearched OI Site-Box gap abutting `L1`'s SW end) remains **`100.0%` untouched across all four phases**.
