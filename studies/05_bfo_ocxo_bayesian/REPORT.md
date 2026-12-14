# Independent Inmarsat AES OCXO Startup Calibration & `00:19 UTC` Descent Bayesian Audit

**Workspace:** ``  
**Primary Sources:** Ashton et al. (2015, *J. Navigation* 68, Tables 1–9); Holland (2018, *IEEE AESM* / `arXiv:1702.02432v3`, Tables I–VII, Sec. III–VI).  
**Data & Code:** [data_log.py](src/data_log.py), [physics.py](src/physics.py), [calibration.py](src/calibration.py), [bayesian_audit.py](src/bayesian_audit.py), [results.json](results.json).

---

## 1. Executive Summary

We perform an independent, first-principles Bayesian audit of the final MH370 (`9M-MRO`) Inmarsat-3F1 Burst Frequency Offset (BFO) pair at `00:19:29 UTC` (`+182 Hz`, Log-on Request) and `00:19:37 UTC` (`-2 Hz`, Log-on Acknowledge; `Δt = 8.0 s`, `ΔBFO = -184 Hz`), explicitly calibrating both the common AES oscillator bias (`Δf_0`) and the Honeywell MCS-6000 oven-controlled crystal oscillator (OCXO) warm-up transient (`Δf_ocxo(t)`) from the same aircraft on the same night.

1. **Dual-Segment `Δf_0` Calibration Confirms Zero Oscillator Drift Over 8 Hours:**
   - Known-position early segment (`16:30:00` KLIA tarmac + `17:07:19` FL350 cruise): **`Δf_0 = 150.46 ± 3.04 Hz`** (with `16:42:32` and `16:55:53` climb residuals implying realistic `+992 fpm` and `+1,662 fpm` climb rates).
   - Steady southern cruise (`19:41:03`–`00:11:00 UTC`, 6 arcs): **`Δf_0 = 148.74 ± 1.76 Hz`** (empirical scatter `2.90 Hz`).
   - Consistency: `Early − Cruise = +1.71 Hz` (`z = +0.49`); joint calibrated bias **`Δf_0 = 149.17 ± 1.52 Hz`**.
2. **`18:25 UTC` OCXO Calibration Proves the Sign Masks Descent Rather Than Mimicking It:**
   - Across the 6 valid post-reboot bursts (`18:25:34`–`18:28:15 UTC`, excluding BER/low-`C/N0` flagged `18:25:27`), MCMC yields a **strictly positive** initial overshoot **`A = +160.79 Hz` (95% CI `[141.87, 186.07]`)**, decay constant **`τ = 95.73 s` (`[73.20, 130.25]`)**, initial slope **`-1.68 Hz/s`**, and 8-second drop **`12.89 Hz` (`[10.80, 15.40]`)** (`RMS = 0.71 Hz`, `Δχ² = 617.3` over constant BFO).
   - Because `9M-MRO`'s OCXO starts **above** its settled frequency (`Δf_ocxo > 0`) in all 7 observed power-up events (Holland 2018 Table II & Fig. 8), subtracting the warm-up transient at `00:19 UTC` pushes the inferred descent rate **steeper**, not shallower.
3. **Decisive Bayes Factors Rule Out Both Controlled Glide (`H2`) and Steady Dive (`H1a`):**
   - **Accelerating dive (`H1b`) vs Controlled glide + calibrated OCXO (`H2`):** **`log10 BF = +428.44`**.
   - **Spiral bank + vertical acceleration + calibrated OCXO (`H3`) vs `H2`:** **`log10 BF = +428.45`**.
   - **Accelerating dive (`H1b`) vs Steady `-15,000` to `-25,000 fpm` dive (`H1a`, `a_z = 0`):** **`log10 BF = +283.80`**.
   - **Spiral bank + acceleration (`H3`) vs Bank-only without acceleration (`H3_bank_only`):** **`log10 BF = +156.77`**. Exact 3D bank-only upper bounds at `500 kt` are **`3.41 Hz`** (`45°` bank) and **`5.82 Hz`** (`60°` bank) over 8 s — `< 3.2%` of the `-184 Hz` drop.
   - **`H1b` vs `H3`:** **`log10 BF = -0.01`** (BFO alone cannot separate straight accelerating dive from banked spiral dive, nor isolate `A_ocxo` from initial `v_z1`).
4. **Strict Invariance of Downward Acceleration `a_z` to `Δf_0` Uncertainty (`±1.5` to `±30 Hz`):**
   - Analytically marginalizing `Δf_0 ~ N(μ, σ_df0^2)` in the orthogonal sum/difference basis proves `d = r2 - r1` is **strictly independent of `σ_df0`**.
   - Across `σ_df0 ∈ {1.52, 5, 15, 30} Hz`, `a_z` remains rock-solid at **`-0.679 ± 0.022 g`** (`H1b`) and **`-0.659 ± 0.027 g`** (`H3`), and even at `±30 Hz`, **`log10 BF(H3 vs H2) = +147.61`**.

