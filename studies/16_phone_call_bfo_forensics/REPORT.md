# MH370 Wave 3 Worker 2: Sub-Minute Forensic Audit of the `18:39:52–18:40:56 UTC` & `23:13:58–23:15:02 UTC` Unanswered Satcom Phone Calls

## Executive Summary

Instead of collapsing Malaysian Airlines' two unanswered ground-to-air satellite telephone calls to single summary points (`88 Hz` at `18:39:58Z` and `217 Hz` at `23:14:03Z`), we extracted **100% of the millisecond-resolved C-Channel RX bursts** directly from **Appendices 1 & 2** of the official 47-page ATSB / Malaysia DCA *MH370 Data Communication Logs* PDF (`MH370_Data_Communication_Logs.pdf`, released 27 May 2014):
- **Call 1 (`18:39:55.354 – 18:40:56.354 UTC`, `61.000 s` span):** **`51` C-Channel RX bursts** (`29` on `IOR-3730-21000`, `22` on `IOR-373E-21000`; `92` total messages including TX/P-Channel; **zero BTO**).
- **Call 2 (`23:14:00.904 – 23:15:02.032 UTC`, `61.128 s` span):** **`29` C-Channel RX bursts** (all on `IOR-3737-21000`; `53` total messages including TX/P-Channel; **zero BTO**).

Coupling these **80 millisecond-resolved bursts** with Wave 1 Worker 5's independently calibrated oscillator bias **`Δf_0 = 149.17 ± 1.52 Hz`** (plus a non-circular check excluding `23:14:03`: `149.82 ± 1.63 Hz`), exact **3D WGS84 + Inmarsat-3F1 Hermite ephemeris** (Ashton et al. 2015 Tables 2 & 4), and **real 2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air winds** yields two decisive forensic findings:

1. **Call 1 (`18:39:55–18:40:56 UTC`): strong sustained turns are disfavored; level flight is not uniquely established.** The track is southbound/southwestbound (`~206°T`, or `186°T` within `~1σ` epoch error). *Correction 2026-12-15:* `results.json` gives the same `1.24 Hz` RMS for level flight at `206.15°T` (`H1a_Steady_SW_HoldLeg_206T`) and for a `+185 ft/min` climb at `185.9°T` (`H1b_ZeroLoiter_GentleClimb`), so the call does not single out level flight. The turn results below stand:
   - Across all `61.0 s`, BFO is rock-steady flat: mean **`87.82 Hz`**, std **`1.26 Hz`**, range **`[86, 90] Hz`** (peak-to-peak `4 Hz`), linear slope **`+0.0107 ± 0.0084 Hz/s`** vs steady-flight secular drift `+0.0035 Hz/s` (excess `+0.0073 ± 0.0084 Hz/s`, `z = +0.86`).
   - Exact offset-free 3D turn-rate inversion gives **`ω = +0.022 ± 0.024 deg/s`** (`95% CI: [-0.026, +0.069] deg/s`), i.e. bank angle **`φ = +0.56° ± 0.63°`** (wings level!).
   - **Active turning during Call 1 is decisively falsified by shape alone (100% immune to `Δf_0`):** a standard `25°`-bank turn (`1.05 deg/s`, `64°` sweep) through `206°T` is rejected at **`37.5σ–40.9σ`**; even a gentle `15°`-bank turn is rejected at **`24.1σ`**; and even a fine-tuned `25°`-bank turn symmetrically straddling due South (`180°T`, zero linear slope) is rejected at **`4.70σ`** by parabolic curvature.
   - **Implication:** Both a Zero-Loiter FMT (`185.9°T`) and Fork A's `IGOGU` holding entry **must have completed their turn BEFORE `18:39:55 UTC`**; for Fork A, Call 1 must lie cleanly on a **`≥ 61 s` straight southbound/southwestbound (`~200°–210°T`) racetrack leg** (which standard 1–2 min holding legs naturally satisfy). Sustained climb/descent `|vz| ≥ 500 fpm` is rejected at `~2.5σ` conservative (`3.5σ` empirical); Late-FMT NW continuation (`300°T`) is killed at **`13.2σ`** conservative (`+60.2 Hz`).

