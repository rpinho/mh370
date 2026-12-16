# MH370 Open-Science Forensic Checks, Verified Nulls & Audits

This repository is the central hub for **361 reproducible open-science checks** on Malaysia Airlines Flight 370 (28 new studies inside [`studies/`](studies/), 37 standalone public repositories indexed below, and 296 refereed Codex studies in [`codex/`](codex/INDEX.md)).

Most of this work rules out dead ends, logs our own self-falsifications and bug fixes, and narrows the remaining sonar blind spots and open technical checks along the 7th Arc. **We make no wreckage discovery claim.** All seabed coordinates listed here are sonar coverage blanks, steep-slope acoustic shadow zones, or historical records-check targets.

If you are part of MH370-IG, or if you are Bobby Ulich, Fredrik Bodin, Victor Iannello, Oleg Nesterov, or an oceanographer or sonar specialist working on these datasets, feedback, corrections, and pull requests are very welcome.

Full cross-study synthesis: [`docs/SYNTHESIS_2026_12_14.md`](docs/SYNTHESIS_2026_12_14.md) · Comprehensive prior-art ledger & audit cross-reference: [`docs/PRIOR_ART.md`](docs/PRIOR_ART.md).

---

## Section 1 — Verified Nulls & Closed Dead Ends

Every row below ran on public archival data with explicit controls or placebo baselines. These 28 studies in `studies/` were done with Gemini (Antigravity) and are **unrefereed**; where a refereed repo disagrees, the refereed result is given first.

| Channel / Claim | Dataset & Sample | Verdict | Key Number | Study |
|---|---|---|---|---|
| **WSPRnet aircraft-scatter tracking** | `wspr.live` (`873,362` real spots, 8 nights) | **Falsified (null)** | `0/4` tracks reach `p < 0.05` (`50–500 km`); `2014-03-08` `\|ΔSNR\| ≥ 3 dB` (`33.9%`) was lower than `6/7` placebo nights (`40.9%`); Godfrey track `p = 0.475` (`0.911` at `500 km`). | [`13_wspr_placebo_audit`](studies/13_wspr_placebo_audit/REPORT.md) |
| **MODIS 250 m oil-slick scan** | 24 NASA Terra/Aqua scenes (`2014-03-08..10`) | **Clean null** | `0` dark slicks and `0` elongated sheen slicks across `148,299 km²` of clear ocean (`33.5°S–38.5°S`). | [`09_misr_modis_oil_slick`](studies/09_misr_modis_oil_slick/REPORT.md) |
| **Geostationary IR / WV cloud-top audit** | NOAA GridSat-B1 (`593 MB`, Mar 1–8, 2014) | **Clean null** | `0/40` tests pass; central 7th Arc (`29°S–37.6°S`) was `81%–100%` overcast (`T_B ≈ 282 K`) at `00:19 UTC`, blocking sea-surface flash visibility. | [`01_geostationary_ir`](studies/01_geostationary_ir/REPORT.md) |
| **Cloud-penetrating Ka/Ku radar altimetry** | `SARAL/AltiKa` (17 passes) & `Jason-2` (22 passes) | **Clean null** | `0/273` AltiKa (`p = 1.000`) and `0/347` Jason-2 (`p = 1.000`) backscatter spikes survived Mar 1–7 placebo controls. | [`23_altika_jason2_slick_scan`](studies/23_altika_jason2_slick_scan/REPORT.md) |
| **Indian Ocean seismic & T-phase search** | IRIS/FDSN 14 broadband channels (`00:00–01:30Z`) | **Clean null** | `0` coherent multi-station arrivals; `5σ` island T-phase limits (`G.RER`/`G.PAF`) rule out `≥ 245–278 kg` submerged TNT or `≥ 12.2–13.9 t` surface impact. | [`03_iris_tphase_audit`](studies/03_iris_tphase_audit/REPORT.md) |
| **Public microbarograph infrasound & GPS-TEC** | IRIS 9 microbarograph channels + GA/IGS GPS-TEC | **Clean null** | No event-window infrasound or ionospheric TEC anomaly survived same-UTC placebo controls. | [`26_infrasound_gpstec_audit`](studies/26_infrasound_gpstec_audit/REPORT.md) |
| **SITA `Current AES Ant Gain (dBi)`** | Unredacted SITA `Telephony.csv` + `80` C-channel bursts | **Dead lead** | All 4 public SITA telephony rows are blank for `AES Ant Gain (dBi)` / `EIRP`; unread `Rx Power` / `C/No` bursts cannot separate Fork A from Zero-Loiter. | [`27_sita_antgain_fsx_audit`](studies/27_sita_antgain_fsx_audit/REPORT.md) |
| **Northern Route** | Inmarsat Arcs 2–7 BTO/BFO + drift/barnacles | **Falsified** | `30.2σ` BFO/BTO failure; incompatible with Southern Indian Ocean debris finds. | [`22_hypothesis_elimination_matrix`](studies/22_hypothesis_elimination_matrix/REPORT.md) |
| **Lyne Penang Hole (`33.0°S, 100.3°E`)** | Inmarsat BTO/BFO + kinematics | **Falsified** | `+50.9σ` BTO residual off the 7th Arc. | [`22_hypothesis_elimination_matrix`](studies/22_hypothesis_elimination_matrix/REPORT.md) |
| **Controlled ditching / extended glide** | OCXO-calibrated `00:19Z` BFO + recovered debris fracture modes | **Strongly disfavoured** (conditional, unrefereed) | Refereed repo 13 gives descent rates only conditional on the BFO model and the oscillator warm-up assumption. Under one such model, unrefereed Study 05 finds a steep accelerating dive beats controlled glide by `log10 BF = +428.4`; recovered flaperon/flap/interior fractures independently require high-energy impact even if `00:19:37Z` BFO is discarded. | [`05_bfo_ocxo_bayesian`](studies/05_bfo_ocxo_bayesian/REPORT.md), [`18_debris_impact_forensics`](studies/18_debris_impact_forensics/REPORT.md) |