---

## 2. Independent Calibration of `Δf_0` and `18:25 UTC` OCXO Transient

### 2.1 Dual-Segment Common AES Bias (`Δf_0`)
Using exact 3D WGS84 geometry, C1 `CubicHermiteSpline` Inmarsat-3F1 ephemeris (Ashton Table 4), Burum Pilot `δf_sat + δf_AFC` (Ashton Table 9, including the `19:19–20:26 UTC` eclipse kink at `-1.0 Hz`), and Honeywell MCS-6000 open-loop Doppler pre-compensation:

| Calibration Segment | Epochs Used | Calibrated `Δf_0` (Hz) | Empirical Scatter | Notes |
|---|---|---:|---:|---|
| Early Known-Position (`16:00–17:07`) | `16:30:00` (KLIA tarmac), `17:07:19` (FL350) | `150.46 ± 3.04` | — | `16:42:32` (`+20.2 Hz` → `+992 fpm`), `16:55:53` (`+33.5 Hz` → `+1,662 fpm`) |
| Steady Southern Cruise (`19:41–00:11`) | 6 arcs (`19:41`, `20:41`, `21:41`, `22:41`, `23:14`, `00:11`) | `148.74 ± 1.76` | `2.90 Hz` | `18:39:58` voice avg independently yields `146.69 Hz` |
| **Joint Precision-Weighted** | **8 level-flight epochs** | **`149.17 ± 1.52`** | — | **Early − Cruise = `+1.71 Hz` (`z = +0.49`)** |

