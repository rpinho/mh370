# MH370 blind synthesis, swarm `opus56`

23 December 2026. Unrefereed AI analysis, not pre-registered. It does not say where the aircraft is, and no box below is a search recommendation. 239 people were aboard, and their families may read this.

I checked the three track reports against their scripts, reran parts of them, and added one calculation none of them had done: Track 1 and Track 3 latitudes run through Track 2's sonar map. I did not open the other swarm's folder.

## Bottom line

1. **Our earlier maps made the 2014–17 search look worse than the operator's own records do.** Our formula for sonar loss on steep ground removes about 13 times more seabed than the ATSB's list of gaps and low-confidence areas (4 to 13 times, depending on the comparison).
2. **With that fixed, no hidden pocket stands out.** If the aircraft came down close to the arc, the chance the searches missed it falls from about 23% to about 11–12%. Track 2 said 7%, but part of that came from a second change it did not flag.
3. **What remains depends on one question: how far did it travel after 00:19?** If not far, the only large unmapped area near the arc is south of about 39.2°S. If far, it is the flanks 25–45 NM out.
4. **The end latitude is less settled than our headlines suggest**, but no track found a better one.

## (a) Errors in our December studies

"Known" means the hub or one of our repos already recorded part of it.

### Solid

| # | Study | Problem | Size | Known? |
|---|---|---|---|---|
| 1 | 04, 11, 14, 17 | The steep-ground detection formula was never calibrated. | 14,409 km² of terrain loss, against 1,133 km² from the ATSB catalogue (1,635 if low-confidence areas are rated 50%). First pass only: 12,353 against 2,890 | New |
| 2 | 05, 22 | "log10 BF = +428" for a dive over a glide comes from the far tail of a bell curve. | About 2 to 3.4 once a bad reading is allowed for. It still favours a dive | New |
| 3 | 05, hub synthesis | Asks for the signal quality of the 00:19:37 burst to be released. | Already printed in the 2018 Safety Investigation Report, Table 1.9D: C/N0 43.38, bit errors 0. I checked the page | New |
| 4 | 22 | 32°S and 29–30°S are failed on flights *without* a hold, while Fork A is scored *with* one. | Three of the four FAILs at 32°S (timing, frequency, fuel) come from that one choice. The fourth treats a withdrawn acoustic shadow as evidence against the site | New |
| 5 | 13 | With 7 placebo nights, p cannot go below 1/8, so "not p < 0.05" was guaranteed. | "Falsified" should read "no evidence". The physics argument against WSPR tracking is separate and still stands | New |
| 6 | 21 | Hydrophone noise at Cape Leeuwin set 12 dB too low. "Strictly rules out" an implosion is too strong. | 76.8 dB used, 89.0 dB published | Our hydro lane had the right figure; Study 21 did not use it |
| 7 | 14, 17 | The latitude prior is applied at the impact point, not where the aircraft crossed the arc. | About 0.43° at 30–40 NM off the arc | New |
| 8 | 11 | H03 and H04 are called "100% unsearched". | They lie within 1.7 and 2.9 km of mapped coverage, about the size of the map error | New |

### Real, but partly known

- **Fuel (08, 14, 22).** `audit08stock` and `audit14fuel` had already corrected the starting fuel. What was missed is that Study 22's northern rows still use the old figure. At 32°S the "+4,821 kg excess" becomes +675 kg.
- **Drift "100/100" (19).** `audit19seeds` already called this fragile. New: with our refereed Western Australia term and no barnacle term it falls to 51/100. It returns to 100/100 if the extra 1.2% Stokes drift is dropped.
- **Cropped coverage (14, 17).** `audit14pixels` found one bad cell. There are eleven, covering 1,497 km² of imaged seabed counted as unsearched.
- **Constant speed and track (end-point study).** The study disclosed this as its main modelling risk, so it is a limit, not a hidden error. Only the size of the effect is new.

## Corrections to our own three tracks

| Claim | Ruling |
|---|---|
| T2: fixing terrain cuts P(missed) from 23% to 7% | **Overstated.** Track 2 also raised flat-seabed detection from 0.90 to 0.95. Terrain alone gives **11–12%** |
| T2: failed search favours a wide spread by 6–7 | **Overstated.** Terrain alone gives **3.9–4.7** (hub: 2.4–2.6). At a detection rate of 0.82, from the four wrecks, it is 2.6–3.1. A 10% prior on "wide" becomes about 30–34%, not 40–43% |
| T2: L1 is two half-gaps | **Supporting evidence only.** Our S34–35 release already noted the 2018 edge and the Equator tracks. The Figure 73 reading is new but does not prove data quality |
| T1: end latitude shifts to 33.4–33.7°S | **Dropped as an estimate.** It needs 3° track drift, which is a lot for an autopilot holding a track, and a third to a half may come from the prior. At 1° drift the median is about 36.0°S, and its two runs differ by up to 1.7° in one mode. The DSTG had already modelled speed and heading changes |
| T1: the 18:25:27 frequency may be valid | **Kept as a data request.** "0 of 106" sounds stronger than it is: only **3** of those bursts were as weak and as error-prone as this one. A −170 Hz outlier is on record from an earlier flight |
| T1: a steep left spiral fits poorly | **Dropped.** The antenna pattern is not public |
| T3: latitude is really a hold-time measurement | **Useful wording, not a discovery.** Studies 08 and 22 already list hold times by latitude |
| T3: 31–34°S holds up to 32% of what is left | **Replaced.** It used the faulty detection formula. The latitude is not excluded, but there is almost no unmapped ground within 25 NM of the arc between 32.25 and 34°S |
| T3: LANL sound near 41°S fits the arc | **Dropped as a lead.** The aircraft could not reach it, and the time is only good to about a minute |
| T3: Kadri's 268.24° sound is 57 s too early | **Kept, minor.** It assumes 1.486 km/s and the published bearing |

