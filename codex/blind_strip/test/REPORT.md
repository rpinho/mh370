# Does a public sonar mosaic reveal poor detection?

**The test failed.** The known strip usually looked unusual, yet the fixed texture rule caught just **6 of 32** usable locations at its two held-out ends. Every one of those 32 cross-sections contained at least one alert away from the strip. I stopped before applying the rule to proposed MH370 sites.

[Geoscience Australia’s 2022 review, pp. 8–9](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=8) describes a roughly 21.7 km² elongated zone with a lower probability of detection. GA judged an aircraft debris field highly unlikely within the Phase 2 data it reviewed. This experiment tests what survives in the public 5 m display. It provides no evidence of wreckage and assigns no new search location.

![Scores by held-out station and cross-track intensity profiles](analysis/diagnostic.png)

## Test fixed before scoring either end

The geometry comes from 14 purple mark centroids on [Figure 3 in the April 2022 copy](https://www.dropbox.com/s/iy5yx89wi349lgk/mh370-data-review-2022.pdf?dl=0). The official V2 report supplies the interpretation. I could not verify its image against the April version. The [map points](analysis/data/labels.csv) span 100.6 km on a fitted WGS84 UTM 45S axis. The marks lie within 21 m of that line, but each source pixel covers about 91 m and the symbols are wider. Only part of the strip appears on the map. The axis is a location proxy. True boundaries and width are unknown.

The [plan](analysis/LOCK.md) uses one station per kilometre. Training used the middle 32–72 km. Test stations were at 8–24 km and 80–96 km from the northeastern endpoint. No training raster blocks appeared in testing (134 versus 120 distinct blocks). Both ends are parts of the same line, so this is a spatial holdout within one feature. Earlier work had examined binary coverage around the marks. The test hid end textures during fitting and used the axis from all 14 marks.

Each station compares one 400 × 160 m window with flanks 400 m either side. All three must have ≥99% positive display and usable coarse depth and slope. This excluded 2 of 41 training stations and 2 of 34 test stations. The northeast test exclusions at km 11 and 12 were due to flanks. Every eligible station also tests up to 76 parallel offsets, 1–8 km on both sides at 200 m intervals plus multiples of 1.7 km.

The six contrasts measure local tonal range, along-track and cross-track differences at 5 and 20 m, and residual variation after 15 m Gaussian smoothing. Each log-transformed central value is compared with its flanks. A regularized linear rule uses equal weight per training station. The 95th percentile among 2,421 training controls fixed the cutoff at 0.456689 before test extraction. Only 8/39 training centers cleared it. I retained the cutoff. [Frozen model](analysis/original.json) · [Script hashes](analysis/lock.txt) · [Training results](analysis/dev_summary.csv)

## What held up

| Holdout | Mapped axis above cutoff | Median rank against local controls | Off-axis alerts | Stations with off-axis alert |
|---|---:|---:|---:|---:|
| Northeast | 5/15 (33%) | 91.8th percentile | 63/833 (7.6%) | 15/15 |
| Southwest | 1/17 (6%) | 88.2nd percentile | 67/1,199 (5.6%) | 17/17 |
| Required per end | ≥80% | ≥90th percentile | ≤10% | Descriptive |

The target beat 84.3% of 2,032 individual controls. The southwest hit rate was nearly identical to the nearby alert rate. Shifting the axis by −100, −50, +50 and +100 m gave northeast rates of 38%, 36%, 33% and 15%, and southwest rates of 24%, 12%, 6% and 6%. Shifts use the eligible subset of baseline stations with adequate data at each displacement. No correction rescued performance. [Station data](analysis/stations.csv) · [Offset tests](analysis/offsets.csv) · [Decision checks](analysis/gates.csv)

- **Terrain and tiles.** Requiring matched center depth within 200 m, slope within 3° and identical tile-crossing status retained 799 comparisons at 31 stations. The target beat 84.1%. Restricting further to the same 512 × 512 storage tile left 11 northeast and 5 southwest stations. The target beat 54 of 60 patches, with too few southwest stations for the required ten. Storage tiles need not correspond to survey seams. In a supplementary test excluding center windows crossing tile boundaries on either side, all 23 supported stations still had off-axis alerts.
- **Nadir and seams.** Multiples of 1.7 km produced 15/235 alerts. Fourteen separate training-selected offsets with the strongest repeated brightness contrasts per kilometre band produced 11/384. The [operational report, p. 59](https://www.atsb.gov.au/sites/default/files/investigation-reports/operational-search-for-mh370_final_3oct2017.pdf#page=68) motivates a spacing sensitivity check. Go Phoenix’s actual tow path, near-nadir fill, overlap, imaging settings and mosaic seams remain unresolved. The offsets are proxies. The model could be responding to these effects.
- **Multiplicity.** The off-axis rate ranged from 1.8% to 9.8% across four-kilometre groups, including partial end groups. The windows share flanks and can follow long survey features. An exploratory thinning to every second control gave alerts in 27 or 28 of 32 transects depending on starting phase. Comparing every eligible control gave 32/32. No independent-window p-values are warranted.

[Matching](analysis/matched.csv) · [Brightness offsets](analysis/repeated.csv) · [Block results](analysis/segments.csv) · [Thinning](analysis/thinning.csv)

**The controls lack quality labels.** Their 130/2,032 alerts measure review workload. If every control had adequate detection, the observed false-positive fraction would be 6.4%. If up to 100 controls actually had poor detection, the corresponding fraction among adequate controls could range from 30/1,932 to 130/1,932 (1.6–6.7%), depending on where those 100 fall. This is a sensitivity example with an arbitrary contamination limit. The data alone provide no useful bound on a true false-positive probability elsewhere.

## A stronger parallel signal

After the primary test, I inspected the 76 offsets for shared alternatives. Among offsets with at least ten paired stations, only **6.6 km northwest** beat the mapped line in a majority at both ends (9/14 northeast and 14/17 southwest). It triggered 21/31 times versus 6/31 on the mapped line at those stations. No offset passed the original 80% hit and 90th-percentile conditions at both ends. These comparisons are descriptive because the choice followed inspection.

The April figure shows a cluster of at least five purple pixels within 500 m of 29/32 mapped-axis centers and 0/31 of these parallel centers. Color extraction can miss labels. Review quality on the parallel line remains unknown. Its brightness profile has a sharp dip near one edge, unlike the broader step on the mapped strip. Median positive coverage across the full 960 m was 99.96% at both ends of the parallel line. A separate offset 7.8 km southeast fired at all 10 eligible southwest stations but had only 91% median coverage across the full span. The original three windows can straddle a blank in between. Requiring ≥99% coverage across the whole span on both sides still left off-axis alerts in all 30 supported transects. [Matched lines](analysis/lines.csv) · [Profiles](analysis/profiles.csv) · [Sensitivity](analysis/secondary.csv)

**What would change the assessment?** Obtain the exact quality polygons, independently labelled good and degraded lines, line-level sonar and tow navigation, and the map’s contributing swath IDs. Test whether similar texture persists under independent passes at a different heading. A response fixed to a particular swath edge would argue for acquisition or processing effects. The present experiment cannot label missing bottom coverage or detection reliability at any candidate.

## Offline reproduction

From the unpacked folder, run `python3 -B analysis/replay.py`. Use `--figures` to redraw. Tested with NumPy 2.5.5, SciPy 1.18.1, pyproj 3.8.0 and optional Matplotlib 3.11.2. The replay checks input digests and the frozen scripts, reproduces the training fit, verifies spatial separation, evaluates both ends and checks 17 rounded result tables. Different numeric libraries may change final rounding. The supplied station samples are the starting point. To recheck the April figure color mask, run `python3 -B analysis/symbol.py /absolute/path/to/mirror.pdf` with PyMuPDF and the linked April document.

[Preparation code](analysis/extract.py) records how samples were constructed from the original local archive cache. Full cache files are excluded. I checked 2,215 native Go Phoenix blocks against the earlier [tile ledger](analysis/data/tiles.csv) and [archive ranges](analysis/data/ranges.csv), using product index 3. The sample strips use nearest native cells at 5 m UTM spacing. All requested cells were recovered. Zero display is treated conservatively as unavailable. Phase 1 depth and slope use 300 m disks, 3 × 3 Horn gradients and median aggregation on a nominal 150 m Web Mercator grid (about 126 m locally). These data cannot control fine relief.

Source imagery and derivatives credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / AusSeabed, 2017–2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Phase 2 public display](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) · [Phase 1 bathymetry](https://pid.geoscience.gov.au/dataset/ga/122551). Samples, crops, approximate map locations, color mask, analysis and plot added.
