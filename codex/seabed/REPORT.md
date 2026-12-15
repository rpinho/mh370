# MH370 · Which apparent sonar gaps survive a closer look?

12 December 2026 · Independent coverage analysis · No wreckage identified

The western gap near **35.70°S, 91.24°E** has the most room between mapped search areas in the base case. The southeastern strip near **35.87°S, 92.44°E** is less sensitive to widening the estimated Ocean Infinity search boundary. Both deserve a check against the actual AUV tracks. The public maps can miss work already done. Neither coordinate is evidence of the aircraft.

![Australian-led sonar imagery, reconstructed Ocean Infinity footprint and gaps](coverage.png)

## What could disprove these leads?

The strongest challenge comes from the ship tracks. The reconstructed 2018 search envelope ends 44.5 km from the southeastern marker. Yet the [CAPTION positions](https://www.mh370-caption.net/index.php/armada-tracking/) put Seabed Constructor on hourly segments passing within 0.90 km at about 24.1 km/h and 2.28 km at 5.6 km/h on 22 January 2018, starting at 21:00 and 22:00 UTC respectively. The western marker is 4.35 km from a slow segment on 28 January 2018 starting at 06:00 UTC. In each case the distance refers to the interpolated line, with uncertainty between hourly observations. A ship can be far from its AUVs. A slow segment alone cannot establish a deployment.

**Decisive next data** would be 2018 Ocean Infinity mission-by-mission AUV navigation, accepted sonar swath polygons, holidays (missing strips), overlap and reacquisition records around these dates and places. Request 2025–26 mission records separately. A complete, good-quality swath across a gap would demote that lead. An uncovered gap would warrant a flight-dynamics and drift assessment before any search recommendation.

## Three original test points

Distances in km. GA image means the nearest visible sonar pixel in the four Australian-led visualization mosaics, using an approximately 40 m overview. DT is the AusSeabed Deep Tow vector footprint. OI is reconstructed from third-party charts and ship positions. See [comparison](compare.csv), [additional checks](extra.csv), [vessel checks](track.csv).

| Point, latitude S and longitude E | GA image | DT | OI 2018 | OI 2025–26 | Caveat |
|---|---:|---:|---:|---:|---|
| 35.68, 91.25 | 7.55 | 7.58 | 4.87 | 95.92 | 2018 track nearby |
| 35.94, 92.34 | 5.55 | 5.57 | 55.95 | 11.10 | 2018 track nearby despite envelope |
| 35.61, 92.78 | 5.07 | 5.10 | 5.00 | 12.34 | Inside DHJ rectangular extent, ambiguous zero, excluded conservatively |

At these three original points the middle has the largest minimum clearance. Optimizing over the whole model core changes the result. The western maximizer moves about 2 km southwest of the first test point.

## Stress tests across the full model core

I sampled all 321 original 0.04° cells in [arniXIII's v1.2 core](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124) on a 36 × 44 subgrid each, totaling 508,464 locations approximately 100 m apart over 5,237.3 km². A core cell appeared among the highest-density 10,000 km² in at least 12 of 16 related scenarios. Scenario counts are neither independent votes nor posterior probabilities. The core already used coverage, so this is a geometry test on a selected subset. It does not re-estimate a probability distribution.

I ranked test locations by minimum distance to visible sonar and modeled OI coverage, then repeated the test treating every published GA vector coverage polygon as searched. The latter deliberately rejects ambiguous empty tiles inside broad survey rectangles. I expanded OI boundaries by 0, 2, 5 and 10 km as stress tests, without assigning probabilities to these distances.

| Extra OI reach | WFS-conservative leader (°S, °E) | Clearance | Outside both | More than 5 km clear |
|---:|---|---:|---:|---:|
| 0 km | 35.697, 91.241 | 6.68 km | 756.5 km² | 52.3 km² |
| 2 km | 35.708, 91.238 | 5.88 km | 601.0 km² | 39.2 km² |
| 5 km | 35.870, 92.435 | 5.68 km | 426.3 km² | 25.0 km² |
| 10 km | 35.870, 92.435 | 5.68 km | 295.0 km² | 8.2 km² |

At +5 km the leader is effectively tied with 36.039°S, 92.204°E. Distances closer than a few tenths of a kilometre should be treated as tied. Only reported representative maxima are separated by 20 km. Area covers **all** qualifying points and need not be contiguous. The weaker visible-pixel-only test leaves 1,177.9 km² at zero extra reach. Its nominal +5 km winner (35.717°S, 92.644°E) lies inside the ambiguous DHJ extent. The +10 km winner survives both tests.

The initial western and southeastern maxima occur in 15 and 14 of the 16 model runs respectively. They are near opposite edges of a modeled flight band. The stripe geometry can itself produce near-equally spaced clearances. Any additional constraint from a short post-logon flight could eliminate these leads.

[Areas](areas.csv) · [Visible-pixel sweep](global.csv) · [Conservative sweep](global_wfs.csv) · [Geodesic cross-checks](candidates.csv)

## Additional navigation tests

- 34.80409°S, 92.70611°E falls outside the GoPhoenix extent by only 0.77 km. It lies 2.30 km from the DT vector. Treat this as edge-sensitive.
- 34.64136°S, 92.92167°E has a zero inside the GoPhoenix footprint. The conservative mask excludes it.
- 35.71136°S, 92.63167°E has a zero inside the DHJ footprint. The conservative mask excludes it.
- 35.69864°S, 91.26278°E is 5.26 km from DT and outside the other available GA vectors. A slow Seabed Constructor segment passed within 5.49 km.

## Raster checks and limits

[Geoscience Australia's release](https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release) provides the [Phase 2 imagery product](https://doi.org/10.4225/25/5b0cd3b139def). I extracted the embedded one-eighth resolution overviews of the AUV, Deep Tow, Dong Hai Jiu 101 and GoPhoenix datasets by reading byte ranges in the [5.74 GB archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip). The compressed prefixes total 89 MiB. The program decodes the RGB-independent grayscale bands using BigTIFF metadata and zlib, then projects pixel centers onto WGS84. I treated positive values except 256 as visible returns. Zero is declared no-data on Deep Tow. DHJ explicitly declares 256 and also contains large zero patches. Zero in the other products is uncertain. The original 5 m tile index shows blank-like compressed lengths at test sites, which is supporting evidence only. I did not reregister raw pings, decode the full-resolution imagery, or perform object recognition. Sharp edges can reflect processing choices. See [native tile lengths](tiles.csv).

The conservative mask adds the DT, DHJ and GoPhoenix L0 coverage vectors available from [AusSeabed WFS](https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows?service=WFS&request=GetCapabilities). No AUV vector was available. The DT geometry has a self-intersection. I repaired it by buffer(0) for area tests and checked point distances against the unbuffered original. The nearest DT edge agrees with the mosaic within 50 m at the five base maxima. Both representations derive from the same survey. The global grid uses a local equal-area projection and nearest exposed sonar-pixel centers. The point checks use ellipsoidal distances. WFS adds a conservative exclusion, not proof of actual sonar returns over every square metre.

The [ATSB 2022 data review](https://www.atsb.gov.au/sites/default/files/media/5781197/mh370-data-review-2022-final-report-v2.pdf) distinguishes high-resolution search imagery, lower-resolution shipborne mapping and areas without available data. This analysis makes no claim about detection quality or non-public survey coverage. No location should be used for navigation.

## Reproduction

Run in a fresh folder with a writable sibling directory named mh370 for the three downloaded model layers. With Python, curl, NumPy 2.5.5, Shapely 2.2.0, SciPy 1.18.1, pyproj 3.8.0 and Matplotlib 3.11.2, run `python3 replay.py`. The script checks SHA-256 values of the extracted TIFF prefixes and three precomputed model layers. WFS release contents can change. The DT geometry SHA-256 for this run was `bb045865ceda1357e43b84cccd8838bd1f3976baf67e6fc93a693007b26d6456`. Source links are in archive.py, survey.py, replay.py and track.py. The script intentionally fetches public source files instead of redistributing them.

Source: Governments of Australia, Malaysia and the People's Republic of China, 2018. MH370 Phase 2 data. Geoscience Australia / AusSeabed, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), overview extraction, projection and coverage analysis here. Later coverage and geographic priors from arniXIII v1.2, vessel observations from [CAPTION](https://github.com/trise5631/trise5631.github.io/tree/3e88c149b2a5e3a6bc64f89bc598e380b1e4585f).
