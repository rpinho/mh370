# MH370 Wave 4 Worker 1 (`Lead #56`): Cloud-Penetrating Ka/Ku-Band Radar Altimeter Oil-Slick Scan (`SARAL/AltiKa` 35.75 GHz & `Jason-2` 13.575 GHz, Mar 8–12, 2014)

## Executive Verdict: **NULL (No Cloud-Penetrating Radar Altimeter Oil-Slick Anomaly Survived Placebo Control)**

Because marine stratocumulus covered `81–100%` of the 7th Arc (`29°S–37.6°S`) at `00:19 UTC` on March 8, 2014 (blinding optical/IR imagery), we conducted a cloud-penetrating radar altimeter scan using **100% real, zero-auth official NOAA NetCDF archives**:
- **`SARAL/AltiKa` (35.75 GHz Ka-band, 1 Hz)** from NOAA STAR RADS v4 (`cycle 011`, `17` corridor passes, `9.4 MB`; `5` event + `9` placebo passes within `±150 km` of the 7th Arc).
- **`Jason-2` (13.575 GHz Ku-band, 1 Hz & 20 Hz ~290 m along-track)** from NOAA NCEI OSTM/Jason-2 GDR-D (`cycles 208–209`, `22` corridor passes, `138.4 MB`; `7` event + `9` placebo passes within `±150 km` of the 7th Arc).

**Key Finding:** No oil-slick capillary-damping backscatter spike (`Δσ0 > +2.0 dB` over local `±25 km` clean-ocean median) survived placebo control (`Mar 1–7, 2014`) in any of the three datasets:
- **`SARAL/AltiKa` Ka-band 1 Hz:** `0 / 273` event points vs `2 / 466` placebo points (Fisher one-sided `p = 1.000`; pass-peak exact permutation `p = 0.5535`).
- **`Jason-2` Ku-band 1 Hz:** `0 / 347` event points vs `4 / 665` placebo points (Fisher `p = 1.000`; pass-peak exact permutation `p = 0.8849`).
- **`Jason-2` Ku-band 20 Hz (~290 m):** `36 / 6,930` event points (`rate = 0.00520`, peak `+4.01 dB`, all in Pass 142 at `+72.7 h`, `33.4°S–33.7°S`, `288–294 km` north of Fork A under glassy calm winds `0.75–1.31 m/s`) vs `103 / 13,287` placebo points (`rate = 0.00775`, peak `+8.64 dB` on March 4 right at `35.09°S, 93.39°E` — `31.4 km` from Fork A under `0.0–0.16 m/s` winds). Fisher one-sided `p = 0.9868`; pass-peak exact permutation `p = 0.8450`.
- **Moderate-wind (`U10 ≥ 3.0 m/s`) bloom-free ocean:** **ZERO (`0`)** anomalies in BOTH event and placebo windows across all 30 corridor passes (`21,968` total clean measurements).
- **Anti-false-negative audit:** **ZERO (`0`)** rain- or quality-flagged positive spikes `> +2.0 dB` across all 30 passes — proving our quality filters did not mask any genuine specular oil slick.

---

## 1. Data Provenance (Zero Synthetic Data)

All NetCDF files were downloaded directly via HTTP 200 with SHA-256 verification recorded in [`data/manifest.json`](data/manifest.json):

| Mission | Sensor / Band | Archive (Zero-Auth HTTP 200) | Corridor Passes (`28°S–40°S, 85°E–102°E`) | Within `±150 km` of 7th Arc (Event / Placebo) | Total Size |
|---|---|---|---|---|---|
| `SARAL/AltiKa` | AltiKa Ka-band `35.75 GHz` (1 Hz, ~6.6 km) | NOAA STAR RADS v4 (`sa/a/c011/`) | `17` (`8` ev / `9` pl) | `5` / `9` | `9.4 MB` |
| `Jason-2` | Poseidon-3 Ku-band `13.575 GHz` (1 Hz & 20 Hz, ~290 m) | NOAA NCEI GDR-D (`cycle208/`, `cycle209/`) | `22` (`9` ev / `13` pl) | `7` / `9` | `138.4 MB` |

Event window boundary: `2014-03-08 00:19:00 UTC` (7th Arc BTO) through `2014-03-12 23:59:59 UTC`. Placebo control window: `2014-03-01 00:00:00 UTC` through `2014-03-08 00:19:00 UTC`.

---

## 2. Closest Event-Window Passes to the 7th Arc, Fork A, and Diamantina

Four event-window passes directly grazed the primary MH370 search zones — including **`Jason-2` Pass 066 just `88.5 minutes` (`+1.48 h`) after the 00:19 UTC 7th Arc BTO**:

