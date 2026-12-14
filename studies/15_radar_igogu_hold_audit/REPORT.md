# MH370 Wave 3 Worker 1: Military Radar Coverage, Kinematic Continuity (`18:22–19:41 UTC`), Smooth `≤25°`-Bank Hold, and `18:55:37 UTC` VIIRS DNB Pixel Audit

## Executive Verdict

1. **Regional 2014 Primary Radar Visibility — FEASIBLE (100% Invisible to All Active 2014 Radars; Southern Hold Also Invisible to Car Nicobar):**
   - **RMAF Western Hill (Penang, `830 m` ASL, `245 NM` max)** sees MH370 at `18:22:12 UTC` (`233.2 NM` to `(6.50°N, 96.50°E)`, `244.9 NM` to `MEKAR`), then loses it `~1.5 min` later. During the entire `IGOGU` / NW-Aceh hold (`354–407 NM`), the aircraft is **`68–120 NM` beyond Western Hill's `4/3 R_e` radio horizon (`286 NM` at FL330)** — radar floor **`55,800–74,200 ft`** (`0.0 min` visible).
   - **RMAF Butterworth AFB (`10 m` ASL)** (`83,900–105,900 ft` floor), **RTAF Phuket (`529 m` ASL, `240 NM` max)** (`264–340 NM`, `30,100–44,900 ft` floor), and **IAF Port Blair (`80 m` ASL)** (`305–417 NM`, `53,700–80,900 ft` floor) all have **`0.0 min` visibility** during the hold.
   - **IAF Car Nicobar (`9.15°N, 92.82°E`, `15 m` ASL, `200 NM` max, `231 NM` horizon):**
     - Geometrically sees the **northern Wave 2 holds (`6.0°–6.6°N`)** at `167–200 NM` (`9.3–38.1 min`, floor `16,600–24,300 ft`) — consistent with non-detection *only* because Indian military officials confirmed Andaman & Nicobar radars operated "as-required" / not 24/7 overnight in 2014.
     - **Shifting the hold `~40–60 NM` south to `4.8°–5.8°N`** (our smooth `≤25°`-bank `35.0°S` hold and `35.6°S` VIIRS-intercept hold) pushes the ENTIRE hold to **`213.6–268.8 NM`** from Car Nicobar — **`0.0 min` visible** even if Car Nicobar *had* been switched on!
   - **Indonesian TNI-AU Sabang (`5.89°N, 95.32°E`, `55–119 NM`) & Lhokseumawe (`5.23°N, 96.95°E`, `155–214 NM`):** Both have geometric line-of-sight to the hold (Lhokseumawe is partially screened by Aceh's Northern Barisan Ridge / Mount Seulawah Agam `1,810 m`, raising its floor to `18,000–30,700 ft`, but FL324–330 still clears it). Non-detection relies on TNI-AU's official March 2014 statement that northern Sumatra military primary radars were **switched off overnight** (`01:22–02:41 WIB`).

2. **Kinematic Continuity & Bank-Angle Audit — Wave 2 Over-Bank Bug Caught & Fixed (`≤25°`-Bank Smooth Autopilot Hold STILL PASSES):**
   - **Audit Finding on Wave 2 Family 2:** Wave 2's `5.0 min` racetrack (`35.6S_GreatCircle_FreeFL`) allocated `60.0 s` per `180°` turn at `TAS = 490 kt`, physically requiring a **`53.4°` bank angle** (`R = 2.60 NM`) — exceeding the B777-200ER autopilot limit (`25°`) by more than `2×`. Wave 2's `flex_period` holds (`9.1–11.3 min`) still required **`30.7°–36.3°` bank** and had instantaneous heading jumps of `36.9°–68.3°` (entry) and `68.8°–165.8°` (exit).
   - **Fix Verified (`simulate_smooth_bank_hold`):** Enforcing **exact B777 autopilot `≤25.0°` bank kinematics** (`ω = g tan(25°)/TAS ≈ 1.04°/s`, `t_180 ≈ 172 s`, `R ≈ 7.45 NM`, **zero instantaneous heading jumps**) STILL reconciles Fork A with ALL 7 BTOs, ALL 7 BFOs, and `00:19 UTC` fuel exhaustion:
     - **`35.6°S` Smooth `≤25°` Hold:** `BTO RMS = 27.65 µs`, `BFO7 RMS = 3.73 Hz`, `Fuel = +4.9 kg` — **STRICT PASS**.
     - **`35.0°S` Smooth `≤25°` Hold:** `BTO RMS = 28.11 µs`, `BFO7 RMS = 3.62 Hz`, `Fuel = -0.3 kg` — **STRICT PASS** (and `0.0 min` visible to Car Nicobar!).
     - **`34.5°S` Smooth `≤25°` Hold:** `BTO RMS = 31.04 µs` (`+1.04 µs` over `30 µs`), `BFO7 RMS = 4.03 Hz`, `Fuel = +6.5 kg` — **NEAR-PASS**.

3. **Ulich & Bodin `18:55:37 UTC` VIIRS DNB Pixel `(5.357°N, 94.208°E)` — DIRECT DEAD-CENTER INTERCEPT PASSES ALL CONSTRAINTS AT `35.6°S`!**
   - The original Wave 2 `IGOGU` holds miss `(5.357°N, 94.208°E)` at `18:55:37 UTC` by **`40.5–66.4 NM`** (`75–123 km`).
   - **HOWEVER**, a slight `~0.6°` southward shift of the smooth `≤25°`-bank CW racetrack (`4.8°–5.6°N, 93.9°–94.3°E`, entry `18:39:03Z`, `35.95 min` hold, exit `19:15:00Z`, cruise `FL324.2 / M0.8104 / 182.22°T`) **passes dead-center through `(5.357°N, 94.208°E)` at `18:55:37 UTC` (`miss = 0.008 NM = 15 meters`, inside the `750 m` VIIRS pixel!)** while STILL achieving:
     - **Fork A `35.6°S` (`-35.605°S, 92.117°E`)** at `00:19:29 UTC`,
     - **Arcs 2–7 BTO RMS = `29.94 µs`** (`≤ 30 µs` **PASS**),
     - **All-7 BFO RMS = `3.79 Hz`** (`18:39:58Z` residual `-3.44 Hz`, **PASS**),
     - **Fuel Margin = `+4.3 kg`** (`±500 kg`, **PASS**),
     - **Max Bank = `25.0°`** (exact B777 AFDS limit, **PASS**),
     - **`0.0 min` radar visibility** from **Malaysia (Western Hill, Butterworth), Thailand (Phuket), AND India (Port Blair, Car Nicobar)**!
   - Pushing the same single rigid VIIRS-anchored racetrack north to `35.0°S` (`BTO = 71.2 µs`) or `34.5°S` (`BTO = 114.0 µs`) degrades Arc 2–4 BTO because `94.208°E` sits `~28 NM` east of Arc 2's `93.74°E` longitude; reconciling `34.5°S–35.0°S` with the VIIRS pixel would require an asymmetric west-shifted exit leg after `18:55:37Z`.

---

## 1. Regional 2014 Primary Radar Visibility Matrix (`4/3 R_e` Horizon + Terrain Masking)

Evaluated at FL324–330 (`~32,400–33,000 ft`) using exact `4/3 R_e` (`R_eff = 8,494.68 km`) spherical refraction and Sumatra/Aceh/Nicobar terrain screening:

| Radar Site (`Lat, Lon`, Elev) | Max Range / `4/3 R_e` Horizon | 2014-03-07 Operational Status | Wave 2 `IGOGU` Holds (`6.0°–6.6°N`) | Smooth `35.0°S` & VIIRS `35.6°S` Holds (`4.8°–5.8°N`) | Terrain Blockers |
|---|---:|---|---|---|---|
| **RMAF Western Hill, Penang** (`5.424°N, 100.252°E`, `830 m`) | `245 / 286 NM` | **ACTIVE** (last MH370 plot `18:22:12Z` at `233–245 NM`) | `365–398 NM`, floor `60–74k ft` — **`0.0 min`** | `354–401 NM`, floor `56–70k ft` — **`0.0 min`** | None (Earth curvature) |
| **RMAF Butterworth AFB** (`5.460°N, 100.390°E`, `10 m`) | `200 / 229 NM` | **ACTIVE** (C2 hub; airfield radar) | `373–406 NM`, floor `89–106k ft` — **`0.0 min`** | `362–410 NM`, floor `84–100k ft` — **`0.0 min`** | None (Earth curvature) |
| **RTAF Phuket** (`8.110°N, 98.310°E`, `529 m`) | `240 / 273 NM` | **ACTIVE** (lost MH370 westbound `~18:35Z`) | `266–312 NM`, floor `31–45k ft` — **`0.0 min`** | `278–340 NM`, floor `34–48k ft` — **`0.0 min`** | None (Earth curvature) |
| **IAF Port Blair** (`11.650°N, 92.730°E`, `80 m`) | `250 / 242 NM` | **INTERMITTENT** (not 24/7 overnight) | `310–366 NM`, floor `56–79k ft` — **`0.0 min`** | `359–417 NM`, floor `76–95k ft` — **`0.0 min`** | None (Earth curvature) |
| **IAF Car Nicobar** (`9.150°N, 92.820°E`, `15 m`) | `200 / 231 NM` | **INTERMITTENT** (not 24/7 overnight) | `167–218 NM`, floor `17–29k ft` — **`9.3–38.1 min` (if on)** | **`214–269 NM`**, floor `28–38k ft` — **`0.0 min` (OUT OF RANGE!)** | None (Earth curvature) |
| **TNI-AU Sabang (Pulau Weh)** (`5.890°N, 95.320°E`, `220 m`) | `220 / 255 NM` | **OFF OVERNIGHT** (official TNI-AU statement) | `70–103 NM`, floor `0.9–3.2k ft` — `27.7–38.1 min` *(if on)* | `61–119 NM`, floor `0.5–3.5k ft` — `36.1–42.3 min` *(if on)* | Pulau Weh (`617 m`, minor) |
| **TNI-AU Lhokseumawe (Aceh)** (`5.230°N, 96.950°E`, `30 m`) | `220 / 234 NM` | **OFF OVERNIGHT** (official TNI-AU statement) | `174–207 NM`, floor `18–31k ft` — `27.7–38.1 min` *(if on)* | `158–204 NM`, floor `20–30k ft` — `36.1–36.1 min` *(if on)* | **Mt. Seulawah Agam (`1,810 m`) & Aceh Barisan Ridge** |

---

## 2. Kinematic Continuity & Smooth `≤25°`-Bank Autopilot Verification

### A. Wave 2 Bank-Angle Audit vs. Exact Smooth `≤25°`-Bank Solutions

| Model / Target Lat | Hold Window (`UTC`, dur) | Hold Entry → Exit (`Lat, Lon`) | Max Bank (`°`) | `180°` Turn Time / Radius | Cruise `FL / Mach / Track` | **BTO RMS 2–7 (`µs`)** | **BFO7 RMS (`Hz`)** (`18:39Z`) | **Fuel Margin (`kg`)** | **VIIRS `18:55:37Z` Miss (`NM`)** | Verdict |
|---|---|---|---:|---|---|---:|---:|---:|---:|:---:|
| Wave 2 `34.5°S` FlexPeriod | `18:39:15–19:17:10` (`37.9m`) | `(6.47, 94.12) → (6.08, 93.70)` | **`30.7°`** | `135.1 s / 5.82 NM` | `FL327 / M0.815 / 180.1°T` | `29.30` | `4.36` (`+6.4`) | `-30.2` | `60.21` | Over-banked (`>25°`) |
| Wave 2 `35.0°S` FlexPeriod | `18:39:17–19:15:56` (`36.6m`) | `(6.03, 94.16) → (5.64, 93.78)` | **`31.4°`** | `131.5 s / 5.66 NM` | `FL326 / M0.814 / 181.1°T` | `28.14` | `4.21` (`+5.9`) | `+5.1` | `40.48` | Over-banked (`>25°`) |
| Wave 2 `35.6°S` GC (`5m` per) | `18:39:30–19:07:00` (`27.5m`) | `(6.59, 94.09) → (6.42, 93.92)` | **`53.4°`** | `60.0 s / 2.60 NM` | `FL329 / M0.821 / 182.1°GC` | `27.04` | `3.72` (`-1.1`) | `+11.3` | `66.37` | **Unphysical bank (`53°`)** |
| **Smooth `≤25°` `34.5°S`** | `18:39:05–19:15:28` (`36.4m`) | `(6.59, 94.15) → (6.23, 93.53)` | **`25.0°`** | `172.5 s / 7.45 NM` | `FL330 / M0.820 / 180.2°T` | `31.04` | `4.03` (`+4.0`) | `+6.5` | `61.92` | Near-Pass (`+1 µs`) |
| **Smooth `≤25°` `35.0°S`** | `18:38:49–19:21:00` (`42.2m`) | `(5.70, 94.32) → (4.95, 93.78)` | **`25.0°`** | `172.0 s / 7.41 NM` | `FL326 / M0.814 / 181.1°T` | **`28.11`** | **`3.62`** (`+1.8`) | **`-0.3`** | `28.06` | **STRICT PASS** |
| **Smooth `≤25°` `35.6°S`** | `18:38:19–19:12:55` (`34.6m`) | `(6.23, 94.26) → (5.56, 93.90)` | **`25.0°`** | `172.7 s / 7.46 NM` | `FL329 / M0.819 / 182.2°T` | **`27.65`** | **`3.73`** (`-1.6`) | **`+4.9`** | `34.64` | **STRICT PASS** |
| **VIIRS Intercept `35.6°S`** | `18:39:03–19:15:00` (`36.0m`) | `(5.59, 94.33) → (4.82, 93.93)` | **`25.0°`** | `171.8 s / 7.39 NM` | `FL324 / M0.810 / 182.2°T` | **`29.94`** | **`3.79`** (`-3.4`) | **`+4.3`** | **`0.008` (`15 m`!)** | **STRICT PASS (VIIRS HIT!)** |
| VIIRS Intercept `35.0°S` | `18:38:23–19:15:43` (`37.3m`) | `(5.66, 94.40) → (5.14, 93.82)` | `25.0°` | `171.6 s / 7.38 NM` | `FL324 / M0.809 / 181.7°T` | `71.17` | `3.49` (`-0.7`) | `+21.2` | `0.036` (`67 m`) | Fail BTO (Arc 2 `+82 µs`) |
| VIIRS Intercept `34.5°S` | `18:39:28–19:19:53` (`40.4m`) | `(5.55, 94.28) → (5.26, 94.47)` | `25.0°` | `171.8 s / 7.39 NM` | `FL323 / M0.812 / 181.1°T` | `114.00` | `3.75` (`+2.7`) | `-195.0` | `0.012` (`22 m`) | Fail BTO (Arc 2 `+178 µs`) |

### B. `18:22:12 UTC` Radar Endpoint & `18:25–18:28 UTC` SDU Reboot Continuity
- **Pre-hold leg (`18:22:12 → 18:38–18:39 UTC`):** `FL350, M0.84, TAS = 495.4 kt, GS = 500.5–501.4 kt`, heading `247°–272°T`.
- **SDU Reboot Sequence (`18:25:27Z` `12,520 µs`, `18:27:04Z` logon, `18:28:15Z` ack):**
  - From Ashton/Worker 8's `(6.50°N, 96.50°E)`, Arc 1 (`18:25:27Z`) residual is `+39.2 to +46.4 µs` (`~1.0σ` of `43 µs` R600 sigma).
  - From the alternative `MOT MEKAR (6.65°N, 96.34°E)` or `ATSB (6.50°N, 96.35°E)` endpoints (`244.9` and `241.8 NM` from Western Hill), Arc 1 residual *improves* to **`-21.8 to -26.4 µs`** (`0.5σ`), merely shifting hold entry `~1.5 min` earlier.

---

## 3. Reproducibility & Verification

- `radar_horizon.py`: Exact `4/3 R_e` spherical radio-horizon, elevation-angle, radar-floor, and Sumatra/Aceh/Nicobar terrain-masking engine.
- `kinematics_viirs_audit.py` & `refine_viirs_holds.py`: Replays Wave 2 Family 2 trajectories, audits true bank angles & heading jumps, and optimizes kinematically exact `≤25°`-bank smooth autopilot holds (both unconstrained and VIIRS-pixel-constrained) -> `results.json`.
- `test_radar_igogu_audit.py`: `<LOCAL_DATA_DIR> -m pytest -q` -> **6 passed in 0.67s**.
