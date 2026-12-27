# MH370 Study 31: Refereed Unified 252 Hz + Calibrated-POD Posterior v2 (Correlated Sonar Misses, Final-Descent BFO Bayes Court, and 28-Endpoint Coverage Audit)

**Disclaimer:** Conditional model calculation only. This analysis does **not** locate MH370 and provides no basis for claiming a wreckage location. All numbers depend on the stated flight model, coverage masks, and detection-rate assumptions. Coverage classifications (`COVERED_*`) mean imaged or traced in public layers, not cleared of wreckage.

**Pre-registration:** [`FREEZE.md`](FREEZE.md) (SHA-256 `71e33792714d1750132ab2a746b4770d0f4dc2e7506bbc01ec3f072fe3d3b022`) · [`FREEZE_AMENDMENTS.md`](FREEZE_AMENDMENTS.md)  
**Reproducible Code & Results:** [`scripts/run_unified_v2.py`](scripts/run_unified_v2.py) · [`results/unified_posterior_v2.json`](results/unified_posterior_v2.json)

---

## 1. Executive Summary

This study extends the Wave 2 unified MH370 posterior (`196,353` `252 Hz`-corrected trajectories paired with `7,634,953` calibrated ATSB steep-ground POD seabed pixels) to address `LEADS.md` #47, `LEADS.md` #50, and `rpinho/mh370` Section 7:

