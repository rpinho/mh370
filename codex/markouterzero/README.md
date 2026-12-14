# DHJ display zeros outside GO Phoenix

Private, offline study. The two supplied coordinates were fixed in [PLAN.md](PLAN.md) before reading values. The follow-up connectivity and brightness comparisons in [REVIEW.md](REVIEW.md) are exploratory.

**Do not count every unmasked zero as acquired sonar.** The display raster is compatible with both extensive zero fill and dark imagery within a survey strip. The first site resembles the former. The second site deserves an ambiguous flag because its enclosure and tone gradient also fit a dark part of the image. Neither establishes a ping, a missing ping, or seafloor detectability at the center.

## Archive and convention

The locally cached [AusSeabed index](raw/comp) lists Wide DHJ (SAS) in the [2018 5 m imagery compilation](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip). Reassembling the six cached compressed fragments of its DHJ member reproduces the native DHJ_Synthetic_Aperture_Sonar_2016_5m_Unknown_cog.tif byte for byte. The nested metadata file is a [single catalog pointer](raw/archive.txt) to GA 120969. The [catalog record](raw/dc5) explicitly describes [5 m sonar images for data visualisation](https://doi.org/10.4225/25/5b0cd3b139def). The local [raw and processed data metadata](raw/ecat) and [NCI description](raw/nci4) also mention Dong Hai Jiu 101 but cover a different product. I found no assignment of individual black samples to specific pings or description resolving the black background in these records.

The WGS84 area raster is 135,439 × 98,355 with angular pitch 0.000049437553281674756°. It has one UInt16 BlackIsZero band, no alpha and TIFF NoData tag 42113 set to 256. In 4,096 independent seeded 9 × 9 windows, GDAL's invalid mask agreed exactly with code 256 and values with direct tile decompression. Black is valid for display. That convention says nothing about source sampling.

## Full native census

* Of 13,321,102,845 pixels, 11,384,801,874 carry 256, 130,734,950 carry 1–255 and 1,805,566,021 carry 0. Zero occupies 93.25% of the unmasked grid. There are 6,287 entirely zero tiles and 808 containing any positive display value.
* Of 26,641,971,896 distinct axial neighbor pairs, none connect 256 directly to 1–255. There are 310,440 zero–256 and 1,630,062 zero–positive pairs. Positive image samples sit inside a broader unmasked footprint.
* The four zero components reaching 256 or an image edge contain 99.9596% of zeros. The remaining 148,015 enclosed components contain 728,558 pixels. This distribution strongly suggests extensive fill. A component touching fill can still include dark image pixels.
* A seeded pixel-weighted draw from all zeros found 4,068 of 4,096 centered 57 × 57 patches constant and only 19 with any positive. Among zero centers restricted to tiles containing multiple classes, 3,605 of 4,096 were constant. The same protocol found no constant patches around positive centers. Samples use replacement, clip at the raster boundary and describe this image only.

## Supplied sites

GO Phoenix begins at 92.71457° E and its southern limit is 35.28259° S. Both sites fall beyond both bounds. Measurements use WGS84 geodesics from the supplied positions to pixel centers. Pixel spacing here is about 4.42 m by 5.49 m, so a half diagonal of about 3.53 m is small compared with the 18–21 m margins at 120 m. Georeferencing or navigation errors are additional and unknown.

| Observation | A | B |
|---|---:|---:|
| Position E, S | 91.69855, 36.57203 | 91.33182, 36.68881 |
| Native zero-based row, column | 71500, 61057 | 73862, 53639 |
| 120 m disk zeros / total | 1,856 / 1,856 | 1,866 / 1,866 |
| Nearest positive center, code | 141.20 m, 90 | 138.09 m, 3 |
| 250 m disk median among positive values | 94 | 21 |
| 2.5 km disk zeros / total | 385,590 / 808,799 | 22,620 / 810,020 |
| Number of 256 pixels inside 2.5 km | 0 | 0 |
| Four-connected region | 1,418,961,625, exterior | 7,976, enclosed |
| Median adjacent positive, distinct samples | 91 | 6 |
| Median positive at 1–2, 2–4, 4–8, 8–16, 16–32 pixels | 89, 90, 90, 93, 94.5 | 10, 16, 28, 91, 116 |
| Local shifted patches with positive image values / 4,096 | 2,605 | 4,045 |

Edge profiles use positive samples within a 130-pixel radius grouped by distance to the local zero region in pixel units. Boundaries belong to the inner bin. For A the region runs off the 1,201-square crop, so the region size and exterior classification above use the global pass. The NW ray stays at zero through 600 diagonal steps. None of 351 distinct immediate positive neighbors are ≤5. A's abrupt boundary and continuity with the background favor a display gap.

B is the largest enclosed four-connected patch. All eight rays reach positive imagery in 24–53 steps. Of 1,053 immediate positive neighbors, 492 are ≤5. Allowing diagonal connections gives 8,624 zeros, still enclosed, and edge-to-outer medians 7, 12, 20, 40, 102, 117. The six other enclosed components of at least 5,000 pixels have similar edge tones, with 91.1% of axial positive contacts at 1–14 versus B's 85.6%. These contact counts can count a given pixel multiple times. Two exterior components elsewhere also have dark contacts (75.4%, 93.2%), so this gradient alone cannot certify acquisition.

In 4,096 synthetic examples per model a sharp mask gave bright edges, while both smoothing a mask before quantization and clipping weak synthetic signal at a floor gave medians ≤14 every time. These are examples of ambiguity, with chosen parameters, not a fit to the instrument. A raw ping-validity or mosaic-support mask tied to the same geometry, plus source imagery and processing rules, could distinguish the explanations. Do not infer survey success, acoustic shadow, or the existence of any object from a black disk.

## Offline replay

From this directory clone to a fresh sibling using `git clone -q --no-local . ../replay`, then run `cd ../replay && sh replay.sh && git status --porcelain`. Keep the external pinned local inputs at the relative paths in [INPUTS](INPUTS). Set GEO to a Python interpreter if the default local environment is unavailable. Verified stack uses Python 3.12.13, numpy 2.5.5, rasterio 1.5.2, scipy 1.18.1, pyproj 3.8.0 and Pillow 13.0.0. [OUTPUTS](OUTPUTS) fixes all regenerated tables and the component data.

* [hist.csv](hist.csv) lists counts by code and directed neighbor contacts. [adj.csv](adj.csv) counts right and down links once each, with 0, 1, 2 denoting zero, positive display and NoData. [tiles.csv](tiles.csv) and [tiles_group.csv](tiles_group.csv) show tile populations.
* [topology.py](topology.py) merges four-connected tile labels at seams. Rows of components.npy are indexed by [members.csv](members.csv) and record size, contacts to 256, raster edge and positive, positive contacts ≤5, ≤14, ≥250, sum of positive contact values and inclusive row and column extrema. [groups.csv](groups.csv) pools contacts by cohort.
* [sites.csv](sites.csv), [disks.csv](disks.csv), [rays.csv](rays.csv) and [profiles.csv](profiles.csv) hold local geometry and tones. Distances were cross-checked using the local linear approximation within 0.4 m out to 2.5 km, with the same nearest center.
* [tests.py](tests.py) checks raw windows and 4,096 shuffled, injected and seam cases. [controls.csv](controls.csv) includes local shifts uniform within ±450 rows and columns, with the same 57 × 57 patches as global draws. [structured.csv](structured.csv) shows the constructed ambiguities. Seeds are 274700 and 274701.
