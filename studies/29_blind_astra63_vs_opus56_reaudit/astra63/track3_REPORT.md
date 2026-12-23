# MH370 · Blind Track 3 re-audit

23 December 2026 · Local evidence only · [Machine-readable findings](track3.json) · [Reproduction](#reproduction)

**No latitude band can be ruled out from these channels.** The evidence supports keeping 37–38°S alongside 34.5–35.6°S. A reported hydrophone bearing conflicts with some straight-flight solutions under tight assumptions. That conflict concerns the identification of a sound. There is no basis here to move the search to a new seabed corridor.

The most useful new test is to look for **the same pulse at Cape Leeuwin and SWAMS 2 or 3**. Their relative arrival times could separate three competing bands even if the impact time is unknown. Neither set of raw recordings was available here.

![Differential arrival times and sensitivity to Western Australian reporting](results/summary.svg)

## 1. A timing test that cancels the unknown impact time

I used H01W2 at Cape Leeuwin and the SWAMS 2 position transcribed in hub Study 24, 42°58′S 74°31′E. This avoids the disputed SWAMS 1 latitude. For geodesic distances in km, the predicted delay is **SWAMS distance / SWAMS speed − HA01 distance / HA01 speed**. Negative means SWAMS earlier. I varied each effective speed independently from 1.45 to 1.52 km/s as a sensitivity test. These bounds are assumptions, without a statistical confidence level.

| Arc label | SWAMS 2 minus HA01 | SWAMS 3 minus HA01 | HA08S minus HA01 |
|---|---:|---:|---:|
| 31.75–32.25°S | +247 to +551 s | +240 to +543 s | +1,142 to +1,521 s |
| 34.5–35.6°S | −293 to +115 s | −300 to +108 s | +958 to +1,383 s |
| 37–38°S | −789 to −378 s | −796 to −385 s | +764 to +1,201 s |

On the hydro study's 10.7 km altitude arc, sampled every 0.01° with normal offsets every 2 NM through ±40 NM, the smallest SWAMS 2 gap is **84.90 s**. Extra symmetric uncertainty of roughly ±42 s per interval would close it. The southern and middle gap falls to 4.35 s at ±80 NM and becomes an 84.22 s overlap at ±124 NM. HA08S ranges already overlap at ±40 NM. These are extrema over sampled cells. The gaps apply only to the specified bands and path family. Intermediate latitudes can fill them. [Timing grid](results/delays.csv) · [Gap checks](results/checks.json)

**Practical test.** For an origin between 00:19:29 and 00:35 UTC on 8 March, the three bands together suggest checking approximately 00:33–01:02 at SWAMS 2 and 00:37–01:03 at HA01, with additional guard time for clock and propagation error. Recover deployment clock corrections first. Test common waveform structure, consistent back bearings, dispersion and control-day coincidence rates before using a delay. Geography alone cannot establish a match. The raw SWAMS series is described as request-only in Study 24. No external request was made.

Five new reciprocal 5 Hz runs at SWAMS 2, nominal receiver depth 1,050 m, gave in-channel excess losses from 1.45 to 10.16 dB. The 37.25°S centerline gives 1.45 dB, but 37°S at −20 NM gives 8.56 dB over an intervening sill near 1,094 m. A favorable modeled path for one source cannot be extended to its entire band. [SWAMS runs](results/swams.csv) · [65 transects](results/SW2_sills.csv)

## 2. Fuel, bearing and drift at the same release point

I reintegrated the timing candidates in the 455-command constant-true-track sweep from hub `codex/audit08stock`, using its NCEP inputs and checking fuel margins against `audit14fuel/runs.csv`. Of 455 commands, 203 passed the 60 µs timing screen. I also required frequency RMS ≤12 Hz and absolute fuel margin ≤1,000 kg, then checked exhaustion **within 30 seconds of 00:17:29 UTC**. The 120 s lead before the last log-on and its tolerance are illustrative, following `codex/flightreach`. The integrator carries unmet fuel demand to the last arc. A negative final margin can be appropriate for earlier exhaustion.

| Total fuel at 18:25:27, with 500 kg unavailable | Radio and margin passes | Also within 30 s | Arc latitudes of those examples |
|---|---:|---:|---|
| 33,854 kg, Table 3 estimate carried back | 18 | 1 | 37.213°S |
| 34,136 kg, alternate burn reconstruction | 25 | 2 | 37.328, 37.458°S |
| 38,000 kg, Study 08 assumption | 37 | 2 | 37.285, 37.407°S |

At ±120 s the three counts rise to 5, 6 and 5. The narrow cluster depends on grid spacing, chosen commands and the assumed burn law. The sweep does not establish early radar continuity, the turn, a single-engine descent, or a physically sustained cruise after power loss. The hub's separate `southfuel`, `audit15climb` and `flightreach` checks show why changes in burn, holds and engine sequencing matter. [All timing passes](results/fuel.csv) · [Five examples](results/clock.csv) · [Tolerance sensitivity](results/flight.log)

**A conditional counterexample to excluding the south.** Command 446, FL400 and Mach 0.83875, ends at 37.2131°S 89.7712°E with RMS errors 27.96 µs and 4.15 Hz and fuel exhaustion 10.1 s early relative to the assumed cutoff. At that exact coordinate the new 5 Hz in-channel excess losses are −0.25 dB to HA01, +1.73 to HA08S and +1.72 to SWAMS 2. The corresponding near-surface differences are +4.81, +7.88 and +9.48 dB. Neither a common shadow nor a detectable impact is required. SWAMS 2 would lead HA01 by 452–568 s under the speed test.

Using the same coordinate in the 1° GDP chains, modeled first entry to coastal cells within 100 km of the Réunion find by day 505 is 0.31%, 2.49% and 4.20% for undrogued, +1% and +2% extra windage. Mozambique/Tanzania entry by day 730 is 7.98%, 37.35% and 43.48%. These are separate proxy target probabilities. The latter horizon is a prior-study diagnostic, not the exact Pemba find date. These calculations assume release at the modeled arc position and ignore subsequent displacement. They provide a consistency check, not a flight reconstruction. [Direct runs](results/extra.csv) · [First passages](results/passage.csv)

### Can a reported sound be assigned to those examples?

The hydro folder's `research/STATION_FACTS.md` §§2–3 records very different HA01 bearings around 00:52 UTC. I tested them separately. Treating arrival as 00:52 ±60 s and bearing uncertainty as ±3° is my stress test. For direct arrivals emitted in 00:19:29–00:35, the LANL 246.9° report intersects **38.96–40°S arc labels**, actual source latitudes 39.52–40.58°S, in the ±40 NM grid. Kadri's 306° report intersects 25.01–26.55°S labels. The 01:34:50 Curtin arrival fails this time window, and the 00:50 E2 bearing 234.6° misses the grid even at ±10°. [Event screens](results/events.json)

For each of the five fuel examples I minimized the displacement required from the final arc to a point on the allowed HA01 bearing rays, divided by time available before emission. I allowed the latest arrival and fastest sound speed, unrestricted direction of travel and no extra propagation delay. Even this favorable calculation needs **at least 377 m/s mean horizontal speed** for 246.9° ±3°, and over 1,095 m/s for 306° ±3°. At 246.9° ±5° the minimum drops to **248 m/s**. A 300 m/s cap therefore rejects the first pairing at ±3° and fails to reject it at ±5°. The cap is a scenario. Apparent bearing, ice interference, horizontal refraction, phase identification and terminal motion remain unresolved. [Per-command minima](results/cones.csv)

## 3. Acoustic shadows and detectability

The archive contains 810 reciprocal paths for 405 cells, at 5 and 15 Hz. I recomputed real-minus-flat losses and paired stations by exact coordinates. M1 averages intensity at 10–50 m depth. M2 averages from 200 m to the shallower of 2,000 m and 50 m above bottom. Both use ±40 km in range. Neither is a detection probability.

| Archived M2 test | 5 Hz | 15 Hz |
|---|---:|---:|
| Cells ≥20 dB at both stations | 0/405 | 0/405 |
| HA01 alone / HA08S alone at threshold, inclusive | 0 / 4 | 0 / 2 |
| Largest lesser loss of the pair | 7.03 dB | 4.53 dB |
| Uniform dB multiplier needed for first dual cell | 2.846 | 4.419 |

One HA08S value at 5 Hz is barely over 20 dB. The multipliers are diagnostics, not corrections. The hydro study's C2 and C5 graded-ridge comparisons underestimate losses relative to other models, while C3 over-blocks a path around a bank. The lack of 3D propagation prevents a categorical visibility claim. [Archive summary](results/hydro_summary.json) · [Joined cells](results/joint.csv)

**Targeted propagation reruns.** I ran 40 paired real/flat tests plus six new HA01/HA08S and five SWAMS tests with the supplied PyRAM engine, WOA23 profiles and GMRT mosaic. The refined runs sample bathymetry every 150 m, insert the available fine tiles only where intersected and use 150 m range steps. Two 5 Hz checks use 75 m steps and 3.75 m vertical spacing. The source-depth mask is identical between real and flat runs. This changes both the path sampling and numerical step, so the difference from the archive cannot be attributed solely to bathymetry.

* **Broken Ridge.** The 704 m figure in `RESULT_R1.md` is a box extremum on the western edge, 14.02 km off the 32.2°S 95.94°E path to H08S2. The comparison document gives the box qualification. A 10 m transect samples 977.64 m at minimum in that tile. M2 to HA08S is 15.49 dB at 5 Hz, 15.30 on refinement and 7.41 at 15 Hz. HA01 gives 0.11 and 0.36 dB. Steering through the box minimum intersects the reference arc at 32.3905°S 95.9561°E. The new M2 pair is 0.59 and 15.58 dB. No dual blackout emerges. This does not reproduce Study 02's different source, depth averaging or propagation solver.
* **Reference mismatch.** The archive uses a primary flat seabed even for basalt and different water-column masks on shallow crests. At 32.25°S −40 NM the matched-mask primary 5 Hz pair shifts from 9.92/7.03 to 8.64/6.35 dB with the original grid. For 39.25°S on-axis at HA08S, matching basalt on both sides changes M1 from 4.69 to 14.54 dB. The matched basalt M2 is 16.73 dB. This is a different experiment from measuring both bottoms against a single reference.
* **Southern bank.** At 39.25°S on-axis HA08S M2 moves from 33.81 to 25.53 dB at 5 Hz, then 26.08 on the finer check. It is 29.74 dB at 15 Hz. HA01 stays below 1 dB at both frequencies. The basalt result crosses the threshold in the other direction. A one-station sensitivity survives here, with no location inference from silence.

[Paired runs](results/pe.csv) · [Sill locations](results/sill_positions.csv) · [Arc comparison](results/geometry.csv)

**Signal level.** I reproduced 48 Study 21 scenarios from its transmission losses, empirical noise model, 20 Hz bandwidth, 10 s duration and ideal three-element gain. At four sites its 1.5 t TNT equivalent surface scenario with coupling 10⁻⁴ gives HA01 −7.00 to −4.03 dB at 10–20 Hz. Substituting the hydro folder's François–Garrison absorption for the study's Thorp term raises that range to −0.62 to +1.91 dB, still below its +6 dB criterion. This substitution tests model dependence.

For the 10 m³, 1,000 m implosion, reducing coupling from 1% to 0.1%, spreading energy over 60 s and losing ideal array gain removes 22.55 dB. HA08S then spans −12.09 to +1.70 dB at 10–20 Hz. Its survey noise also complicates signal identification. Study 21's categorical flooding inference exceeds what these scenarios establish. [SNR calculations](results/snr.csv)

## 4. What drives the debris ranking?

The strongest change comes from **how likely an Australian landing was to be reported**. I used the three confirmed pieces D01, D10 and D19, nominal discovery days 508, 794 and 835. The comparison uses 25 flaperon settings crossed with four panel settings for each wind reconstruction in `codex/audit19seeds/runs`, Stokes coefficient 0.012. The counted wins compare equal three-node bands at 34.5, 35, 35.5°S and 37, 37.5, 38°S. Counts share simulations and are not posterior odds.

| Settings favoring the middle band, of 100 | NCEP | Metop-A |
|---|---:|---:|
| Western Indian Ocean arrivals with discovery delays | 18 | 38 |
| Same, with nominal Australian non-recovery and independent effort factors | 95 | 100 |
| Same, with a shared effort factor | 88 | 99 |
| Independent factors plus hypothetical 14-day SST interval | 100 | 100 |
| Last 30 days for flaperon arrival, no absence or SST term | 15 | 34 |
| Last 30 days plus shared nominal Australian effort | 80 | 94 |

I integrated the ratio of Western Australian to western Indian Ocean arrivals under a beta-prime distribution with half-count corrections, subregional weights and lognormal effort spread 0.97. A shared factor allows the same reporting environment to affect both types of debris. With discovery delays and no early temperature factor, the mid-band first wins a majority between **0.20× and 0.25×** nominal odds for NCEP and **0.05× and 0.075×** for Metop-A. These multipliers scale relative reporting odds, not measured search completeness. Doubling quadrature order from 24 to 48 changed no signs. The original ten-item NCEP joint result reproduces 100/100. The registered ten give 98 and the earlier Mossel Bay photograph gives 80. [Effort sweep](results/effort.csv) · [Catalogue and timing tests](results/kernel_summary.csv) · [Raw score contrasts](results/kernel_grid.csv)

The alternative flaperon window sums the smoothed 5-day bins covering days 480–509. It approximates a late arrival and includes one day after discovery. These kernels already smooth by 15 days and use an 8% contamination allowance in scoring. Individual zero cells do not establish impossible travel. Calendar, effort and temperature terms cannot be treated as independent observations of the same piece.

**Independent GDP replay.** Backward first-passage recursion reproduces the lead 38 Réunion/Mauritius values through day 505. The `P_by_730d` entry in `timetable.py` and corresponding seed calculation use left insertion minus one, giving day 725. The largest correction across three undrogued classes and 21 original starts is +0.00430 absolute. All 405 hydro cells have positive modeled entry probability by day 505 to the two coastal cells near Réunion in each class. Lead 41's marginal absence-only ratio never falls below 0.275 of best. Lead 39 failed its original held-out drifter criterion and its effort gain disappears with find-independent covariates. These checks limit claims about absolute latitude. [Replay log](results/drift.log) · [Flaperon kernels](results/flaperon.csv)

**Shell clock.** In `codex/marksstref/data/Isotope_day2.csv`, the 49 irregular temperatures span nominal days **354–507** after disappearance, minimum 22.84°C. Only five are later than day 57 of that series. The interpolated product differs from linear interpolation by up to 0.53°C. If 18.18 mm is the relevant scutum length, the supplied growth equations give 47.21 days, whereas 154 days would require 25.01 mm. The anatomical conversion is uncertain. Either timing leaves the measured sequence late in the voyage. The earlier synthetic 450-day template and Study 06's hypothetical 18–22°C early interval supply no measured March settlement temperature. I leave early SST unweighted. [Shell calculations](results/shell.json)

The Study 06 and hydro release longitudes differ by 71.6 km at 32°S, 66.0 km at 35°S and 62.4 km at 37.5°S measured at equal latitude. The older drift kernels therefore serve as band comparisons only. The GDP replay explicitly uses the hydro coordinates. I did not multiply a flight posterior by the same drift evidence twice or assign a likelihood to hydrophone silence.

## 5. Seismic, contrail and WSPR controls

**Seismic.** From the round-2 station feature stacks I rebuilt the full-grid maxima for all 600 calibration windows and the target. The empirical combined rank is 487/601 = 0.810. Restricting each search and its own calibration to 31–33°, 34–36° and 37–39°S gives 0.817, 0.541 and 0.604. These post hoc tests have just two, two and three source nodes. The score takes the smaller P or T rank and recalibrates against the null minima. Overlapping windows, inland conversion, network averaging and coarse spacing limit sensitivity. Hub `audit03grid` found 21/120 recovery for one off-node six-island injection test. Neither the feature replay nor synthetic magnitudes bound the energy of an aircraft impact. [Network results](results/seismic.json)

**Contrails.** Recounting unplanted MODIS segments from the round-2 archive gives 28 compatible segments in 1,693,640 km², score 1.653 per 100,000 km², rank 10/18 at 5/0/60. The original 4/2/40 setting gives 93 and rank 9/18. The highest target segment ranks 8/21, or 8/18 with the same clear-area gate. At 2 K and 3 K the fallback detector recovered 72/120 and 108/120 target plants. Only 0 and 2 respectively scored above the highest real comparison-night segment. This is a top-segment comparison, distinct from the aggregate count test.

The report's “one at a time” wording overstates trial isolation. The target files and `r1_plant.py` show 20 batches of six per amplitude, with centers at least 250 km apart to limit local interference. They share maps and preprocessing. The route-enrichment control remains weak and VIIRS lacked a validated setting. An ordinary night cannot exclude a single contrail or a turn. [Ranks and plant counts](results/contrail.json)

**2014 WSPR.** The saved Study 13 script and results cover 50, 100 and 200 km. All 72 track-by-radius-by-metric results matched. I added the reported 500 km sweep and recovered Track C's 3/42 joint anomalies and shifted-track p = 0.911. At 100 km, the single joint anomaly among 15 distinct eligible spots is shared by C and D. At 500 km all three are shared by all four tracks. From 23:14 through 00:19, **none of the 16 retained spots** comes within 500 km of any tested track, even sampling the subsequent two minutes at 10 s intervals. The minimum is 1,853 km. This is a statement about the retained short-arc paths and timestamps. Seven comparison nights give a minimum rank p of 1/8. A reported null therefore cannot by itself falsify an aircraft-scatter mechanism. [Replayed tests](results/radio_tests.csv) · [500 km](results/radio500.csv) · [Shared hits](results/radio_overlap.json) · [Late coverage](results/radio_late.csv)

**Modern WSPR control.** Only March 8 and June 8, 2024 and June 11, 2025 have complete daily sufficient-statistics files in the supplied eight-day project. This exploratory analysis is separate from the 2014 proxy test. I pooled link-hour risk differences using the stored Mantel–Haenszel numerator and denominator, 7 and 14 MHz, 4.63 km exposure radius, any anomaly. Intervals use 1,000 Poisson bootstrap draws clustered on informative links.

| Subset | Exposed minus unexposed, percentage points | 95% interval | Rank among 21 shifts including zero | Shifted intervals excluding zero |
|---|---:|---:|---:|---:|
| Three completed days | +0.176 | −0.131 to +0.479 | 2 | 14/20 |
| Two better-covered 2024 days | +0.448 | +0.132 to +0.748 | 1 | 4/20 |

The original control rule allows at most three. March 2024 alone gives +0.781 points, June 2024 +0.076 and the sparse 2025 day −1.208. The three-day analysis recovers injected drift and intermittent ±3 dB anomalies, but time shifts fail the calibration check. No eight-day decision or operational tracking claim is justified. [Statistics, plants and shifts](results/modern.csv)

## 6. Priorities and evidence boundaries

1. Check clock-corrected SWAMS 2/3 and HA01 recordings for a common event. Estimate direction and path uncertainty from independent transients before applying the timing table. A non-detection would need injected-signal recovery in the actual noise.
2. Calibrate Western Australian reporting against independently documented floating objects with known exposure. That information can change the sign of the debris comparison. A new early shell constraint would require a defensible attachment chronology and linked temperature measurements.
3. Test the southern fuel examples against a continuous flight including the early radio sequence and terminal engine-out dynamics. No inference here measures how well the seafloor has been searched. A latitude that survives these tests is not automatically an under-surveyed site.

### Reproduction

Run from the Track 3 folder in the supplied checkout.

```sh
python3 -B scripts/run.py --quick
python3 -B scripts/run.py
```

The first command verifies the supplied expensive products and repeats the shorter calculations. The second also regenerates the inventory, modern bootstrap and all 51 paired propagation tests. Both use the existing hydro and WSPR Python environments and write within Track 3. No downloads or credentials are needed. The scripts depend on the sibling input layout. The tested environments used Python 3.14.9, NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0, netCDF4 1.7.5.1.post1 and PyRAM 1.3.0, with pandas 3.1.2 and PyArrow 26.0.1 for modern WSPR. [Verification output](results/checks.json)

| Scripts under `scripts/` | Local evidence under the supplied roots |
|---|---|
| `inventory.py`, `paths3.py` | Hub and all six prior folders, including the HF staging inventory |
| `ram.py`, `sills.py`, `swams.py` | Hydro `src/env.py`, `src/pe.py`, data, comparison paths and stations |
| `joint.py`, `timing.py`, `flight.py` | Hydro arc and station facts, hub Studies 06/21/24 and Codex fuel replays |
| `drift.py`, `effort.py` | Debris leads 38/39/41 and shared register, hub `marksstref` and `audit19seeds` |
| `signals.py`, `modern.py`, `radio500.py` | Seismic `r2/out`, contrail `r2/out_v2_r1`, WSPR `data/stats`, hub Study 13 |
| `figure.py`, `verify.py` | Derived tables, SVG and cross-file assertions |

**Scope.** The [inventory](results/inventory.json) covers 21,572 non-symlink files after skipping repository internals, standard environment and cache directories. The [screening index](results/screen.csv) hashes and keyword-screens 9,608 documentation and source files, including duplicates. I reviewed relevant evidence, prior referee corrections and implementations selectively. I did not manually read every file, follow external source pointers, or rebuild every raw data product. The HF folder is an inventory and staging resource, not another independent experiment. The transfer matrices, smoothed particle kernels, seismic features, detected optical segments and modern exposure statistics were used as supplied. The hub lacks some raw inputs, including Study 06's daily OISST file. All new comparisons are retrospective.
