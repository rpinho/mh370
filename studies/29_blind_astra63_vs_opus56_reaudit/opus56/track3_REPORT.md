# MH370 Track 3: hydroacoustics, seismic, debris drift, WSPR and contrails (Claude Opus 5.6)

23 December 2026. This is exploratory work: nothing was pre-registered and no referee has read it. It does not locate the aircraft.
Scripts are in `scripts/` (`sh scripts/run_all.sh` reruns all 12 in under a minute) and outputs are in `out/`.

## Short answer

1. **No new corridor is established. Acoustic blockage, debris timing and fuel don't fix the latitude, alone or combined.** What does set it is how long the aircraft held or detoured before 19:41 UTC. In the refereed satellite posterior, each degree further north needs about 7 more minutes of hold (2 min at 37-38°S, 37 min at 32-33°S, after an 18:40 turn).
2. **The hub rules out 31-34°S for reasons that don't hold up.** Fuel doesn't count against this band once Boeing's modelled 18:28 fuel is used, and the acoustic "FAIL" in Study 22 is a logic error. The band's share of the unsearched probability runs from 0.2% to 32%, depending almost entirely on the hold-time prior.
3. **All three published HA01 candidate sounds I tested fail as an impact on the 7th arc at about 00:19:37 UTC.** The most interesting is Kadri's faint 00:39:02 signal at 268.24°, which points at 33.8°S. It arrives 57-65 s too early.
4. **Several earlier conclusions are worded more strongly than their tests allow.** These are WSPR "falsified", drift "100/100", and implosion "strictly ruled out".

## Errors found in prior work

| # | Where | Problem | Number | Effect |
|---|---|---|---|---|
| E1 | Study 22 matrix, H-E (32°S) and H-D (29-30°S) | Double standard. Fork A is scored *with* a hold; 32°S and 29-30°S are scored on a straight path *without* one. Their BTO, BFO and fuel FAILs are three views of one assumption. | Hold after an 18:40 turn: 24 min at 34-35°S, 37 min at 32-33°S, 52 min at 29-30°S | "Falsified" should read "needs a longer hold" |
| E2 | Study 22, H-E, seismic/SOFAR column | FAIL is given because the dual-station *shadow* was withdrawn. Losing a shadow doesn't exclude a site: Study 21 says silence is expected without one. | n/a | Should be non-discriminating |
| E3 | Studies 08, 14, 22: fuel | The codex audit already corrected the 18:25 stock (38,000 to 33,854 kg). Nobody carried it to the northern rows. The "+4,821 kg excess" at 32°S (FL350, no hold) becomes +675 kg. At 37.36°S, FL350, +1,738 kg becomes -2,408 kg. | shift of -4,146 kg | Fuel no longer argues against 32°S |
| E4 | Study 14, Regime 2 | A flat 0-35 min hold rule removes the north by construction. "<0.06% north of 32.25°S" is that rule, not data. | The rule drops 58% of the satellite posterior north of 34°S (75% with a free BFO bias) | Report results against the hold prior |
| E5 | Study 21: HA01 noise | Assumes 76.8 dB at 10 Hz. The published 2004-12 mean at HA01W is **89.0 dB re 1 µPa²/Hz at 10-13 Hz** (Matsumoto et al. 2014, p. 7; checked in the PDF). | 12.2 dB too quiet. Coupling needed for detection rises from 0.12-0.20% to 1.9-3.2% | Strengthens "silence is expected"; also weakens Study 24's SWAMS-vs-HA01 comparison, which uses the same noise |
| E6 | Study 21: "silence strictly rules out" a deep implosion, "dual-station" | HA08S had airgun noise of 2-4 Pa. The modelled implosion gives about 0.35-0.63 Pa there, 10-16 dB lower, so HA08S silence says nothing. The scenario is also not physical: 1,000 m is 10 MPa, against a cabin design differential of about 0.06 MPa. | HA01 alone: SNR 17-19 dB with the published noise, if 1% coupling is right | Drop "strictly", "dual-station" and "confirms" |
| E7 | Study 13: WSPR placebo nights | With 7 placebo nights the smallest possible p is 1/8. "Not p < 0.05" could not have come out otherwise. | All 154 reported placebo-night p-values are ≥ 0.125 | That statistic carries no information at 0.05 |
| E8 | Study 13: power of the other tests | 4-10 usable spots per track. For 80% power, the true rate of ≥3 dB anomalies must reach 59-87%, against a 10-27% background. The Godfrey dual test is better, at 39%. | Power 1-26% if the true rate is 30% | "No evidence", not "falsified". The physics bound (repo 34) is the stronger argument |
| E9 | Study 19: "Fork A wins 100/100" | The wins come from the Western Australia (WA) zero-find term. Its median weight is 11.5x; the refereed value for the same comparison is 1.45x. | WIO timing alone: 46/100. With the refereed WA term and no shell term: **51/100, none above 10:1** | The result is a coin flip. It also follows one parameter: 50/50 at ≤0.3% panel windage, 1/50 at ≥0.6% |
| E10 | `STATION_FACTS.md` (hydro lane) | Lists Kadri 2024's 306° signal at 00:52 as the only candidate. The paper's Table 1 gives 00:54:30, and it also reports a 268.24° signal at 00:39:02, which the lane missed. | n/a | See "HA01 candidates" below |