---

## Section 2 — Corrections & Self-Falsifications

When a follow-up check broke one of our own earlier findings or caught a bug in a script or upstream table, we logged it directly instead of burying it:

1. **`31.8°S` SOFAR dual-blackout self-falsification ([`02_sofar_318s_deepdive`](studies/02_sofar_318s_deepdive/REPORT.md)):** Re-running our earlier hydroacoustic blockage check on `104 m` GMRT v4.5.1 bathymetry with a corrected parabolic-equation starter showed the earlier ETOPO1-based dual-station blackout was an artifact (`0/9` ≥20 dB dual-station shadow). Unrefereed: single-station `HA08s` shadowing (`25–26.5 dB`) remains, with steep scarps at `31.98°S` (`38.9°`) and `32.07°S` (`48.2°`). Refereed repo 36 makes no shadow claim.
2. **May 2014 zero-wind ASCAT bug ([`19_windage_leeway_sweep`](studies/19_windage_leeway_sweep/REPORT.md)):** Cross-auditing caught a missing May 2014 ASCAT wind month in an earlier drift script (the gap is wider than May, see Section 6). Fixing it and sweeping all `100/100` physically measured CSIRO Griffin et al. (2017) windage × leeway pairs favours Fork A (`34.5°S–35.6°S`) over Zero-Loiter (`37.36°S`) across all 100 parameter pairs (unrefereed). Refereed repos 10 and 5 don't support a latitude band: the debris finds can't pin the latitude with those drift models (repo 10), and the barnacle shells give `30.94°S ± 2.69°` (repo 5).
3. **Wave 2 `53.4°` over-bank bug ([`15_radar_igogu_hold_audit`](studies/15_radar_igogu_hold_audit/REPORT.md)):** Our initial Wave 2 holding-loop fit used a 5-minute racetrack that exceeded the B777 autopilot bank limit (`25°`). Replacing it with smooth `≤25°`-bank kinematics (`R ≈ 7.45 NM`, zero instantaneous heading jumps) still passes all 7 BTOs, 7 BFOs, and `00:19 UTC` fuel exhaustion at `35.0°S` and `35.6°S`.
4. **Geoscience Australia Record 2017/13 errata ([`25_pleiades_40obj_backdrift`](studies/25_pleiades_40obj_backdrift/REPORT.md)):** Extracting every row directly from the official GA 2017/13 PDF showed the Rating-4/5 count is `12 + 27 = 39` (not `40`; `70` objects total across Tables 1–4) and caught a printed lat/lon column swap on Table 2 (`PHR_2`) Point `12^`.

---

## Section 3 — Open Technical Checks & Remaining Sonar Blind Spots

These nine studies hold the open questions, kinematic constraints, and remaining steep-slope seabed blind spots worth checking next:

- [`15_radar_igogu_hold_audit`](studies/15_radar_igogu_hold_audit/REPORT.md) — 2014 military primary radar visibility, smooth `≤25°`-bank holding-loop kinematics, and dead-center intercept check on the `18:55:37 UTC` VIIRS DNB pixel `(5.357°N, 94.208°E)`.
- [`16_phone_call_bfo_forensics`](studies/16_phone_call_bfo_forensics/REPORT.md) — Millisecond-resolved audit of all `80` C-channel RX bursts across the `18:39:55Z` and `23:14:00Z` unanswered phone calls. Strong sustained turns during Call 1 are disfavored; level flight is not uniquely established (a 185 ft/min climb fits as well).
- [`17_armada_2025_2026_post_posterior`](studies/17_armada_2025_2026_post_posterior/REPORT.md) — 960-cell residual Bayesian posterior updated with Ocean Infinity *Armada 78 06* / *86 05* 2025–2026 Phases 1–4 sustained AUV-dwell tracks.
- [`18_debris_impact_forensics`](studies/18_debris_impact_forensics/REPORT.md) — Structural fracture-energy analysis of recovered ATSB-cataloged debris independent of the `00:19:37 UTC` BFO burst.
- [`19_windage_leeway_sweep`](studies/19_windage_leeway_sweep/REPORT.md) — 100-point CSIRO windage × leeway sweep combining WIO arrival times, WA zero-find effort, and NOAA OISST v2.1 barnacle temperatures.
- [`20_fork_a_sonar_raytrace`](studies/20_fork_a_sonar_raytrace/REPORT.md) — 3D geometric side-scan sonar LOS ray-tracing over `50 m` GMRT and `150 m` AusSeabed micro-relief in `MH370-H01..H04`: modelled line-of-sight pockets that need vehicle geometry to confirm (see [`docs/sonar-coverage`](docs/sonar-coverage/README.md)).
- [`24_ohasisbio_kerguelen_hydro`](studies/24_ohasisbio_kerguelen_hydro/REPORT.md) — Acoustic propagation audit of the active March 8, 2014 French OHASISBIO `SWAMS 1/2/3` hydrophone triad (`798–991 km` closer than `HA01` to Diamantina); raw waveforms are a clean remaining data request.
- [`25_pleiades_40obj_backdrift`](studies/25_pleiades_40obj_backdrift/REPORT.md) — 15-day back-drift of all 39 Rating-4/5 (70 total) March 23, 2014 Pléiades 1A floating objects from GA Record 2017/13 against Fork A and Diamantina.
- [`28_unified_fork_a_targets`](studies/28_unified_fork_a_targets/REPORT.md) — Master unification of 45 sonar-blank and acoustic-shadow targets from three pipelines on the same GA mosaic into 26 deduplicated clusters (`U-01`..`U-26`) plus a positive control and verifier ready for a pending NCI `iy57` raw sonar data request. The [sonar-coverage audit](docs/sonar-coverage/README.md) found FE0196 lies 134 m outside L1.

