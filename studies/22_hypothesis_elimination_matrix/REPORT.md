# MH370 Comprehensive Alternative-Hypothesis Falsification Matrix (9 Hypotheses × 9 Independent Physical Constraints)

**Generated (UTC):** `2026-12-14T19:30:08Z`
**Upstream Datasets Synthesized:** `15` real-data studies (`01..14` Wave 1–2 Swarm + `mh370_ulich_viirs_dnb_light` + live Ashton 2015 / Holland 2017 Inmarsat 3F1 forward model).

---

## Executive Summary: Master 9-Constraint Elimination Matrix

Legend: **PASS** = quantitatively consistent; **COND** = conditional / requires auxiliary assumption or carries statistical caution; **FAIL** = quantitatively falsified (`σ`, `log10 BF`, or physical impossibility).

| Hypothesis | Verdict | (1) Arcs 2–7 BTO | (2) Cruise+18:39 BFO | (3) 00:19Z Dive BFO | (4) NCEP Fuel | (5) Debris Drift | (6) Barnacle SST | (7) WSPR Placebo | (8) Seismic/SOFAR | (9) Sonar Holidays | Tally (P/C/F) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **H-A**: Fork A (34.5°S–35.6°S) via IGOGU Hold + Steep-Slope Holiday | **SURVIVOR #1** | ✅ PASS<br>`RMS 27.0–29.3 µs` | ✅ PASS<br>`RMS 3.72–4.36 Hz` | ✅ PASS<br>`log10 BF = +428.5` | ✅ PASS<br>`Margin -30 to +11 kg` | ✅ PASS<br>`#1 MAP 34.5°S (P=24.0%)` | ✅ PASS<br>`SST 19.9–18.2°C` | ✅ PASS<br>`Null (p=1.00)` | ✅ PASS<br>`Null (<12.2 t TNT)` | ✅ PASS<br>`2236 km² hol. + 6838 km² uns.` | `9/0/0` |
| **H-B**: Zero-Loiter Diamantina (37.18°S–37.75°S) + #1 Scarp Holiday | **SURVIVOR #2** | ✅ PASS<br>`RMS 27.5 µs (χ²=5.39)` | ✅ PASS<br>`RMS 4.59 Hz (18:39Z -3.5 Hz)` | ✅ PASS<br>`log10 BF = +428.5` | ✅ PASS<br>`Margin +10.6 kg (FL325)` | ⚠️ COND<br>`SODA P=9.1% (BF 0.35×)` | ⚠️ COND<br>`SST 17.0°C (LR 0.07× @0d)` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`Open to HA01/HA08s (ΔTL 0.22 dB)` | ✅ PASS<br>`388 km² scarp (POD 0.186)` | `7/2/0` |
| **H-C**: Ulich & Bodin (2026) 18:55Z VIIRS Pixel → 37.36°S | **CONDITIONAL (OVERLAPS H-B; LEE CAUTION)** | ✅ PASS<br>`χ²_BTO=6.47 (χ²_red=1.11)` | ✅ PASS<br>`χ²_BFO=2.38 (5 arcs)` | ✅ PASS<br>`log10 BF = +428.5` | ✅ PASS<br>`Burn 36496 kg (<41.5t)` | ⚠️ COND<br>`SODA P=9.1% (same as H-B)` | ⚠️ COND<br>`SST 16.5°C (needs ≥14–21d lag)` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`Consistent with IRIS null` | ⚠️ COND<br>`Inside ATSB Ph1 (1961 km² hol.)` | `6/3/0` |
| **H-D**: Godfrey WSPRnet (29.1°S–30.0°S / 33.177°S) | **FALSIFIED** | ❌ FAIL<br>`29°S straight RMS 670 µs (χ²=3189)` | ❌ FAIL<br>`29°S straight RMS 23.5 Hz (χ²=210)` | ⚠️ COND<br>`Dive OK; 33.177°S off-arc glide FALSIFIED` | ❌ FAIL<br>`Needs 72 min loiter (+5456 kg excess)` | ⚠️ COND<br>`29–30°S P=6.0% (33.5°S 14.9%)` | ✅ PASS<br>`SST 22.0°C (29.5°S) / 20.6°C (33°S)` | ❌ FAIL<br>`Box p=0.875; Track p=0.475` | ✅ PASS<br>`Null (non-discriminating)` | ⚠️ COND<br>`29–30°S: 12 km² hol.; 33–34°S: 747 km²` | `2/3/4` |
| **H-E**: Broken Ridge 31.8°S–32.2°S SOFAR Corridor | **FALSIFIED** | ❌ FAIL<br>`Straight RMS 473 µs (χ²=1592)` | ❌ FAIL<br>`Straight RMS 23.4 Hz (χ²=206)` | ✅ PASS<br>`log10 BF = +428.5` | ❌ FAIL<br>`Needs 50 min loiter (+4821 kg)` | ✅ PASS<br>`SODA P=11.9%` | ✅ PASS<br>`SST 20.41°C` | ✅ PASS<br>`Null (non-discriminating)` | ❌ FAIL<br>`Dual blackout 0/9 (SELF-FALSIFIED)` | ✅ PASS<br>`140 km² hol. (48.2° max)` | `5/0/4` |
| **H-F**: Christmas Island / Northern SIO (25°S–28°S) | **FALSIFIED** | ❌ FAIL<br>`26.5°S straight RMS 1354 µs (χ²=13084)` | ❌ FAIL<br>`Worse than 29°S (>23.5 Hz, >14σ)` | ✅ PASS<br>`log10 BF = +428.5` | ❌ FAIL<br>`Needs ~90 min loiter (GS 353 kt)` | ❌ FAIL<br>`SODA P=1.31% (BF 0.07× @28°S)` | ❌ FAIL<br>`SST 23.3–23.9°C (too warm)` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`45114 km² unsearched (78%)` | `4/0/5` |
| **H-G**: Piloted Controlled Glide (+50 to +115 NM East, Blelly/Marchand) | **FALSIFIED** | ✅ PASS<br>`Crosses Arcs 2–7 on schedule` | ✅ PASS<br>`Cruise BFOs match pre-00:19Z` | ❌ FAIL<br>`log10 BF = -428.5 (-147.5 @±30 Hz)` | ⚠️ COND<br>`Max L/D=19 glide 109–123 NM` | ✅ PASS<br>`Drift insensitive to ±100 NM E/W` | ✅ PASS<br>`SST insensitive to ±100 NM E/W` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`Gentle ditching < detection floor` | ✅ PASS<br>`100% unsearched > +40 NM East` | `7/1/1` |
| **H-H**: Northern Route (Central Asia / Kazakhstan) | **FALSIFIED** | ⚠️ COND<br>`GC RMS 162 µs (curved path fits)` | ❌ FAIL<br>`ΔBFO -8.1 vs +141.0 Hz (30.2σ)` | ❌ FAIL<br>`Landlocked / opposite-hemisphere Doppler` | ⚠️ COND<br>`Range ~2,800 NM feasible (~469 kt)` | ❌ FAIL<br>`0.0% (20+ confirmed SIO debris items)` | ❌ FAIL<br>`0.0% (pelagic Lepas marine barnacles)` | ✅ PASS<br>`Null (non-discriminating)` | ⚠️ COND<br>`Overland crash would trigger local seismic/radar` | ❌ FAIL<br>`N/A (overland / non-marine)` | `1/3/5` |
| **H-I**: Vincent Lyne 'Penang Hole' (~33°S, 101°E, Broken Ridge 6,000 m) | **FALSIFIED** | ❌ FAIL<br>`+2188 µs (+50.9σ); 221–287 NM E` | ⚠️ COND<br>`Pre-00:19Z track could reach 31–33°S with loiter` | ❌ FAIL<br>`log10 BF = -428.5 (requires controlled glide)` | ❌ FAIL<br>`Needs 221–287 NM glide (1.80×–2.34× max)` | ✅ PASS<br>`33°S band P=14.9%` | ✅ PASS<br>`SST 20.65°C` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`Null (non-discriminating)` | ✅ PASS<br>`100% unsearched (>220 NM E of 7th Arc)` | `5/1/3` |

