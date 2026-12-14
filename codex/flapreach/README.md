# Can the Réunion flaperon distinguish the southern endpoints?

**The answer changes with ten degrees of drift direction.** The southernmost of 313 simulated water contacts beat site A 78 to 11 in one test. Under a second direction from the same experimental study, site A led 57 to 2. These counts give no secure basis for ranking the sites.

We used an approximation motivated by [CSIRO Part II, Fig. 2.3.1 and section 3](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf#page=17). It applies to the flaperon, whose motion differs from that of the two other confirmed fragments. The reference calculation uses wind multiplied by 1.2%, plus an additional 10 cm/s, rotating the total 20° to the left of the direction the wind blows toward. The real waves need not follow the wind. We separately rotate just the increment, change speed, allow the extra term to vanish below 2 m/s, vary numerical resolution and diffusivity, and rerun with another seed. At exactly calm wind the wind-driven terms vanish. This is a new sensitivity exercise using the [earlier BRAN and NCEP fields](../indian_holdout/SOURCES.md). It is not a reproduction of CSIRO's circulation model.

| Assumption | A | SE | 12062 | 35.6°S reference | Southern extreme | Northern extreme of southern sample |
|---|---:|---:|---:|---:|---:|---:|
| 20° left | 11 | 41 | 10 | 18 | 78 | 39 |
| Independent random draws | 9 | 38 | 10 | 20 | 60 | 44 |
| 10° left | 57 | 75 | 61 | 53 | 2 | 13 |
| Rotate only increment | 35 | 48 | 53 | 35 | 2 | 9 |

Each cell counts simulated approaches within 100 km of 55.5°E 21.1°S through day 508 from 4,096 hypothetical releases on a 10 km disk per source. The two extremes are 88.70915°E 38.57813°S and 87.86736°E 37.64833°S. Nearby origins overlap. All trajectories share environmental fields, with common random numbers across sites. An approach does not establish beaching. The date of discovery limits the possible arrival time. The primary southernmost sample has 81 domain exits and 1,299 dry terminations. At 10° these grow to 1,784 and 1,691. Their fate under different coast or boundary handling is unknown. The comparison fails the robustness rule in PLAN.md even before accounting for these losses. Only the primary 100 km metric was compared here. See hits.csv for all radii, earlier cutoff and final 90 days.

Run `sh replay.sh` in the extracted directory alongside indian_holdout and terminalfootprint. For a standalone clone pass the path to outputs/mh370. The table has 319,488 simulated paths. The C solver is adapted from indian_holdout. Independent SciPy, complex-vector and heading, calm, recovery, diffusion and timing controls precede the run. Inputs and code hashes are pinned. SOURCES.md here is the original source record from indian_holdout. Its earlier selection of destinations and calibration refer to that study. Keep private.