---

## Section 4 — Full Index of All 28 Studies in This Repo

These studies were done with Gemini (Antigravity) and are unrefereed. Large raw downloads (`.nc`, `.tif`, `.mseed`, `.pdf`, raw satellite PNGs) are excluded to keep the repository lightweight; each study's scripts fetch or reference the public archival datasets directly.

| # | Directory | Verdict | Summary |
|---|---|---|---|
| 01 | [`studies/01_geostationary_ir`](studies/01_geostationary_ir/REPORT.md) | Clean null | NOAA GridSat-B1 IR/WV audit; `81%–100%` stratocumulus overcast along central 7th Arc at `00:19 UTC`. |
| 02 | [`studies/02_sofar_318s_deepdive`](studies/02_sofar_318s_deepdive/REPORT.md) | Self-falsified | `104 m` GMRT PE re-check rules out `31.8°S` dual-station blackout (`0/9`); unrefereed `HA08s`-only shadow with scarps at `31.98°S` and `32.07°S`. Refereed repo 36 makes no shadow claim. |
| 03 | [`studies/03_iris_tphase_audit`](studies/03_iris_tphase_audit/REPORT.md) | Clean null | IRIS/FDSN 14-channel broadband seismic & T-phase search (`0` coherent arrivals; `5σ` TNT/KE upper limits). |
| 04 | [`studies/04_oi2018_holidays`](studies/04_oi2018_holidays/REPORT.md) | Unshaded on traced 2018 maps; acceptance unknown | 2018 *Seabed Constructor* AIS vs AUV coverage audit (`3,794 km²` unshaded inside traced site boxes; steep holiday density by latitude). |
| 05 | [`studies/05_bfo_ocxo_bayesian`](studies/05_bfo_ocxo_bayesian/REPORT.md) | Steep dive | Calibration of all 7 `9M-MRO` SDU OCXO reboots + Bayesian `00:19 UTC` descent inversion (`log10 BF = +428.4`). |
| 06 | [`studies/06_barnacle_sst_drift`](studies/06_barnacle_sst_drift/REPORT.md) | Favours `34.5°S–35.6°S` (unrefereed) | Joint debris drift + *Lepas* barnacle SST calibration on NOAA OISST v2.1: about `26%` in that band under an assumed `18–22°C` window (`34.5°S` MAP). Refereed repos 10 and 5 don't support a band. |
| 07 | [`studies/07_satellite_catalog_audit`](studies/07_satellite_catalog_audit/REPORT.md) | `0` `<50 m` scenes | NASA CMR/STAC archive audit for March 8–26, 2014 (`0` Landsat-8/ASTER/SAR; 450 MISR granules cataloged). |
| 08 | [`studies/08_fuel_wind_envelope`](studies/08_fuel_wind_envelope/REPORT.md) | Straight cruise `37.2°S–39.5°S` | Real NOAA/NCEP `250 hPa` winds + B777-200ER fuel envelope (`37.36°S` zero-loiter; Fork A needs `21–30 min` delay). |
| 09 | [`studies/09_misr_modis_oil_slick`](studies/09_misr_modis_oil_slick/REPORT.md) | Clean null | 24 NASA MODIS 250 m scenes (`148,299 km²` clear ocean, Mar 8–10, 2014); `0` oil slicks with injection-recovery limits. |
| 10 | [`studies/10_fork_a_late_fmt_kinematics`](studies/10_fork_a_late_fmt_kinematics/REPORT.md) | Feasible with a hold (unrefereed) | Holding/loiter loop NW of Banda Aceh (`Family 2`). Fits redone in Study 15 after the `53.4°` bank bug: `35.0°S` and `35.6°S` pass all 7 BTO, 7 BFO and fuel, `34.5°S` is a near-pass (BTO RMS `31.04 µs`); late NW continuation rejected at `14–16σ`. |
| 11 | [`studies/11_top10_holiday_pinpoint`](studies/11_top10_holiday_pinpoint/REPORT.md) | 10 targets ranked | Top-10 steep-slope sonar holidays (`±20 NM` of 7th Arc), including OI pocket `MH370-H04`, which has no public coverage record; it can't be called unsearched without OI line files ([`docs/sonar-coverage`](docs/sonar-coverage/README.md)). |
| 12 | [`studies/12_diamantina_3765s_deepdive`](studies/12_diamantina_3765s_deepdive/REPORT.md) | Partial survival | Deep-dive on Diamantina `#1` scarp (`-37.650, 88.529`, `388 km²`, `61.2°`); penalized `4.3×–6.6×` on barnacle SST+drift. |
| 13 | [`studies/13_wspr_placebo_audit`](studies/13_wspr_placebo_audit/REPORT.md) | Falsified (null) | Blind placebo audit of `873,362` real `wspr.live` spots across 8 nights (`0/4` tracks reach `p < 0.05`). |
| 14 | [`studies/14_master_bayesian_posterior`](studies/14_master_bayesian_posterior/REPORT.md) | 2-regime map | 960-cell (`0.25° × 5 NM`) 2D Bayesian posterior for Delay-Allowed (`34°S–36°S = 60.3%`) and Zero-Loiter (`37°S–38°S = 69.3%`). |
| 15 | [`studies/15_radar_igogu_hold_audit`](studies/15_radar_igogu_hold_audit/REPORT.md) | Feasible (fixed) | 2014 military radar visibility + fixed smooth `≤25°`-bank autopilot hold + `18:55:37Z` VIIRS DNB intercept check. |
| 16 | [`studies/16_phone_call_bfo_forensics`](studies/16_phone_call_bfo_forensics/REPORT.md) | No strong turn | 80 millisecond-resolved C-channel bursts from the `18:39Z` and `23:14Z` phone calls (flat `87.82 ± 1.26 Hz` in Call 1). |
| 17 | [`studies/17_armada_2025_2026_post_posterior`](studies/17_armada_2025_2026_post_posterior/REPORT.md) | Updated posterior | Residual 960-cell posterior conditioned on 2025–2026 Ocean Infinity *Armada* Phases 1–4 AUV-dwell tracks. |
| 18 | [`studies/18_debris_impact_forensics`](studies/18_debris_impact_forensics/REPORT.md) | High-energy impact | Structural fracture forensics on recovered ATSB debris independently ruling out gentle controlled ditching. |
| 19 | [`studies/19_windage_leeway_sweep`](studies/19_windage_leeway_sweep/REPORT.md) | Favours Fork A (unrefereed) | Fixes May 2014 ASCAT zero-wind bug; Fork A beats Zero-Loiter across all `100/100` CSIRO windage × leeway pairs. Refereed repos 10 and 5 don't support a latitude band. |
| 20 | [`studies/20_fork_a_sonar_raytrace`](studies/20_fork_a_sonar_raytrace/REPORT.md) | Modelled pockets | 3D geometric side-scan sonar LOS ray-tracing on `50 m` GMRT micro-relief (`MH370-H01..H04`); modelled line-of-sight pockets, needs vehicle geometry. |
| 21 | [`studies/21_ctbto_ha01_snr_physics`](studies/21_ctbto_ha01_snr_physics/REPORT.md) | Silence expected | Calibrated PE propagation + ERA5 Beaufort 5–6 winds at Cape Leeuwin explain `HA01`/`HA08s` non-detection of surface impact. |
| 22 | [`studies/22_hypothesis_elimination_matrix`](studies/22_hypothesis_elimination_matrix/REPORT.md) | 9×9 matrix | Quantitative pass/fail falsification matrix across 9 competing MH370 hypotheses and 9 physical constraints. |
| 23 | [`studies/23_altika_jason2_slick_scan`](studies/23_altika_jason2_slick_scan/REPORT.md) | Clean null | Cloud-penetrating `SARAL/AltiKa` (Ka-band) & `Jason-2` (Ku-band) oil-slick scan (`0` spikes surviving placebo control). |
| 24 | [`studies/24_ohasisbio_kerguelen_hydro`](studies/24_ohasisbio_kerguelen_hydro/REPORT.md) | Open data lead | Propagation audit of active March 8, 2014 French OHASISBIO `SWAMS 1/2/3` triad (closer and higher SNR than `HA01`). |
| 25 | [`studies/25_pleiades_40obj_backdrift`](studies/25_pleiades_40obj_backdrift/REPORT.md) | GA errata + drift | Direct extraction of GA Record 2017/13 (`39` vs `40` fix, Table 2 lat/lon swap fix) + 15-day back-drift test. |
| 26 | [`studies/26_infrasound_gpstec_audit`](studies/26_infrasound_gpstec_audit/REPORT.md) | Clean null | Public IRIS 1 Hz microbarograph infrasound + GA/IGS GPS-TEC audit + 2014-03-08 NCEP stratospheric ducting map. |
| 27 | [`studies/27_sita_antgain_fsx_audit`](studies/27_sita_antgain_fsx_audit/REPORT.md) | Dead `dBi` / FSX | Proves public SITA `AES Ant Gain (dBi)` is blank; audits 80 C-channel power bursts and deleted FSX 6-waypoint track. |
| 28 | [`studies/28_unified_fork_a_targets`](studies/28_unified_fork_a_targets/REPORT.md) | 26 clusters ready | Unifies 45 sonar-blank/shadow targets from 3 pipelines on the same GA mosaic into 26 clusters + positive control for NCI `iy57` check ([audit](docs/sonar-coverage/README.md): FE0196 is 134 m outside L1). |