---

## Key Live Physics Falsifications (Computed Directly from Ashton 2015 / Inmarsat 3F1 Ephemeris)

### 1. H-H: Northern Route (Central Asia / Kazakhstan) — Opposite-Sign BFO Falsification
- Best-fit northbound great-circle from MEKAR (`6.50°N, 96.50°E`, `18:22:12Z`) ends at **`45.14°N, 66.59°E`** (`init_track=331.02°`, `GS=469.3 kt`).
- **Exact `ΔBFO` Sign Reversal (`19:41Z → 00:11Z`):** Observed BFO rises **`+141.0 Hz`** (`111 → 252 Hz`), whereas the northbound trajectory predicts **`-8.1 Hz`** (`184.3 → 176.2 Hz`) because Inmarsat 3F1's southward motion (`v_z < 0`) moves *away* from a Northern-Hemisphere aircraft.
- **Statistical Rejection:** Even allowing an arbitrary free BFO bias offset, Arcs 2–6 cruise BFO residuals give **`RMS = 53.0 Hz`**, **`χ² = 912.4` (`30.2σ`, `log10 BF = -196.8`)**. With calibrated bias across all 7 points incl. `18:39Z`: **`χ² = 1244.5` (`35.3σ`, `log10 BF = -268.9`)**.
- Independently falsified by **20+ confirmed 9M-MRO marine debris items** (including *Lepas* barnacles on the Réunion flaperon) that cannot originate from landlocked Kazakhstan.

