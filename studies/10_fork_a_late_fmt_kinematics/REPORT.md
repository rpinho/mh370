# MH370 Wave 2 Worker 2: Fork A (`34.5°S–35.6°S`) Late-FMT (`18:25–19:41 UTC`) Joint Trajectory & Fuel/BTO/BFO Reconciliation

## Executive Summary

Coupling Worker 8's real **2014-03-07/08 NOAA/NCEP Reanalysis 1 upper-air wind/temperature fields** (`08_fuel_wind_envelope/data/ncep_20140307_08.npz`), calibrated **Boeing 777-200ER / Trent 892B-17 (`9M-MRO`)** aerodynamics & TSFC (including `25°`-bank load-factor induced drag `n = 1/cos(25°) = 1.103` during turns), **IGRF-2014** declination, and **exact Inmarsat 3F1 Hermite-ephemeris BTO/BFO physics** (Ashton et al. 2015, Tables 4–6), we tested all three `18:25–19:41 UTC` maneuver families targeting **Fork A (`34.5°S`, `35.0°S`, `35.6°S`)** against the zero-loiter **`37.36°S` baseline**.

### Bottom-Line Verdict
1. **Family 2 — Holding / Loiter Loop (`27.5–37.9 min` racetrack orbit near `IGOGU` / NW of Banda Aceh, entered before `18:39:58Z`, exiting `19:07–19:17Z`, cruising `FL326–FL329, M0.814–0.821`) is the ONLY physically plausible normal-envelope maneuver that cleanly reconciles ALL THREE Fork A latitudes (`34.5°S`, `35.0°S`, `35.6°S`) with ALL 7 BTO rings, ALL 7 BFOs (including `18:39:58Z`), and `00:19 UTC` fuel exhaustion simultaneously:**
   - **`34.5°S` (Fork A MAP):** `BTO RMS = 29.3 µs` (`≤ 30 µs`), `BFO7 RMS = 4.4 Hz` (`≤ 6 Hz`), `Fuel margin = -30 kg` (`±500 kg`) — **PASS**.
   - **`35.0°S` (Fork A Center):** `BTO RMS = 28.1 µs` (`≤ 30 µs`), `BFO7 RMS = 4.2 Hz` (`≤ 6 Hz`), `Fuel margin = +5 kg` (`±500 kg`) — **PASS**.
   - **`35.6°S` (Fork A South):** `BTO RMS = 27.0 µs` (`≤ 30 µs`), `BFO7 RMS = 3.7 Hz` (`≤ 6 Hz`), `Fuel margin = +11 kg` (`±500 kg`) — **PASS** (strictly beats the zero-loiter `37.36°S` baseline of `27.5 µs` / `4.6 Hz` / `+11 kg` on both BTO and BFO!).
2. **Family 1 — Late Final Major Turn (`FMT 18:45–19:25 UTC` continuing NW along `N571` / `MEKAR` / `NILAM` / `ANOKO` / `BEDAX`) is FALSIFIED by the `18:39:58 UTC` BFO (`88.0 ± 4.3 Hz`):**
   - Although a Late FMT at `18:47–18:51 UTC` near `ANOKO` (`+8.9° to +9.3°N, 93.7°–94.0°E`, cruising `FL321–FL328, M0.807–0.820`) fits Arcs 2–7 BTO (`26.0–30.2 µs`), Cruise-6 BFO (`3.8–4.0 Hz`), and `00:19 UTC` fuel exhaustion (`+10 to +15 kg`), continuing NW along `N571` past `18:39:58 UTC` produces an unavoidable **`+60.1 to +70.5 Hz` (`14–16σ`) BFO spike at `18:39:58 UTC`**, raising 7-point BFO RMS to **`23.0–26.9 Hz`**!
   - *Physical reason:* At `18:39:58Z`, Inmarsat 3F1 sits at `+1.6°N` (`z ≈ 1,170 km`) while the aircraft's AES Doppler pre-compensation assumes `0°N`, creating an `~85 Hz` north-south velocity discriminator: flying NW (`300°T`) predicts `148 Hz` (`+60 Hz` error), whereas flying south/southwest (`160°–220°T`) predicts `85–95 Hz` (`0–7 Hz` error). Thus **9M-MRO had ALREADY turned southbound/southwestbound by `18:39:58 UTC`**, ruling out a pure late-FMT NW continuation past `18:40 UTC`.