---

## Section 5 — Standalone `rpinho/mh370-*` Public Repositories (37)

These standalone public repositories remain live at their original URLs so existing links and DOIs stay intact. Going forward, all new MH370 studies will be added as subfolders inside this hub repository.

| # | Repository | Description |
|---|---|---|
| 1 | [mh370-100m-mc-master-grid-2026](https://github.com/rpinho/mh370-100m-mc-master-grid-2026) | 100-Million-Sample Vectorized MH370 Bayesian Master Grid & Exact Negative-Evidence Search Conditioning (R2 VERDICT: ACCEPT). **Caveat (12-14), see Section 6:** the leading square moves 38-227 km under new seeds. |
| 2 | [mh370-argo-sst-isoscape-2026](https://github.com/rpinho/mh370-argo-sst-isoscape-2026) | Pre-registered validation of NOAA OISST v2.1 and seawater d18O_sw isoscapes against 2014-2015 SIO Argo/MEOP profiles for MH370 barnacle paleothermometry (R1 ACCEPT) |
| 3 | [mh370-armada-residual-map-2026](https://github.com/rpinho/mh370-armada-residual-map-2026) | Terrain-aware Bayesian residual probability map of the MH370 7th-arc seabed search through Ocean Infinity Armada 78-06 / 86-05 Phases 1-4 (2026-12-13). |
| 4 | [mh370-ausseabed-sonar-audit-2026](https://github.com/rpinho/mh370-ausseabed-sonar-audit-2026) | Pre-registered terrain-aware coverage and detection-completeness audit of Geoscience Australia's 4-layer 5 m MH370 Phase-2 sonar mosaic and GMRT bathymetry (32S-39S) |
| 5 | [mh370-barnacle-oisst-2026](https://github.com/rpinho/mh370-barnacle-oisst-2026) | Blind clean-room Bayesian inversion of MH370 Réunion flaperon barnacle d18O profiles using daily NOAA OISST v2.1 and NASA GISS seawater d18O (R2 ACCEPT) |
| 6 | [mh370-bfo-descent-2026](https://github.com/rpinho/mh370-bfo-descent-2026) | Blind clean-room BFO physics & 3-estimator Bayesian inversion of the MH370 18:25 OCXO transient and 00:19 final descent |
| 7 | [mh370-bto-bfo-end-point-2026](https://github.com/rpinho/mh370-bto-bfo-end-point-2026) | MH370 7th-arc end point from the Inmarsat BTO/BFO data under five autopilot modes; open, reproducible, blind AI referee. **Corrected v1.1.0 (12-14, doi:10.5281/zenodo.25215059):** the 19:41 start must be reachable from the 18:22 radar fix at no more than 1,000 km/h. The widened 95% range is now 27.0°S to 40.7°S (41.0°S with the speed-limit sensitivity runs), and magnetic-heading modes are no longer supported under this model, in agreement with DSTG. |
| 8 | [mh370-contrail-split-window-2026](https://github.com/rpinho/mh370-contrail-split-window-2026) | MH370 final turn: pre-registered MODIS/VIIRS split-window contrail search (null; not sensitive to a single contrail) |
| 9 | [mh370-crlb-arc-map-2026](https://github.com/rpinho/mh370-crlb-arc-map-2026) | Exact 7th-arc Cramér-Rao Information Map (25°S-40°S) & AR(1) spatial-autocorrelation-controlled AusSeabed Phase-2 overlap audit for MH370 (R2 VERDICT: ACCEPT) |
| 10 | [mh370-debris-forensics-2026](https://github.com/rpinho/mh370-debris-forensics-2026) | Pre-registered blind tests of what the MH370 debris finds can say about the 7th-arc latitude: search effort, absence, drift class. **v1.2 (12-15, doi:10.5281/zenodo.25250325):** wording fixes after a second-opinion referee reran it; no result changed. **Corrected v1.1 (12-15, doi:10.5281/zenodo.25238858):** ASCAT All-Metop has no wind data from 3 Apr to 14 Jun 2014 (15 Jun partial), so v1.0 ran with a gap. v1.1 fills it from NCEP and adds a Metop-A check: some ablation rows move by 1-2° of latitude, which v1.1 lists, but the main result stands. The debris still can't pin the latitude. Blind referee round 4: accept with edits, all applied. |
| 11 | [mh370-debris-pair-dispersion-2026](https://github.com/rpinho/mh370-debris-pair-dispersion-2026) | Blind clean-room test of MH370 debris pair-dispersion clock and observer-clustering bias in the South Indian Ocean (R2 VERDICT: ACCEPT) |
| 12 | [mh370-end-of-flight-energy-2026](https://github.com/rpinho/mh370-end-of-flight-energy-2026) | Pre-registered three-model flight-dynamics and work-energy bounding study of MH370 post-fuel-exhaustion 7th-arc cross-arc distance (R1-ACCEPTED). **Caveat (12-14):** inherits the uncalibrated glide assumption, see Section 6. |
| 13 | [mh370-final-descent-bfo-2026](https://github.com/rpinho/mh370-final-descent-bfo-2026) | MH370 final-descent BFOs (00:19:29, 00:19:37): conditional posteriors on vertical speed; frozen controls; three blind referee rounds |
| 14 | [mh370-fragment-powerlaw-2026](https://github.com/rpinho/mh370-fragment-powerlaw-2026) | Selection-corrected Bayesian and power-law analysis of the official 27-item MH370 floating debris catalog (R1 VERDICT: ACCEPT) |
| 15 | [mh370-global-bto-bfo-2026](https://github.com/rpinho/mh370-global-bto-bfo-2026) | Pre-registered, blinded global 7-arc Inmarsat BTO+BFO trajectory inversion for MH370 with Tempered SMC posteriors and 4,250 pre-unblinding controls |
| 16 | [mh370-island-seismic-tphase-2026](https://github.com/rpinho/mh370-island-seismic-tphase-2026) | Pre-registered blind multi-station Indian Ocean island seismic & T-phase search for MH370 (2014-03-08) — R2 VERDICT: ACCEPT |
| 17 | [mh370-joint-target-pinpoint-2026](https://github.com/rpinho/mh370-joint-target-pinpoint-2026) | Pre-registered, pixel-streamed Bayesian target pinpointing map for MH370 fusing 7 physical, oceanographic, geochemical, acoustic-search, and bathymetric constraints (R1 VERDICT: ACCEPT) |
| 18 | [mh370-logon-1825-2026](https://github.com/rpinho/mh370-logon-1825-2026) | MH370 18:25-18:28 UTC SATCOM log-on: which hypotheses the BTOs and BFOs can and cannot tell apart; frozen controls, two blind referee rounds |
| 19 | [mh370-longliner-negative-evidence-2026](https://github.com/rpinho/mh370-longliner-negative-evidence-2026) | Pre-registered Bayesian negative-evidence audit of Mar-Jun 2014 pelagic longline effort along the MH370 7th arc (IOTC + SODA/ASCAT + NOAA GDP drifters; R1 VERDICT: ACCEPT) |
| 20 | [mh370-mesoscale-eddy-trap-2026](https://github.com/rpinho/mh370-mesoscale-eddy-trap-2026) | Pre-registered, blinded audit of 2014 Southern Indian Ocean mesoscale eddy trapping along the MH370 7th arc (NOAA DT altimetry, SODA 2014, NOAA GDP drifters, Bayesian WIO arrival spread; R1 VERDICT: ACCEPT, HONEST NULL) |
| 21 | [mh370-modis-viirs-contrails-2026](https://github.com/rpinho/mh370-modis-viirs-contrails-2026) | Blind clean-room MODIS/VIIRS split-window contrail & Schmidt-Appleman thermodynamic audit for MH370 (2014-03-07 18:48-19:15 UTC) |
| 22 | [mh370-multi-observable-fusion-2026](https://github.com/rpinho/mh370-multi-observable-fusion-2026) | Synthetic WGS84 multi-observable Bayesian fusion & identifiability benchmark for MH370 7th-arc localization (R2 CLEAN_ROOM ACCEPT) |
| 23 | [mh370-piloted-maneuver-escape-2026](https://github.com/rpinho/mh370-piloted-maneuver-escape-2026) | Pre-registered 800,000-trajectory 4D NCEP-wind analysis of MH370 piloted maneuvers, holding patterns, and post-Arc-7 controlled glide escape zones (R2 VERDICT: ACCEPT). **Caveat (12-14):** inherits the uncalibrated glide assumption, see Section 6. |
| 24 | [mh370-radar-consistency-2026](https://github.com/rpinho/mh370-radar-consistency-2026) | MH370 radar records (SIR 2018, DSTG 2016): reproducible screen against stated Boeing 777 assumptions; three blind referee rounds |
| 25 | [mh370-radar-fuel-burn-2026](https://github.com/rpinho/mh370-radar-fuel-burn-2026) | Pre-registered 3-model Boeing 777 primary radar & fuel-range consistency study for MH370 (R2 CLEAN_ROOM VERDICT: ACCEPT) |
| 26 | [mh370-sas-swath-pod-map-2026](https://github.com/rpinho/mh370-sas-swath-pod-map-2026) | MH370 Phase-2 5 m SAS/SSS pixel-level swath footprint reconciliation and terrain-degraded POD map (R2 VERDICT: ACCEPT) |
| 27 | [mh370-satellite-archive-audit-2026](https://github.com/rpinho/mh370-satellite-archive-audit-2026) | Pre-registered audit of public March 8–23, 2014 NASA MODIS/VIIRS, Landsat-8 STAC, and GA 2017 Pleiades 1A archives over the MH370 7th arc (R2 VERDICT: ACCEPT) |
| 28 | [mh370-seismic-7th-arc-2026](https://github.com/rpinho/mh370-seismic-7th-arc-2026) | MH370: a pre-registered search of 17 public land seismometers for an impulsive signal on the 7th arc, 00:19-00:35 UTC, 8 March 2014. Null (p = 0.81), with controls and two blind referee rounds. |
| 29 | [mh370-sunrise-ditching-2026](https://github.com/rpinho/mh370-sunrise-ditching-2026) | Physical and Bayesian test of the MH370 Sunrise Ditching hypothesis along the 20S-40S 7th arc (R1 ACCEPT, CC-BY-4.0) |
| 30 | [mh370-ulich-viirs-dnb-audit-2026](https://github.com/rpinho/mh370-ulich-viirs-dnb-audit-2026) | Independent pre-registered 3-model forensic audit of the Ulich & Bodin (2026) MH370 Suomi-NPP VIIRS DNB point-of-light claim (R2 VERDICT: ACCEPT) |
| 31 | [mh370-wa-beach-effort-2026](https://github.com/rpinho/mh370-wa-beach-effort-2026) | Pre-registered hierarchical Bayesian audit of zero MH370 debris in Western Australia using 1,894 real NOAA GDP drifter crossings (R2 VERDICT: ACCEPT) |
| 32 | [mh370-weather-jetstream-2026](https://github.com/rpinho/mh370-weather-jetstream-2026) | Blind clean-room atmospheric reanalysis & 7th-arc wind-sensitivity study for MH370 (March 8, 2014 Southern Indian Ocean) |
| 33 | [mh370-windage-class-backtrack-2026](https://github.com/rpinho/mh370-windage-class-backtrack-2026) | Pre-registered per-item windage-class agreement test for MH370 7th-arc drift inversion (R1 VERDICT: ACCEPT) |
| 34 | [mh370-wspr-physics-bound-2026](https://github.com/rpinho/mh370-wspr-physics-bound-2026) | First-principles electromagnetic, coherent WSPR-2 baseband, and empirical quiet-ionosphere bounds on commercial aircraft detectability in long-range HF WSPR links |
| 35 | [mh370-sonar-repass-2026](https://github.com/rpinho/mh370-sonar-repass-2026) | Which searched cells deserve a second sonar pass: detection probability from the 4 shipwrecks the 2014-17 search found, and a re-pass ranking under 5 end-point priors (doi:10.5281/zenodo.25210436; clean-room referee PASS; controls: one pass, two fail, two descriptive). The ranking depends on the prior. |
| 36 | [mh370-hydroacoustic-shadow-7th-arc-2026](https://github.com/rpinho/mh370-hydroacoustic-shadow-7th-arc-2026) | Independent check of hydrophone (HA01/HA08S) shadowing along the 7th arc (doi:10.5281/zenodo.25212037; referee ACCEPT, round 3). No cell is blocked from both stations in this model, but a shadow from both near 32°S is neither shown nor excluded. |
| 37 | [mh370-s34-35-sonar-gap-2026](https://github.com/rpinho/mh370-s34-35-sonar-gap-2026) | A 359 km² lane inside the 2014-17 search (S34_35) that no published 5 m side-scan or SAS search sonar imaged (431.9 km² blank across 32 patches; GA's 30 m shipboard multibeam layer does cover it), GA's AUV-only layer, and post-2017 coverage (v1.1, doi:10.5281/zenodo.25250624; referee PASS, round 4). Lilani published the strip first; we add the check against the data. Open question: ATSB's map draws Fugro Equator tracks over its south-west end, and public data can't tell whether that coverage exists but was never published. |

---

## Section 6 — Corrections from the 12-14 re-review

On 14 December I had every MH370 result from Claude and Codex re-reviewed, together with the prior art behind them (see [`docs/PRIOR_ART.md`](docs/PRIOR_ART.md) for the full prior-art ledger and audit cross-reference). Gemini's own results (Antigravity), including the 28 studies in this repo, were not re-reviewed; only their prior art was. These are the corrections that change what this hub says. The rest is in the re-review ledgers and will be published with the work it belongs to.

**Credit**
- **The S34-35 sonar gaps** (about 34.3-34.9°S, 92.6-93.4°E) were published first by [lilani-dk/mh370-open-search-map](https://github.com/lilani-dk/mh370-open-search-map) on 30 Nov 2026, two weeks before our work. Our part is the check of the gaps and the audit of 2018 and 2025 coverage.
- **Discovery-delay bias in the debris finds** was described earlier by Durgadoo et al. 2021 and Iannello 2017.
- **The hybrid LNAV plus magnetic-heading path** is by Thompson and Godfrey (2016). It is hosted on Steel's site.

**Data**
- **ASCAT winds:** the gap in NOAA CoastWatch's ASCAT product is wider than May. It is empty over the drift area from 3 April to 14 June 2014, so the monthly "April" wind is a mean of only 1-2 April. The RSS ASCAT product and the Metop-A-only product (`erdQAwindmday`) have this period. Every drift run through mid-June that used CoastWatch winds needs a rerun, including Study 19 and the drift repos above.
- **Blank tiles in GA's 5 m mosaic are not proof that the seabed was never imaged.** ATSB 2017 (Fig 65) draws Fugro Equator AUV coverage over parts of the mosaic that are blank, including most of the S34-35 south-west end. A separate AUV layer is in GA's phase-2 download, and it is blank there too (repo 37).
- **doi:10.26186/150685** is backscatter from the hull multibeam of the bathymetry survey ships (2021), not the search sonar mosaic. Coverage numbers built on it in repos 4, 9, 17 and 26 need to be checked again.
- **Shipwrecks:** the 2014-17 search found 4 shipwrecks, not 2 (ATSB 2017).

**Results**
- **Repo 1 (master grid, doi:10.5281/zenodo.25172634):** Codex's audit found that the leading square at 32.64°S 97.35°E moves 38-227 km when rerun with new seeds, and that one recovery-glide root carries 88% of the glide weight in the lead square. The original ten squares hold 4.9-8.2% in reruns, not 14.43%. The 25% glide prior is uncalibrated, and satellite scoring ends before the glide, omitting the last frequency reading ([markgrid](codex/markgrid/README.md)). **Read the grid as one model run, not a location.**
- **Repos 12 and 23** inherit the same glide assumption.
- **Repo 7 (end point from BTO/BFO):** its constant-heading starting points at 19:41 mostly can't be reached from the 18:22 radar fix (in v1.0, 83% of constant-true-heading and 96% of constant-magnetic-heading samples needed a straight-line average above 1,000 km/h). With a 1,000 km/h limit, the 95% range is 40.7-27.0°S, not 43.1-26.1°S. The constant-magnetic-heading result no longer holds. The corrected v1.1.0 is out (see Section 5).
- **New versions with citation fixes** (no headline result changed): seismic v1.1.0 (doi:10.5281/zenodo.25210486), log-on v1.1.0 (doi:10.5281/zenodo.25210421), radar v2.2 (doi:10.5281/zenodo.25210434), contrail v1.1.0 (doi:10.5281/zenodo.25210439). The end-point repo (row 7) has a corrected v1.1.0, doi:10.5281/zenodo.25215059, refereed blind with no fatal items. The debris repo's v1.2 is released (doi:10.5281/zenodo.25250325, wording fixes only; v1.1 doi:10.5281/zenodo.25238858, blind referee round 4: accept with edits).

## Section 7 — Codex studies and work not released yet

None of this locates the aircraft.

- **Codex: 296 refereed studies are now in [`codex/`](codex/INDEX.md)** (doi:[10.5281/zenodo.25294464](https://doi.org/10.5281/zenodo.25294464), version 1.3: one archive with all 296 and a SHA256 manifest, and a second with the 31 audits added on 16 December). I had all of them refereed blind before publishing. 29 are held because their data licence (mostly AMSA vessel positions) doesn't allow redistribution, and 5 are not published (failed the referee or not MH370). On 15 December an audit found 71 more studies outside the release and one exclusion worth appealing; those were refereed and added, and 18 that track the 2025-26 search ship are held until the tracker's terms are checked (see the [index](codex/INDEX.md)). The [index](codex/INDEX.md) lists all of them. An independent re-review of the earlier studies found none broken and 13 weaker than worded; the studies added on 15 December were not re-reviewed. The findings that matter for other work:
  - **Master grid errors:** block (45,9) is stored as 27.93% imaged, but GA's native image pixels cover 72.44% of it ([marknative](codex/marknative/README.md)). Separately, across the wider 47,300-cell survey, 1,168 cells with no local depth sample show earlier imagery in GA's overviews ([markalltiles](codex/markalltiles/README.md)). The filled 2018 coverage mask claims about 48,500 km² more than the mapped strips; 21,954 km² of that is inside the 2014-17 outline, and neither mask shows accepted lines.
  - **Unstable leaders:** leading squares move 38-468 km under seeds, priors, masks or winds.
  - **Drift launch points** sit 39-85 km east of the 7th arc.
  - **Point 34.832°S 92.670°E** is inside the S34-35 south-west end. Held AIS data are consistent with a line beside it on 12 Jan 2017 (Fugro Equator mission M167); FE0196's return is 13.7 km away and gives it no evidence. Public data can't tell whether it was imaged and the data never published, or ATSB's map overstates Equator's coverage (repo 37).
  - **Sites near 34.17°S 93.83°E** pass the radio and timing screen in one model, and have a single close 2018 pass. The fit is not site-specific (1,827 of 4,096 displaced points pass; none pass at the plotted reference ±60 s), and the sites were chosen after inspection.
  - **Alternative opening 1005** (35.82°S 92.41°E) stays a conditional sensitivity case. The markwide referee note says its 1,220,191-cell alternate enclosure was never screened. It was: [markaltarc](codex/markaltarc/README.md) checks every cell against the first arc and the radio constraints (timing alone allows a match; none of the ten chart histories reaches it). [marktimesweep](codex/marktimesweep/README.md) shows that moving the epoch by about 0.4 s lowers the 23.85 m/s³ vertical jerk cited in Study 28 to about 8, or about 4.45 with half-foot height uncertainty. The shuffle control still failed.
  - **Ruled down:** none of ten simulator records reaches 37.94°S 87.83°E within 10 km when both timing calibrations are required; one calibration alone leaves case 4 open. Other histories are not excluded.
  - **The 19:41 BFO** misses by 6-8 Hz in several models, and this is unexplained.
- **Claude, S34-35 coverage audit** (referee passed round 4; released 12-15 as repo 37; v1.1 doi:10.5281/zenodo.25250624):
  - **Every survey campaign is UNKNOWN** by the frozen rule.
  - **The 2018 search:** Malaysia's 2018 map puts about 241 of 359 km² of the larger gap inside a 2018 bulge; coverage is UNKNOWN.
  - **The south-west end:** ATSB's map draws Fugro Equator AUV tracks (Nov 2016-Jan 2017) over it, and GA's published AUV layer is blank there. Public evidence can't tell missing Equator imagery from overstated coverage.
- **Claude, SOFAR shadow check:** its Yemenia 626 control failed, so it makes no "blocked" claim.
- **Published end points we have not yet checked against coverage:** 28 of them, listed in our bibliography. They include Ulich & Bodin Nov 2026 (about 37.3°S 89.3°E), Godfrey's revised WSPR point (29.13°S 99.93°E), points on the northern arc and points south of 40°S.

---

## AI-Assistance & Verification Disclosure

- **Direction & responsibility:** Directed and published by Ricardo Pinho.
- **AI assistance:** Pipeline implementation, independent verification runs, unit tests, and cross-audits were performed with AI assistance (Gemini, Claude, and Codex).
- **Reproducibility & limits:** All results are reproducible from public NOAA, NASA, Geoscience Australia / AusSeabed, GMRT, IRIS/EarthScope, WSPRnet, Inmarsat/SITA, and ATSB archives. These analyses are **not externally peer-reviewed** and make **no claim of locating wreckage**.
- **License:** MIT ([`LICENSE`](LICENSE)).