### 2. H-I: Vincent Lyne 'Penang Hole' (`33.0°S, 101.0°E`, Broken Ridge `6,000 m`) — Off-Arc BTO & Aerodynamic Range Falsification
- At `33.0°S`, the exact 7th Arc (`00:19:29Z`) lies at **`95.302°E`** — placing `(33.0°S, 101.0°E)` **`286.9 NM` due East of the 7th Arc**.
- Even measuring to the **closest point anywhere on the 7th Arc** (`30.76°S, 97.560°E`), the hole is **`221.0 NM` away**.
- **7th-Arc BTO Violation:** At `(33.0°S, 101.0°E, FL350)`, predicted `00:19:29Z` BTO is **`20588.0 µs`** vs observed **`18400.0 µs`** → **`+2188.0 µs` (`+50.9σ`)**.
- **Aerodynamic Unpowered Glide Violation:** After `00:19:29Z` fuel exhaustion on the 7th Arc, the maximum B777-200ER unpowered glide (`FL350, L/D=19`, Study 08) is **`109.4 NM` still air / `122.8 NM` downwind** (`136.8 NM` from `FL390`). Reaching `(33.0°S, 101.0°E)` requires **`1.80×–2.34×` the maximum possible glide range**, AND controlled gliding is independently falsified by `00:19Z` BFO (`log10 BF = -428.5`).

### 3. H-F: Christmas Island / Northern SIO (`25°S–28°S`) — Multi-Constraint Collapse
- Reference point `26.5°S, 100.956°E` is only **`1998.3 NM`** from MEKAR (`req_GS = 353.2 kt`), violating straight-cruise Arcs 2–7 BTO by **`1354.2 µs`** (`χ² = 13084.0`) and requiring **`~90 min` of loiter** to exhaust fuel at `00:19Z`.
- Simultaneously falsified by **NOAA OISST (SST 23.3–23.9°C (too warm))** and **SODA debris drift (SODA P=1.31% (BF 0.07× @28°S); Study 14 posterior = `0.0%`)**.

---

## Detailed Per-Hypothesis Forensic Dossiers

### H-A: Fork A (34.5°S–35.6°S) via IGOGU Hold + Steep-Slope Holiday
- **Region:** `34.5°S–35.6°S, ±20 NM of 7th Arc` | **Verdict:** **`SURVIVOR #1`** | **Tally:** `9 PASS / 0 CONDITIONAL / 0 FALSIFIED`
- **Bayesian Posterior Context:** Regime 2: 37.4% (34–36°S = 60.3%)
  - **Arcs 2–7 BTO** — `PASS` (`RMS 27.0–29.3 µs`): Family 2 hold near IGOGU fits all 7 BTO arcs (35.6°S GC: 27.0 µs; 35.0°S: 28.1 µs; 34.5°S: 29.3 µs). *(Sources: 10)*
  - **Arcs 2–6 + 18:39Z BFO** — `PASS` (`RMS 3.72–4.36 Hz`): Passes all 7 cruise BFOs incl. 18:39:58Z (-1.05 to +6.39 Hz), beating 37.36°S zero-loiter (4.59 Hz). *(Sources: 10)*
  - **00:19Z OCXO/Dive BFO** — `PASS` (`log10 BF = +428.5`): Steep accelerating dive (-0.66g, -14.9k..-18.5k fpm) keeps impact within ±20 NM of 7th Arc (beats glide by +428.5, +147.5 at ±30 Hz). *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `PASS` (`Margin -30 to +11 kg`): Real NCEP R1 winds reconciled via 27.5–37.9 min IGOGU holding loop at FL326–329 M0.81–0.82 (00:19Z exhaustion). *(Sources: 08, 10)*
  - **Multi-Item Debris Drift** — `PASS` (`#1 MAP 34.5°S (P=24.0%)`): Drift-only SODA P=17.3%; Joint SODA+SST MAP jumps to 34.5°S (P=24.0%). *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `PASS` (`SST 19.9–18.2°C`): Exact match to Lepas 18–22°C larval thermal window at lag=0d (34.5°S Mar 2014 OISST = 19.91°C; SST-only MAP = -34.5°). *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (p=1.00)`): Does not rely on WSPR; blind placebo audit confirms WSPR is non-discriminating across all tracks (p > 0.05). *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Null (<12.2 t TNT)`): Consistent with IRIS 14-station null (P-stack 1.289, T-stack 1.225; 5σ island limit ~5–13× B777 KE). *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `PASS` (`2236 km² hol. + 6838 km² uns.`): Only 66.0% cleanly cleared; includes 100% unsearched OI box pocket MH370-H04 (84.1 km²). *(Sources: 04, 11)*

