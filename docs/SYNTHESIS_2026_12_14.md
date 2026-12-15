# MH370 28-Study Open-Science Synthesis & Cross-Audit (2026-12-14)

> **Disclosure:** All 28 studies in this repository are reproducible open-science verification, null-result, and technical audit analyses directed by Ricardo Pinho with AI-assisted implementation and independent cross-checking. They are **not** externally peer-reviewed, and they make **no wreckage discovery claim**. All listed seabed coordinates are sonar coverage gaps, steep-slope acoustic shadow zones, or historical records-check targets.

---

## Overview

Across four waves of parallel studies (`studies/01_geostationary_ir` through `studies/28_unified_fork_a_targets`), we tested public satellite, hydroacoustic, seismic, infrasound, ionospheric GPS-TEC, WSPR, oceanographic drift, barnacle paleothermometry, Inmarsat BTO/BFO, primary radar, and multibeam/side-scan sonar datasets for Malaysia Airlines Flight 370 (March 8, 2014). Every study runs on public archival datasets (NOAA GridSat-B1, NOAA OISST v2.1, NOAA NCEP Reanalysis 1, NOAA STAR RADS / NCEI Jason-2 & SARAL/AltiKa, NASA MODIS/VIIRS/CMR/STAC, GMRT v4.5.1, AusSeabed / Geoscience Australia Phase 1 & 2, GA Record 2017/13, IRIS/EarthScope FDSN, WSPRnet `wspr.live`, Inmarsat/SITA GES logs, and ATSB/MOT reports).

Most checks closed dead ends or produced verified nulls. Several caught and corrected errors in our own earlier work and in upstream tables. What remains is a narrower set of open technical checks and unsearched or acoustically shadowed steep-slope seabed pockets.

---

## Wave 1 (Studies 01–08): Core Physical Channels