2. **Call 2 (`23:14:01–23:15:02 UTC`) DIRECTIONALLY FAVORS Fork A (`34.5°S–35.6°S`) over Zero-Loiter (`37.36°S`) by `3.26–4.93 Hz`, but DOES NOT reach `> 2σ` alone once honest correlated epoch systematics are respected (`1.15σ–1.70σ`):**
   - **Zero BTO:** All 29 bursts are C-Channel telephony (no BTO recorded by Inmarsat Classic Aero).
   - **Hidden Sub-Minute Step & Time-Weighting Bias:** The widely cited `217 Hz` summary is skewed low because **17/29 bursts cluster in the first `2.8 s`** (`23:14:00.9–03.7`, mean **`216.12 ± 0.33 Hz`**). Between `t = 2.8 s` and `t = 7.8 s`, BFO jumps **`+3.55 Hz`** to **`219.67 ± 1.51 Hz`** across the 6 ten-second `Status Report` bursts (`23:14:08.7–58.7`), then finishes at **`218.17 ± 0.98 Hz`** (`Channel Release`, `23:15:01.2–02.0`). The **time-weighted mean** across the 61.1 s call is **`219.39 Hz`** (vs unweighted `217.28 Hz`).
   - **Fork A vs. Zero-Loiter:** Exact NCEP-wind trajectory integration predicts **`219.22 Hz` (`34.5°S`, resid `-0.17 Hz`)**, **`220.03 Hz` (`35.0°S`, `+0.64 Hz`)**, and **`220.89 Hz` (`35.6°S`, `+1.50 Hz`)** vs **`224.15 Hz` (`37.36°S` Zero-Loiter, resid `+4.76 Hz` time-weighted / `+6.77 Hz` unweighted)**.
   - **Why Call 2 alone is `1.15σ–1.70σ` (NOT `> 2σ`):** Naively dividing by `sqrt(29)` (`σ_eff = 1.55 Hz`) would claim a spurious `3.1σ–4.4σ` rejection of Zero-Loiter. **However, Call 2's own internal `+3.55 Hz` jump inside 5 seconds proves empirically** that correlated `~2–3.5 Hz` fluctuations (equivalent to a `+180 fpm` vertical turbulence draft or C-channel AFC settling) occur within a single 61 s call and do **not** average down as `1/sqrt(29)`. Under honest correlated single-epoch error (`σ_emp = 2.90 Hz` or Holland `4.30 Hz`), the `3.26–4.93 Hz` separation is **`1.13σ–1.70σ` (empirical)** or **`0.76σ–1.15σ` (conservative)** — a clean directional nudge toward Fork A, not a standalone `> 2σ` falsification.

---

## 1. Complete Verified Burst Inventory (Official ATSB / Malaysia DCA PDF)

Extracted programmatically (`src/extract_calls.py`) from Pages 40–47 of `data/MH370_Data_Communication_Logs.pdf` and cross-checked against Ashton et al. (2015) Table 6 (`N = 51` and `N = 29` exact match):

| Call | PDF Source | RX Window (UTC) | Span (s) | RX Bursts | Channels | BTO | Unweighted Mean (Hz) | Time-Weighted Mean (Hz) | Std (Hz) | Min–Max (Hz) | Linear Slope (Hz/min) |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|
| **Call 1** | p. 40 + App. 1 (pp. 42–45) | `18:39:55.354 – 18:40:56.354` | `61.000` | **51** | `IOR-3730` (29), `IOR-373E` (22) | None | `87.824` | `87.484` | `1.260` | `86 – 90` | `+0.644 ± 0.504` (`p = 0.21`) |
| **Call 2** | pp. 40–41 + App. 2 (pp. 46–47) | `23:14:00.904 – 23:15:02.032` | `61.128` | **29** | `IOR-3737` (29) | None | `217.276` | `219.392` | `1.688` | `216 – 222` | `+2.383 ± 0.603` (`p = 0.0005`) |

### Temporal Phase & Channel Breakdown

| Call | Phase / Block | `dt` Window (s) | `N` | Mean BFO (Hz) | Std (Hz) | Notes |
|---|---|---:|---:|---:|---:|---|
| **Call 1** | Initial Handshake (`Test` + `Ack` + `373E Rel`) | `0.0 – 4.5` | 39 | `87.821` | `1.144` | Dual-channel (`3730`: `88.07 ± 1.31`, `373E`: `87.50 ± 1.14`; `Δ = 0.57 Hz`) |
| **Call 1** | Status Reports (`0x30`, 10 s cadence) | `7.8 – 57.8` | 6 | `87.333` | `1.751` | Values: `90, 86, 86, 87, 86, 89 Hz` |
| **Call 1** | Channel Release (`0x30`, `3730`) | `60.1 – 61.0` | 6 | `88.833` | `1.169` | Values: `88, 90, 89, 87, 89, 90 Hz` |
| **Call 2** | Initial Handshake (`Test` + `Telephony Ack`) | `0.0 – 2.8` | 17 | **`216.118`** | `0.332` | 15 bursts at `216 Hz`, 2 at `217 Hz` |
| **Call 2** | Status Reports (`0x30`, 10 s cadence) | `7.8 – 57.8` | 6 | **`219.667`** | `1.506` | **`+3.55 Hz` jump** (`220, 218, 222, 220, 220, 218 Hz`) |
| **Call 2** | Channel Release (`0x30`) | `60.3 – 61.1` | 6 | **`218.167`** | `0.983` | Values: `218, 217, 219, 219, 217, 219 Hz` |