### 2.2 `18:25 UTC` SDU Power-Up OCXO Model (`9M-MRO`, Same Night)
Following a ~63-minute SDU power outage (`17:22–18:25 UTC`), `9M-MRO` transmitted 7 bursts between `18:25:27` and `18:28:15 UTC`:
- **`18:25:27 UTC` (`+142 Hz`, `0x10` Log-on Request):** Flagged untrustworthy by Holland (2018, Sec. V-A) due to **non-zero BER and unusually low `C/N0`** (mirroring a `-170 Hz` low-`C/N0` outlier in `9M-MRO`'s prior 20 flights). Extrapolating the subsequent exponential decay 7 s backward predicts **`+285.0 Hz` (`[274.9, 295.7]`)**. Even if `18:25:27` were physical, the `18:25:27 → 18:25:34` step was **`+131 Hz` UPWARD** — opposite in sign to the `-184 Hz` drop at `00:19 UTC`.
- **`18:25:34–18:28:15 UTC` (`+273, +176, +175, +172, +144, +143 Hz`, `N = 6`):**
  - **Free-asymptote MLE / MCMC:** `BFO_inf = 111.61 Hz` (`MCMC 112.33 [86.24, 130.17]`), `A = +161.41 Hz` (`MCMC +160.79 [141.87, 186.07]`), `τ = 96.55 s` (`MCMC 95.73 [73.20, 130.25]`), `RMS = 0.71 Hz`, `χ² = 0.16` (vs constant-BFO null `χ² = 617.50`).
  - **Radar-constrained MLE** (`BFO_inf = 141.53 Hz`, NW `300°` track): `A = +132.38 Hz`, `τ = 60.94 s`, `RMS = 5.31 Hz`, 8-second drop = `16.29 Hz`.
  - **Key physical constraint:** Over an 8-second interval (`00:19:29 → 00:19:37`), the `18:25`-calibrated OCXO decays by only **`12.89 Hz` (`[10.80, 15.40]`)** (`~16.3 Hz` under the radar-constrained fit), and its sign is **strictly positive (`Δf_ocxo > 0`)**.

---

## 3. Bayesian Model Comparison at `00:19:29` & `00:19:37 UTC`

Exact marginal likelihoods (`log Z`) were computed via defensive mixture importance sampling (`N = 80,000`, `0.5 * prior + 0.5 * Laplace`, `SE(log Z) <= 0.33` nats) with exact analytic marginalization of `Δf_0 ~ N(149.17, 1.52^2)` and surrogate fidelity verified to `0.112 Hz` against full 3D WGS84 propagation.

| Hypothesis | `log Z` | `log10 BF` vs `H2` | `v_z1` at `00:19:29` (fpm) | `v_z2` at `00:19:37` (fpm) | `a_z` (g) |
|---|---:|---:|---:|---:|---:|
| **`H1b` Accelerating dive (minimal OCXO)** | `-11.75 ± 0.04` | **`+428.44`** | `-4,422 [-5,091, -3,791]` | `-14,916 [-15,459, -14,293]` | **`-0.678 [-0.723, -0.635]`** |
| **`H3` Spiral bank + accel + calibrated OCXO** | `-11.74 ± 0.10` | **`+428.45`** | `-8,274 [-12,348, -4,950]` | `-18,532 [-22,571, -15,459]` | **`-0.658 [-0.714, -0.614]`** |
| **`H3_bank_only` Bank `±60°` + OCXO (`a_z = 0`)** | `-372.72 ± 0.04` | `+271.68` | `-14,950 [-14,998, -14,698]` | `-14,950 [-14,998, -14,698]` | `0.000` (fixed) |
| **`H1a` Steady dive (`-15k` to `-25k` fpm, `a_z = 0`)** | `-665.22 ± 0.33` | `+144.64` | `-15,004 [-15,035, -15,001]` | `-15,004 [-15,035, -15,001]` | `0.000` (fixed) |
| **`H2` Controlled glide + calibrated OCXO** | `-998.28 ± 0.17` | `0.00` | `-2,996 [-3,000, -2,981]` | `-3,763 [-3,770, -3,744]` | `-0.050` (pinned at bound) |

### Adversarial Test: What OCXO Anomaly Would Be Needed to Rescue `H2`?
For a `-2,000 fpm` controlled glide at `260 kt` south (`BFO_no_ocxo = +224.2 Hz, +224.3 Hz`), matching `(+182, -2) Hz` requires:
- **`Δf_ocxo(00:19:29) = -42.2 Hz`** and **`Δf_ocxo(00:19:37) = -226.3 Hz`**
- An 8-second drop of **`-184.1 Hz` (`-23.01 Hz/s`)** — **opposite in sign** to all 7 observed `9M-MRO` SDU power-ups and **`13.7×` steeper** than the `18:25 UTC` decay slope (`-1.68 Hz/s`).

---

## 4. Sensitivity to `Δf_0` Uncertainty (`±1.52`, `±5`, `±15`, `±30 Hz`)

| `σ(Δf_0)` | `log10 BF(H1b vs H2)` | `log10 BF(H3 vs H2)` | `H1b v_z1` (fpm) | `H1b a_z` (g) | `H3 v_z1` (fpm) | `H3 a_z` (g) |
|---:|---:|---:|---:|---:|---:|---:|
| `1.52 Hz` (calibrated) | `+428.45` | `+428.47` | `-4,418 ± 332` | `-0.679 ± 0.022` | `-8,274 ± 2,260` | `-0.658 ± 0.027` |
| `5.00 Hz` | `+262.48` | `+262.53` | `-4,415 ± 434` | `-0.679 ± 0.023` | `-8,355 ± 2,271` | `-0.663 ± 0.026` |
| `15.0 Hz` | `+180.47` | `+180.53` | `-4,414 ± 902` | `-0.679 ± 0.023` | `-8,733 ± 2,484` | `-0.659 ± 0.027` |
| `30.0 Hz` | `+147.54` | `+147.61` | `-4,608 ± 1,497` | `-0.679 ± 0.022` | `-8,693 ± 2,869` | `-0.659 ± 0.027` |

**Takeaway:** Increasing `σ(Δf_0)` by `20×` (`1.52 → 30 Hz`) widens `v_z1` and `v_z2` together (`±30 Hz ≈ ±1,713 fpm`), but leaves downward acceleration `a_z` **identically invariant** and still rejects `H2` by `> 147` orders of magnitude.

---

## 5. What Observations Cleanly Separate `H1b` vs `H2` vs `H3`?

1. **Separating `H2` (Controlled Glide) from `H1b`/`H3` (Accelerating Dive):**
   - **Single point of failure in the BFO evidence:** The entire `log10 BF > +147` rejection of `H2` rests on the integrity of the single `00:19:37 UTC` (`-2 Hz`, `0x15` Log-on Ack) burst. Releasing the raw Perth GES **bit error rate (BER), `C/N0`, and modem lock status** for `00:19:37` (just as DSTG checked for `18:25:27`) would decisively confirm or falsify whether `-2 Hz` is physical vs a low-`C/N0` demodulator glitch.
   - **Independent physical discriminators:** Flaperon/outboard-flap impact-energy forensics (high-energy shatter vs intact ditching) and **seabed distance from the 7th Arc** (`< 15 NM` for `H1b`/`H3` vs `30–100 NM` for a `1:17` L/D glide under `H2`).
2. **Separating `H1b` (Minimal OCXO, Straight Dive) from `H3` (Calibrated OCXO, Spiral Bank):**
   - BFO alone gives `log10 BF(H1b vs H3) = -0.01` because `A_ocxo` is linearly degenerate with `v_z1` (`17.5 Hz ≈ 1,000 fpm`) and bank angle `φ` shifts BFO by `< 5.8 Hz` over 8 s.
   - A **Honeywell MCS-6000 bench test** measuring `Δf_ocxo(t)` specifically after a **60-second** APU-transfer power outage (vs the 35–442 min outages in Holland Table II) would break the `(A_ocxo, v_z1)` degeneracy and pin down `v_z1` to `±400 fpm`.