### H-B: Zero-Loiter Diamantina (37.18°S–37.75°S) + #1 Scarp Holiday
- **Region:** `37.18°S–37.75°S, incl. -37.650, 88.529` | **Verdict:** **`SURVIVOR #2`** | **Tally:** `7 PASS / 2 CONDITIONAL / 0 FALSIFIED`
- **Bayesian Posterior Context:** Regime 1: 69.3% (Regime 2: 5.8%)
  - **Arcs 2–7 BTO** — `PASS` (`RMS 27.5 µs (χ²=5.39)`): Zero-loiter const_true_track from 18:40Z FMT hits 37.36°S with BTO RMS 27.5 µs across Arcs 2–7. *(Sources: 08, 10)*
  - **Arcs 2–6 + 18:39Z BFO** — `PASS` (`RMS 4.59 Hz (18:39Z -3.5 Hz)`): Fits all 7 cruise BFOs (χ²=7.97) with zero loiter or late-FMT maneuver. *(Sources: 08, 10)*
  - **00:19Z OCXO/Dive BFO** — `PASS` (`log10 BF = +428.5`): Steep uncontrolled dive (-0.66g) keeps wreckage near 7th Arc inside Diamantina scarp cluster. *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `PASS` (`Margin +10.6 kg (FL325)`): Northern edge of straight-cruise NCEP fuel envelope (37.18°S–39.55°S) with ~0 kg margin at 00:19Z. *(Sources: 08, 10)*
  - **Multi-Item Debris Drift** — `CONDITIONAL` (`SODA P=9.1% (BF 0.35×)`): Drift-only SODA P=9.1% (log10 BF vs 35°S = -0.46); plausible but disfavored vs 34.5°S. *(Sources: 06, 12)*
  - **NOAA OISST Barnacle SST** — `CONDITIONAL` (`SST 17.0°C (LR 0.07× @0d)`): Mar 8 OISST is 16.5–17.0°C (<18°C floor); requires ≥14–21d colonization lag drifting north (lag=21d adv SST 18.3°C, joint penalty 4.3×–6.6× vs Fork A). *(Sources: 06, 12)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): Does not rely on WSPR; WSPR placebo audit is null across all tracks. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Open to HA01/HA08s (ΔTL 0.22 dB)`): Consistent with IRIS 14-station null; wide open to HA01 (ΔTL 0.22 dB) & HA08s (no bathymetric shadow needed since B777 impact is below detection floor). *(Sources: 03, 12)*
  - **Sonar Unsearched/Holidays** — `PASS` (`388 km² scarp (POD 0.186)`): #1 Diamantina scarp (61.2° max slope, Deep Tow POD=0.186, AUV infill only 0.10%); 37–38°S has 1961 km² holidays. *(Sources: 04, 11, 12)*

### H-C: Ulich & Bodin (2026) 18:55Z VIIRS Pixel → 37.36°S
- **Region:** `5.357°N, 94.208°E (18:55Z) → 37.36°S, 89.53°E` | **Verdict:** **`CONDITIONAL (OVERLAPS H-B; LEE CAUTION)`** | **Tally:** `6 PASS / 3 CONDITIONAL / 0 FALSIFIED`
- **Bayesian Posterior Context:** Maps onto H-B (37.36°S); VIIRS P_LEE = 12.6%–48.9%
  - **Arcs 2–7 BTO** — `PASS` (`χ²_BTO=6.47 (χ²_red=1.11)`): From 38k ft parallax fix (5.357°N, 94.208°E), TT=185.84° M0.828 fits Arcs 2–7 BTO (χ²_red=1.11, 8 DOF). *(Sources: ulich)*
  - **Arcs 2–6 + 18:39Z BFO** — `PASS` (`χ²_BFO=2.38 (5 arcs)`): Matches Arcs 2–6 BFO cleanly; 18:22→18:55Z leg requires ~14 min NW continuation + ~18:36Z FMT. *(Sources: ulich)*
  - **00:19Z OCXO/Dive BFO** — `PASS` (`log10 BF = +428.5`): Impacts near 37.36°S, 89.53°E on 7th Arc; compatible with steep 00:19Z dive. *(Sources: 05, ulich)*
  - **Real NCEP Fuel Endurance** — `PASS` (`Burn 36496 kg (<41.5t)`): 4D NCEP R2 wind-coupled burn 36496 kg from 18:22Z; exact physical overlap with H-B (37.36°S). *(Sources: 08, ulich)*
  - **Multi-Item Debris Drift** — `CONDITIONAL` (`SODA P=9.1% (same as H-B)`): Shares H-B's 37.36°S 7th-Arc endpoint: plausible but disfavored vs Fork A (34.5°S). *(Sources: 06, 12)*
  - **NOAA OISST Barnacle SST** — `CONDITIONAL` (`SST 16.5°C (needs ≥14–21d lag)`): Identical thermal tension to H-B (37.36°S Mar 8 OISST 16.5°C). Optical pixel itself has P_LEE=12.6%–48.9% (14 moonless nights, 92 optical-PSF background sources). *(Sources: 06, 12, ulich)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): Does not rely on WSPR; note VIIRS itself requires ADS-B/ATC traffic exclusion due to 12.6%–48.9% LEE. *(Sources: 13, ulich)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Consistent with IRIS null`): Consistent with IRIS 14-station null and open acoustic path from 37.36°S. *(Sources: 03, 12)*
  - **Sonar Unsearched/Holidays** — `CONDITIONAL` (`Inside ATSB Ph1 (1961 km² hol.)`): 37.36°S, 89.53°E lies inside ATSB Phase-1 sonar swath; requires hiding in nearby Diamantina scarp holidays (H-B) or steep-slope shadow. *(Sources: 04, 12, ulich)*