## (b) What is new

### 1. Where unmapped ground near the arc is

Within 25 NM of the arc, after the 2014–17, 2018 and inferred 2025–26 coverage:

| Arc latitude | Unmapped |
|---|---|
| 32.25–39.2°S | about 550 km² |
| South of 39.2°S, to the edge of our terrain tiles at 40.0°S | about 11,500 km² |

That imagery stops near 39.45°S is public knowledge. What we missed is the weight it should carry. Our search maps (R1, R2) put 0.1% or less of the prior south of 39.45°S, while our own refereed end-point result puts 7.4% there. That drops to 3.1% if the aircraft was still heading north-west at 18:28, and to 1.6% with Boeing's fuel figure.

**The catch:** reaching it needs a turn south almost immediately. The median is 1 minute after 18:28, and 95% of cases turn within about 5 minutes, at about 496 kt. If an 18:40 turn is right, this area is out.

### 2. Which area matters depends on the final minutes

Share of the remaining probability, given an arc crossing between 32.25 and 40°S. Terrain is corrected and flat-seabed detection stays at 0.90. Ranges cover six latitude priors: three hub, three hold-time.

| Box | σ = 10 NM (steep descent) | σ = 25 NM | σ = 45 NM (long glide) |
|---|---|---|---|
| C. South end, on the arc | **0–24%** | 0–7% | 0–2% |
| A. North-west flank, 37–38°S | under 1% | **2–19%** | 1–11% |
| B. North-west flank, 34–34.75°S | up to 1% | 0–12% | 0–7% |
| D. South-east flank, 33.75–35°S | under 1% | 0–7% | 0–5% |
| Ground already searched | 71–97% | 29–38% | 10–14% |

- For C at σ = 10 NM: 12–24% with hold-time priors, 9% with DSTG, 1% or less with the hub's two priors.
- Track 1's priors would give C 16–38%, but they ignore the 18:28 position, so I left them out.
- The last satellite frequencies favour a steep descent, which points to C. The failed search pulls moderately towards the flanks. Neither settles it.
- **If the descent was steep, most of the remaining probability is still in ground already searched.** Re-reading existing sonar data costs far less than new survey.

### 3. Data requests, cheapest first

1. **ATSB sonar-coverage database** (gap and low-confidence polygons). It would replace our terrain formula and clarify L1 south.
2. **Fugro Equator and 2018 Ocean Infinity Site 1 line files**, for L1, H03 and H04.
3. **Signal logs from 9M-MRO's 20 earlier flights.** They would show whether weak, error-prone log-on readings like 18:25:27 can be trusted.
4. **Bench test of the same oscillator model after a one-minute power cut.** Published warm-up figures come from outages of 20 minutes or more.
5. **SWAMS hydrophone data, paired with Cape Leeuwin.** The arrival difference shifts 181 s per degree near 35°S. A surface impact may be too quiet to hear, so silence would prove little.

## (c) The story worth publishing

**"We checked our own MH370 search maps against the investigators' records, and ours were too pessimistic."**

- We had published maps suggesting that steep seabed could have hidden an aircraft from sonar. The ATSB's catalogue of its gaps implies far less loss.
- Correcting this roughly halves the chance, in our model, that the wreckage was passed over close to the arc.
- It lowers the case for our "steep pocket" targets. They are still weaker spots than average, but not blind ones.
- What remains is a clear choice between the southern end of the imaged strip and the flanks, set by how the flight ended.

It is a correction of our own work, uses public records, credits the original search teams and offers families no false hope. It needs an outside referee first, and the ATSB database would test it directly.

**Do not claim:** a location, a "most likely box", that the ATSB missed something, or that 13 times is a measured detection rate.

## Limits

- The ATSB catalogue is the operator's own rating of data quality. It does not measure how hard debris is to recognise on rough ground, so the true terrain loss may lie between the two figures.
- Terrain tiles cover 32–40°S and about ±40 NM. Ground beyond is counted as unsearched, which inflates the wide-spread results.
- 2018 coverage is traced from a progress map, and 2025–26 coverage is inferred from ship tracks.
- Hold-time priors and spread widths are illustrative. Hold-time priors do not penalise an early turn, which favours box C.
- All latitude priors assume steady flight after 19:41.
- I did not rerun the acoustic, drift, contrail or WSPR models, and did not re-derive items 5–8 beyond reading the track outputs.

## Reproduce

From this folder, with `../track2_sonar_gaps_bathymetry_search/.venv/bin/python`, run in order: `scripts/hold_priors.py`, `joint_check.py`, `joint_conditional.py`, `south_end.py`. Outputs are in `results/`. The count of 3 comparable bursts came from a one-off query on Track 1's `bursts.csv` (bit errors 5 or more, C/N0 below 32, clean neighbour within 10 s).