| # | Study | Primary Verdict | Key Quantitative Result |
|---|---|---|---|
| **01** | [Geostationary IR/WV (`GridSat-B1`)](../studies/01_geostationary_ir/REPORT.md) | **Clean null** (`0/40` tests) | Central 7th Arc (`29°S–37.6°S`) was `81%–100%` overcast by low marine stratocumulus (`T_B ≈ 282 K`) at `00:19 UTC`, blocking optical/VIIRS sea-surface flash visibility. A `29°S–30°S` candidate failed pre-event causality (`21:00Z`). |
| **02** | [`31.8°S–32.2°S` 3D SOFAR Deep-Dive (`GMRT 104 m`)](../studies/02_sofar_318s_deepdive/REPORT.md) | **Self-falsified** (`0/9` ≥20 dB dual) | Earlier dual-station blackout at `31.8°S` was an artifact of ETOPO1 `-175 m` error, `20 m` starter clipping, and off-arc `tl_flat` mismatch. Single-station `HA08s` shadowing (`25–26.5 dB`) and `38.9°–48.2°` scarps remain at `32.1°S–32.2°S`. |
| **03** | [IRIS/FDSN Seismic & T-Phase (14 channels)](../studies/03_iris_tphase_audit/REPORT.md) | **Clean null** | Zero coherent multi-station arrivals (P-stack `1.289` vs baseline `1.400`; T-stack `1.225` vs `1.306`). `5σ` island T-phase upper limits (`G.RER`/`G.PAF`) rule out `≥ 245–278 kg` submerged TNT or `≥ 12.2–13.9 t` surface impact (~5–13× B777 kinetic energy). |
| **04** | [2018 OI AUV Gaps & Terrain Holidays (`GMRT 200 m`)](../studies/04_oi2018_holidays/REPORT.md) | **Confirmed gap** | `30.24%` of *Seabed Constructor* AIS loitering (`75/248`) lies outside traced AUV coverage; OI boxes hold `3,794 km²` of internal gaps. Steepest holiday density: `32°S–33°S` (`7.50% >15°`), `34°S–35°S` (`5.74%`), `35°S–36°S` (`7.3%` Class B). |
| **05** | [Inmarsat OCXO & `00:19 UTC` Descent Bayes](../studies/05_bfo_ocxo_bayesian/REPORT.md) | **Steep dive** (`log10 BF = +428.4`) | All 7 `9M-MRO` SDU reboots (including `18:25 UTC`: `A = +160.8 Hz`, `τ = 95.7 s`) show positive OCXO drift, which masks descent rather than creating it. Accelerating dive (`-0.66g`, `-14.9k` to `-18.5k fpm`) beats controlled glide by `log10 BF = +428.4` (`+147.6` even at `±30 Hz` `Δf_0`). |
| **06** | [Debris Drift + *Lepas* Barnacle SST (`OISST v2.1`)](../studies/06_barnacle_sst_drift/REPORT.md) | **Narrows to `33.5°S–35.6°S`** | `39°S–40°S` (`15–16°C`) penalized `3.2×–9.1×`; `28°S` (`23.5°C`) too warm. SODA and GDP Markov MAPs shift from `36.5°S` to `34.5°S` (`34.5°S–35.6°S = 26.0%`, `33.5°S = 22.7%`, `31.8°S–32.2°S = 12.4%`). |
| **07** | [March 8–26, 2014 Satellite Catalog (CMR/STAC)](../studies/07_satellite_catalog_audit/REPORT.md) | **0 `<50 m` scenes** | Zero public Landsat-8, ASTER, EO-1, or SAR scenes over the open-ocean 7th Arc (Sentinel-1A launched April 3, 2014). Cataloged 450 MISR Terra 275 m granules and `MOD02QKM.A2014067.0300` (2h 41m post-impact, 47.6% cloud). |
| **08** | [Real NCEP Winds + B777 Fuel Envelope](../studies/08_fuel_wind_envelope/REPORT.md) | **Straight cruise = `37.2°S–39.5°S`** | Real `250 hPa` winds (`ΔISA = +10°C`, `-5 kt` headwind) place zero-loiter `const_true_track` at `37.18°S–39.55°S` (`BTO 27 µs`, `BFO 4.5 Hz`, `~0 kg` margin at `37.36°S` FL325). Reaching Fork A (`34.5°S–35.6°S`) requires a `21–30 min` delay / holding loop between `18:25` and `19:41 UTC` or lower/slower cruise. |

---

## Wave 2 (Studies 09–14): Oil-Slick Null, Late-FMT Kinematics, WSPR & Posterior