### H-D: Godfrey WSPRnet (29.1°S–30.0°S / 33.177°S)
- **Region:** `29.1°S–30.0°S & 33.177°S, 100.278°E` | **Verdict:** **`FALSIFIED`** | **Tally:** `2 PASS / 3 CONDITIONAL / 4 FALSIFIED`
- **Bayesian Posterior Context:** 29–30°S: 0.0% (R1 & R2); 33–34°S: 0.0% (R1), 12.8% (R2, non-WSPR)
  - **Arcs 2–7 BTO** — `FALSIFIED` (`29°S straight RMS 670 µs (χ²=3189)`): Direct flight to 29°S–30°S violates Arcs 2–7 BTO by 670 µs (56σ) unless an ad-hoc 72 min loiter is invented. *(Sources: 08)*
  - **Arcs 2–6 + 18:39Z BFO** — `FALSIFIED` (`29°S straight RMS 23.5 Hz (χ²=210)`): Straight-track BFO fails at 14.5σ; 29°S–30°S GridSat IR anomaly also falsified by 21:00Z pre-event causality. *(Sources: 01, 08)*
  - **00:19Z OCXO/Dive BFO** — `CONDITIONAL` (`Dive OK; 33.177°S off-arc glide FALSIFIED`): If on 7th Arc, steep dive passes; Godfrey's piloted holding/glide claim is falsified by 00:19Z BFO (log10 BF = -428.5). *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `FALSIFIED` (`Needs 72 min loiter (+5456 kg excess)`): 29°S requires M0.661 (below cruise envelope) or 72 min unmotivated loiter to burn +5456 kg excess fuel. *(Sources: 08)*
  - **Multi-Item Debris Drift** — `CONDITIONAL` (`29–30°S P=6.0% (33.5°S 14.9%)`): 29°S–30°S has low drift probability (6.0%, BF 0.24× vs 35°S); 33.2°S is drift-compatible. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `PASS` (`SST 22.0°C (29.5°S) / 20.6°C (33°S)`): SST at 29.5°S–33.2°S (20.9–22.0°C) is near upper edge / inside 18–22°C barnacle range. *(Sources: 06)*
  - **WSPR Placebo Test** — `FALSIFIED` (`Box p=0.875; Track p=0.475`): 873,362 real spots (8 nights): Mar 8 |ΔSNR|≥3 dB (33.9%) LOWER than placebo (40.9%); Godfrey track scores BELOW random shifted null tracks (p=0.475, 0/4 tracks p<0.05). *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Null (non-discriminating)`): Consistent with IRIS 14-station null. *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `CONDITIONAL` (`29–30°S: 12 km² hol.; 33–34°S: 747 km²`): 29°S–30°S is mostly flat (12 km² holidays); 33.177°S is ~28 NM east of 7th Arc (outside steep dive footprint). *(Sources: 04, 14)*

### H-E: Broken Ridge 31.8°S–32.2°S SOFAR Corridor
- **Region:** `31.8°S–32.2°S, ±40 NM of 7th Arc` | **Verdict:** **`FALSIFIED`** | **Tally:** `5 PASS / 0 CONDITIONAL / 4 FALSIFIED`
- **Bayesian Posterior Context:** R1: 0.0%; R2: 0.06% (<0.06%)
  - **Arcs 2–7 BTO** — `FALSIFIED` (`Straight RMS 473 µs (χ²=1592)`): Without a ~50 min loiter, straight cruise to 32.0°S fails Arcs 2–7 BTO by 473 µs (40σ). *(Sources: 08)*
  - **Arcs 2–6 + 18:39Z BFO** — `FALSIFIED` (`Straight RMS 23.4 Hz (χ²=206)`): Straight cruise BFO fails at 14.4σ without ~50–60 min loiter. *(Sources: 08)*
  - **00:19Z OCXO/Dive BFO** — `PASS` (`log10 BF = +428.5`): Steep dive on 7th Arc is compatible with 00:19Z BFO. *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `FALSIFIED` (`Needs 50 min loiter (+4821 kg)`): Requires M0.716 (sub-cruise) or ~50 min loiter to burn +4821 kg excess fuel under real NCEP winds. *(Sources: 08)*
  - **Multi-Item Debris Drift** — `PASS` (`SODA P=11.9%`): Drift-only P=9.9%, Joint SODA+SST P=11.9%. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `PASS` (`SST 20.41°C`): Mar 2014 OISST at 32.0°S (20.41°C) lies inside 18–22°C Lepas window. *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): Does not rely on WSPR. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `FALSIFIED` (`Dual blackout 0/9 (SELF-FALSIFIED)`): GMRT 104 m audit self-falsified dual-station ≥20 dB blackout (0/9 unclipped; earlier result was ETOPO1 -175 m error). Only single-station HA08s shadow survives (2/9). *(Sources: 02, 03)*
  - **Sonar Unsearched/Holidays** — `PASS` (`140 km² hol. (48.2° max)`): Real Broken Ridge scarps up to 48.2° (2226 km² unsearched), though OI 2018 + Armada 2025/2026 heavily traversed it. *(Sources: 02, 04)*

### H-F: Christmas Island / Northern SIO (25°S–28°S)
- **Region:** `25.0°S–28.0°S, 100°E–103°E` | **Verdict:** **`FALSIFIED`** | **Tally:** `4 PASS / 0 CONDITIONAL / 5 FALSIFIED`
- **Bayesian Posterior Context:** 0.0% (R1 & R2)
  - **Arcs 2–7 BTO** — `FALSIFIED` (`26.5°S straight RMS 1354 µs (χ²=13084)`): Straight cruise to 26.5°S (1998 NM) violates Arcs 2–7 BTO by 1354 µs (114σ). *(Sources: 08, inmarsat_live)*
  - **Arcs 2–6 + 18:39Z BFO** — `FALSIFIED` (`Worse than 29°S (>23.5 Hz, >14σ)`): Too far north: requires extreme slow flight (~385 kt) or >90 min loiter, incompatible with Arcs 2–6 BFOs. *(Sources: 08, inmarsat_live)*
  - **00:19Z OCXO/Dive BFO** — `PASS` (`log10 BF = +428.5`): 00:19Z steep dive constrains terminal descent rate, not latitude along the 7th Arc. *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `FALSIFIED` (`Needs ~90 min loiter (GS 353 kt)`): Only 1998 NM from MEKAR: requires ~90 min loiter (or sub-stall ~385 kt) to exhaust 37.5t fuel at 00:19Z. *(Sources: 08, inmarsat_live)*
  - **Multi-Item Debris Drift** — `FALSIFIED` (`SODA P=1.31% (BF 0.07× @28°S)`): 25°S–28°S carries only 1.31% drift-only SODA mass (log10 BF at 28°S = -1.17); too far north for Réunion/SE Africa arrival timing. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `FALSIFIED` (`SST 23.3–23.9°C (too warm)`): Mar 2014 OISST is 23.3–23.9°C (above 18–22°C Lepas window; joint SODA+SST 25–28°S P=0.69%). *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): WSPR is non-discriminating. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Null (non-discriminating)`): Consistent with IRIS 14-station null. *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `PASS` (`45114 km² unsearched (78%)`): Mostly unsearched flat abyssal plain (77.8% of 25°S–28°S unsearched), but already killed by BTO/fuel/drift/SST. *(Sources: 04)*

