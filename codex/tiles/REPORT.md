# MH370 | A blank map where a sonar contact was logged

**FE0194 changes how we should read the northern gap.** The Australian contact catalogue identifies a survey line and ping, yet there are no visible returns within a kilometre of its listed position in any of the four public five-metre layers. An apparently blank part of this display can have a survey record. This undermines any attempt to infer a missed search directly from blank pixels. It does not tell us whether A or B was covered.

FE0196, a second nearby contact, appears on a textured part of the AUV display. At the scale of a 75 m radius, its intensity variation is almost exactly the median of the comparison locations. Its appearance supplies no basis for identification.

![FE0196 under three magnifications compared with samples along the survey heading](contact.png)

## What the records identify

The [Geoscience Australia contact layer](https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/MH370_Phase_2_contacts/FeatureServer/0) lists these two Class 2 contacts. The [ATSB’s account of a separate Class 2 contact](https://www.atsb.gov.au/sites/default/files/2022-11/ATSB%20Annual%20Report%202014_15.pdf#page=117) describes this category as of interest but unlikely to be MH370. Blank reacquisition entries cannot establish whether or how a return was resolved.

| Contact | Catalogue point | Acquisition | Ping | AUV cells with display data within 100 m |
|---|---|---|---:|---:|
| FE0194 | 34.68157°S, 92.77102°E | 9 Jan 2017, block 13C | 115900 | 0 / 1,234 |
| FE0196 | 34.76050°S, 92.79154°E | 12 Jan 2017, block 13A | 87831 | 1,235 / 1,235 |

The first record describes several returns and shadows. The second describes distortion near the track directly under the vehicle. Their positions are indicative. The [GA display product](https://doi.org/10.4225/25/5b0cd3b139def) combines source images and has insufficient detail to resolve shape or identity reliably. A positive unmasked display value does not guarantee search quality. Zero or 256 is treated as blank depending on the layer. [Pixels and distances](pixels.csv)

## FE0196 compared with its surroundings

The center and survey heading came from the catalogue. I inspected the image, then recorded the [comparison choices](DESIGN.md) before calculating the ranks. The windows are sampled along a line through the contact parallel to that heading, every 50 m out to 700 m in both directions. They must have complete data out to 1.5 times the radius. They overlap, and some intersect different parts of the mosaic. They cannot be counted as independent experiments.

| Diagnostic | 35 m radius | Controls greater | 75 m radius | Controls greater |
|---|---:|---:|---:|---:|
| Intensity standard deviation | 16.39 | 4 / 20 | 15.39 | 8 / 16 |
| 90th minus 10th percentile | 40.1 | 5 / 20 | 39.0 | 6 / 16 |
| Absolute mean difference from surrounding ring | 5.88 | 7 / 20 | 0.99 | 15 / 16 |
| Elongation of darkest pixels | 1.40 | 12 / 20 | 1.51 | 3 / 16 |

Intensity is measured in display levels. Elongation is the square root of the ratio of the two position covariance eigenvalues for pixels below the local 15th percentile. The dark pattern's long axis changes from 3° to 157° as the radius grows, a 26° difference for an unoriented line. At 75 m the mean difference from the surrounding ring changes sign with a 10 m shift. The apparent line is sensitive to placement. Windows shifted by 100 or 200 m across the heading also contain comparable variation where coverage permits. No result here can distinguish a geology feature, an instrument or processing effect, or manufactured debris. [All windows](windows.csv) · [Control comparisons](comparison.csv)

## Decisive records and replay

The original file identifiers are in [p2.geojson](p2.geojson). Inspect the native sidescan lines including navigation and altitude, overlapping passes, unmerged backscatter, bathymetry and final contact reports. The [retired Phase 2 record](https://geonetwork.nci.org.au/geonetwork/srv/api/records/f3092_9987_3313_4540) lists access by request. The public five-metre images do not substitute for those records.

Use Python 3 with NumPy, pyproj and Matplotlib. Run `python3 -B compare.py` and `python3 -B plot.py` on the included crops. For an independent download first run the [northern replay](../north/REPORT.md) through the TIFF header step, then run `python3 -B extract.py` from this folder. The decoder locates native TIFF tiles by repeated byte counts and checks the file offset, length fields, trailer bytes and zlib checksum. Compare the printed hashes against [the extraction log](extraction.txt).

Imagery and contact records from Geoscience Australia / AusSeabed and the Governments of Australia, Malaysia and the People’s Republic of China, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Crops, masks, comparisons and annotations added. Unsuitable for navigation.