| Mission | Cycle / Pass | Closest Arc UTC | `Δt` vs 00:19Z | Min Dist 7th Arc | Min Dist Fork A (`35.05°S, 93.05°E`) | Min Dist Diamantina (`37.50°S, 89.35°E`) | Sea State (`SWH`, `Wind`) | Peak `Δσ0` (1 Hz / 20 Hz) | Anom `>+2 dB` |
|---|---|---|---|---:|---:|---:|---|---:|---:|
| **`Jason-2`** | **c209 / p066** (desc) | `2014-03-08 01:47:29Z` | **`+1.48 h`** | **`0.10 km`** (`34.71°S, 93.48°E`) | **`51.9 km`** | `467.3 km` | `4.21 m`, `6.45 m/s` | `0.31 dB` / `1.16 dB` | `0` / `0` |
| `Jason-2` | c209 / p077 (asce) | `2014-03-08 11:40:14Z` | `+11.35 h` | `76.18 km` (`39.24°S, 85.03°E`) | `438.9 km` | `248.6 km` | `2.90 m`, `5.42 m/s` | `0.34 dB` / `1.40 dB` | `0` / `0` |
| **`SARAL/AltiKa`** | **c011 / p281** (asce) | `2014-03-09 00:36:38Z` | **`+24.29 h`** | **`0.54 km`** (`38.16°S, 88.62°E`) | `473.0 km` | **`80.5 km`** | `2.52 m`, `6.36 m/s` | `0.39 dB` / — | `0` |
| `Jason-2` | c209 / p092 (desc) | `2014-03-09 02:10:32Z` | `+25.86 h` | `0.31 km` (`38.76°S, 87.56°E`) | `627.9 km` | `204.2 km` | `2.54 m`, `6.15 m/s` | `0.37 dB` / `0.97 dB` | `0` / `0` |
| `SARAL/AltiKa` | c011 / p294 (desc) | `2014-03-09 11:52:25Z` | `+35.56 h` | `1.27 km` (`39.65°S, 85.81°E`) | `517.5 km` | `245.3 km` | `2.66 m`, `2.22 m/s` | `1.64 dB` / — | `0` |
| `SARAL/AltiKa` | c011 / p309 (asce) | `2014-03-10 00:06:24Z` | `+47.79 h` | `2.11 km` (`33.33°S, 95.07°E`) | `223.8 km` | `601.2 km` | `2.43 m`, `4.67 m/s` | `0.50 dB` / — | `0` |
| `Jason-2` | c209 / p116 (desc) | `2014-03-10 00:35:51Z` | `+48.28 h` | `130.40 km` (`28.02°S, 101.19°E`) | `1034.4 km` | `1461.1 km` | `2.92 m`, `6.04 m/s` | `0.31 dB` / `1.07 dB` | `0` / `0` |
| `SARAL/AltiKa` | c011 / p322 (desc) | `2014-03-10 11:18:46Z` | `+59.00 h` | `1.03 km` (`32.49°S, 95.88°E`) | `184.5 km` | `429.6 km` | `2.53 m`, `5.05 m/s` | `0.25 dB` / — | `0` |
| `Jason-2` | c209 / p142 (desc) | `2014-03-11 00:59:12Z` | `+72.67 h` | `0.81 km` (`33.04°S, 95.35°E`) | `285.6 km` | `697.6 km` | `2.52 m`, `2.90 m/s` | `1.25 dB` / **`4.01 dB`**\* | `0` / `36`\* |
| **`Jason-2`** | **c209 / p153** (asce) | `2014-03-11 10:52:57Z` | **`+82.57 h`** | **`0.19 km`** (`38.17°S, 88.59°E`) | `203.2 km` | **`24.7 km`** | `1.97 m`, `5.47 m/s` | `0.36 dB` / `1.35 dB` | `0` / `0` |
| `SARAL/AltiKa` | c011 / p367 (asce) | `2014-03-12 00:42:12Z` | `+96.39 h` | `0.59 km` (`38.84°S, 87.39°E`) | `598.3 km` | `203.3 km` | `1.88 m`, `6.01 m/s` | `0.30 dB` / — | `0` |
| **`Jason-2`** | **c209 / p168** (desc) | `2014-03-12 01:22:24Z` | **`+97.06 h`** | **`1.87 km`** (`37.54°S, 89.58°E`) | `405.3 km` | **`16.1 km`** | `1.89 m`, `5.57 m/s` | `0.36 dB` / `1.16 dB` | `0` / `0` |