### H-G: Piloted Controlled Glide (+50 to +115 NM East, Blelly/Marchand)
- **Region:** `33°S–36°S, +50 to +115 NM East of 7th Arc` | **Verdict:** **`FALSIFIED`** | **Tally:** `7 PASS / 1 CONDITIONAL / 1 FALSIFIED`
- **Bayesian Posterior Context:** R3 (only if 00:19:37 BFO discarded): out-of-corridor tail 37.4%; FALSIFIED by 00:19Z BFO
  - **Arcs 2–7 BTO** — `PASS` (`Crosses Arcs 2–7 on schedule`): Glide begins *after* 00:19:29Z Arc 7 ping, so pre-exhaustion Arcs 2–7 BTO can match Fork A or Zero-Loiter. *(Sources: 08, 10)*
  - **Arcs 2–6 + 18:39Z BFO** — `PASS` (`Cruise BFOs match pre-00:19Z`): Pre-exhaustion cruise BFOs (18:39Z–00:11Z) are identical to the corresponding 7th-Arc crossing track. *(Sources: 08, 10)*
  - **00:19Z OCXO/Dive BFO** — `FALSIFIED` (`log10 BF = -428.5 (-147.5 @±30 Hz)`): All 7 9M-MRO SDU reboots have POSITIVE OCXO drift (+160.8 Hz, τ=95.7 s) which *masks* descent; controlled glide (-1,500..-2,000 fpm) is crushed by log10 BF = -428.5 (single-point caveat: Perth GES raw BER/C/N0 on 00:19:37 -2 Hz). *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `CONDITIONAL` (`Max L/D=19 glide 109–123 NM`): Aerodynamically reachable from FL350 (109 NM still air, 123–124 NM downwind at L/D=19), but requires conscious pilot + surviving 00:19Z BFO. *(Sources: 08)*
  - **Multi-Item Debris Drift** — `PASS` (`Drift insensitive to ±100 NM E/W`): Indian Ocean drift is insensitive to a +50..+115 NM eastward offset at 34°S–36°S. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `PASS` (`SST insensitive to ±100 NM E/W`): OISST at 34°S–36°S (+50..+115 NM E) remains in 18–22°C Lepas window. *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): WSPR is non-discriminating. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Gentle ditching < detection floor`): Consistent with IRIS 14-station null. *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `PASS` (`100% unsearched > +40 NM East`): Everything > +40 NM east of 7th Arc is completely unsearched by ATSB/OI, but requires invalidating the 00:19:37Z BFO (-2 Hz) signal. *(Sources: 04, 05, 14)*

### H-H: Northern Route (Central Asia / Kazakhstan)
- **Region:** `~45.1°N, 66.6°E (Kazakhstan)` | **Verdict:** **`FALSIFIED`** | **Tally:** `1 PASS / 3 CONDITIONAL / 5 FALSIFIED`
- **Bayesian Posterior Context:** 0.0% (mathematically excluded by BFO sign & SIO debris)
  - **Arcs 2–7 BTO** — `CONDITIONAL` (`GC RMS 162 µs (curved path fits)`): BTO rings are symmetric N/S of Inmarsat 3F1; simple GC gives 162 µs, and a curved/speed-adjusted northbound route can fit Arcs 2–7 BTO. *(Sources: inmarsat_live)*
  - **Arcs 2–6 + 18:39Z BFO** — `FALSIFIED` (`ΔBFO -8.1 vs +141.0 Hz (30.2σ)`): OPPOSITE SIGN: Observed BFO rises +141.0 Hz (111→252 Hz, 19:41→00:11Z), while northbound predicts -8.1 Hz. Even with free bias, Arcs 2–6 χ²=912.4 (30.2σ, log10 BF=-196.8); fixed-bias all-7 χ²=1244.5 (35.3σ). *(Sources: inmarsat_live, 08)*
  - **00:19Z OCXO/Dive BFO** — `FALSIFIED` (`Landlocked / opposite-hemisphere Doppler`): 00:19Z SDU reboot + steep descent occurred over the Southern Indian Ocean, not Central Asia. *(Sources: 05, inmarsat_live)*
  - **Real NCEP Fuel Endurance** — `CONDITIONAL` (`Range ~2,800 NM feasible (~469 kt)`): Fuel endurance alone could reach Kazakhstan (~2,800 NM), though overflying India/China/Central Asia military radar without detection is implausible. *(Sources: inmarsat_live)*
  - **Multi-Item Debris Drift** — `FALSIFIED` (`0.0% (20+ confirmed SIO debris items)`): Confirmed 9M-MRO flaperon (Réunion) + 20+ MH370 debris items on W Indian Ocean beaches cannot drift from landlocked Kazakhstan. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `FALSIFIED` (`0.0% (pelagic Lepas marine barnacles)`): Pelagic marine Lepas anatifera barnacles on the 9M-MRO flaperon prove oceanic immersion in 18–22°C SIO waters. *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): WSPR is non-discriminating. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `CONDITIONAL` (`Overland crash would trigger local seismic/radar`): SIO IRIS/CTBTO audit does not cover Kazakhstan, but overland B777 impact would be seen by dense regional seismic/ATC networks. *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `FALSIFIED` (`N/A (overland / non-marine)`): Not an underwater sonar-holiday problem; landlocked desert/steppe. *(Sources: 04)*

### H-I: Vincent Lyne 'Penang Hole' (~33°S, 101°E, Broken Ridge 6,000 m)
- **Region:** `33.0°S, 101.0°E (221–287 NM East of 7th Arc)` | **Verdict:** **`FALSIFIED`** | **Tally:** `5 PASS / 1 CONDITIONAL / 3 FALSIFIED`
- **Bayesian Posterior Context:** 0.0% (outside 7th Arc by 221–287 NM; >50σ BTO & >1.9× max glide)
  - **Arcs 2–7 BTO** — `FALSIFIED` (`+2188 µs (+50.9σ); 221–287 NM E`): 7th Arc at 33.0°S is 95.302°E (286.9 NM west of 101°E); closest 7th-Arc point (-30.76°S, 97.560°E) is still 221.0 NM away. BTO at (33°S, 101°E) = 20588 vs 18400 µs (+50.9σ). *(Sources: inmarsat_live, 08)*
  - **Arcs 2–6 + 18:39Z BFO** — `CONDITIONAL` (`Pre-00:19Z track could reach 31–33°S with loiter`): Requires ~50–60 min loiter to reach 31–33°S on Arc 7, then fails catastrophically on post-Arc-7 distance & BTO. *(Sources: 08)*
  - **00:19Z OCXO/Dive BFO** — `FALSIFIED` (`log10 BF = -428.5 (requires controlled glide)`): Lyne's controlled-ditching-into-hole scenario is falsified by 00:19Z BFO accelerating dive (log10 BF = -428.5, -147.5 even at ±30 Hz). *(Sources: 05)*
  - **Real NCEP Fuel Endurance** — `FALSIFIED` (`Needs 221–287 NM glide (1.80×–2.34× max)`): After 00:19:29Z fuel exhaustion on 7th Arc, max B777-200ER unpowered glide (FL350, L/D=19, downwind) is 122.8 NM (136.8 NM from FL390) — physically impossible to reach 221.0–286.9 NM east without fuel. *(Sources: 08, inmarsat_live)*
  - **Multi-Item Debris Drift** — `PASS` (`33°S band P=14.9%`): Latitude ~33°S is drift-compatible, though 101°E is east of the 7th Arc. *(Sources: 06)*
  - **NOAA OISST Barnacle SST** — `PASS` (`SST 20.65°C`): 33°S OISST lies inside the 18–22°C Lepas thermal window. *(Sources: 06)*
  - **WSPR Placebo Test** — `PASS` (`Null (non-discriminating)`): Does not rely on WSPR. *(Sources: 13)*
  - **Seismic/SOFAR Acoustics** — `PASS` (`Null (non-discriminating)`): Consistent with IRIS 14-station null. *(Sources: 03)*
  - **Sonar Unsearched/Holidays** — `PASS` (`100% unsearched (>220 NM E of 7th Arc)`): Unsearched solely because it lies 221–287 NM outside the physically reachable 7th-Arc corridor. *(Sources: 04, inmarsat_live)*

---

## Auxiliary Observational Audits Integrated (Studies 01, 07, 09, 11)
- **Study 01 (`GridSat-B1` IR/WV):** Central 7th Arc (`29°S–37.6°S`) was 81%–100% overcast by marine stratocumulus at `00:19Z` (`0/40` placebo tests significant); `29°S–30°S` anomaly falsified by `21:00Z` pre-event causality.
- **Study 07 (NASA CMR/STAC Catalog):** `0` public `<50 m` optical or SAR scenes over the open-ocean 7th Arc in March 8–26, 2014.
- **Study 09 (MODIS 250 m Oil-Slick Scan):** `0` dark slicks and `0` elongated sheen slicks across `148,299 km²` clear ocean (`33.5°S–38.5°S`, March 8–10, 2014).
- **Study 11 (Top-10 Steep-Slope Holiday Pinpoint):** `10` concrete sonar-holiday targets ready for NCI `iy57` verification across Fork A (`H-A`) and Diamantina (`H-B`).