E9 caveat: without the extra Stokes term, Fork A still wins 100/100 after the same replacement. The answer depends on whether 1.2% Stokes drift is added to CSIRO's windage. That is a modelling choice the study does not settle.

I agree with these existing corrections and did not redo them: the solver-step problem in the 32.2°S shadow, the flat barnacle factor, the coarse T-phase grid, and the failed air-route control in the contrail search. The contrail result remains "no excess, no evidence either way".

## New cross-constraints

### 1. Latitude is a hold-time measurement
This combines the refereed BTO/BFO samples (repo 7 v1.1, five autopilot modes) with fuel endurance from 33,524 kg at 18:28. Hold is the time left over after an 18:40 turn, in minutes (5%, median, 95%).

| End latitude | Hold | Fuel likelihood relative to 37-38°S |
|---|---|---|
| 39-40°S | -23, -14, -7 (needs an earlier turn) | 0.76 |
| 37-38°S | -5, 2, 8 | 1.00 |
| 35-36°S | 12, 17, 22 | 1.08 |
| 34-35°S | 19, 24, 29 | 1.07 |
| 33-34°S | 26, 31, 36 | 1.06 |
| 32-33°S | 33, 37, 42 | 1.05 |
| 31-32°S | 38, 43, 48 | 1.04 |
| 29-30°S | 49, 52, 54 | 1.02 |

- **Why fuel is flat:** the airspeed that fits the satellite data barely changes with latitude (489 kt at 38-39°S, 478 kt at 31-32°S). A hold burns fuel by the minute, the same as cruise does.
- **Robustness:** I varied burn from -3% to +6%, the tolerance, and the flight-level prior. With Boeing's stock, 31-34°S stays between 0.76 and 7.5 times as likely as 37-38°S on fuel. Higher burn favours the north.

### 2. What is left after the 2014-18 search
Share of the *unfound* probability, primary satellite model. "WA" adds the refereed Western Australia non-find.

| Hold prior beyond an 18:40 turn | 25-31°S | 31-34°S | 34-36°S | 36-39°S | 39-42°S |
|---|---|---|---|---|---|
| Any length equally likely | 2% | 16% | 30% | 46% | 7% |
| Same + WA | 3% | 24% | 35% | 35% | 4% |
| Exponential, mean 30 min + WA | 1% | 13% | 30% | 51% | 6% |
| Exponential, mean 15 min + WA | 0% | 6% | 22% | 64% | 8% |
| Exponential, mean 7 min + WA | 0% | 1% | 8% | 79% | 13% |

- With a free 25 Hz BFO bias, the 31-34°S share rises to 32% (any hold, WA).
- About 22% of the probability remains unfound in every row. This uses the hub's sonar detection rates, which are themselves modelled.

