# Private MH370 search-chart audit

Both modeled blocks lie between the shaded legs of Site 1 in the Malaysian 2018 charts and within the broad band of earlier sonar coverage in the Australian charts. The records support a distinction between survey campaigns. They cannot tell whether every part of either block received usable sonar, or whether a later mission revisited any given point.

## Evidence

* Government of Malaysia operational search updates [10, April 3](https://web.archive.org/web/20210411182714id_/http://www.mh370.gov.my/en/mh370-underwater-search-2018?download=132:3-april-2018-english-version) and [18, May 29](https://web.archive.org/web/20190920215828id_/http://mh370.gov.my/en/mh370-underwater-search-2018?download=150:29-may-2018-english-version). The PDFs are local copies from markinfill and marknewcoverage respectively. I used the supplied archive addresses and checked the documents internally. I did not reauthenticate them with the archive. Each is marked for official use only. Keep this audit private. Diagram 2, page 2 in both, uses pale green for data coverage. Update 10 shows a survey in progress. Update 18 reports completion of Site 1. The drawings likely share a base and are correlated.
* [ATSB, The Operational Search for MH370](https://www.atsb.gov.au/investigations/ae-2014-054), Figures 53 and 65, printed pages 75 and 88, PDF pages 84 and 97. Local originals came from flaparcsource/src/raw/operational.pdf. Figure 53 shows coverage at June 2016. Figure 65 distinguishes the AUV campaigns from broader sonar coverage. Both show a black seventh arc over the region of interest.
* [Geoscience Australia phase 2 sonar imagery](https://pid.geoscience.gov.au/dataset/ga/120969) and [collection description](https://researchdata.edu.au/the-search-flight-images-visualisation/3436437). The local raw GeoJSON from marknewcoverage is the deep tow inverse SSS 5 m coverage feature only. The 2018 product date is later than the 2014–17 acquisition period. Credit Commonwealth of Australia, Geoscience Australia and ATSB. Do not infer the extent of earlier searches from one instrument.
* Grid coordinates come exclusively from lon_grid and lat_grid, sliced into 5 by 5 arrays of 2 NM sample centers from the supplied markgrid master grid. Blocks (39,8) and (43,8) have respective centers near 34.65942 S 93.43317 E and 34.19192 S 94.01051 E. No preexisting 2018 outline or model scores entered the registration.

## Measurements

I read nine graticule crosses per Site 1 raster. The ties are at 92, 94, 96 E and 32, 34, 36 S, in raster pixel-center coordinates with origin at top left. The middle cross intersects a dark outline and is less distinct. The larger April image supports reading the smaller May labels. I fit affine image coordinates after WGS84 UTM 46S projection, allowing different image scales in x and y. This is a local calibration. The reports do not specify this projection. For April and May, respectively, leave-one-cross-out RMS errors were 0.69 and 0.46 pixels, compared with 1.17 and 1.00 for quadratic geographic polynomials and 5.62 and 4.33 for direct geographic affine fits. One pixel spans approximately 0.93 and 1.26 km. The two alternate models shift the block samples at most 1.23 km and give the same absence of green fill. The April centers project to (276.53,339.13) and (333.63,283.98). The May centers project to (208.83,247.44) and (251.63,207.25).

For each block I used both the exact 25 samples and a 121 by 121 bilinear interpolation extended half a cell beyond the outer samples. These are rotated, grid-aligned blocks. The dense grid approximates the full 10 NM square and is not independent evidence. Below are distances in km to the nearest pixel whose Euclidean RGB distance to the legend swatch is below 45.

| Date | Block | Center | Nearest of 25 | Nearest dense | Shaded samples |
|---|---|---:|---:|---:|---:|
| April | 39 | 17.38 | 9.87 | 7.52 | 0/25 |
| April | 43 | 17.55 | 9.58 | 7.70 | 0/25 |
| May | 39 | 19.28 | 11.42 | 9.56 | 0/25 |
| May | 43 | 20.41 | 12.83 | 10.93 | 0/25 |

Distances describe colored pixels only. The broadest tested cutoff of 65 leaves at least 6.89 km to fill from dense samples, yet dark pixels that could represent outlines approach to about 3 km. Compression, line width, and regional cartography limit the spatial interpretation. No distance here measures physical sonar clearance.

Figure 53 has seven longitude and five latitude margin ticks. An affine fit per axis after spherical Mercator projection leaves at most 0.46 pixel latitude residual. Each pixel is about 1.53 km locally. The centers land on the black arc at (505.49,288.84) and (540.13,254.97). Direct yellow readings give 20/25 and 16/25. In 25/25 and 24/25 cases yellow lies at the sample or on opposite sides within three pixels. A square 5 by 5 morphological closing bridges arc and grid overprints and gives 25/25 on each block and all dense samples. A 3 by 3 closing gives 22/25 and 19/25. This supports regional coverage only. In Figure 65 both centers also hit the black arc. Four and 18 of the 25 samples match the gray sonar swatch within 30 RGB units and 11 and one look magenta, respectively. The latter is consistent with the visible Fugro Equator AUV overprint near block 39, without establishing particular mission positions.

The GA deep tow subset covers the center and middle column of block 39 (5/25), and none of block 43 (0/25). The global geometry self-intersects. The geometry clipped to each local box is valid and all three tests agree, including the raw geometry, local make-valid and local buffer-zero. The aggregate ATSB charts include additional sensors.

## Checks and limitations

With fixed seed 6290926, each registration recovers all 5,000 synthetic tie sets jittered up to 0.75 pixel per axis at a 1-pixel RMS threshold and rejects 5,000 random permutations. A coherent east–west mirror also fits with low residual, so the printed labels and north-up orientation matter. Code checks axis signs. Perturbing all measured ties by up to one pixel in 5,000 trials shifts the four corners at most 1.02 km. This is a sensitivity check, not a confidence interval. The classifier recovers 5,000 noisy swatch injections per chart and rejects all 5,000 noisy samples drawn from distinctly blue sea. Some red-blue channel swaps still pass. Similar hues elsewhere cannot be identified reliably by color alone. For 5,000 randomly oriented synthetic overprints, the 5 by 5 closing bridges two-pixel strokes and crossings but also erases genuine two-pixel gaps. It preserves all eight-pixel gaps tested. No test proves that a survey reached a particular seafloor pixel or correctly detected an object.

## Replay

Use Python 3.12 and the pinned dependencies. The shell check verifies input hashes and compares full numerical outputs with audit.txt and controls.txt. To regenerate only the block subset and ATSB extracts from the private originals, run extract.py before the check with the master grid and ATSB PDF as positional arguments. Their hashes are checked in that script.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
source .venv/bin/activate
sh replay.sh
```
