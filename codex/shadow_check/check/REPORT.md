# Do the five FE0086 patches look like sonar shadows?

**The five patches reverse contrast between public displays.** All five dark peaks in the Deep Tow file fall within 6.1 m of distinct bright peaks in Geoscience Australia's map. The simplest reading is that these may be the bright returns described by the analyst. Calling them five physical shadows would presume an unverified relationship between displayed brightness and echo strength.

**The test of a single look direction is inconclusive.** No direction produces three distinct shadow–reflector pairs under the specified checks. The procedure also missed the positive control at a known shipwreck. The result provides no basis for identifying debris, excluding real objects or inferring that the sonar crew missed something.

![Native and web display at FE0086, wreck 4 and geological FE0150](analysis/compare.png)

The cyan circles have 100 m radius. The arrow runs across the reported track. The green line is the earlier estimate of a change in mosaic brightness. The dashed amber circle is an exploratory estimate of the location of the main wreck 4 return. All panels show local residual intensity, clipped at four robust noise units in each direction. The two rows share underlying survey data.

## Why the sign matters

At **35.117771°S, 92.310107°E**, the [GA contact record](https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/MH370_Phase_2_contacts/FeatureServer/0/19) describes bright returns near rocky terrain. Its height and shadow fields are zero. Their meaning is unclear. The record gives a heading of 230.59°, making the two perpendicular directions 320.59° northwest and 140.59° southeast. It does not identify which original pass contributes each displayed pixel.