\*Pass 142's 20 Hz spikes occurred at `33.40°S–33.66°S, 95.55°E–95.70°E` (`288–294 km` north of Fork A) inside a glassy calm patch (`U10 = 0.75–1.31 m/s`, baseline `σ0 = 16.5–17.9 dB`), characteristic of natural low-wind `σ0` blooms and strictly weaker/less frequent than identical low-wind blooms in the March 1–7 placebo passes (e.g., March 4 Pass 229 at `35.09°S, 93.39°E`: `U10 = 0.0–0.16 m/s`, `Δσ0 = +8.64 dB`).

---

## 3. Event vs. Placebo Statistical Summary

| Dataset | Event Passes / Clean Pts | Placebo Passes / Clean Pts | Event Anom (`>+2 dB`, rate) | Placebo Anom (`>+2 dB`, rate) | Fisher `p` (ev > pl) | Pass Peak `Δσ0` Mean / Max (ev vs pl) | Exact Perm `p` (ev > pl) | `U10 ≥ 3 m/s` Anom (ev / pl) |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| **`SARAL/AltiKa` Ka 1 Hz** | `5` / `273` | `9` / `466` | `0` (`0.00000`) | `2` (`0.00429`) | `1.0000` | `0.616 / 1.64` vs `0.668 / 2.54 dB` | `0.5535` (2,002 combs) | `0` / `0` |
| **`Jason-2` Ku 1 Hz** | `7` / `347` | `9` / `665` | `0` (`0.00000`) | `4` (`0.00602`) | `1.0000` | `0.471 / 1.25` vs `1.194 / 3.90 dB` | `0.8849` (11,440 combs) | `0` / `0` |
| **`Jason-2` Ku 20 Hz** | `7` / `6,930` | `9` / `13,287` | `36` (`0.00520`) | `103` (`0.00775`) | `0.9868` | `1.589 / 4.01` vs `2.624 / 8.64 dB` | `0.8450` (11,440 combs) | `0` / `0` |

### Matched Repeat-Track Control (`Jason-2` Cycle 208 Placebo vs. Cycle 209 Event)
Three `Jason-2` event passes have exact 9.92-day repeat-track matches in the placebo window:
- **Pass 153 (`24.7 km` from Diamantina):** 20 Hz peak `Δσ0` was `1.37 dB` (placebo) vs `1.35 dB` (event, `+82.6 h`), `0` anomalies in both.
- **Pass 168 (`16.1 km` from Diamantina):** 20 Hz peak `Δσ0` was `1.38 dB` (placebo) vs `1.16 dB` (event, `+97.1 h`), `0` anomalies in both.
- **Pass 142 (`285.6 km` north of Fork A):** 20 Hz peak `Δσ0` rose from `1.44 dB` (placebo, `U10 = 6.79 m/s`) to `4.01 dB` (event, `+72.7 h`, `U10 = 0.75–1.31 m/s`), fully explained by the drop into calm-wind `σ0`-bloom regime.

---

## 4. Physical & Geometric Interpretation (Caveats)

1. **1D Nadir Sampling Limit:** Radar altimeters are nadir-pointing 1D profilers (pulse-limited footprint `~8–12 km` diameter), not wide-swath imaging radars. While `Jason-2` Pass 066 (`+1.48 h`, `51.9 km` from Fork A), `Jason-2` Pass 153/168 (`16–25 km` from Diamantina), and `SARAL/AltiKa` Pass 281 (`+24.3 h`, `80.5 km` from Diamantina) definitively rule out an oil slick crossing their exact nadir tracks, inter-track spacing (`~100–300 km`) means a localized (`1–15 km`) jet-fuel slick between tracks would not be intercepted.
2. **Rough Post-Impact Sea State (`SWH = 4.21 m`):** `Jason-2` Pass 066 directly measured **`SWH = 4.21 m` and `U10 = 6.45 m/s`** on the 7th Arc at `34.7°S` just `88.5 minutes` after `00:19 UTC` — an energetic Southern Indian Ocean sea state that rapidly emulsifies and evaporates light Jet A-1 aviation fuel, further explaining the absence of persistent multi-day slicks.

---

## 5. Reproducibility

- [`download_altimetry.py`](download_altimetry.py): Downloads & SHA-256-verifies all 39 NetCDF passes from NOAA STAR RADS and NOAA NCEI GDR-D.
- [`slick_scan.py`](slick_scan.py): Runs the `±25 km` clean-ocean median `Δσ0 > +2.0 dB` detector, anti-false-negative check, and exact permutation/Fisher placebo tests, outputting [`results.json`](results.json).
- [`test_slick_scan.py`](test_slick_scan.py): Unit & integration test suite (`pytest -q`).
