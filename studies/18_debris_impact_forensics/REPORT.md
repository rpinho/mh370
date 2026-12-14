# Structural Impact-Energy Forensics of Recovered MH370 Debris vs. Steep Dive & Controlled Ditching

**Workspace:** ``  
**Primary Official Sources:** ATSB *Search and Debris Examination Update* (2 Nov 2016, AE-2014-054); ATSB *The Operational Search for MH370* (Final Report, 3 Oct 2017); BEA / DGA-TA Toulouse *Technical Examination of Item 1 (Flaperon)* (Appendix 1.12A-2); Malaysian ICAO Annex 13 Safety Investigation Team *Safety Investigation Report MH370/01/2018* (2 Jul 2018, Sec. 1.12).  
**Code & Data:** [debris_catalog.py](src/debris_catalog.py), [impact_physics.py](src/impact_physics.py), [bayesian_forensics.py](src/bayesian_forensics.py), [run_analysis.py](src/run_analysis.py), [results.json](results.json).

---

## 1. Executive Verdict

Wave 1 Worker 5 (`05_bfo_ocxo_bayesian`) proved `log10 BF = +428.44` for an accelerating steep dive (`-0.66g`, `-14,916` to `-18,532 fpm`) at `00:19:37 UTC`, leaving **one** technical escape hatch for a controlled ditching (`H2`): hypothetical BER/`C/N0` corruption of the single `00:19:37 UTC` (`-2 Hz`) Perth GES burst.

**Independent physical debris engineering decisively CLOSES that escape hatch — even if `00:19:37 UTC` is 100% discarded, and even if ALL Inmarsat BFO data are set aside:**

1. **Pure Physical Debris Only (ZERO Inmarsat BFO bursts used):**
   - **Primary Balanced Model (Empirical Beta-Binomial `Beta(0.5, 0.5)` calibrated on 14 real jet-airliner water impacts, with disputed flaperon channel dampened 50%):** **`BF = 414.5 : 1` (`log10 BF = +2.617`, `P(H1) = 99.76%` under equal priors)** favoring high-speed steep impact (`H1`) over Vance-style controlled intact ditching (`H2a`).
   - **Full 3-Channel Empirical Model (`E1 + E2 + E3`):** **`BF = 1,383 : 1` (`log10 BF = +3.141`, MC 95% CI `[+2.16, +8.56]`)**.
   - **Flaperon Completely Neutralized (`BF_E3 = 1.0`, using ONLY Pemba retracted flap + cabin interior fragmentation):** **`BF = 124.2 : 1` (`log10 BF = +2.094`, `P(H1) = 99.20%`)** — still Jeffreys-decisive (`> 100:1`).
   - **Adversarial Correlated-Channel + Conservative Expert Sensitivity (`P(E1|H2a) = 5%`, `P(E2|E1, H2a) = 40%`, `BF_E3 = 2.0`):** **`BF = 91.2 : 1` (`log10 BF = +1.960`, `P(H1) = 98.92%`)**.
   - **Honest Nuance vs. `H2b` (ET961-style failed/unconfigured ditching attempt, flaps `0°`, wing-low breakup):** Pure debris alone yields **`BF = 45.5 : 1` (`log10 BF = +1.658`)** under Jeffreys full and **`BF = 5.1 : 1` (`log10 BF = +0.705`)** under correlated conservative bounds — meaning physical debris alone crushes intact ditching (`H2a`) by `~100–1,400×`, while kinematics are needed to decisively separate `H1` from a botched ET961-style `0°`-flap ditching (`H2b`).
