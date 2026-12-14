# Western Australia debris test, private 2026-12-13

**Status.** Registered contrast failed. We cannot use these results to rank the four gaps by probability, infer accepted sonar coverage or identify the aircraft. C7 is interesting for sensitivity checks. C4 is a geographically distant control.

**Falsifiers.** The contrasts must survive alternative wave and wind assumptions and real shoreline calibration. A documented drift law for each part and withheld contemporaneous buoy trajectories near these entry routes could change this. No contact or publication.

See PLAN.md, SECOND.md and LAG.md for the sequential disclosures and thresholds. Run sh replay.sh locally with Python, numpy, scipy and a C compiler. All data needed for numerical replay are included. No new communications. No AMSA derivatives.

## What could the lack of Australian reports tell us?

The [CSIRO Part I §3.2](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf#page=23) comparison groups starts in latitude bands and uses destination regions. Its Australian finding motivates this falsification. The following are specific sites and first visits in a coarser model. A disagreement here cannot overturn the original study. A buoy near Australia can continue west or stop reporting.

| Release | Entered broad WA box by day 365 | Dry cell in WA by day 365 | Same with second seed | Dry cell with 1.2% wind instead of waves | Réunion 100 km by day 508, at 20° / 10° |
|---|---:|---:|---:|---:|---:|
| C5 | 1,239 | 33 | 45 | 480 | 235 / 344 |
| C6 | 1,291 | 44 | 50 | 464 | 270 / 362 |
| C7 | 172 | 6 | 11 | 62 | 222 / 333 |
| C8 | 1,220 | 56 | 51 | 653 | 255 / 320 |
| A, 34.81°S | 1,117 | 28 | 26 | 59 | 220 / 268 |
| Ref, 35.6°S | 1,024 | 7 | 16 | 32 | 238 / 249 |
| SE, 35.87°S | 1,335 | 46 | 54 | 155 | 266 / 221 |
| C4, 37.94°S | 3,091 | 691 | 698 | 1,031 | 273 / 62 |

Each cell uses 4,096 releases. Across 18 scenarios and eight sites we ran 589,824 paths. [Case definitions](run.py), [counts](outputs.csv) and [paired differences](pairs.csv). No primary site reached a WA dry cell by day 180. C5, C6, C7, C8 and SE had exactly the same day 298 and day 365 dry counts. At C4, 621 of the 691 stops had passed through the historical gate. Dry stops elsewhere and exits are recorded. In pairs.csv lower and upper assign unresolved exits to one side, assuming other dry stops are final. Monte Carlo standard errors are in counts and only quantify finite draws conditional on forcing. The coarse coastline, omitted re-entry, shortened dry paths, release assumptions and wave representation can all dominate that error.

C5 versus SE reverses sign on switching to the wind proxy. C7 versus SE stays lower on the first-year approach diagnostic in every wave or wind case except the current-only limit. Yet dry stops are 7 versus 5 using 0.6% wind. The nearby C5/C6 dry difference of 11 has paired Monte Carlo error 5.74 and reverses to +16 (C5 minus C6) under the 1.2% variant (see outputs). The difference alone cannot resolve a kilometre.

For Réunion only, change the assumed 0.1 m/s extra drift direction by ten degrees and the comparison of C7 to both SE and C4 flips. The second seed at 20° gives 223 / 262 / 287 respectively. [CSIRO II](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf) motivated a sensitivity, without fixing offshore performance. Discovery gives a deadline, leaving beaching, flotation and reporting delays unknown. A previous test using 24 undrogued 2015 buoys had 466 km median error at 90 days for the current and wave model, with one path within 120 km of its recorded position ([prior validation](old_validation.txt)). No validated odds for a real flap follow.

**Sensitivity to detection.** For the primary C7 versus SE contrast of 6 versus 46, zero reports weigh 10 to 1 for C7 only after 2,357 independent fragments at an assumed 10% chance per exposed fragment, or 23,577 fragments at 1%. For groups of 100 following the same path, individual recognition independent, 10% requires 23,500 fragments. No data here calibrate that chance or the fragment count. With a common path for every piece the evidence ratio is at most (1−6/4096)/(1−46/4096), about 1.01. The threshold is conditional on these modeled fractions. With q tending to zero, zero reports lose information. [All hypothetical thresholds](reports.csv).

## A field check with new data

Of the first 235 [NOAA GDP](https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.html) IDs observed inside the 110–116°E, 22–35°S box in 1990–2024, 115 had a known loss of drogue by that time. Within 150 days, **22 of 115** had a grounded flag and last good position in the broader WA window. Another 31 had missing or ambiguous endpoints. Treating every one as a grounding gives 53 of 115. A grounded flag is for the whole instrument and its last good fix can be offshore. This cannot measure human reporting. A final date lacking sub-day precision precedes a later same-day fix on 48 IDs and on 39 farther west. No first fix postdates the stated end. Blank dates for still-live IDs count as uncertain.

* At 90 days there were 21, at 365 days 24. Eight of 42 undrogued first entries during 2018–24 had a coded grounding in the 150-day test. September and October together yielded four of 31. For all other drogue states there were 11 of 120 across seasons.
* All 22 came from 99 entrants south of 28.5°S. The 16 northern entrants include five uncertain outcomes. Six degrees west the code was recorded for ten of 168 undrogued IDs at 150 days. The boxes share 202 IDs across all states, so counts cannot be treated as independent.
* Only one already-undrogued first arrival in the coastal box was eligible for the 2014–15 hindcast, below our ten-ID threshold. The 2014 state near this coast remains poorly validated. [Individual fixes](ids.csv) · [Sensitivity](observed.csv) · [Hindcast](hindcast.csv)

A post hoc check grouped simulated first entries by latitude, allowing 150 further days. The primary C5 simulation stopped 33/819 trajectories entering the southern half. SE stopped 46/1,040. C4 stopped 621/2,993. Applying the two observed historical fractions to the simulated entry mixes gives about 182, 231 and 665 total stops among box entries, respectively. Different years and entry routes can invalidate this transfer. These values diagnose sensitivity. Under the exploratory 0.25° edge criterion, all 1,239 C5 and all 1,335 SE entries were on the west side. There were ten groundings among 54 undrogued west-side buoys, with 15 uncertain outcomes. The south edge takes precedence at corners. [Entry checks](split.csv) · [Arithmetic stress](exposure.csv) · [Boundary sensitivities](boundary.csv)

## Provenance and verification

[NOAA GDP](https://doi.org/10.25921/7ntx-z961), Lumpkin and Centurioni (2019), NOAA NCEI, 6-hour interpolated observations under CC BY 4.0. This study used data collected and made freely available by the NOAA Global Drifter Program, accessed 13 December 2026. See gate110.url and gate104.url, raw CSVs and meta.csv. First gate observations are archive firsts. Nearby deployments, data gaps or prior passes outside the time window can alter the entry sample. Earlier historical and held-out studies share data families. Date and position gaps prevent independent calibration of the 2014 rates.

[Input notes](SOURCES.md) are the earlier model's original notes. Source acquisition scripts and buoy snapshots mentioned there remain in work/indian_holdout/deliver. Here we use its BRAN2023 2.5 m velocity and NCEP winds. We use work/flapwave/src daily ERA5 Stokes velocity from [ARCO ERA5](https://github.com/google-research/arco-era5), a processed subsample of Copernicus Climate Change Service reanalysis. No endorsement by ECMWF or the European Commission implied. Site coordinates C4–8 are frozen from work/simsmall/src. C4 is only a control. C7 is a known report gap. No claims of missed wreckage.

The 4,096 synthetic entry and grounding pairs and shifted miss controls, Scipy integration check, missing end date regression and original Réunion anchors gate replay. The second entry-geography run must preserve the original particle coordinates, times, flags and distances byte-for-byte. check.py verifies dry stops, 5,697 reporting thresholds and independent SQL selection on all 177,425 records. First development runs caught incomplete NOAA transfers, missing end dates on active buoys and a SQL quoting fault. Replay checks full input hashes, all output hashes and both implementations. The archive has no remote.