### 3. HA01 candidates tested in bearing *and* time
The aircraft was still transmitting at 00:19:37, so no impact sound can start earlier. Speed 1.486 km/s (Curtin's modelled value).

| Candidate | Arc point on that bearing | Earliest arrival | Observed | Verdict |
|---|---|---|---|---|
| Kadri 2024, 268.24°, "faint" | 33.78°S 94.4°E | 00:39:59 | 00:39:02 | **57 s too early** (65 s for the arc at sea level). Needs 1.56 km/s, or a bearing 4.4° off. Descent or glide time makes it worse. |
| Kadri 2024, 306.18° | 25.8°S 101.4°E | 00:37:22 | 00:54:30 | 17 min late (the paper says this too) |
| LANL 2014, 246.9° (~00:52) | 40.96°S 81.8°E | 00:52:09 | ~00:52 | **Fits the arc in both.** But the aircraft can't get there: the 40.3-41.35°S share falls from 1.9% to 0.05% once it must still be heading north-west at 18:28. |

The LANL match is the one coincidence worth recording. LANL's time is only given to about a minute, and an ice arrival interfered with it.

### 4. HA01 silence carries almost no latitude information
I used the refereed propagation map with coupling anywhere from 10⁻⁶ to 10⁻². The largest likelihood ratio between any two latitudes is 1.5-2.5. Multiplying the ridge loss by 5 to cover its known bias leaves it there. Whether a shadow exists near 32°S therefore hardly matters.

### 5. Amsterdam Island seismometer (G.AIS)
This is the nearest land receiver to the southern arc (1,028 km at 37.5°S, against 2,015 km for Kerguelen). Study 03 omitted it, and the refereed lane used it only inside a network average. Tested alone, by latitude: **no signal** (global p = 0.38; lowest single-latitude p = 0.12). I did not calibrate its sensitivity, so this is not a limit on impact energy.

## Leads

- **Pair the OHASISBIO SWAMS hydrophones with HA01, not only with SSEIR.** The HA01 minus SWAMS arrival difference changes by 181 s per degree near 35°S and does not need the impact time. Fork A and 37.36°S differ by about 390 s, against about 70 s for the hub's SSEIR minus SWAMS pair. A 10 s timing error would be about 6 km along the arc. Limit: on this budget a surface impact is probably below the noise, so silence would prove little.
- **Work on the hold, not the drift.** Anything that bounds the track between 18:28 and 19:41 (the 18:40 call, radar, the 18:25-18:28 log-on) constrains latitude more than another drift run would.
- **Re-rank 31-34°S as open but conditional.** It is not a recommended search box.

## Ruled out, and how firmly

- **40.3-41.35°S:** needs an aircraft already turned south before 18:28, or faster than about 500 kt. Strong, within the constant-speed autopilot modes.
- **The three HA01 signals above as a 00:19:37 impact on the 7th arc:** firm for 306.18°. For 268.24° it is firm unless the bearing or sound speed is off by the amounts shown.
- **Nothing between 26°S and 40°S** is ruled out by acoustics, seismic data, fuel or debris.

## Limitations

- The satellite posterior assumes one constant airspeed and one autopilot mode from 19:41 to 00:19. A mid-flight change would loosen the latitude-hold relation.
- Hold times assume the aircraft flew on 296° from the 18:22 fix until the turn and ignore wind on that leg (a few minutes' effect).
- The fuel formulas are Study 08's. Codex's Boeing-table fits burn more, which would favour the north slightly.
- The hold priors are mine, chosen to show the sensitivity. They are not measured.
- Fisher power figures use placebo counts rebuilt from published percentages.
- The LANL bearing and Curtin sound speed come from the hydro lane's notes, not the original PDFs. I checked Kadri 2024 (through a page-reading agent) and Matsumoto 2014 (directly).
- I did not rerun the acoustic propagation code, any drift simulation or the contrail detector.
- Blindness: I read the hub, the `mh370_*` folders and this folder. I also read the swarm launch script, which shows the other tracks' prompts but no results. I did not open the other swarm's output.
