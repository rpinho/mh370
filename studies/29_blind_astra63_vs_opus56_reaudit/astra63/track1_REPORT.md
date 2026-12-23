# MH370 Blind Track 1 | Satellite, radar and end-of-flight audit

**The largest reproducible change comes from one frequency entry.** At 00:10:59.928 UTC on 8 March 2014, the recorded burst frequency offset (BFO) was **252 Hz**. The hub’s `codex/markproposal` calculation scored **240 Hz**. Correcting only this entry moves its mean latitude at the seventh arc from **33.48°S to 36.29°S**, a **2.81° southward shift**. Withholding the reading gives 36.27°S. The correction removes a strong pull north in this particular model.

My working band for comparing cruise reconstructions is **about 34–38°S**. The central 68% of a corrected constant-track refit is 34.16–37.89°S and its central 95% is 32.38–38.93°S. Those are conditional model intervals for the aircraft at **00:19:29.416 UTC**. The evidence does not establish a narrow latitude, an impact point, aircraft control state, or the whereabouts of the wreckage.

![Changes in the modeled airborne latitude under the frequency correction and alternative assumptions](results/latitude.svg)

## 1. Trace of the 12 Hz discrepancy

The hub’s `codex/markclockdata/messages.csv` records page 41, IOR-R1200-0-36ED, unit 4, code 0x15, **252 Hz / 18,040 µs**. This agrees with [Ashton et al., Tables 1, 6 and 9](https://doi.org/10.1017/S037346331400068X) and [Holland, section IV](https://arxiv.org/pdf/1702.02432#page=4). The 252 is a measurement even though the example prediction happens to round to the same number.

In `codex/markproposal/src/physics.py` line 78 the timing is correct and the frequency is 240. The observation enters `src/engines.py` lines 293–315 and `forward.py` lines 9–13 as frequency number five, column 10 counting from zero in the full residual array. The 00:19 frequency is excluded there. No documented observation correction accounts for the 12 Hz difference. At the assumed 4.3 Hz standard deviation the change is 2.79 standard deviations. This describes an input change, not the significance of a discovery.

I reproduced the archived sampler with three original designs, 65,536 proposals each and 196,353 retained in the prior box. The supplied hub omits the generated sample file and the expected weather archive. I rebuilt weather arrays from the archived NOAA R2 grids in `codex/audit00last/R2_{air,uwnd,vwnd}.txt`. The baseline agrees with `markproposal/summary.json` to 0.0000002° in mean latitude and 0.004 in effective sample size (ESS). This is numerical replication without a claim of file identity.

For each trajectory, with original standardized residual r = (predicted − 240)/4.3, I added [r² − (r − 12/4.3)²]/2 to the log weight and renormalized. The same proposal densities, fuel screen and distance screen remain. A direct 252 Hz override in the engine on 512 randomly selected proposals matched recalculated χ² within 1.5 × 10⁻¹⁴. Dropping the row gives identical results whether starting from 240 or 252.

| Same archived trajectories | Mean °S | Median °S | Central 95% °S | Weight south of 37°S | ESS |
|---|---:|---:|---:|---:|---:|
| As supplied | 33.48 | 33.22 | 31.21–37.02 | 2.57% | 78,128 |
| Only 240 → 252 Hz | 36.29 | 36.48 | 32.69–38.85 | 37.88% | 39,521 |
| Also change final timing SD from 43 to 62 µs | 36.29 | 36.47 | 32.67–38.87 | 37.89% | 38,973 |
| Also use 218 Hz near 23:14:58 | 36.37 | 36.57 | 32.76–38.89 | 39.89% | 37,032 |

The corrected means for the three designs span 36.278–36.297°S. Allowing a shared Gaussian bias of 3 or 25 Hz moves the corrected mean to 36.70 or 36.90°S. Widening ordinary BFO noise to 7 Hz gives 36.13°S. These tests measure model dependence. ESS measures weight concentration, not the number of independent observations. See [paired runs](results/paired.csv), [bias and holdout checks](results/robustness.csv) and [direct verification](results/verification.json).

**Scope of repair.** Correct the row and regenerate cruise weights before using the hub index entry or downstream resamples. `markflowpath/README.md` explicitly imports draws from these proposals. `markprearc/physics.py` and `markglidedef/evidence/glide/physics.py` also contain 240. A duplicated constant alone does not prove every dependent result changes. Recheck which weights or optimized paths each analysis consumes. The angle1 A10 baseline already uses 252. Its reported 36.67°S median needs no such correction. Its earlier reachability bug and the descent referee’s earlier reversed velocity had already been addressed.

## 2. Independent radio model and latitude tests

### Geometry and clocks

The [independent model](scripts/radio.py) parses the Ashton tables from the supplied PDF text extraction. It uses WGS84 geodetic coordinates and Earth-fixed SI vectors. Let S, G and X be the satellite, ground station and aircraft positions. Let u, d and u₀ be unit vectors from aircraft to satellite, ground station to satellite, and aircraft to the nominal equatorial 64.5°E satellite. V is aircraft velocity, Vₕ its horizontal part, U satellite velocity, and c the speed of light.

    BTO (µs) = b + (2 × 10⁶/c) (|S − G| + |S − X|)
    BFO (Hz) = (fᵤ/c) [(V − U)·u − Vₕ·u₀] − (fᵈ/c) U·d
               + satellite/AFC term + 150 + bias change + warm-up

I used 1,646.6525 and 3,615.1525 MHz. Position and velocity were separately spline-interpolated from rounded Tables 2 and 4. The combined satellite and automatic frequency control (AFC) term comes from Table 9, linearly interpolated and held at −38 Hz for the last eight seconds. The fit therefore tests the implementation of a published calibration. It cannot validate the AFC history independently.

* **Gate timing.** The 17 Table 3 rows give b = −495,679.07 µs and sample SD 31.09 µs. All 54 R rows before 16:30 under the same stationary assumption give −495,678.00 and 30.04 µs. The 17-row linear trend is +26.1 µs/h with naïve standard error 36.3 µs/h. A short, clustered sample cannot support extrapolating that slope over eight hours.
* **Frequency drift.** The six late, level example states give an observed-minus-modeled slope of −0.44 ± 0.82 Hz/h, or −0.03 ± 0.77 excluding the call, with naïve regression errors. The assumed example path was itself chosen using the radio data. Study 05’s claim that agreement confirms zero drift overstates the evidence. A slotted timing bias, the AES frequency reference and a radar timestamp offset are different quantities.
* **Ephemeris.** All 13 Table 9 predictions agree within 1.35 Hz. At the request the satellite is at (18,178.356, 38,050.847, 393.042) km, moving (1.505, −1.576, −83.146) m/s. A joint cubic Hermite interpolation changes position by 2.55 m and BFO by −0.092 Hz at 35°S, 450 kt southbound. Using the stationary compensation satellite for actual ranging instead would miss by −614 µs there.
* **Archived orbit.** The fitted analytic orbit in `markproposal` differs from the table spline by 5.94 km at 20:41. The full model difference in BTO on the published example is −79.5 µs there but only −0.39 µs at the final request. Its 19:41 BFO exceeds the published prediction by 10.36 Hz. The latter includes different AFC and bias assumptions. Agreement on the final arc does not validate the earlier trajectory.

Numerical records are in [clock fits](results/clock.csv), [Table 9 components](results/table9.csv), [satellite checks](results/radio.json) and [archived model comparisons](results/ephemeris.csv).

### Two routes to a new fit

**Refit with the archived flight model.** I replaced its radio calculation in memory, used 252 Hz and 62 µs on the final request, and regenerated three importance proposals of 32,768 points each. The legacy call approximation of 217 Hz at 23:14:58 is retained here for comparison. The measured 217 Hz at 23:14:03.071 is used in the separate profile fits. The late call’s 29 C bursts average 217.28 Hz, and the nearest burst at 23:14:58.696 reads 218. Treating 29 dependent rows as separate cruise fixes would give the call excessive leverage.

Uniform starting box at 19:41 covers 3°S–5.5°N, 89.5–97.5°E, true track 172–202°, Mach 0.76–0.86 and FL300–400. The engine uses constant true track, constant Mach and flight level, R2 winds, the inherited 1,220 km reach screen and 25–36.5 t burn screen. The likelihood uses six timings and six frequencies, including the call and excluding both final frequencies. SDs are 29 µs on normal timings, 4.3 Hz for ordinary BFO and 7 Hz on the call. The weather grid is finite and clamps at its edge. The fraction of corrected weight ending outside it is under 0.001%.

I found a further geometric assumption in `engines.py::_lat_lon_rates`. With local ground velocity defined at the aircraft, angular rates use M+h and (N+h)cos φ, where M and N are the ellipsoid curvature radii. The archived implementation uses the surface radii. Adding flight altitude at the same inputs changes predicted final BTO by a median −25.88 µs across 8,192 sampled paths. Re-optimizing absorbs most of this effect. Mean latitude moves from 36.02 to 36.05°S.

| Height-adjusted fit | Mean °S | Central 95% °S |
|---|---:|---:|
| Restore 240 as a negative control | 33.30 | 31.34–36.71 |
| Corrected, level at 00:11 | 36.05 | 32.38–38.93 |
| Omit 00:11 frequency | 36.27 | 32.15–39.12 |
| Remove inherited fuel screen | 35.97 | 32.33–38.92 |
| Add shared 3 Hz bias SD | 35.17 | 31.73–38.93 |
| Perturb predicted 00:11 BFO by −8.75 Hz | 37.60 | 34.62–39.28 |

The last line represents roughly 500 ft/min downward at that instant. It changes one predicted frequency only. It is a sensitivity test, without a matched altitude history. The sign of the shared-bias effect changes with the radio model. The independent refit gives no reason to attach sub-degree confidence to the mean. See [refit](results/refit.csv) and [height-adjusted results](results/height.csv).

**Separate trajectory solver.** [cruise.py](scripts/cruise.py) works backward from fixed latitudes 30–40°S in 0.5° increments. It iterates integrated WGS84 rates with NOAA R1 winds at 250 hPa, fits longitude, final course and mid-cruise TAS by nonlinear least squares and uses 7 Hz for all six frequencies. These are local profile minima, conditional on the chosen course laws. They do not integrate over parameter volume. The 120 s and 30 s fits at each selected minimum differ in score by less than 0.002.

| Change from level FL350 constant true track | Best grid °S | Sum of squared standardized residuals |
|---|---:|---:|
| Baseline | 37.5 | 7.48 |
| Geodesic course | 38.0 | 6.41 |
| TAS falls 15 kt linearly | 35.5 | 5.97 |
| TAS rises 15 kt linearly | 37.5 | 9.48 |
| FL350 to FL300 in 15 min ending at 00:17:29 | 38.0 | 7.56 |
| Frequency bias ramps from −5 to +5 Hz | 32.5 | 10.25 |
| Opposite ramp | 38.0 | 5.76 |
| Ordinary SD 4.3 Hz, final timing SD 43 µs, 240 Hz | 32.0 | 14.89 |
| Same settings with 252 Hz | 35.5 | 10.02 |

A 30 kt slowdown improved the score to 4.91 but required peak ISA Mach 0.879 and exceeded the FL350 fuel table. I exclude it from the interpretation. A ±20 µs linear timing ramp left the best baseline grid point unchanged. These scenarios approximate height by pressure altitude and keep the same wind layer even when altitude varies. The profiles test the radio constraints separately from fuel and the uncertain early turn. [Every fit and residual](results/profiles.csv) is retained.

## 3. Seventh arc and the final two bursts

### Timing width

The final R600 request gives 23,000 − 4,600 = **18,400 µs** in Ashton’s convention. Boeing Appendix 1.6E Table 1 prints **18,440 µs** at the same epoch. I treat this as a convention discrepancy. Its origin is unresolved. With all other terms held fixed, 40 µs moves the line out by 7.70 km near 35°S. The two figures must not be averaged as independent measurements.

The modeled satellite-to-aircraft slant range is 37,861.981 km. At 35°S and 10.7 km height the eastern solution is 92.9073°E, elevation 38.88°. A timing perturbation δt produces local horizontal normal displacement c δt/(2 cos elevation). This is 0.19256 km/µs. [DST Group, section 5.2](https://doi.org/10.1007/978-981-10-0379-0_5) gives 29 µs for regular R1200, 62 for R600 and 43 for anomalous R1200. Thus the last request alone has about **11.94 km one-SD normal scatter**, or roughly ±23.4 km at 1.96 SD under Gaussian errors. Using 43 as in markproposal gives 8.28 km, and using 31.1 as in angle1 gives 5.99 km. The measured gate scatter does not establish R600 precision.

Changing height from 10.7 km to sea level moves the nominal locus about 8.66 km inward. Neither this height choice nor the calibration discrepancy is independent zero-mean noise. Along-arc latitude uncertainty and subsequent travel are separate. Comparing the actual fitted 43.940984° small circle in repass with the 10.7 km timing surface, the top 100 published cells shift by a median +5.93 km in signed normal distance. **20 change side** under this convention. I did not change search coverage or rerank those cells. See [arc geometry](results/arc.csv) and [repass comparison](results/repass100.csv).

At 00:19:37.443 the raw acknowledgement timing is 49,660 µs. Four empirical 7,820 µs interrupts give 18,380. Four nominal 7,812.5 µs periods give 18,410. The representative descending case below predicts +7.73 µs of motion in 8.027 s. The two timing residuals relative to this motion are −27.73 and +2.27 µs. Neither establishes the interrupt convention or constrains the descent sharply. The integer correction was selected using the first burst. I did not count this as a second independent arc. [Timing diagnostics](results/ack.csv)

### Descent and oscillator behavior

The clocked observations are **182 and −2 Hz**, 8.027 s apart. For positive upward velocity w the vertical sensitivity is k = (fᵤ/c) sin elevation, about **1.75 Hz per 100 ft/min**. I solved w = (observed − level prediction − warm-up − bias change)/k, updated the second position and height, and formed (w₂ − w₁)/(8.027 g). The reference state is 35°S on the request arc at 10 km, 450 kt horizontal speed, due south. Rates below are positive downward.

| Request / acknowledgement warm-up, Hz | First ft/min | Second ft/min | Mean downward acceleration, g | Height lost, m |
|---|---:|---:|---:|---:|
| 0 / 0 | 4,253 | 14,765 | 0.678 | 388 |
| 17 / 17 | 5,224 | 15,735 | 0.678 | 427 |
| 80 / 77 | 8,820 | 19,161 | 0.667 | 570 |
| 136 / 130 | 12,017 | 22,187 | 0.656 | 697 |
| 136 / 17, deliberately unpaired stress | 12,017 | 15,735 | 0.240 | 566 |

[Holland, sections V–VI](https://arxiv.org/pdf/1702.02432#page=7) discusses seven prior starts, changes in compensation and an unreliable first reading. The positive bounds are conditional on the startup interpretation. Their marginal extremes cannot freely be combined as a typical pair. Positive warm-up increases the sink required at either instant. A common ±25 Hz bias moves each speed by about 1,430 ft/min but largely cancels in the difference. Losing 184 Hz in this interval is equivalent to about 112 parts per billion of the uplink frequency, an effective slope of −22.9 Hz/s if assigned entirely to a frequency disturbance. This is not a measurement of crystal drift.

For the earlier restart I fit a constant plus a decaying exponential to the six R bursts from 18:25:34.461 onward. The free baseline is 111.4 Hz, amplitude 161.6 Hz and time constant 96.5 s, with 0.66 Hz RMS residual. Fixing the baseline at 141.52 Hz changes the time constant to 60.8 s and RMS to 5.31 Hz. Allowing that baseline to fall 0.1 Hz/s gives 79.0 s and 0.84 Hz RMS. Back-extrapolating the free fit to the flagged request predicts 285 Hz versus 142 observed. This tests why fitting the acknowledgement onward cannot calibrate the request phase. The temperature, outage duration and navigation state at 00:19 are unknown. See [fits](results/warmup.csv) and [inversions](results/descent.csv).

**Study 05 numerical check.** Its `bayesian_audit.py` checks the fast approximation at one H3 optimum. I compared its own approximation and full propagator on 540 H2 and 540 H3 inputs across five latitudes, three speeds per model and 36 headings. **741 of 1,080** exceed the advertised 0.15 Hz in at least one packet, with maximum 1.74 Hz. The largest error in the two-packet difference is only 0.36 Hz. This is a designed stress grid, not posterior sampling. It challenges precision claims without explaining away the 184 Hz change. H1b and H2 also impose different oscillator priors. I would not use the published log₁₀ Bayes factor of 428 as calibrated odds about control or intent. [Paired shortcut tests](results/study05.csv)

### Bank, compensation age and subsequent travel

A coordinated-turn approximation uses ω = g tan(bank)/horizontal speed. Across 86,400 sampled combinations of latitude, height, heading, speed and 0°, 25°, 45° or 60° right bank, level-flight BFO moved at most 6.62 Hz with current horizontal compensation. Even at 3,000 ft/min downward, with zero warm-up and a favorable −28 Hz residual, the second prediction was at least **163 Hz above** −2. This supports rapid descent **if the acknowledgement and navigation compensation are reliable**. Discarding it leaves no two-point acceleration estimate. The request alone is sensitive to reboot bias, consistent with the descent referee’s W3 test.

A separate test delayed just the horizontal velocity used for compensation in a steady turn. At 450 kt and 45° bank, a one-second effective lag can change one BFO by 41.6 Hz and the difference by up to 14.1 Hz over initial headings. At 60° the corresponding changes reach 72.1 and 41.9 Hz. The assumed delay is unmeasured. A timestamped record of navigation updates and their use by the SDU would be valuable. These turn laws approximate level coordination, with no claim that the aircraft sustained such loads during an accelerating descent. [Bank grid](results/bank.csv) · [Lag test](results/latency.csv)

From an assumed 10 km remaining height, constant 15,000 ft/min down and 450 kt horizontal give 131 s and 16.4 NM of track. A steady 25° bank in the same approximation gives 12.2 NM net displacement. A straight 3,000 ft/min and 350 kt scenario gives 63.8 NM but requires a subsequent change of state if the second frequency is trusted. These are [kinematic illustrations](results/range_scenarios.csv), without wind, energy balance, structural limits, recovery dynamics or an impact probability distribution. No constant acceleration was extrapolated to the ocean.

## 4. Radar, clock alignment and endurance

**Radar.** The nominal positions in `mh370_radar_referee/r3/data/fixes.csv` imply WGS84 minimum average speeds of 553 kt from M1 to M2 and 488 kt from M2 to M3, or 469 kt to the alternative M3n. Several locations are interpretations of descriptions. Reading the printed B03–B04 and B08–B09 heights literally implies 36,665 and 53,400 ft/min downward. I give these heights little weight as flight constraints. They do not describe the later descent.

Propagating the “after MEKAR” M3 location at 490 kt along 296° from 18:22:12 at FL300 gives timing residuals +19.4 µs at 18:25:27 and −89.5 at 18:28:06. The literal “north” M3n variant gives +91.4 and −17.9. This tradeoff argues against fixing both the start and the entire connection. The 51 early C bursts average 87.82 Hz with SD 1.26. Flat frequency cannot distinguish a turn from combined horizontal and vertical motion. The logon referee’s discrimination also depends on admitting the flagged request.

Rechecking both A10 seeds per mode, all 8,000 starts per mode pass the original 1,000 km/h straight-line screen from M3. Requiring a continuation from the M3n-based example at 18:28:06 leaves 7,770 geodesic, 7,831 constant true track and only 1,006 constant true heading starts. M3-based extrapolation leaves 1,272 true heading starts. These are conditional screens of already selected draws. They omit the cost of turning and do not yield new mode probabilities. [Radar legs](results/radar_legs.csv) · [Heights](results/radar_vertical.csv) · [Early logon](results/radar_logon.csv) · [Calls](results/calls.csv) · [Reachability](results/reach.csv)

**Fuel clock.** [Boeing Appendix 1.6E, Tables 1–4](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf) estimates 73,908 lb (33,524 kg) at **18:28:05.904**, its arc 1. Linear interpolation of its last segment gives about 33,832 kg at 18:25:27, well below Study 08’s 38,000 kg, a discrepancy already flagged by `audit08stock`. At 18:22:12 Boeing’s modeled 75,425 lb is about 34.21 t. The archived markproposal constants instead include 41.5 t at 18:22, and its active mass model starts with 33 t at **19:41**. This later initialization needs a separate ledger. Its 25–36.5 t screen even admits modeled burn above 33 t, accounting for 16.4% of corrected weight in the paired replay.

Summing distance/(TAS + tailwind) from 17:06:43 for the first three Boeing legs gives 18:01:48.51, supporting the prior radarclock calculation. Leg 5 uses 331.2 printed seconds versus 353.904 elapsed from the assumed last radar epoch. Covering 46.4 NM in the elapsed time requires 472 kt versus 503 kt by TAS plus wind. These discrepancies can arise from segment definitions, trajectory assumptions and rounding. They do not establish radar clock drift.

**Fuel sensitivity.** Assuming final power loss 120 seconds before the logon as an [ATSB timing scenario](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=15), 5.823 hours from Boeing arc 1 permits average use of 5,757 kg/h if all fuel is available. The table prints Mach 0.824 for both 466 and 475 kt at FL350. Standard atmosphere gives 0.808 and 0.824 respectively. I used the speed column. Integrating markproposal’s fuel law at FL350 and 466 kt from 33,524 kg with its 165 t zero-fuel mass gives 5.08 h versus the table’s 5.9 h. At FL300 and 437 kt it gives 3.11 versus 5.7 h. This limits the meaning of the inherited fuel gate. [Clock arithmetic](results/fuel.json) · [Table checks](results/endurance.csv) · [Fuel-law control](results/fuel_control.csv)

My alternative is an explicit sensitivity model. I interpolate inverse tabulated endurance by shape-preserving cubics without speed extrapolation. For zero-fuel mass Z = 174,369 kg and reference fuel F = 33,524 kg, set L = ln(1 + F/Z). Integrate d ln(m)/dt = −L k/E, where E is tabulated endurance in hours and k a trial flow multiplier. The required fuel is Z[exp(L ∫ k dt/E) − 1]. This reproduces all 13 high-altitude table knots by construction. It omits climb and acceleration costs. Equal time at 445 and 475 kt at FL350, compared with steady 460 kt, consumes an extra 770 kg in this model despite equal mean TAS. [Schedules](results/schedules.csv)

I also tested 8,192 systematic draws from the corrected radio refit before the radius change. I assigned the missing 18:28–19:41 segment a **cost only** of FL350 at 455 kt. Thereafter I interpolated rates between levels at equal Mach and applied a square-root R2/ISA temperature factor along each path. The median required-fuel excess is 816 kg at k = 1. Of 8,192 draws, 1,204 cover that budget, compared with 5,302 at 0.97 and one at 1.03. Only 298 are within ±50 kg at unity. Varying the early cost to 435 or 475 kt changes the unity count to 2,004 or 129. The 50 kg tolerance is illustrative. These fractions are neither survival probabilities nor proof of exhaustion on time. The [linked calculations](results/linked.csv) and [integration checks](results/linked.json) expose the sensitivity. A continuous pre-19:41 route, validated thrust model, per-tank fuel and engine shutdown sequence remain missing.

## 5. Review coverage and reproduction

I inventoried all six requested trees without following symlinks. [Inventory](results/inventory.csv) lists 94,751 file entries, including 80,398 environment, cache and version-control entries and 36 links. I screened 9,332 text records for relevant terms and hashed those and 4,985 other artifacts. Detailed review focused on the source papers, observations, code, referee revisions, weights and search-grid conventions relevant to this track. This was not a line-by-line review of every log, image or unrelated study. No sibling track was used.

The hub paths above are relative to `mh370_megaswarms_1223/corpus_mh370_hub`. Other principal sources under the specified open-science directory were `mh370_descent_referee/r3` (including the Ashton, DSTG and Holland papers and extracts), `mh370_logon_referee/r2`, `mh370_radar_referee/r3` (including `source_pdfs/Appendix_1.6E.pdf`), `mh370_angle1_referee/r2c` (A10 draws and NOAA R1 winds), and `mh370_repass_1214` (grid summary, ranked cells and interpreter). The scripts use these existing relative directory relationships. No source file is modified.

From this Track 1 directory run

```sh
prior_archive/mh370_repass_1214/.venv/bin/python -B scripts/run_all.py
```

Tested with Python 3.14, NumPy 2.5.5, SciPy 1.18.1 and pyproj 3.8.0. [Runner](scripts/run_all.py) launches each script in a separate interpreter. Radio, clock, kinematic, radar, fuel and profile calculations are independent implementations. The [Study 05 test](scripts/check05.py), [archive replay](scripts/replay.py), [robustness checks](scripts/robustness.py) and [refit](scripts/refit.py) deliberately exercise supplied code to isolate differences. [Verification](scripts/verify.py) checks the outputs, generates the figure and writes SHA-256 checksums. Python replays require no network access.

The most useful follow-up is to propagate the verified 252 Hz row through any reused trajectory weights before comparing search maps. For independent physical validation, the highest-value records would be the raw reboot frequency traces with navigation-input age, channel-specific timing calibration and a reconciled radar and fuel timeline. The current calculations support a broad southern arc comparison only.