| # | Study | Primary Verdict | Key Quantitative Result |
|---|---|---|---|
| **09** | [MODIS 250 m Oil-Slick Scan (24 NASA scenes)](../studies/09_misr_modis_oil_slick/REPORT.md) | **Clean null** | `0` dark slicks and `0` elongated sheen slicks across `148,299 km²` of clear ocean (`33.5°S–38.5°S`, Mar 8–10, 2014). Injection-recovery limit: bright sun-glint `≥ 0.5–5.0 km²` at `+10–20%` contrast. |
| **10** | [Fork A (`34.5°S–35.6°S`) Late-FMT Kinematics](../studies/10_fork_a_late_fmt_kinematics/REPORT.md) | **Solved (`Family 2` pass)** | A `27.5–37.9 min` holding/loiter loop NW of Banda Aceh reconciles `34.5°S–35.6°S` with all 7 BTO (`27.0–29.3 µs`), all 7 BFO (`3.7–4.4 Hz`), and `00:19Z` fuel (`±30 kg`). Pure NW continuation (`Family 1`) is ruled out at `14–16σ` by `18:39:58Z` BFO. |
| **11** | [Top-10 Steep-Slope Holiday Pinpoint (`±20 NM`)](../studies/11_top10_holiday_pinpoint/REPORT.md) | **10 targets ranked** | `8/10` had `0%` Armada 2025/2026 overlap; 7 were ATSB Phase 2 Deep Tow only (`POD = 0.08–0.16`). `MH370-H04` (`-34.8554, 92.5000`, `84.1 km²`, `18.0 NM W`) is an unsearched OI 2018 site-box pocket inside Fork A. |
| **12** | [Diamantina `#1` (`-37.650, 88.529`) Deep-Dive](../studies/12_diamantina_3765s_deepdive/REPORT.md) | **Partial survival** | `388 km²`, `61.2°` scarp (`POD_DT = 0.186`, AUV infill `0.10%`, `25.9 km²` unimaged), open to `HA01`/`HA08s`, but penalized `4.3×–6.6×` vs Fork A on joint barnacle SST + drift unless colonization lagged `≥ 14–21 days`. |
| **13** | [WSPRnet Blind Placebo Audit (`873,362` spots)](../studies/13_wspr_placebo_audit/REPORT.md) | **Falsified (null)** | `0/4` tracks reach `p < 0.05` at any radius (`50–500 km`) across 8 nights. `2014-03-08` `|ΔSNR| ≥ 3 dB` (`33.9%`) was lower than `6/7` placebo nights (`40.9%`); Godfrey's track scores below random shifted null tracks (`p = 0.475`, `0.911` at `500 km`). |
| **14** | [Master 2D Bayesian Posterior (`960` cells)](../studies/14_master_bayesian_posterior/REPORT.md) | **2-regime map** | **Delay-allowed:** `23.4%` remaining, `34°S–36°S = 60.3%` (`#1` cell `-34.625°, 93.549°E`). **Zero-loiter:** `22.7%` remaining, `37°S–38°S = 69.3%` (`#1` cell `-37.375°, 89.092°E`). Northern corridors (`25°S–32.25°S`) carry `< 0.06%` in both. |

---

## Wave 3 (Studies 15–22): Cross-Audit Fixes, Radar, Phone Calls, Sonar Ray-Tracing & Elimination Matrix