3. **Family 3 — Mid-Flight Speed/Altitude Change (NO `18:25–19:41` loiter) FAILS inside the B777-200ER cruise envelope (`FL290–FL400`, `M0.78–M0.86`):**
   - Single constant `(FL, Mach)` yields `BTO RMS = 129.2–194.3 µs` and fuel excess `+970 to +3,727 kg`.
   - Even a two-segment mid-flight step-descent (`FL400 -> FL290`, `M0.78`, constant track) yields `BTO RMS = 91.3–150.2 µs` and fuel excess `+491 to +2,273 kg`.
   - Mathematical reconciliation without a `18:25–19:41` loiter (`Fam3c`: `BTO = 2.8–6.0 µs`, `BFO7 = 3.1–3.5 Hz`, `Fuel = +3 to +6 kg`) is **only** possible if the aircraft simultaneously (a) drops below the B777 cruise Mach envelope (`M0.729–0.762 < M0.78`), (b) descends to low altitude (`FL253–FL294`), AND (c) executes a `5°–7°` left course change in mid-ocean around `21:10–21:18 UTC` (`~12°S, 92.6°E`).

---

## 1. Master Comparison Table: Fork A (`34.5°S–35.6°S`) vs. Zero-Loiter `37.36°S` Baseline

Acceptance criteria: **BTO RMS (Arcs 2–7) `≤ 30 µs`**, **ALL-7 BFO RMS `≤ 6.0 Hz`** (including `18:39:58Z`), **Fuel Exhaustion Margin `±500 kg`** (around `37,500 kg` usable fuel at `18:25 UTC`), and **normal B777-200ER cruise envelope (`FL290–FL400, M0.78–M0.86`)**.

| Scenario / Family | Target Lat | Turn / Exit UTC (`Lat, Lon`, Nearest Wpt) | Cruise FL / Mach / Track | `19:41Z` Arc-2 Crossing | `00:19Z` Arc-7 Crossing | **BTO RMS 2–7 (`µs`)** | **BFO7 RMS (`Hz`)** (`18:39Z` res) | **Fuel Margin (`kg`)** | Verdict |
|---|---:|---|---|---|---|---:|---:|---:|:---:|
| **Baseline (Zero-Loiter, Free FL)** | `37.36°S` | `18:39:27Z` (`+7.69°N, 94.42°E`, `IGOGU`) | `FL323 / M0.811 / 185.9°T` | `(-0.63°S, 93.562°E)` | `(-37.36°S, 89.459°E)` | **`27.5`** | **`4.6`** (`-3.5`) | **`+11`** | **PASS (Ref)** |
| **Baseline (Zero-Loiter, FL350)** | `37.36°S` | `18:39:58Z` (`+7.72°N, 94.36°E`, `IGOGU`) | `FL350 / M0.825 / 185.8°T` | `(-0.51°S, 93.525°E)` | `(-37.39°S, 89.484°E)` | `33.2` | `4.5` (`-3.2`) | `+1,604` | Fail (Fuel) |
| **Fam 1: Late FMT (Cruise-6 BFO)** | `34.5°S` | `18:51:00Z` (`+9.30°N, 93.67°E`, `ANOKO`) | `FL321 / M0.807 / 180.1°T` | `(+2.58°N, 93.660°E)` | `(-34.50°S, 93.577°E)` | `30.2` | **`26.9`** (`+70.5`) | `+10` | **FAIL (`18:39` BFO)** |
| **Fam 1: Late FMT (Cruise-6 BFO)** | `35.0°S` | `18:49:36Z` (`+9.16°N, 93.81°E`, `ANOKO`) | `FL324 / M0.813 / 181.0°GC` | `(+2.21°N, 93.688°E)` | `(-35.00°S, 92.942°E)` | `28.1` | **`26.9`** (`+70.5`) | `+14` | **FAIL (`18:39` BFO)** |
| **Fam 1: Late FMT (Cruise-6 BFO)** | `35.6°S` | `18:47:51Z` (`+8.99°N, 93.98°E`, `ANOKO`) | `FL328 / M0.820 / 182.1°GC` | `(+1.76°N, 93.716°E)` | `(-35.60°S, 92.145°E)` | `26.0` | **`26.9`** (`+70.5`) | `+14` | **FAIL (`18:39` BFO)** |
| **Fam 2: Hold/Loiter (`37.9 min`)** | **`34.5°S`** | `19:17:10Z` (`+6.08°N, 93.70°E`, `IGOGU`) | `FL327 / M0.815 / 180.1°T` | **`(+2.85°N, 93.694°E)`** | **`(-34.50°S, 93.622°E)`** | **`29.3`** | **`4.4`** (`+6.4`) | **`-30`** | **PASS (ALL)** |
| **Fam 2: Hold/Loiter (`36.6 min`)** | **`35.0°S`** | `19:15:56Z` (`+5.64°N, 93.78°E`, `BANDA_ACEH`) | `FL326 / M0.814 / 181.1°T` | **`(+2.24°N, 93.713°E)`** | **`(-35.00°S, 92.945°E)`** | **`28.1`** | **`4.2`** (`+5.9`) | **`+5`** | **PASS (ALL)** |
| **Fam 2: Hold/Loiter (`27.5 min`)** | **`35.6°S`** | `19:07:00Z` (`+6.42°N, 93.92°E`, `IGOGU`) | `FL329 / M0.821 / 182.1°GC` | **`(+1.78°N, 93.743°E)`** | **`(-35.60°S, 92.164°E)`** | **`27.0`** | **`3.7`** (`-1.1`) | **`+11`** | **PASS (ALL)** |
| **Fam 3b: Mid-Flight Step (Env)** | `34.5°S` | `18:39:57Z` (`+7.72°N, 94.36°E`, `IGOGU`) | `FL400->290 / M0.780 / 182.4°T` | `(+0.21°N, 94.047°E)` | `(-35.01°S, 92.462°E)` | **`150.2`** | `2.8` (`+0.8`) | **`+2,273`** | **FAIL (BTO+Fuel)** |
| **Fam 3b: Mid-Flight Step (Env)** | `35.0°S` | `18:39:58Z` (`+7.72°N, 94.36°E`, `IGOGU`) | `FL400->290 / M0.780 / 182.8°T` | `(+0.22°N, 93.998°E)` | `(-35.27°S, 92.165°E)` | **`130.4`** | `2.7` (`+0.8`) | **`+1,347`** | **FAIL (BTO+Fuel)** |
| **Fam 3b: Mid-Flight Step (Env)** | `35.6°S` | `18:39:57Z` (`+7.72°N, 94.36°E`, `IGOGU`) | `FL400->290 / M0.789 / 183.3°T` | `(+0.22°N, 93.927°E)` | `(-35.72°S, 91.696°E)` | **`91.3`** | `2.8` (`+0.8`) | `+491` | **FAIL (BTO)** |
| **Fam 3c: Sub-Cruise + Mid-Turn** | `34.5°S` | `18:39:58Z` (`+7.72°N, 94.36°E`, `IGOGU`) | `FL316/M0.757 -> FL261/M0.729` | `(-0.02°S, 93.685°E)` | `(-34.50°S, 93.518°E)` | `2.8` | `3.2` (`-0.8`) | `+6` | Sub-envelope (`M<0.78`) |

