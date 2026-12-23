# Track 1 re-audit: BTO/BFO, 7th arc, radar and final descent

23 December 2026. Unrefereed AI analysis. It makes no claim about where the aircraft is, and nothing here is a search recommendation. This was a real accident with 239 people aboard; please read the numbers with that in mind.

## Main results

1. **The end latitude is less certain than the refereed "about 36.7°S" suggests.** My own code reproduces that result (36.71°S against 36.67°S). It depends on assuming constant airspeed and a perfectly steady track for 4.6 hours. Allowing small drifts (Mach SD 0.015, track SD 3°) moves the median to about 33.4–33.7°S. The data can't choose between the two (ΔlnZ about 1 or less).
2. **The usual reason for discarding the 18:25:27 log-on frequency does not hold up in this aircraft's own log.** The reading (142 Hz) is normally dropped for bit errors and weak signal. On 7 March before the diversion, 0 of 106 bursts with bit errors were more than 20 Hz from clean bursts within 10 s.
3. **That matters for the final descent.** If the 18:25:27 reading is real, the oscillator moved 131 Hz in 7 s. The "−0.68 g, strictly invariant" acceleration at 00:19 then no longer holds. The fast descent at 00:19:37 still does.
4. **One of the hub's open data requests is already answered.** It asks for signal quality on the 00:19:37 burst. The 2018 Safety Investigation Report (SIR), Table 1.9D, prints it: C/N0 43.38, bit errors 0.
5. **The Bayes factor of 10^428 for dive over glide is not meaningful.** With a small allowance for a bad reading it is about 10^2 to 10^3.4. That still favours a dive.

## What I checked and what held

| Item | Result | Script |
|---|---|---|
| BTO bias at the gate | −495,679.0 µs, SD 31.1 µs: same as Ashton et al. | 01 |
| BFO model against Ashton Table 9 | every row within 1.3 Hz | 01 |
| Refereed end-point study v1.1.0 | median 36.71°S, 95% 40.2–30.6°S; published 36.67°S, 40.2–30.8°S; same mode weights | 08, variant A |
| Final speeds, no warm-up | −4,840 and −15,330 ft/min, −0.68 g; refereed −4,190 and −14,690, −0.68 g. The gap comes from my freer final track | 09 |
| Study 08 fuel burn against Boeing's Table 4 | endurance within −4% to +6%. The burn model is sound; its starting fuel was too high, as the hub already says | 14 |
| Radar legs | 553 kt and 488 kt, matching the radar study | 12 |

**New validation of the vertical-speed method.** MH371 was the same aircraft that morning, with ACARS altitudes. I integrated BFO-implied vertical speed through its top of descent:
- Result: −3,752 ft, against −3,766 ft from ACARS.
- Other plausible turn timings give −3,171 to −3,980 ft (84% to 106%).
- My first attempt gave about −2,090 ft. It used the wrong track and a baseline from 12 minutes earlier. I then anchored on the level segment just before descent, so this is a consistency check, not a blind test.

## Errors and hidden assumptions in the earlier work

**A. Rigid flight (end-point study).** Constant airspeed and a fixed mode carry much of the southern preference.

| Model, 19:41 to 00:19 | Median | 68% | 95% |
|---|---|---|---|
| Rigid, constant Mach | 37.3°S | 39.3–32.8 | 40.6–29.6 |
| Mach drifting −0.06 to +0.02 | 35.5°S | 38.7–31.2 | 40.3–28.4 |
| Wander × 1/3 (Mach 0.005, track 1°) | 36.0°S | 38.8–31.5 | 40.2–28.0 |
| Wander × 2/3 | 33.9°S | 37.6–30.0 | 39.7–26.4 |
| Wander × 1 | 33.7°S | 37.2–29.6 | 39.7–25.5 |
| Wander × 1 + Boeing endurance | 33.2°S | 37.0–28.9 | 39.3–25.2 |

Control: on noise-free synthetic flights ending at 37.7 and 38.8°S, the wander model pulled the median north by 1.0° and 1.7°. The real-data shift is about 3.6°. So perhaps a third to a half of it could be prior pull.

**B. The 18:25:27 request (Study 05, log-on and descent studies, following Holland).**
- 106 bursts with bit errors had a clean neighbour within 10 s. None was more than 20 Hz away. They form 65 separate messages, so the 95% upper limit on the failure rate is 4.5%.
- Every deviation of 9 Hz or more, at any window up to 30 s, belongs to the 12:50 power-up, where the frequency really was drifting.
- A near twin exists: the 04:03:36 log-on request, same channel, C/N0 31.2 and one bit error. Its BFO was right to 1 Hz.
- Against this: Holland reports one −170 Hz outlier with bit errors in the 20 earlier flights, and the ground power-ups show no fast rise. **The reading is unresolved, not "corrupt by default".**

**C. Study 05's Bayes factor.** It extrapolates a Gaussian tail dozens of SDs out. With an outlier chance of 0.06% to 1% per burst, log10 BF is 3.4 to 2.2.

**D. "Strict invariance" of −0.68 g.** Study 05 only varied the shared frequency bias. The acceleration also depends on any oscillator change *between* the two bursts:

| Assumed change, request to acknowledge | 00:19:37 speed (ft/min, 95%) | Acceleration (g, 95%) |
|---|---|---|
| Normal warm log-on | −18,590 to −14,800 | −0.72 to −0.63 |
| Rise like 18:25, scaled to a short outage | −18,540 to −14,860 | −0.88 to −0.67 |
| Unknown sign, up to ±150 Hz | −24,880 to −7,990 | −1.20 to −0.15 |

A full-size 18:25 rise would need −1.13 g, more than free fall, so it is unlikely.

**E. Warm-up size.** Holland's 17–136 Hz comes from outages of 20 to 442 minutes. At 00:19 the outage was about one minute. With assumed oven-cooling times of 3–30 minutes, the offset is about 16 Hz (95% 4–54). The central speeds become about **−5,800 and −16,300 ft/min**. The same model with Holland's range gives −9,200 and −19,500 (refereed study: −8,550 and −18,880).

**F. Smaller points.**
- DSTG states that the aircraft's software places the satellite 422 km too high; I did not find this in the earlier code I read. Effect: about −1 Hz in the far south.
- The end-point study used 31 µs for the 00:19:29 timing. DSTG gives 63 µs, and also uses the 00:19:37 timing.
- Boeing's appendix lists 18,440 µs for the 7th arc against Ashton's 18,400: 7.7 km apart.
- SIR p. 390 says 1 m/s of navigation drift gives up to 16 Hz. I get 5.5 Hz.

## 7th-arc width

- Combining both 00:19 timings gives 18,386 ± 38 µs: ±14 km (95%), against ±24 km from the request alone.
- Altitude moves the arc 8.6 km between FL350 and sea level.
- With altitude unknown between 5,000 and 37,700 ft, the crossing lies −21 to +9 km from the standard FL350 arc (positive is outward).

This is the position at 00:19, not the impact point.

## Physical effects not modelled before

- **Stale navigation data in a turn.** If the satellite unit's velocity input lags, a turn creates a false frequency error: up to 42 Hz at 45° of bank with a 1 s lag. MH371's turn fits a lag of 0.5–1.5 s, but the fit is unstable, so treat it as "under about 2 s". Allowing up to 2 s and 75° of bank widens the acceleration to −1.04 to −0.32 g. The chance that the 00:19:37 descent was slower than 3,000 ft/min stays near 0.1%.
- **Attitude from the healthy link.** C/N0 at 00:19:37 was better than 77% of normal airborne bursts. Heading south, a left bank beyond about 44° would put the satellite below the cabin-floor plane. Yet −0.68 g needs about 71° of bank at 1 g, or a pitch-over. So a steep *left* spiral still heading south fits poorly. A right bank, a pitch-over, or a left spiral that had already turned 30° or more all remain possible. The antenna pattern is not public, so this is a lead, not a limit.
- **Size of the final change.** The largest 8 s BFO change in normal flight that day was 34 Hz, including a descent and turns. The final pair changed by 184 Hz.

## Favoured latitude on the 7th arc

Radio, wind and reachability only (Boeing endurance in some variants), giving rigid and wander models equal weight: **38.7–31.1°S (68%)**, 40.3–26.9°S (95%), median 35.5°S. Rigid flight peaks at 37–39°S. The wander models are nearly flat from 31 to 39°S. The equal weighting is my choice.

Fuel barely separates latitudes: every band from 29 to 40°S has solutions at about FL320–410 and 470–490 kt that match Boeing's endurance.

## Next checks worth making

1. Repeat the bit-error test on the 20 earlier 9M-MRO flights. It would settle whether 18:25:27 is usable.
2. Bench-test the oscillator (MCS-6000 unit) after a 60-second power cut.
3. Get the measured high-gain antenna pattern, to turn the attitude lead into a constraint.
4. Referee result A with a manoeuvre prior taken from real flights.

## Limits

- The burst log is a workbook passed on by a passenger's relative and published in 2017. Its 00:19 values match the SIR; 18:25:34 C/N0 differs slightly (42.65 against 42.55).
- It covers one day. The bit-error test has only 17 bursts below 34 dB-Hz with a clean neighbour.
- My wander sizes, cooling times and outlier rates are assumptions. None is calibrated on other flights.
- I used three autopilot modes, not five (no magnetic modes), and did not model 18:28 to 19:41 beyond a reachability limit.
- The Boeing table assumes a standard day and still air. I scaled it for temperature.
- Nothing after 00:19:37 is constrained. No drift, debris or search-coverage data were used.
- From 18:22 to 18:28 the timings imply about 330 kt along the airway (all tracks: 260–630 kt, 95%), against 488 kt before. A slowdown or a sidestep both fit. This was already known.

## Reproduce

From this folder: `.venv/bin/python scripts/NN_*.py` (packages in `requirements.txt`). Run `00` first. `08` takes the sample count and a variant letter, for example `scripts/08_endpoint_posterior.py 1200 L`, and takes about 90 s per variant. Then run `16`. Script `06` is the failed first closure attempt, kept for the record; `06b` replaces it.

**Blindness.** I read only the hub corpus, `mh370_*` folders and this folder, and did not open the other swarm tracks. An earlier study froze a blind on signal-power values for 19:41–22:41. I masked those fields and did not look at them.