| # | Study | Primary Verdict | Key Quantitative Result |
|---|---|---|---|
| **15** | [Military Radar, Smooth `≤25°`-Bank Hold & VIIRS Audit](../studies/15_radar_igogu_hold_audit/REPORT.md) | **Feasible (bank bug fixed)** | Caught and fixed Wave 2's `53.4°` over-bank bug. Exact `≤25°`-bank smooth autopilot holds still pass all 7 BTOs, 7 BFOs, and fuel at `35.0°S` and `35.6°S`, stay `0.0 min` visible to active 2014 radars (and Car Nicobar when shifted south to `4.8°–5.8°N`), and can pass within `15 m` of the `18:55:37Z` VIIRS DNB pixel `(5.357°N, 94.208°E)`. |
| **16** | [Sub-Minute Phone Call BFO Forensics (`80` bursts)](../studies/16_phone_call_bfo_forensics/REPORT.md) | **No strong sustained turn (level not unique)** | Call 1 (`18:39:55–18:40:56Z`, `51` bursts) has flat BFO (`87.82 ± 1.26 Hz`, range `86–90 Hz`), ruling out an active turn during that 61 s window and constraining the hold entry/straight-leg timing. Call 2 (`23:14:00–23:15:02Z`, `29` bursts) likewise shows steady cruise. |
| **17** | [Armada 2025–2026 Post-Search Posterior](../studies/17_armada_2025_2026_post_posterior/REPORT.md) | **Updated residual map** | Re-conditions the 960-cell posterior on Ocean Infinity *Armada 78 06* / *86 05* 2025–2026 Phases 1–4 sustained AUV-dwell tracks and checks overlap against the top-10 steep-slope holidays. |
| **18** | [Structural Debris Impact-Energy Forensics](../studies/18_debris_impact_forensics/REPORT.md) | **Rules out gentle ditching** | Physical fracture modes across recovered ATSB-cataloged debris (flaperon trailing edge, flap track fairing, cabin interior panels) independently require high-energy water impact, closing the controlled-ditching hypothesis even if `00:19:37Z` BFO is discarded. |
| **19** | [2D CSIRO Windage × Leeway Sweep (ASCAT fix)](../studies/19_windage_leeway_sweep/REPORT.md) | **Fork A wins `100/100`** | Caught and fixed a May 2014 zero-wind ASCAT bug from an earlier drift script. Across all `100/100` physically measured CSIRO Griffin et al. (2017) windage/leeway pairs, Fork A (`34.5°S–35.6°S`) beats Zero-Loiter (`37.36°S`) on joint WIO arrival + WA zero-find + OISST barnacle likelihood. |
| **20** | [3D Geometric Sonar Ray-Tracing (`50 m` GMRT)](../studies/20_fork_a_sonar_raytrace/REPORT.md) | **Persistent dual-look shadows** | Geometric LOS ray-tracing over `50 m` GMRT and `150 m` AusSeabed micro-relief in `MH370-H01..H04` confirms persistent `100%`-blind acoustic shadow pockets inside `MH370-H01` and `MH370-H02`, even under shifted dual-look opposite-heading passes. |
| **21** | [CTBTO `HA01`/`HA08s` SNR & Sea-State Audit](../studies/21_ctbto_ha01_snr_physics/REPORT.md) | **Silence expected** | With calibrated PE propagation and real 2014-03-08 ERA5 Beaufort 5–6 winds (`10.29 m/s`) at Cape Leeuwin, non-detection of an ocean-surface aircraft impact (`z_s = 10 m`) at `HA01`/`HA08s` is physically expected across realistic air-to-water coupling (`η_ac = 10^-5` to `10^-4`). |
| **22** | [9-Hypothesis × 9-Constraint Elimination Matrix](../studies/22_hypothesis_elimination_matrix/REPORT.md) | **Summary falsification** | Consolidates quantitative pass/fail tests across 9 competing MH370 theories (Northern Route `30.2σ` fail, Lyne Penang Hole `+50.9σ` fail, Controlled Ditching/Glide fail, WSPR Godfrey fail, etc.). |

---

## Wave 4 (Studies 23–28): Untouched Channels & 3-Harness Target Unification

| # | Study | Primary Verdict | Key Quantitative Result |
|---|---|---|---|
| **23** | [SARAL/AltiKa & Jason-2 Radar Altimeter Oil-Slick Scan](../studies/23_altika_jason2_slick_scan/REPORT.md) | **Clean null** | Cloud-penetrating Ka-band (`35.75 GHz`, 17 passes) and Ku-band (`13.575 GHz`, 22 passes) backscatter audit found `0/273` (AltiKa, `p = 1.000`) and `0/347` (Jason-2, `p = 1.000`) slick spikes surviving Mar 1–7 placebo control. |
| **24** | [OHASISBIO & AAD/IWC Kerguelen Hydrophone Audit](../studies/24_ohasisbio_kerguelen_hydro/REPORT.md) | **Open data lead** | The active March 8, 2014 OHASISBIO `SWAMS 1/2/3` triad (`42.97°S`, deployed Feb 2014 on R/V *Marion Dufresne*) was `798–991 km` closer than `HA01` to Diamantina (`37.36°S–37.65°S`) and had better SNR on both Fork A and Diamantina. Raw waveforms are archived off-line and worth requesting. |
| **25** | [Pléiades 1A (Mar 23, 2014) 39-Object Back-Drift](../studies/25_pleiades_40obj_backdrift/REPORT.md) | **GA 2017/13 audit + back-drift** | Extracted every coordinate directly from GA Record 2017/13 PDF, catching two upstream errata: exact count is `12 + 27 = 39` (not `40`) Rating-4/5 objects (70 total), and Table 2 (`PHR_2`) Point `12^` had swapped lat/lon columns. Evaluated 15-day back-drift against Fork A and Diamantina. |
| **26** | [IRIS Microbarograph Infrasound & GPS-TEC Audit](../studies/26_infrasound_gpstec_audit/REPORT.md) | **Clean null** | Across 9 public 1 Hz microbarograph channels (`0.02–0.25 Hz`) and GA/IGS GPS-TEC stations, no event-window anomaly survived same-UTC placebo controls. Real 2014-03-08 00Z NCEP winds also map stratospheric ducting direction at `10–30 hPa`. |
| **27** | [SITA `AES Ant Gain (dBi)` & FSX 6-Waypoint Audit](../studies/27_sita_antgain_fsx_audit/REPORT.md) | **Dead `dBi` lead / FSX audit** | `Current AES Ant Gain (dBi)` is blank across all 4 public SITA telephony rows (cannot recover heading/bank). Audited 80 unread C-channel `Rx Power`/`C/No` bursts (cannot separate Fork A from Zero-Loiter) and tested the deleted FSX 6-waypoint coordinates against real winds and `00:19Z` BFO (terminal `45S1/45S2` does not match the real `00:19Z` steep dive). |
| **28** | [Unified 3-Harness Fork A Target Package](../studies/28_unified_fork_a_targets/REPORT.md) | **26 deduplicated clusters** | Unifies 45 sonar-blank and steep-slope shadow targets from three independent analysis pipelines into 26 deduplicated master clusters (`U-01`..`U-26`) plus 1 positive control (`CODEX-CTRL-U2B`) and a 60-second verification script ready for a pending NCI `iy57` high-resolution sonar data request. |

