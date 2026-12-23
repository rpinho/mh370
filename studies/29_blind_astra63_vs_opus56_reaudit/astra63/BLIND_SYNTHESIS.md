# MH370 · astra63 final blind synthesis

23 December 2026 · Retrospective audit of the supplied December studies · [Machine-readable findings](hotspots.json)

**One frequency entry pulled a cruise reconstruction north.** Restoring the recorded value moved the model’s mean airborne latitude **2.81° south**. Withholding that frequency altogether yielded nearly the same mean as correcting it. **No new seabed search box clears the evidence threshold.** Two places merit a check of the survey records.

## The one story worth publishing

### What happened when we left out one satellite reading?

At 00:10:59.928 UTC on 8 March 2014, the [signalling record, row 596](../../corpus_mh370_hub/codex/markclockdata/messages.csv#L596) gives a burst frequency offset (BFO) of **252 Hz** and a burst timing offset of **18,040 µs**. [Ashton et al., Tables 1 and 6](../../../mh370_descent_referee/r3/_referee_audit/ashton2015.txt#L520) agree. Our [markproposal input](../../corpus_mh370_hub/codex/markproposal/src/physics.py#L78) paired the correct timing with **240 Hz**. The [cruise likelihood](../../corpus_mh370_hub/codex/markproposal/src/engines.py#L293) scored it with a 4.3 Hz standard deviation. The error belongs to our model input. The underlying satellite record is unchanged.

I rescored all **196,353** retained trajectories directly in the archived engine with the 252 Hz override. The normalized weights matched the single-residual calculation below to within 3 × 10⁻¹⁹ per trajectory. All three comparisons use the same constant true track and Mach model, winds, proposal densities, fuel screen and reach limit. The fuel screen [allows more burn than the nominal starting stock](../../corpus_mh370_hub/codex/markproposal/README.md). Capping burn at that stock gives [36.31°S](../track1_bto_bfo_radar_kinematics/results/robustness.csv) after correction.

| Treatment of the 00:11 frequency | Mean latitude at 00:19:29.416 UTC | Weight south of 37°S |
|---|---:|---:|
| Supplied, 240 Hz | 33.483°S | 2.57% |
| Omitted, timing retained | 36.272°S | 41.24% |
| Recorded, 252 Hz | 36.290°S | 37.88% |

**How unusual was the effect?** I removed each of the six cruise frequencies separately. With 240 Hz in the file, omitting that entry changed the mean by 2.789°. The largest change from omitting any other frequency was 0.363°. After correction, the corresponding changes were **0.018°** and **0.540°**. Without the disputed frequency, the remaining model gave a weighted mean prediction of **252.63 Hz** for that burst. This is an internal consistency check. The source record establishes the value.

The [three corrected runs](../track1_bto_bfo_radar_kinematics/results/paired.csv) span 36.278–36.297°S in mean latitude. The [alternative radio and altitude refit](../track1_bto_bfo_radar_kinematics/results/height.csv) gives 36.05°S with a central 95% model interval of **32.38–38.93°S**. A shared 3 Hz bias standard deviation moves that mean to 35.17°S. The narrow spread between runs measures numerical repeatability. The choice of flight and radio model matters much more.

**Correction scope.** Regenerate both residuals and weights before reusing [markflowpath draws](../../corpus_mh370_hub/codex/markflowpath/flight.py#L5). Its bias calculation reads both. Check the copies in `markprearc` and `markglidedef` for active use. [A10](../../../mh370_angle1_referee/r2c/code/model.py#L224) and [Track 3’s flight engine](../../corpus_mh370_hub/codex/audit08stock/trajectory_bto.py#L120) already use 252 Hz. Those flight examples share observations and supply no independent confirmation of a southern impact.

For families and readers, the useful result is a public correction that anyone can check. It changes one estimate of where the aircraft was at the last log-on request. It provides no new observation of the aircraft, no evidence of intent and no location for the wreckage.

<details>
<summary>Reproduce the six omissions from the synthesis directory with Python and NumPy</summary>

[Track 1’s replay](../track1_bto_bfo_radar_kinematics/scripts/replay.py) rebuilt missing weather inputs from archived R2 extracts. Its baseline reproduces the [original summary](../../corpus_mh370_hub/codex/markproposal/summary.json) within 0.000001° in mean latitude. This is numerical replication. The original draws were absent.

```python
from pathlib import Path
import numpy as np
z = np.load(next(Path("..").glob("track1*/results/replay_draws.npz")))
south = -z["arc7_lat"]
ok = z["fuel_ok"] & z["mekar_ok"]
for hz in (240, 252):
    for omit in (None, 6, 7, 8, 9, 10, 11):
        e = z["std_resid"].copy()  # predicted minus observed, in SD units
        e[:, 10] -= (hz - 240) / 4.3
        predicted = hz + 4.3 * e[:, 10]
        if omit is not None:
            e[:, omit] = 0
        logw = np.where(ok, -z["log_q"] - (e**2).sum(1)/2, -np.inf)
        w = np.exp(logw - logw.max())
        w /= w.sum()
        print(hz, omit, w @ south, w[south > 37].sum(), w @ predicted)
```

</details>

## Other corrections that survived review

**Lead 50 overstated the chance of three empty searches.** The [proxy grid](../../../mh370_search_theory_1213/lead50_bayes_factors/src/grid_mh370.py#L132) assigns disjoint portions of each cell to campaigns. The [likelihood](../../../mh370_search_theory_1213/lead50_bayes_factors/src/model.py#L34) multiplied campaign-average misses. Two disjoint halves each searched with 90% detection leave a 10% miss chance. Multiplying 0.55 by 0.55 gives 30.25%. Use `1 − Σ fᵢ pᵢ` for these disjoint fractions. For overlapping surveys, combine misses at the same location first.

I checked all 63,351 baseline cells, including the shared band boundary. The 522 mixed cells carry 9.95% of prior weight. [Recalculation](../track2_sonar_gaps_bathymetry_search/results/statistics.json) changes the modeled empty-search probability from **14.005% to 12.748%** and the normalized location distribution by **0.0827 total variation**. The seven explanations retain their order. The proxy cannot resolve glide distance versus detection performance.

| Earlier result | Correction and consequence |
|---|---|
| [Study 05 frequency approximation](../track1_bto_bfo_radar_kinematics/results/study05.csv) | The claimed 0.15 Hz tolerance fails at 741 of 1,080 designed inputs. Maximum packet error is 1.74 Hz. Error in the packet difference peaks at 0.36 Hz, far short of explaining the observed 184 Hz change. |
| [Lead 47 repeat coverage](../track2_sonar_gaps_bathymetry_search/scripts/statistics_audit.py) | Under prior PA and independent misses, hold the subpoint likelihood fixed. Majority-labelled cells contain 4.56% of residual weight. Only 3.57% lies in the modeled overlap itself. The original 12.08% also used a different coverage rule. |
| [Studies 11](../../corpus_mh370_hub/studies/11_top10_holiday_pinpoint/src/pinpoint_top10_holidays.py#L334) and [17](../../corpus_mh370_hub/studies/17_armada_2025_2026_post_posterior/src/armada_post2026_posterior.py#L747) | “No Armada” included proxy overlap below 5%, including H01 at 1.2% and H08 at 3.2%. Study 17 compared a restricted 7,414 km² window to the reported area, then used full phases totaling 11,947.5 km² for its official scenario. That comparison cannot validate the larger footprint. |
| [Study 20 sonar shadows](../track2_sonar_gaps_bathymetry_search/results/study20.csv) | Infill used one line placement against an average baseline. H01 averaged 1.163 km² blind, with only 0.260 km² common to both tested placements. The average cannot locate a persistent gap. |
| [Lead 38 drift timetable](../../../mh370_debris_forensics_1213/lead38_fads/src/timetable.py#L53) | Left insertion minus one selected day 725 for an inclusive 730-day cutoff. Including day 730 raises modeled Mozambique/Tanzania entry by at most [0.43 percentage points](../track3_hydro_seismic_debris_wspr/results/drift.log) across 21 starts and three drift classes. |
| [Broken Ridge acoustic path](../track3_hydro_seismic_debris_wspr/results/sill_positions.csv) | The 704 m tile minimum lies 14.02 km off the 32.2°S, 95.94°E path to H08S2. The shallowest sampled depth along that path inside the tile is 978 m. The tile minimum cannot establish acoustic blockage. |
| [Study 13 radio null](../track3_hydro_seismic_debris_wspr/results/radio_late.csv) | None of the 16 retained transmissions from 23:14 to 00:19 came within 500 km of any tested track under the study’s short-path geometry. Seven placebo nights give a minimum night-rank p of 0.125. This test cannot exclude a terminal route. |

## New leads and their limits

### Where survey records would help most
The two irregular patches below survived a 40 m grid screen within 20 nautical miles of the 20,000 ft reference arc. The screen excludes visible Geoscience Australia imagery, the 2018 progress trace expanded by 3 km, an 8 km later ship proxy and the archived December footprint. The later ship data are incomplete, with the AIS snapshot ending 12 December 2026. These buffers test sensitivity to map boundaries and vessel proximity. The last column changes only the trace buffer.

| Records priority | WGS84 interior reference | Area at 3 km | Area left at 5 km |
|---|---|---:|---:|
| 1 · Southwest L1 near A and 12062 | 34.79535°S, 92.71748°E | 61.17 km² | 61.17 km² |
| 2 · Strip beside H04 | 34.93841°S, 92.43062°E | 76.60 km² | 4.26 km² |

L1 was [already known](../../corpus_mh370_hub/docs/sonar-coverage/README.md). The new result is its persistence under the [boundary test](../track2_sonar_gaps_bathymetry_search/results/edge_test.csv). The western strip lies inside Study 28’s broad Equator rectangle, but [76.42 km²](../track2_sonar_gaps_bathymetry_search/results/pockets.csv) falls outside the other 44 features. Study 11 [restricted blank candidates to indicative site boxes](../../corpus_mh370_hub/studies/11_top10_holiday_pinpoint/src/pinpoint_top10_holidays.py#L410), excluding 76.44 km² of this strip. Its sensitivity makes it a lower priority.

I checked both [polygons](../track2_sonar_gaps_bathymetry_search/results/pockets.geojson) against the native autonomous underwater vehicle (AUV) image counts. [Zero of 5,428,992 pixels](../track2_sonar_gaps_bathymetry_search/results/validate.csv) were visible, yet both patches fall under Fugro Equator markings on the [registered ATSB Figure 65](../track2_sonar_gaps_bathymetry_search/results/coverage.png). [FE0194](../../corpus_mh370_hub/docs/sonar-coverage/README.md) documents a return elsewhere in blank imagery. Obtain Equator line navigation, valid sonar ranges, quality decisions and subsequent infill, then check Ocean Infinity vehicle logs. **Accepted coverage remains unknown.** Neither point is a vessel target.

### What could change the latitude comparison?

**A debris ranking depends on reporting.** With three confirmed pieces, discovery delays and no early shell-temperature assumption, the 34.5–35.5°S band beat 37–38°S in 18 of 100 NCEP settings and 38 of 100 Metop-A settings. Adding a shared nominal Western Australian reporting factor raised those counts to 88 and 99. [The majority flips](../track3_hydro_seismic_debris_wspr/results/effort.csv) between 0.20 and 0.25 times nominal reporting odds for NCEP and between 0.05 and 0.075 for Metop-A. These settings share simulations. Calibrate reporting independently before using non-recovery to rank bands.

**One test could distinguish broad bands.** For a common pulse, subtract Cape Leeuwin H01W2 arrival time from SWAMS 2 arrival time to cancel emission time. [Direct-path calculations](../track3_hydro_seismic_debris_wspr/results/delays.csv) give −789 to −378 s for 37–38°S and −293 to +115 s for 34.5–35.6°S. The 85 s separation assumes offsets within ±40 nautical miles and independent path speeds of 1.45–1.52 km/s. It falls to 4 s at ±80 and becomes overlap at ±124. Intermediate latitudes fill the gap.

Applying the [same travel-time calculation](../track3_hydro_seismic_debris_wspr/scripts/timing.py) to the 40 m samples in the two polygons gives **overlapping** ranges of −165 to −27 s at L1 and −197 to −30 s beside H04. Even a matched pulse could be ambiguous there. No clock-corrected waveform pair was available. Require a common waveform, consistent bearings and control-day coincidence tests before assigning any location weight.

**Search decision.** The corrected weights describe an airborne position. Debris models start at assumed release points, and survey masks describe possible observations of the seabed. For example, [Study 06’s release point and the acoustic arc](../track3_hydro_seismic_debris_wspr/results/geometry.csv) differ by 66 km at the same 35°S latitude. Combining these as independent votes would invent geographic precision. The search-box list is empty pending evidence of inadequate coverage and a defensible link from flight to impact.