The [Deep Tow visualization](https://doi.org/10.4225/25/5b0cd3b139def) and [GA map tile](https://mh370-tiles.ausseabed.gov.au/MH370_Phase2_5m_WGS84/L15R19801C24786.png) have a correlation of **−0.763** inside 100 m and **−0.704** after removing local background. There is no fitted shift. An independent alignment check in the 100–220 m annulus preferred zero translation on a 2 m lattice. At wreck 4 and geological FE0150 the unfiltered correlations are −0.837 and −0.771. At the FS0056 rock field the map resembles the AUV image much more closely than Deep Tow, with correlations of −0.914 and −0.122 respectively. This helps explain why two displays cannot automatically count as two separate observations.

A follow-up check examined 19 other contact descriptions containing “bright.” One map tile was blank and two did not cover the full 25 m circle. Of the 16 complete circles, 12 had a larger positive than negative excursion in standardized map brightness. The known cable and oil drum had positive peaks of 8.48 and 10.39 units. This is a check on the likely sense of the display. The analyst may have viewed a different pass.

[Overlap and registration](analysis/overlap.csv) · [Translation fits](analysis/offset.csv) · [Matched peaks](analysis/correspondence.csv) · [Description controls](analysis/descriptions.csv)

## What is visible near each patch

| ID | Native cells | Distance to fitted line, m | Nearest map bright peak, m | Principal axis from cross-track | Map NW minus SE, 10–30 m | Map NW minus SE, 5–15 m |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 33.3 | 2.3 | 48° | +1.52 | −0.77 |
| 2 | 5 | 105.2 | 1.3 | 70° | +1.02 | +2.01 |
| 3 | 5 | 2.3 | 2.8 | 88° | −3.46 | −2.17 |
| 4 | 2 | 40.6 | 6.0 | 39° | +0.39 | −1.27 |
| 5 | 3 | 2.7 | 5.8 | 83° | −1.78 | −4.37 |

If the three peaks away from the line are reflectors, a first glance might favor shadows to the southeast. The southeast side is dimmer for all three in the 10–30 m bands. But its actual mean residuals at peaks 1, 2 and 4 are **+0.13, −0.30 and +0.50**. Two remain above local background. Changing the band to 5–15 m reverses the preference at 1 and 4. The two peaks right on the fitted line favor the other direction. Geological FE0150 has larger side differences than any of the three off-line peaks.

If the five native patches themselves are shadows, the corresponding facing bright patches should be sought in the same image. There are **no** compact three-unit bright components within 150 m. Even including single pixels, no opposite-sign peak reaches three units in either 30° half-angle cross-track cone at 5–35 m from any of the five centroids. The strongest reaches 2.77. Among the geological FE0150 peaks, 7 of 14 cones reach three units. The shapes closest to the fitted line run along it. A short shadow from a wide object could also run along track. The small components, some just two cells, offer weak shape evidence.

The [hypothetical height columns](analysis/peaks.csv) show why the dark-patch interpretation can mislead. The spans would imply roughly 2.0–5.4 m if every patch were an entire geometric shadow on level bottom. The formula is height = towfish altitude × shadow length / (horizontal range + shadow length). This assumes a range of 635.1 m, altitude 114.4 m, and one pass. Using slant instead of horizontal range changes little. The intensity inversion, unknown composition of the mosaic and missing pairs defeat any physical height estimate.

[Directional bands](analysis/bands.csv) · [Cone maxima](analysis/profiles.csv) · [Pair geometry](analysis/pairs.csv)

## What the controls establish

![Reported and known contacts on the public web tiles](analysis/references.png)

Amber arrows are the accepted web pairs. Blue-gray areas fall outside the cached tile. The same rules apply at each site.

- **Shipwreck 4, FE0152.** No qualifying pair at the nominal position. The [annotated side scan](https://mh370-storymap.ausseabed.gov.au/FE0152_sidescan.jpg) describes no discernible height. It is a known object with no guaranteed observable shadow. Moreover, if the image is north up and the marker gives the catalog coordinate, the main return could lie about 79 m east and 66 m north of that marker. That is beyond the 50 m control gate. A 40 × 10 m exploratory template at this offset has negative contrast in native Deep Tow and positive contrast on the map. The native contrast changes sign at one alternative scale. This registration is tentative. The original control remains a failure.
- **Shipwreck 3, FE0133.** The record specifically reports a shadow of 20.87 m. The cached map tile ends about 11 m south of the reported point. The complete shadow cannot be tested reliably. Wrecks 1 and 2 also have partial windows.
- **HH0023.** An analyst reported shadows at two features. Two pairs are detected to one side in the web product. Reversing the assumed contrast also gives two in the opposite direction. This is a useful sensitivity example with ambiguous polarity.
- **Natural returns.** Geological FE0150 gives one directional pair in Deep Tow. The FS0056 rock field gives none on either native product. Two of eight shifted FE0086 comparison windows give one pair. None gives three.
- **Thresholds.** For FE0086 the equal 2.5-unit setting and the relaxed geometry setting each give one cross-track pair, on opposite sides. Both also give one along track. Neither gives a pair off the line. No sensitivity setting reaches three in any direction.
- **Synthetic checks.** Ideal flat-bottom highlights with adjacent shadows at eight real backgrounds in two directions were recovered 4/16, 12/16, 15/16 and 15/16 times at heights of 1, 3, 5 and 10 m with six-unit input contrast. At ten units the counts were 12, 14, 15 and 14. No unchanged control passed the centroid test. These are algorithm tests on artificial rectangles with no calibrated sonar physics. They cannot rescue the failed real-world control.

[All sites](analysis/sites.csv) · [Sensitivity settings](analysis/sensitivity.csv) · [Nearby controls](analysis/controls.csv) · [Injections](analysis/recovery.csv) · [Wreck alignment](analysis/wreck.csv) · [Original JPEG](analysis/data/FE0152_sidescan.jpg)

## How to resolve the ambiguity

The decisive evidence is **Contact_E_REP_0187, ping 40294** in `01095_13A_SSS_20150711_102721_Equator_Spero_GA4426_P_HAIN_compressed.xtf`. Check the original line with known contrast polarity, channel, navigation and range corrections. A second line looking from another angle would show whether the bright returns stay fixed while shadows move away from the sensor. The contact disposition and local mosaic source index would help separate overlapping strips from physical returns.

## Method and replay

The [design](analysis/PLAN.md) was saved before computing the new shadow statistics. The five peaks and earlier line fit were known in advance. This was a local lock without external registration. The [polarity follow-up](analysis/ADDENDUM.md), [wreck alignment](analysis/WRECK.md) and [bilateral profile](analysis/PROFILE.md) are exploratory.

The native control crops span 513 × 513 pixels. Map tiles use their original 256 × 256 Web Mercator cells and luminance. The background Gaussian has sigma 25 m. The residual is centered on its median and divided by 1.4826 times the median absolute deviation over supported cells. Components are eight-connected with 2–50 cells and peaks separated by at least 20 m. For four-unit dark and three-unit bright peaks, the centroid displacement must be within 30° of the nominated direction, 4–45 m projected across track, within 50 m overall, with a nearest cell-center gap of at most 12 m and transverse separation of at most 7.5 m for at least one cell pair. Assignments maximize distinct pairs then minimize total distance. The primary test requires three in one direction with dark peaks more than 30 m from the fitted line. Exhaustive angular comparisons are descriptive. Bearings, masks, inputs and provenance are in the [manifest](analysis/data/manifest.json).

From the extracted package run `cd analysis` and `python3 -B replay.py` with NumPy, SciPy and Pillow. Add `--figures` with Matplotlib. The replay verifies the inputs, reruns the detector and comparisons, then checks all 15 tables. The root extraction scripts are for rebuilding the crops from local archive caches only. No new files were downloaded. Native imagery and map crops credit the Governments of Australia, Malaysia and the People's Republic of China, Geoscience Australia / AusSeabed, 2017–2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Crops, annotations and calculations added. [Native archive](https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip) · [Map definition](https://www.arcgis.com/home/item.html?id=405dadf0fdef483392e3f674053c1f09) · [Contact catalog](https://www.arcgis.com/home/item.html?id=53b12c81b3024726936859b84fa6692a)