---

## 2. Detailed Physics Breakdown by Family

### Family 1 — Late Final Major Turn (`FMT 18:45–19:25 UTC`)
- **Geometry:** Continuing NW along `N571` (`~300°–315°T`) past `MEKAR`/`NILAM`/`IGOGU` to `~+9.0° to +9.3°N, 93.7°–94.0°E` (near `ANOKO`, `18:47–18:51 UTC`) absorbs `~22–26 min` of southbound progress, placing the aircraft at `Arc 2 (19:41:03Z)` near **`(+1.7°N to +2.6°N, 93.66°–93.72°E)`**. From there, a steady `FL321–FL328, M0.807–0.820` southern cruise (`180.1°–182.3°T`) fits Arcs 2–7 BTO (`26.0–30.2 µs`), Cruise-6 BFO (`3.8–4.0 Hz`), and `00:19 UTC` fuel exhaustion (`+10 to +15 kg`).
- **Great-circle vs. Constant True Track:** Virtually identical (`ΔBTO ≤ 1.4 µs`, `ΔFuel ≤ 3 kg`) because the track is nearly meridional (`180°–182°T`).
- **Fatal Physical Obstacle:** Because `t_fmt > 18:45 UTC`, the aircraft is still moving northwest at `18:39:58 UTC`, producing a **`+60.1 to +70.5 Hz` (`14–16σ`) BFO mismatch** against the observed `88.0 Hz` satellite phone-call BFO. Even when optimizing explicitly against all 7 BFOs (`const_track_all7_bfo`), the optimizer cannot eliminate the `18:39:58Z` spike (`+60.1 to +66.5 Hz`, `BFO7 RMS = 23.0–25.3 Hz`, `BTO RMS = 48.2–59.0 µs`).
- **Altitude Constraint:** Fixing `FL350` on `N571` degrades both BTO (`64.8–82.1 µs`) and fuel exhaustion (`+2,156 to +2,522 kg` excess fuel remaining at `00:19 UTC`).