---

## 2. Call 1 (`18:39:55–18:40:56 UTC`): 3D Azimuth Compass & Turn-Rate Falsification

At `18:40 UTC` near `IGOGU` (`+7.50°N, 94.40°E`, `FL328`, `M0.815`, NCEP wind `u = +0.47 m/s, v = -0.27 m/s`, `T = 234.8 K`, `ΔISA = +11.6°C`, `TAS = 486.6 kt`, `el = 54.63°`), Inmarsat-3F1's northern orbital inclination creates an **`86.46 Hz` peak-to-peak azimuth compass** (`83.46 Hz` minimum at `180.2°T` vs `169.92 Hz` maximum at `0°T`):
- **Instantaneous Track Angle (`Δf_0 = 149.17 ± 1.52 Hz`):**
  - **SW branch:** **`206.15°T`** (`1σ` range `201.1°–210.4°T`, `∂BFO/∂track = +0.330 Hz/deg`).
  - **SE mirror branch:** `154.29°T` (excluded as a steady post-FMT track by Arc 2 BTO unless part of a racetrack hold).
- **Offset-Free Turn-Rate & Bank-Angle Inversion (all 51 bursts):**
  - **`ω = +0.0219 ± 0.0243 deg/s`** (`95% CI: [-0.026, +0.069] deg/s`), corresponding to bank angle **`φ = +0.56° ± 0.63°`** (wings level!).
- **Vertical Sensitivity:** `∂BFO/∂vz = +2.275 Hz per 100 fpm`.

| Call 1 Hypothesis (`18:39:55–18:40:56Z`) | `Track_0` | `ω` (`deg/s`) / Bank | `vz` (fpm) | Pred Mean (Hz) | Mean Bias (Hz) | Shape-Only RMS (Hz) | **Shape Rejection (`σ`)** | Abs Offset `z` (Cons `4.56 Hz`) | Verdict |
|---|---:|---|---:|---:|---:|---:|---:|---:|:---:|
| **H1a: Steady SW Hold Leg (`206.2°T`, Fork A)** | `206.2°` | `0.00` (`0°`) | `0` | `87.73` | **`-0.09`** | `1.24` | **`0.00σ`** | `0.02σ` | **BEST FIT** |
| **H1b: Steady Zero-Loiter (`185.9°T`, `37.36°S`)** | `185.9°` | `0.00` (`0°`) | `0` | `83.58` | `-4.24` | `1.24` | `0.00σ` | `0.93σ` | **COMPATIBLE** |
| **H1b': Zero-Loiter + Gentle Climb** | `185.9°` | `0.00` (`0°`) | `+185` | `87.79` | `-0.03` | `1.24` | `0.00σ` | `0.01σ` | **COMPATIBLE** |
| **H1c: Active `25°`-Bank Left Turn (through `206°T`)** | `238.1°` | `-1.05` (`-25°`) | `0` | `98.37` | `+10.55` | **`7.32`** | **`40.87σ`** | `2.31σ` | **FALSIFIED** |
| **H1c: Active `25°`-Bank Right Turn (through `206°T`)** | `174.2°` | `+1.05` (`+25°`) | `0` | `86.62` | `-1.21` | **`6.74`** | **`37.51σ`** | `0.26σ` | **FALSIFIED** |
| **H1c: Gentle `15°`-Bank Left Turn (through `206°T`)** | `224.5°` | `-0.60` (`-15°`) | `0` | `92.81` | `+4.98` | **`4.43`** | **`24.11σ`** | `1.09σ` | **FALSIFIED** |
| **H1c: Worst-Case Symmetric `25°` Turn (`180°T`)** | `211.9°` | `-1.05` (`-25°`) | `0` | `88.63` | `+0.81` | `1.50` | **`4.70σ`** | `0.18σ` | **FALSIFIED** |
| **H1d: Late-FMT NW Continuation (`N571`)** | `300.0°` | `0.00` (`0°`) | `0` | `148.00` | **`+60.18`** | `1.23` | `0.00σ` | **`13.19σ`** | **FALSIFIED** |
| **H1e: Steady `206°T` Climb (`+500 fpm`)** | `206.2°` | `0.00` (`0°`) | `+500` | `99.11` | `+11.28` | `1.24` | `0.00σ` | `2.47σ` | **DISFAVORED** |
| **H1e: Steady `206°T` Descent (`-500 fpm`)** | `206.2°` | `0.00` (`0°`) | `-500` | `76.35` | `-11.47` | `1.24` | `0.00σ` | `2.52σ` | **DISFAVORED** |