2. **Closing the `00:19:37` Escape Hatch (`00:19:37` `-2 Hz` Burst 100% Discarded):**
   - Even if `00:19:37 UTC` (`-2 Hz`) is completely discarded as a hypothetical demodulator glitch, the preceding **`00:19:29 UTC` (`+182 Hz`) Log-on Request ALONE** sits **`-9.26σ`** below a `-2,000 fpm` glide (`+224.23 Hz`) and **`-5.42σ`** below a `-3,000 fpm` glide (`+206.72 Hz`) under the most charitable possible assumption of **zero OCXO overshoot** (`A_ocxo = 0 Hz`), giving **`log10 BF = +6.746`** (`+8.278` with minimal `[0, 25] Hz` OCXO; `+208.96` with `9M-MRO`'s calibrated `18:25 UTC` positive OCXO).
   - **Joint Debris + `00:19:29`-Only BFO (ZERO `00:19:37`):**
     - **vs. `H2a` (Controlled Intact Ditching):** **`log10 BF = +9.363`** (`2.3 × 10^9 : 1`, primary balanced) / **`+8.706`** (`5.1 × 10^8 : 1`, correlated conservative).
     - **vs. `H2b` (ET961-style Unconfigured Ditching Attempt):** **`log10 BF = +7.451`** (`2.8 × 10^7 : 1`, correlated conservative).
3. **Full Joint Synthesis (Debris + Full Worker 5 `00:19:29` & `00:19:37` BFO):** **`log10 BF = +431.06`** (primary) / **`+430.40`** (correlated conservative) — and **`+149.57`** even at `σ(Δf_0) = ±30 Hz`.

---

## 2. Official MH370 Structural Debris Forensic Inventory

Strictly restricted to officially adjudicated items in ATSB (2016/2017), BEA/DGA-TA Appendix 1.12A-2, and Malaysian Safety Investigation Report `MH370/01/2018` Sec. 1.12. *(Post-2018 unverified finds such as the 2022 Madagascar main landing gear trunnion door are excluded from the primary likelihood.)*

| Item | Component | Location & Date | Official Status | Channel | Forensic Measurement & Physical Implication |
|---|---|---|---|---|---|
| **Item 20** (ATSB Part 5) | **Right outboard flap** (inboard section + seal pan) | Pemba Island, Tanzania (2016-06-20) | **Confirmed** (`9M-MRO`) | `E1` Flap Position | Matching witness marks, dents & fractures on two internal aluminum stiffeners inside the seal pan prove the auxiliary support track was **fully inserted** → **flaps fully retracted (`0°`, stowed against wing)** at breakup (ATSB, 2 Nov 2016). |
| **Item 8** | **Left outboard flap** (trailing-edge section) | Île aux Cerfs, Mauritius (2016-05-10) | **Confirmed** (`9M-MRO`) | `E1` Flap Position | Part-number confirmed; high-energy fracture without deployed-flap lower-skin hydrodynamic scooping. |
| **Item 5** | **Cabin interior Door R1 stowage closet panel** | Rodrigues Island, Mauritius (2016-03-30) | **Almost Certain** | `E2` Cabin Breakup | Pressurized passenger-cabin interior honeycomb laminate partition; liberation requires catastrophic surface/breakup rupture of the pressure hull (impossible in an intact US1549-style sink). |
| **Item 11** | **Cabin interior seatback IFE monitor bezel** | Sainte Marie, Madagascar (2016-06-06) | **Highly Likely** (App. 1.12I) | `E2` Cabin Breakup | Passenger-cabin interior IFE housing/trim fragment; independently confirms violent cabin interior disintegration. |
| **Item 1** | **Right wing flaperon** (`~2.0 × 1.0 m`) | Saint-André, Réunion (2015-07-29) | **Confirmed** (`9M-MRO`) | `E3` Flaperon Mode | Clean dual-location fracture of both hinge fittings (leading-edge & lower-surface), serrated progressive trailing-edge delamination, major **upper-surface** crack, relatively intact leading edge, absence of uniform lower-surface ditching crush. DGA-TA noted likely deflected water entry while acknowledging Boeing FEM limitations. |
| **Item 3** | **Right horizontal stabilizer panel** (`"NO STEP"`) | Vilankulo, Mozambique (2016-02-27) | **Almost Certain** | Supporting | Empennage composite honeycomb skin torn free during high-energy breakup. |
| **Items 2, 4, 6** | **Flap track fairing #7; Rolls-Royce Trent 892 cowlings** | Mozambique / Mossel Bay, South Africa (2015–2016) | **Almost Certain** | Supporting | High-energy nacelle and underwing fairing fragmentation across wing, engine, and tail zones. |

---

## 3. First-Principles Boeing 777-200ER (`9M-MRO`) Water-Impact Energetics

For end-of-flight fuel-exhausted mass `m = 174,700 kg`, seawater density `ρ_w = 1,025 kg/m³`, sound speed `c_w = 1,500 m/s`, and reference fuselage skin/honeycomb rupture pressure `P_rupt ≈ 0.30 MPa`:

| Impact Regime | Total Speed (kt) | Sink Rate (fpm) | FPA (°) | Total KE (GJ / kg TNT) | Vertical $q_{w,z}$ (MPa) | $q_{w,z}$ vs US1549 | $q_{w,z} / P_{\text{rupt}}$ | Water-Hammer $P_{wh}$ (MPa) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`H2a` Controlled Ditching** (US1549-like, Flaps 20–30) | `135.0` | `-780` | `3.27°` | `0.421` (`100.7 kg`) | `0.008` | `1.0×` | `0.03×` | `6.09` |
| **`H2b` Unconfigured Ditching** (ET961-like, Flaps `0°`) | `175.0` | `-1,500` | `4.86°` | `0.708` (`169.2 kg`) | `0.030` | `3.7×` | `0.10×` | `11.72` |
| **`H1` Deep Stall** (AF447-like, Flaps `0°`) | `152.0` | `-10,900` | `45.08°` | `0.534` (`127.7 kg`) | `1.571` | **`196.4×`** | **`5.24×`** | `85.13` |
| **`H1b` Steep Dive** (Worker 5 low, Flaps `0°`) | `320.0` | `-14,916` | `27.41°` | `2.367` (`565.8 kg`) | `2.943` | **`367.8×`** | **`9.81×`** | `116.50` |
| **`H3` Spiral Dive** (Worker 5 high, Flaps `0°`) | `400.0` | `-18,532` | `27.23°` | `3.699` (`884.0 kg`) | `4.542` | **`567.8×`** | **`15.14×`** | `144.74` |
| **`H1` Extreme Dive** (MS990/SR111-like, Flaps `0°`) | `450.0` | `-25,000` | `33.27°` | `4.681` (`1,118.9 kg`) | `8.266` | **`1,033.3×`** | **`27.55×`** | `195.26` |

- **Flap-Retraction Penalty:** Failing to deploy Flaps 20–30 raises minimum touchdown speed from `~135 kt` to `~175–180 kt`, increasing impact kinetic energy by **`+68.0%`** (conversely, deploying flaps reduces impact KE by **`43.8%`**). On a B777-200ER with APU electrical power confirmed online at `00:19:29 UTC` (via SDU reboot), Alternate Electric Flap Extension is explicitly available on the QRH Ditching checklist.
- **Hull Pulverization Threshold:** At Worker 5's `-14,916` to `-18,532 fpm` descent rate, vertical hydrodynamic stagnation pressure (`2.94–4.54 MPa`) is **`368×–568×`** higher than US Airways 1549 and **`9.8×–15.1×`** above fuselage rupture pressure — directly explaining why interior cabin partitions (Item 5 R1 closet, Item 11 IFE bezel), tailplane skins (`NO STEP`), and engine cowlings were violently liberated to float across the Indian Ocean.

---

## 4. Multi-Evidence Structural Bayes Factor & `00:19:37`-Discarded Joint Test

### 4.1 Empirical Calibration Database (14 Real Transport-Category Jet Water Impacts)

| Regime | Historical Jet Cases (`n`) | `E1` Flaps `0°` (`k/n`) | `E2` Cabin Interior Fragmentation (`k/n`) | `E3` High-Energy Control-Surface Shear (`k/n`) |
|---|---:|---:|---:|---:|
| **`H1` High-Speed Impact** | `6` (SR111, MS990, AF447, MI185, JT610, FSH604) | `6 / 6` | `6 / 6` | `6 / 6` |
| **`H2a` Controlled Ditching** | `5` (US1549, ALM980, GA421, Aeroflot 1963, JAL2) | `0 / 5` | `0 / 5` | `0 / 5` |
| **`H2b` Unconfigured Ditching** | `3` (ET961, JT904, PX073) | `1 / 3` | `1 / 3` | `0 / 3` |

### 4.2 Structural Bayes Factors (Pure Debris Only — ZERO BFO Bursts)

| Model / Sensitivity Variant | `H1 vs H2a` (Controlled Ditching) `BF` | `log10 BF` | `P(H1)` (50/50 prior) | `H1 vs H2b` (ET961-style) `log10 BF` |
|---|---:|---:|---:|---:|
| **Jeffreys `Beta(0.5, 0.5)` — Full `E1+E2+E3`** | `1,383.3 : 1` | **`+3.141`** (MC 95% CI `[+2.16, +8.56]`) | `99.93%` | `+1.658` |
| **Jeffreys `Beta(0.5, 0.5)` — Dampened `E3^0.5` (Primary Balanced)** | **`414.5 : 1`** | **`+2.617`** (MC 95% CI `[+1.77, +7.35]`) | **`99.76%`** | `+1.280` |
| **Jeffreys `Beta(0.5, 0.5)` — Flaperon Neutralized (`BF_E3 = 1.0`)** | `124.2 : 1` | **`+2.094`** (MC 95% CI `[+1.21, +6.44]`) | `99.20%` | `+0.903` |
| **Laplace `Beta(1, 1)` — Full `E1+E2+E3`** | `637.9 : 1` | `+2.805` | `99.84%` | `+1.351` |
| **Correlated `(E1, E2)` + Conservative Expert (`BF_E3 = 2.0`)** | **`91.2 : 1`** | **`+1.960`** | **`98.92%`** | `+0.705` |
| **Correlated `(E1, E2)` + Flaperon Neutralized (`BF_E3 = 1.0`)** | `45.6 : 1` | `+1.659` | `97.85%` | `+0.404` |

### 4.3 Joint Synthesis With Worker 5's `00:19 UTC` BFO Evidence (Including `00:19:37` Completely Discarded)

| Evidence Scenario | `H1 vs H2a` (Primary Balanced) `log10 BF` | `H1 vs H2a` (Correlated Conservative) `log10 BF` | `H1 vs H2b` (Correlated Conservative) `log10 BF` | Verdict |
|---|---:|---:|---:|---|
| **A. Pure Structural Debris Only** (ZERO BFO) | **`+2.617`** (`414 : 1`) | **`+1.960`** (`91 : 1`) | `+0.705` (`5.1 : 1`) | Decisively rejects `H2a` intact ditching; favors `H1` over `H2b`. |
| **B. Debris + `00:19:29`-Only BFO** (`00:19:37` 100% DISCARDED, charitable `A_ocxo = 0`) | **`+9.363`** (`2.3 × 10^9 : 1`) | **`+8.706`** (`5.1 × 10^8 : 1`) | **`+7.451`** (`2.8 × 10^7 : 1`) | **Closes the `00:19:37` BER/`C/N0` escape hatch by `> 7–9` orders of magnitude.** |
| **C. Debris + Full Worker 5 `00:19:29` & `00:19:37` BFO** | **`+431.057`** | **`+430.400`** | — | Overwhelming joint confirmation of steep high-energy impact (`+149.57` even at `±30 Hz` `Δf_0`). |

---

## 5. Honest Limitations & What Remains Open

1. **Sample Size of Historical Jet Ditchings (`n = 5` for `H2a`, `n = 3` for `H2b`):** Transport-category jet water ditchings are rare; we therefore report both Jeffreys/Laplace predictive intervals and an explicit correlated-channel conservative bound (`BF = 91:1`) rather than overclaiming from small-sample point estimates.
2. **Flaperon (Item 1) Interpretive Nuance:** DGA-TA noted that the flaperon likely impacted water while deflected and lacked Boeing's full dynamic FEM. By proving that **neutralizing the flaperon completely (`BF_E3 = 1.0`) still yields `BF = 124:1` (`log10 BF = +2.094`)** from Pemba's retracted flap + cabin interior shards alone, our conclusion is strictly immune to the Vance vs. DGA-TA flaperon controversy.
3. **Post-2018 Unverified Debris:** The 2022 Madagascar main landing gear trunnion door (argued by Godfrey & Gibson to show gear-down radial slicing) has not been formally adjudicated by ATSB/MOT and is excluded here; if ever confirmed as `9M-MRO`, it would further raise `BF(H1 vs H2a)` (gear extension is explicitly prohibited by the B777 QRH Ditching checklist because extended gear causes violent nose-over breakup).