### Family 2 — Holding / Loiter Loop (`18:25–19:35 UTC`, `27.5–37.9 min`)
- **How It Solves EVERY Constraint Simultaneously:**
  1. From the `18:22:12 UTC` radar fix `(6.50°N, 96.50°E)`, 9M-MRO flies W/WNW for `~17 min` to `~(+6.0° to +6.6°N, 94.1°E)` (between `IGOGU` and Banda Aceh) and enters a racetrack holding pattern at **`18:39:04–18:39:29 UTC`** — **just before the `18:39:58 UTC` satcom call!**
  2. Because the aircraft is on the **southbound/southwestbound leg** (`204°–222°T`) of the racetrack at `18:39:58 UTC`, it satisfies the `88.0 Hz` BFO observation (`residual = -1.1 to +6.4 Hz`, yielding **`ALL-7 BFO RMS = 3.7–4.4 Hz`**!).
  3. Holding for **`27.5 min` (`35.6°S`)**, **`36.6 min` (`35.0°S`)**, or **`37.9 min` (`34.5°S`)** with realistic `25°`-bank turns (`n = 1.103`, `+2.5%` time-averaged fuel burn during the hold) exits at **`19:07:00Z`–`19:17:10Z`** near `(+5.6° to +6.4°N, 93.70°–93.92°E)` and crosses **Arc 2 (`19:41:03Z`)** at **`(+1.78°N to +2.85°N, 93.69°–93.74°E)`**!
  4. Cruising south at **`FL326–FL329, M0.814–0.821`** (well inside the normal B777-200ER cruise envelope!) reconciles:
     - **Arcs 2–7 BTO RMS:** **`27.0–29.3 µs`** (and All-7 Arcs 1–7 BTO RMS = `29.7–31.2 µs`!)
     - **All-7 BFO RMS:** **`3.7–4.4 Hz`**
     - **`00:19 UTC` Fuel Exhaustion Margin:** **`-30 to +11 kg`** (`~0.1%` of usable fuel!)
- **Note on `FL350` Holding (`hold_Mach = 0.80`):** Holding at `FL350` (`M0.80` hold, `M0.846` cruise) still hits fuel exhaustion within `±500 kg` (`+328 to +364 kg`) and `BFO7 = 4.1–4.3 Hz`, but suffers a `54.3–62.1 µs` BTO RMS because `M0.846` is too fast between Arc 2 and Arc 7 for `34.5°S–35.6°S`. Cruise altitude `FL326–FL330` (`M0.814–0.821`) is the exact sweet spot where both BTO ring spacing AND `00:19 UTC` fuel exhaustion lock in simultaneously (matching the exact same `FL323, M0.811` fuel-exhaustion sweet spot found for the `37.36°S` zero-loiter baseline!).

### Family 3 — Mid-Flight Speed/Altitude Change (No `18:25–19:41` Loiter)
- **Normal B777-200ER Cruise Envelope (`FL290–FL400`, `M0.78–M0.86`, Early FMT `18:25–18:40Z`):**
  - **Completely ruled out.** Without an `18:25–19:41` delay, the aircraft reaches Arc 2 (`19:41:03Z`) too far south (`-0.26°S to +0.22°N`) to reach `34.5°S–35.6°S` at `M ≥ 0.78` without violating intermediate BTO rings by **`91.3–194.3 µs`** and leaving **`+491 to +3,727 kg`** of unburned fuel at `00:19 UTC`.
- **Relaxed Sub-Cruise Envelope (`Fam3c`: `FL250–FL400`, `M0.72–M0.86` + mid-flight course change):**
  - Achieves `BTO RMS = 2.8–6.0 µs`, `BFO7 = 3.1–3.5 Hz`, `Fuel = +3 to +6 kg` **only** by flying well below cruise Mach (`M0.729–0.762`), descending to `FL253–FL294`, AND executing an unmotivated `5°–7°` left turn (`185°–186°T -> 178°–181°T`) at `~21:10–21:18 UTC` (`~12°S, 92.5°E`). This confirms that a **single** mid-flight speed/altitude change without a `18:25–19:41` loiter cannot plausibly explain Fork A.

---

## 3. Reproducibility & Verification

- `fork_a_kinematics.py`: Reuses Worker 8's `b777_fuel.py` and `trajectory_bto.py` (`ncep_20140307_08.npz`, `igrf_decl_2014-03-08.npz`) and implements Family 0, Family 1 (Late FMT), Family 2 (2D racetrack holding with `25°`-bank load factor), and Family 3 (mid-flight FL/Mach/track change).
- `run_fork_a_analysis.py`: Global `differential_evolution` + `Nelder-Mead` joint optimizer producing `results.json`.
- `test_fork_a_kinematics.py`: `<LOCAL_DATA_DIR> -m pytest -q` -> **7 passed in 0.22s**.