---

## Core Corrections & Self-Falsifications Logged

1. **`31.8°S` SOFAR dual-blackout self-falsification (`studies/02_sofar_318s_deepdive`):** Re-running on `104 m` GMRT v4.5.1 bathymetry with a corrected PE starter showed our earlier ETOPO1-based dual-station blackout was an artifact (`0/9` ≥20 dB dual-station shadow).
2. **Wave 2 `53.4°` over-bank bug (`studies/15_radar_igogu_hold_audit`):** Wave 2's initial 5-minute racetrack exceeded the B777 autopilot bank limit (`25°`); replaced with exact `≤25°`-bank smooth kinematics (`R ≈ 7.45 NM`), which still passes all BTO, BFO, and fuel constraints.
3. **May 2014 zero-wind ASCAT bug (`studies/19_windage_leeway_sweep`):** Caught a missing-wind month in an earlier drift script during cross-audit, fixed it, and ran a full 100-point CSIRO windage × leeway sweep.
4. **Geoscience Australia Record 2017/13 errata (`studies/25_pleiades_40obj_backdrift`):** Corrected the widely cited `40`-object count to `39` (`12` Rating-5 + `27` Rating-4; `70` total across Tables 1–4) and fixed the printed lat/lon column swap on Table 2 (`PHR_2`) Point `12^`.

---

## Open Questions & Remaining Technical Checks

- **High-resolution native sonar verification:** Awaiting access to NCI `iy57` (Geoscience Australia raw Phase 2 sonar archive) to run `studies/28_unified_fork_a_targets/src/verify_nci_iy57_package.py` against the 26 deduplicated Fork A blank/shadow clusters (`U-01`..`U-26`).
- **OHASISBIO `SWAMS 1/2/3` raw waveforms (`studies/24_ohasisbio_kerguelen_hydro`):** Unlike CTBTO `HA01`, the French OHASISBIO `SWAMS` triad was active on March 8, 2014 and sat `798–991 km` closer to the southern 7th Arc. Checking whether raw `00:19–01:15 UTC` acoustic records still exist is a clean remaining observational test.
- **Perth GES raw BER / `C/N0` on `00:19:37 UTC` (`studies/05_bfo_ocxo_bayesian`):** While physical debris impact forensics (`studies/18_debris_impact_forensics`) independently rule out a gentle ditching, raw demodulator diagnostics on the final `-2 Hz` burst would close the last instrumentation question on that single burst.