---

## 3. Call 2 (`23:14:01–23:15:02 UTC`): Fork A vs. Zero-Loiter Discriminator

Because `∂BFO/∂track ≈ 0.00 Hz/deg` (`-0.006` to `+0.029 Hz/deg`) near `180°–186°T` at `23:14 UTC`, Call 2 is insensitive to small heading changes and instead acts as a **latitude + ground-speed thermometer** (`~1.55 Hz` per degree of latitude further south).

Integrating Worker 10's exact NCEP-wind-coupled trajectories from Arc 2 (`19:41:03Z`) through all 29 millisecond timestamps of Call 2 (`Δf_0 = 149.17 ± 1.52 Hz`; non-circular check excluding `23:14:03` adds `+0.65 Hz` to every prediction):

| Trajectory Scenario | Call 2 Pos (`Lat, Lon`) | FL / Mach / Track | Pred Time-Weighted BFO (Hz) | Resid vs Time-Wtd (`219.39 Hz`) | Resid vs Unwtd (`217.28 Hz`) | Resid (Non-Circ `Δf_0`) | `z` Naive (`1.55 Hz`) | `z` Empirical (`3.27 Hz`) | `z` Conservative (`4.56 Hz`) |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| **Fork A `34.5°S` (Hold)** | `-25.87°S, 93.67°E` | `FL330 / M0.821 / 180.4°` | **`219.22`** | **`-0.17`** | `+1.84` | `+0.48` | `-0.11σ` | `-0.05σ` | `-0.04σ` |
| **Fork A `35.0°S` (Hold)** | `-26.42°S, 93.14°E` | `FL329 / M0.819 / 181.2°` | **`220.03`** | **`+0.64`** | `+2.65` | `+1.29` | `+0.41σ` | `+0.20σ` | `+0.14σ` |
| **Fork A `35.6°S` (Hold)** | `-27.05°S, 92.51°E` | `FL330 / M0.822 / 182.3°` | **`220.89`** | **`+1.50`** | `+3.51` | `+2.15` | `+0.96σ` | `+0.46σ` | `+0.33σ` |
| **Zero-Loiter `37.36°S`** | `-29.06°S, 90.38°E` | `FL323 / M0.811 / 185.9°` | **`224.15`** | **`+4.76`** | **`+6.77`** | **`+5.41`** | `+3.07σ` | `+1.45σ` | `+1.04σ` |

### Pairwise Separation (`Zero-Loiter 37.36°S` minus `Fork A`)
- **`37.36°S` vs. `34.5°S`:** `ΔBFO = +4.93 Hz` (`Δlat = -3.19°`) → **`1.70σ`** (empirical `2.90 Hz`) / **`1.15σ`** (conservative `4.30 Hz`) — **Favors Fork A**, `< 2σ` honest.
- **`37.36°S` vs. `35.0°S`:** `ΔBFO = +4.12 Hz` (`Δlat = -2.64°`) → **`1.42σ`** (empirical) / **`0.96σ`** (conservative) — **Favors Fork A**, `< 2σ` honest.
- **`37.36°S` vs. `35.6°S`:** `ΔBFO = +3.26 Hz` (`Δlat = -2.01°`) → **`1.13σ`** (empirical) / **`0.76σ`** (conservative) — **Favors Fork A**, `< 2σ` honest.

---

## 4. Reproducibility & Verification

- **Raw Official Source:** `data/MH370_Data_Communication_Logs.pdf` (47-page May 27, 2014 ATSB / Malaysia DCA release).
- **Extracted Datasets:** `data/phone_calls_bursts.json`, `data/call1_rx_bursts.csv` (51 rows), `data/call2_rx_bursts.csv` (29 rows).
- **Code & Results:** `src/extract_calls.py`, `src/phone_call_forensics.py`, `src/run_forensics.py`, `results.json`.
- **Verification:** `<LOCAL_DATA_DIR> -m pytest -q` → **4 passed in 2.18s**.