1. **AF447-Motivated Correlated Sonar Misses (`LEADS.md` #47) Boost Overlap Seams (`2.38x-5.04x`) but Barely Move the Global Map (`< 0.3 pp` for `rho <= 0.75`; `0.51 pp` at uniform `rho = 1.0`):**
   - Across `166,847.7 km²` of modeled searched seabed in `32°S-40°S` (`119,778.9 km²` ATSB 2014-17 4-layer mosaic, `43,610.5 km²` OI 2018 traced coverage, `8,512.0 km²` Armada 2025-26 dwell proxy), only **`4,971.3 km²` (`2.98%`)** is covered by two or more campaigns (`82.5 km²` triple-covered; `896.7 km²` hard-terrain overlap with `slope >= 10°` or `sz >= 100 m`).
   - Under the Gaussian-copula miss model (`rho in {0, 0.25, 0.50, 0.75, 1.0}`), multiply-covered posterior share at `10 NM` rises from `0.1950%` to `0.4640%` (terrain-coupled `rho = 0.75`) or `0.9836%` (uniform `rho = 0.75`).
   - Because `97.02%` of searched ground has only a single campaign pass (mathematically invariant to `rho`), total searched-core posterior share shifts by only `+0.0138 pp` at `10 NM` and `+0.0894 pp` at `25 NM` (terrain-coupled `rho = 0.75`).
2. **Joint Empty-Search x `00:19 UTC` Final-Descent BFO Bayes Court & Relaxed Assumptions (`LEADS.md` #50):**
   - Conditioned on `32-40°S`, empty seabed searches alone favor wider cross-arc spread (`BF_search = 2.316x` for `25 NM`, `4.423x` for `45 NM`) and lower flat POD (`2.320x` for `p0 = 0.75`). Treating out-of-domain trajectory mass as unsearched in both variant and baseline (`BF_uncond`, where `sdu_bias_m10Hz` has `45.2%` north of `32°S`), a `-10 Hz` common SDU bias reaches `4.49x` (or `4.83x` if baseline outside mass were fully detected).
   - Shifting or dropping the `19:41 UTC` BFO (`6-8 Hz` residual cited in `rpinho/mh370` Section 7; this replay's weighted mean is `+2.63 Hz`) leaves in-domain `BF_search = 1.000x` (`BF_uncond <= 1.05x`).
   - Conditioned on `00:19:29 (+182 Hz)` and `00:19:37 (-2 Hz)` BFOs, steep accelerating descent beats `45 NM` glide across all 12 sensitivity rows (`joint log10 BF = +9.99` to `+386.90`, min OCXO; note large values reflect Gaussian tails and grid sums, not literal odds).
   - **Single-point-of-failure & sink-rate sensitivity:** Dropping `00:19:37 (-2 Hz)` leaves the `1-burst` joint value vs `45 NM` glide negative in **8 of 12** sensitivity rows with min OCXO (even at `sigma_BFO = 20 Hz, sigma_df0 = 1.52 Hz`: `-0.21` vs `25 NM`, `-0.49` vs `45 NM`). At `(4.3, 1.52) Hz` (min OCXO, fine grid), `1-burst` joint `log10 BF` vs `45 NM` falls from `+4.73` at the frozen `-3,000 fpm` glide ceiling to `-0.46` at `-4,000 fpm` and `-1.12` at `-5,000 fpm`.
3. **All 28 Unchecked Bibliography Entries (`32` Coordinates) Audited Against the Complete Eastern Branch of Arc 7 (`doc.kml`) & Calibrated POD:**
   - `10` covered (imaged/traced; includes two range entries judged at their midpoints: UWA `~91%` inside OI 2018 trace, JIT/IG `~51%`), `1` partial coverage (Blelly & Marchand CAPTION trapeze: `27.9%` within `5 km`, `54.5%` within `15 km`, mean calibrated POD `0.26` at `5 km` / `0.50` at `15 km`), `9` unsearched near-arc (`<= 45 NM`, including Javanomaly `-2.9 NM` and Kristensen `+15.7 NM` on the northern branch, Godfrey revised WSPR `+42.7 NM` with `0%` OI 2018 trace in its `30 km` disk, Stephens `-33.6 NM`, and 5 northern-arc points `20.5-26.0°S`), `2` outside searched corridor (`55-58 NM` off-arc: Bailey, Pleter), and `10` far off-arc (`> 150 NM`).
   - **Ulich & Bodin (Nov 2026, `37.35°S, 89.30°E`):** `-2.74 NM` NW of Arc 7, `100.0%` ATSB-imaged within both `5 km` and `15 km`, mean calibrated POD **`0.893`** (`5 km`, slope `4.49°`).

---

## 2. Pre-Registered Controls (`C1-C4`)

| Control | Description | Result | Status |
|---|---|---|:---:|
| **C1** | Wave 2 exact regression at `rho = 0` (`10, 25, 45 NM`) | Max absolute difference `< 1e-12` in `P(no detection)` and `searched_posterior` | **PASS** |
| **C2** | Gaussian-copula exactness + AF447-motivated 2-pass synthetic check (`200,000` worlds, true `rho = 0.50`; code verification, not empirical fit to AF447) | `p = 0.95` 2-pass miss: `rho = 0` (`0.0025`), `rho = 0.50` (`0.0122`), `rho = 1` (`0.0500`); synthetic empirical multi-pass share matches copula (`z = 1.07 < 2.0`) vs independent (`z = 29.90`) | **PASS** |
| **C3** | `300` properly conditioned empty-search worlds (`1220` simulated) with same Module 2 BFO likelihood on coarser grid (see Amendment 2) | Search-only top-1 = `35.3%` (weakly diagnostic, always picks `glide_45nm`); joint top-1 = `55.7%` (BFO cannot separate steep hypotheses from each other); joint steep-vs-glide accuracy = **`98.3%`** | **PASS** |
| **C4** | Eastern-branch Arc 7 endpoint geometry positive (`-37.80, 89.00`) & negative controls (see Amendment 1) | Positive: `100.0%` ATSB native (`POD = 0.894`); Negative Cambodia: `OFF_ARC_FAR`, `0%`, `359.9 km` from northern branch (fails original `> 5000 km` bar; disclosed); Far negative Maldives: `OFF_ARC_FAR`, `0%`, `4463.8 km` | **PASS (amended)** |

---

## 3. Module 1: Correlated Sonar Misses (`LEADS.md` #47)

### 3.1 Campaign Overlap Geometry (`32°S-40°S`, `7,634,953` Native Pixels)

| Metric | Area (`km²`) | Share of Searched (`%`) |
|---|---:|---:|
| ATSB 2014-17 4-layer mosaic (`>= 50%` max fraction) | `119,778.94` | `71.79%` |
| Ocean Infinity 2018 traced coverage | `43,610.46` | `26.14%` |
| Armada 2025-26 dwell proxy (`3.2 km` slow fixes) | `8,512.04` | `5.10%` |
| Union of all three campaigns (`searched_any`) | `166,847.68` | `100.00%` |
| Multi-campaign overlap (`>= 2` campaigns) | **`4,971.27`** | **`2.98%`** |
| Triple-campaign overlap (ATSB + OI 2018 + Armada) | `82.49` | `0.05%` |
| Hard terrain (`slope >= 10°` or `sz >= 100 m`) inside domain | `25,281.64` | - |
| Hard terrain with multi-campaign overlap | **`896.67`** | **`0.54%`** |

### 3.2 Posterior Sensitivity to Miss Correlation (`rho in {0, 0.25, 0.50, 0.75, 1.0}`)

**Terrain-Coupled Correlation (`rho_c = rho` on hard terrain, `rho / 4` on benign terrain):**

| `rho` | `P(no det)` 10 NM | `P(no det)` 25 NM | `P(no det)` 45 NM | Searched 10 NM | Searched 25 NM | Multi-Pass 10 NM | Multi-Pass 25 NM | Hard-Searched 10 NM |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `0.00` | `11.0170%` | `25.5111%` | `48.7251%` | `94.8645%` | `33.1898%` | `0.1950%` | `0.0942%` | `13.6390%` |
| `0.25` | `11.0248%` | `25.5200%` | `48.7313%` | `94.8681%` | `33.2132%` | `0.2663%` | `0.1291%` | `13.6711%` |
| `0.50` | `11.0345%` | `25.5312%` | `48.7391%` | `94.8726%` | `33.2423%` | `0.3540%` | `0.1726%` | `13.7142%` |
| `0.75` | `11.0467%` | `25.5453%` | `48.7490%` | `94.8783%` | `33.2792%` | `0.4640%` | `0.2278%` | `13.7733%` |
| `1.00` | `11.0633%` | `25.5660%` | `48.7637%` | `94.8860%` | `33.3331%` | `0.6132%` | `0.3085%` | `13.8632%` |

**Uniform Correlation (`rho_c = rho` on all multi-campaign pixels):**

| `rho` | `P(no det)` 10 NM | `P(no det)` 25 NM | `P(no det)` 45 NM | Searched 10 NM | Searched 25 NM | Multi-Pass 10 NM | Multi-Pass 25 NM |
|---:|---:|---:|---:|---:|---:|---:|---:|
| `0.00` | `11.0170%` | `25.5111%` | `48.7251%` | `94.8645%` | `33.1898%` | `0.1950%` | `0.0942%` |
| `0.25` | `11.0368%` | `25.5339%` | `48.7411%` | `94.8737%` | `33.2494%` | `0.3745%` | `0.1833%` |
| `0.50` | `11.0647%` | `25.5662%` | `48.7638%` | `94.8866%` | `33.3337%` | `0.6256%` | `0.3093%` |
| `0.75` | `11.1047%` | `25.6129%` | `48.7967%` | `94.9050%` | `33.4553%` | `0.9836%` | `0.4911%` |
| `1.00` | `11.1828%` | `25.7090%` | `48.8651%` | `94.9406%` | `33.7040%` | `1.6751%` | `0.8630%` |

---

## 4. Module 2: Relaxed Assumptions & Final-Descent BFO Bayes Court (`LEADS.md` #50)

### 4.1 Single Relaxed Assumptions on the `196,353` `252 Hz` Trajectories & `7.63M` Pixels

`BF_in_domain` is conditional on a crossing inside `32-40°S`. `BF_uncond (outside unsearched)` treats trajectory mass outside `32-40°S` as unsearched in both the variant and the baseline (not an upper bound, because raising the baseline denominator lowers variants with less outside mass; if baseline outside mass were fully detected, `sdu_bias_m10Hz` would cap at `4.83x`).

| Assumption Variant | Prior Mean (`°S`) | Prior ESS | Inside `32-40°S` | `P(no det)` in-dom | `BF_in_domain` | `BF_uncond (outside unsearched)` | Searched Post |
|---|---:|---:|---:|---:|---:|---:|---:|
| `baseline_10nm` | `36.290` | `39,521` | `99.17%` | `11.017%` | `1.000x` | `1.000x` | `94.86%` |
| `archive_240hz_10nm` | `33.483` | `78,128` | `81.87%` | `11.523%` | `1.046x` | `2.345x` | `82.20%` |
| `1941_shift_m8Hz` | `36.484` | `32,863` | `99.54%` | `11.018%` | `1.000x` | `0.972x` | `95.41%` |
| `1941_shift_m6Hz` | `36.439` | `34,515` | `99.47%` | `11.017%` | `1.000x` | `0.978x` | `95.28%` |
| `1941_shift_p6Hz` | `36.120` | `44,378` | `98.73%` | `11.020%` | `1.000x` | `1.033x` | `94.36%` |
| `1941_shift_p8Hz` | `36.058` | `45,908` | `98.55%` | `11.021%` | `1.000x` | `1.048x` | `94.17%` |
| `1941_dropped` | `36.212` | `41,843` | `98.95%` | `11.019%` | `1.000x` | `1.017x` | `94.63%` |
| `sdu_bias_m10Hz` | `32.216` | `23,712` | `54.78%` | `13.835%` | `1.256x` | `4.492x` | `62.22%` |
| `sdu_bias_m5Hz` | `33.206` | `60,511` | `81.00%` | `11.653%` | `1.058x` | `2.419x` | `79.93%` |
| `sdu_bias_p5Hz` | `38.297` | `6,269` | `100.00%` | `11.155%` | `1.013x` | `0.949x` | `96.25%` |
| `sdu_bias_p10Hz` | `38.733` | `2,411` | `100.00%` | `11.284%` | `1.024x` | `0.960x` | `94.01%` |
| `fuel_gate_dropped` | `36.209` | `65,901` | `99.13%` | `11.017%` | `1.000x` | `1.003x` | `94.65%` |
| `glide_25nm` | `36.290` | `39,521` | `99.17%` | `25.511%` | `2.316x` | `2.223x` | `33.19%` |
| `glide_45nm` | `36.290` | `39,521` | `99.17%` | `48.725%` | `4.423x` | `4.181x` | `11.87%` |
| `pod_075` | `36.290` | `39,521` | `99.17%` | `25.564%` | `2.320x` | `2.227x` | `97.79%` |
| `pod_075_rho050` | `36.290` | `39,521` | `99.17%` | `25.611%` | `2.325x` | `2.231x` | `97.79%` |
| `lpd50_rho050` | `36.290` | `39,521` | `99.17%` | `11.419%` | `1.037x` | `1.034x` | `95.05%` |
| `corr_rho050_tc` | `36.290` | `39,521` | `99.17%` | `11.035%` | `1.002x` | `1.001x` | `94.87%` |
| `corr_rho075_tc` | `36.290` | `39,521` | `99.17%` | `11.047%` | `1.003x` | `1.003x` | `94.88%` |
| `corr_rho075_unif` | `36.290` | `39,521` | `99.17%` | `11.105%` | `1.008x` | `1.007x` | `94.91%` |

### 4.2 Joint Conditioning: Empty-Search Glide LR x `00:19 UTC` Final-Descent BFO Likelihood (All 12 Grid Rows)

Positive `log10 BF` favors steep accelerating descent (`10 NM`) over controlled glide (`25 NM` or `45 NM`). All comparisons are like-for-like (`min_ocxo`: `Delta f_ocxo = 0 Hz`; `cal_ocxo`: `18:25 UTC` calibrated positive transient `A = +161.6 Hz, tau = 96.5 s`, 8 s drop `12.90 Hz`). Grid-sum numerical integration; large values reflect Gaussian tails and should not be read as literal betting odds.

| `sigma_BFO` | `sigma_df0` | 2-Burst (min OCXO) | 2-Burst (cal OCXO) | Joint vs 25 NM (min) | Joint vs 45 NM (min) | Joint vs 45 NM (cal) | 1-Burst (min OCXO) | 1-Burst (cal OCXO) | Joint 1-Burst vs 45 NM (min) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `4.3 Hz` | `1.52 Hz` | `+387.542` | `+1440.482` | `+387.177` | `+386.896` | `+1439.837` | `+5.249` | `+352.249` | `+4.604` |
| `4.3 Hz` | `5.00 Hz` | `+244.559` | `+583.419` | `+244.194` | `+243.913` | `+582.773` | `+2.569` | `+168.842` | `+1.924` |
| `4.3 Hz` | `15.00 Hz` | `+182.260` | `+210.825` | `+181.896` | `+181.615` | `+210.179` | `+0.381` | `+30.680` | `-0.264` |
| `4.3 Hz` | `30.00 Hz` | `+174.130` | `+163.217` | `+173.765` | `+173.484` | `+162.571` | `-0.064` | `+8.340` | `-0.709` |
| `10.0 Hz` | `1.52 Hz` | `+80.441` | `+314.096` | `+80.077` | `+79.796` | `+313.450` | `+1.084` | `+72.194` | `+0.438` |
| `10.0 Hz` | `5.00 Hz` | `+65.970` | `+227.651` | `+65.605` | `+65.324` | `+227.005` | `+0.873` | `+59.213` | `+0.227` |
| `10.0 Hz` | `15.00 Hz` | `+41.543` | `+82.545` | `+41.178` | `+40.897` | `+81.899` | `+0.240` | `+23.101` | `-0.406` |
| `10.0 Hz` | `30.00 Hz` | `+34.847` | `+43.612` | `+34.482` | `+34.201` | `+42.966` | `-0.078` | `+7.670` | `-0.723` |
| `20.0 Hz` | `1.52 Hz` | `+21.201` | `+82.025` | `+20.837` | `+20.556` | `+81.379` | `+0.154` | `+18.738` | `-0.492` |
| `20.0 Hz` | `5.00 Hz` | `+19.923` | `+74.541` | `+19.558` | `+19.277` | `+73.895` | `+0.134` | `+17.757` | `-0.511` |
| `20.0 Hz` | `15.00 Hz` | `+14.503` | `+43.053` | `+14.139` | `+13.858` | `+42.407` | `+0.018` | `+12.168` | `-0.628` |
| `20.0 Hz` | `30.00 Hz` | `+10.635` | `+21.111` | `+10.270` | `+9.989` | `+20.465` | `-0.112` | `+5.919` | `-0.758` |

**One-burst (`00:19:29 UTC` only, min OCXO, `4.3 / 1.52 Hz`) sensitivity to the glide sink-rate ceiling:**

| Glide Sink Ceiling | 1-Burst `log10 BF` | Joint vs 45 NM Glide |
|---:|---:|---:|
| `-3000 fpm` | `+5.378` | `+4.732` |
| `-4000 fpm` | `+0.187` | `-0.459` |
| `-5000 fpm` | `-0.475` | `-1.121` |

---

## 5. Module 3: 28 Unchecked Bibliography Entries (`32` Coordinates) vs. Eastern Branch of Arc 7, Coverage & Calibrated POD

Offsets are computed against the **complete eastern branch** of `Arc 7 at 20000ft` as published in `doc.kml` (`44.8°N` to `43.7°S`, 502 vertices; all audited points lie east of the satellite). For in-domain (`32-40°S`) endpoints, `Native (5 km / Audit Rad)` reports `any_searched_frac` and mean terrain-coupled calibrated POD (`rho = 0.50`) over a `5 km` disk and a study-chosen audit radius (`15 km` for points; `30-50 km` for boxes). Godfrey (`02`) is the only entry with an explicit published radius (`30 km`), lies outside the native `32-40°S` tiles, and has `0%` OI 2018 traced coverage within `30 km`. Endpoints `19`, `22a`, and `24b` are `COVERED_OI2018` by point-in-polygon check only, with no POD estimate. Range entries are audited at their representative midpoint: for UWA (`19`, `28.3-33.2°S`), `~91%` of the on-arc range lies inside the OI 2018 trace; for JIT/IG (`24b`, `20.6-32.7°S`), only `~51%` lies inside the OI 2018 trace (which ends near `26.3°S`).

| ID | Group | Published Source / Target | Lat, Lon | Arc Offset (NM) | Native (`5 km` / `Audit Rad` cov & POD) or Vector Polygons | Nearest Armada (km) | Status |
|---|---|---|---|---:|---|---:|---|
| `01` | Recent 7th-Arc | Ulich & Bodin (Nov 2026, Zenodo 24509766) | `-37.350, 89.300` | `-2.7` | 5 km: `100.0%` (POD `0.893`, slp `4.49°`) / 15 km: `100.0%` (POD `0.890`) | `239.3` | `COVERED_ATSB_ONLY` |
| `02` | Recent 7th-Arc | Godfrey revised WSPR (r=30 km) | `-29.128, 99.934` | `+42.7` | Polygons: `none` | `713.7` | `UNSEARCHED_NEAR_ARC` |
| `03a` | Recent 7th-Arc | CSIRO Part III lower-likelihood alt 1 | `-34.700, 92.600` | `-21.5` | 5 km: `98.2%` (POD `0.900`, slp `4.68°`) / 15 km: `80.8%` (POD `0.749`) | `8.4` | `COVERED_OI2018` |
| `03b` | Recent 7th-Arc | CSIRO Part III lower-likelihood alt 2 | `-35.300, 91.800` | `-21.3` | 5 km: `97.8%` (POD `0.899`, slp `2.62°`) / 15 km: `93.1%` (POD `0.862`) | `12.4` | `COVERED_OI2018` |
| `04` | Recent 7th-Arc | Blelly & Marchand CAPTION trapeze (35.52-36.03S) | `-35.775, 93.030` | `+40.2` | 5 km: `27.9%` (POD `0.257`, slp `3.63°`) / 15 km: `54.5%` (POD `0.503`) | `5.3` | `PARTIAL_COVERAGE` |
| `05` | Recent 7th-Arc | Ashton et al. (2015, illustrative) | `-34.700, 93.000` | `-8.0` | 5 km: `100.0%` (POD `0.916`, slp `6.54°`) / 15 km: `100.0%` (POD `0.921`) | `10.8` | `COVERED_ATSB_ONLY` |
| `06` | Recent 7th-Arc | COSMO-SkyMed 21 Mar 2014 back-drift | `-35.400, 92.800` | `+16.0` | 5 km: `100.0%` (POD `0.895`, slp `3.61°`) / 15 km: `100.0%` (POD `0.892`) | `38.1` | `COVERED_ATSB_ONLY` |
| `07` | South / Near-40S | Hardy (39°22'46"S, 87°06'20"E) | `-39.379, 87.106` | `+37.5` | 5 km: `100.0%` (POD `0.888`, slp `5.32°`) / 15 km: `100.0%` (POD `0.886`) | `535.1` | `COVERED_ATSB_ONLY` |
| `08` | South / Near-40S | Bailey (39°10'S, 88°18'E) | `-39.167, 88.300` | `+57.9` | 5 km: `0.0%` (POD `0.000`, slp `2.54°`) / 15 km: `0.0%` (POD `0.000`) | `450.3` | `OUTSIDE_SEARCHED_CORRIDOR` |
| `09` | South / Near-40S | Pleter et al. (2016, timing-only box) | `-40.700, 85.000` | `+54.7` | Polygons: `none` | `764.7` | `OUTSIDE_SEARCHED_CORRIDOR` |
| `10` | South / Near-40S | Stephens (2025, Zenodo 17389822) | `-39.000, 85.000` | `-33.6` | 5 km: `0.0%` (POD `0.000`, slp `3.71°`) / 15 km: `0.0%` (POD `0.000`) | `644.4` | `UNSEARCHED_NEAR_ARC` |
| `11` | South / Near-40S | Kadri et al. (2017, acoustic E2) | `-43.487, 94.469` | `+432.6` | Polygons: `none` | `796.1` | `OFF_ARC_FAR` |
| `12` | South / Near-40S | 2014 Gaofen-1 satellite object | `-44.950, 90.217` | `+392.6` | Polygons: `none` | `951.4` | `OFF_ARC_FAR` |
| `13` | South / Near-40S | AMSA/ATSB Mar 2014 surface box (43-45S) | `-44.000, 93.500` | `+429.9` | Polygons: `none` | `838.4` | `OFF_ARC_FAR` |
| `14` | South / Near-40S | NASA possible contrail (cloud/shadow) | `-45.500, 84.000` | `+288.6` | Polygons: `none` | `1210.1` | `OFF_ARC_FAR` |
| `15` | South / Near-40S | Pirti et al. (2023, 42-45S 87-92E) | `-43.500, 89.500` | `+303.2` | Polygons: `none` | `808.5` | `OFF_ARC_FAR` |
| `16` | North of 30S | Griffin (2018 drifter analogue, 23.6S) | `-23.600, 102.721` | `-0.4` | Polygons: `none` | `1177.1` | `UNSEARCHED_NEAR_ARC` |
| `17` | North of 30S | Miron et al. (2019 Chaos, ~25S) | `-25.000, 101.892` | `-0.1` | Polygons: `none` | `1200.8` | `UNSEARCHED_NEAR_ARC` |
| `18` | North of 30S | Godfrey (2018 drifter study, 20.5S) | `-20.500, 104.305` | `+0.1` | Polygons: `none` | `842.8` | `UNSEARCHED_NEAR_ARC` |
| `19` | North of 30S | UWA/Pattiaratchi (28.3-33.2S midpoint) | `-30.750, 97.521` | `-0.3` | Polygons: `oi2018_traced, oi2018_sites` | `431.1` | `COVERED_OI2018` |
| `20` | North of 30S | Kadri et al. (2017, acoustic E1) | `-23.662, 96.676` | `-285.8` | Polygons: `none` | `1162.2` | `OFF_ARC_FAR` |
| `21` | North of 30S | Haixun 01 pinger (25.975S, 101.461E) | `-25.975, 101.461` | `+9.0` | Polygons: `none` | `1086.1` | `UNSEARCHED_NEAR_ARC` |
| `22a` | North of 30S | Ed Anderson Gulden Draak (28.75S, 99.25E) | `-28.750, 99.250` | `+0.3` | Polygons: `oi2018_traced, oi2018_sites` | `708.4` | `COVERED_OI2018` |
| `22b` | North of 30S | Ed Anderson T-wave (25.938S, 104.626E) | `-25.938, 104.626` | `+157.1` | Polygons: `none` | `1217.4` | `OFF_ARC_FAR` |
| `23` | North of 30S | Rolston (2026, 23-24S on arc) | `-23.500, 102.778` | `+0.0` | Polygons: `none` | `1165.9` | `UNSEARCHED_NEAR_ARC` |
| `24a` | North of 30S | Gibson Broken Ridge (~32.5S, 96.5E) | `-32.500, 96.500` | `+27.1` | 5 km: `100.0%` (POD `0.913`, slp `4.62°`) / 15 km: `82.2%` (POD `0.752`) | `216.0` | `COVERED_OI2018` |
| `24b` | North of 30S | Superseded 2014-19 JIT/IG interim (26.65S) | `-26.650, 100.810` | `-0.0` | Polygons: `oi2018_traced, oi2018_sites` | `987.8` | `COVERED_OI2018` |
| `25` | Off-Arc / Fringe | Ed Anderson Javanomaly (8.36S, 107.92E) | `-8.360, 107.920` | `-2.9` | Polygons: `none` | `732.5` | `UNSEARCHED_NEAR_ARC` |
| `26` | Off-Arc / Fringe | Dall'Osto & Duncan (2023 JASA, W of Maldives) | `4.200, 66.500` | `-2410.3` | Polygons: `none` | `4464.1` | `OFF_ARC_FAR` |
| `27a` | Off-Arc / Fringe | Kristensen (arXiv:1811.09315) | `-13.530, 107.110` | `+15.7` | Polygons: `none` | `438.2` | `UNSEARCHED_NEAR_ARC` |
| `27b` | Off-Arc / Fringe | Coppinger (2026, Zenodo 24709603, Maldives) | `5.000, 73.000` | `-2080.6` | Polygons: `none` | `3872.8` | `OFF_ARC_FAR` |
| `28` | Off-Arc / Fringe | Cambodia Google Maps image (12°05'N, 104°09'E) | `12.083, 104.150` | `-194.3` | Polygons: `none` | `2783.3` | `OFF_ARC_FAR` |

**Summary of `32` Audited Coordinates (`28` Bibliography Entries):** `10` covered (imaged/traced), `1` partial coverage (Blelly & Marchand CAPTION trapeze: `27.9%` at `5 km`, `54.5%` at `15 km` with `6.3%` ATSB, `4.7%` OI 2018, `46.9%` Armada dwell proxy), `9` unsearched near-arc (`<= 45 NM`), `2` outside searched corridor (`55-58 NM`), and `10` far off-arc (`> 150 NM`).

---

## 6. Limitations & Reproducibility

1. **No acceptance logs for OI 2018 or Armada 2025-26:** OI 2018 uses traced shading (`oi-2018-coverage-traced.geojson`) and Armada 2025-26 uses a `3.2 km` slow-vessel dwell proxy (`sog_kts <= 4`, `>= 3` fixes within `15 km`), neither of which confirms sonar deployment or quality acceptance.
2. **Inter-campaign vs intra-campaign overlap:** Public GA 5 m mosaic tiles merge all ATSB 2014-17 infill passes into one mask, so correlated misses are evaluated across the three distinct campaigns (ATSB, OI 2018, Armada 2025-26).
3. **Final-descent BFO single point of failure:** Releasing raw Perth GES `BER`, `C/N0`, and demodulator lock status for `00:19:37 UTC` (`-2 Hz`) remains the decisive archival check of the steep-dive vs glide BFO likelihood.

### Reproduce Offline
```sh
$OPEN_SCIENCE_ROOT/mh370_megaswarms_1223/swarm_opus56/track2_sonar_gaps_bathymetry_search/.venv/bin/python \
  $OPEN_SCIENCE_ROOT/mh370_unified_posterior_v2_1226/scripts/run_unified_v2.py
```
