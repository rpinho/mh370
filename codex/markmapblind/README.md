# Private 2018 operational map audit

**4,755 of 47,300 centers** have strong support for visible shading on at least one of the four maps in Malaysia's May 29 update. The shaded count falls to **4,299** if all four analysis variants must agree. **20,673** centers lie beyond these displays and **4,358** have ambiguous readings. Another **17,514** show legible blue background only. A blue background gives no assurance that a center was unsearched. These observations cannot measure detection probability, complete sonar coverage of a cell, or the probability of wreckage.

## What the reports show

All dates below are in 2018. Dates in the arrays are the last day covered by the update. February through April show Site 1 only. May covers Sites 1–4. Update 18 page 2 reports completed survey work for Sites 1–3, with Site 4 underway. Page 3 shows the incomplete Site 4 panel. May 27 is the last snapshot in this sample. These data cannot establish final coverage after that date.

| Update | Issued | Through | Outside | Ambiguous | Blue only | Shaded | Double error | Hue rule | Free affine | All four shaded |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | Feb 6 | Feb 4 | 29,996 | 2,154 | 14,872 | 278 | 216 | 332 | 281 | 216 |
| 5 | Feb 27 | Feb 25 | 31,190 | 2,381 | 13,314 | 415 | 306 | 441 | 419 | 303 |
| 7 | Mar 13 | Mar 11 | 31,159 | 2,975 | 12,118 | 1,048 | 726 | 1,122 | 1,030 | 726 |
| 8 | Mar 20 | Mar 18 | 31,149 | 2,498 | 12,391 | 1,262 | 1,080 | 1,461 | 1,258 | 1,065 |
| 10 | Apr 3 | Apr 1 | 31,171 | 2,611 | 11,802 | 1,716 | 1,343 | 1,925 | 1,718 | 1,336 |
| 18 | May 29 | May 27 | 20,673 | 4,358 | 17,514 | 4,755 | 4,316 | 5,005 | 4,745 | 4,299 |

The four May panels contribute 1,711, 936, 2,108 and zero robustly shaded centers respectively. Site 4's map has substantial shaded area but very little overlap with this grid. **761** centers show strong shading on one May panel and blue on another. Each panel shows the progress of its own site. The merged layer retains the positive and flags the overlap. Of 1,716 April positives, 1,522 remain positive in May, none are blue only and 194 are unresolved or outside. No monotonicity condition was applied.

An area check exposes a limitation. Using the fitted local pixel area and **all** green pixels in the maps before applying a grid or uncertainty threshold gives the following approximate areas in km². The displayed estimates omit blurred edges, ink and gaps. They also depend on the report authors' cartography. No reported area was used to set the classification thresholds or to scale a result.

| Update | Main color | Hue rule | Report p. 2 |
|---|---:|---:|---:|
| 2 | 5,750 | 6,274 | 7,500 |
| 5 | 7,896 | 8,639 | 8,200 |
| 7 | 21,887 | 23,632 | 24,000 |
| 8 | 22,733 | 24,479 | 29,500 |
| 10 | 29,572 | 31,511 | 37,000 |
| 18 Sites 1–3, sum of panels | 76,071 | 78,776 | 88,200 |
| 18 Site 4 | 17,847 | 18,091 | 18,000 |

For Sites 1–3 the main color estimate is about 14% below the May reported total. The discrepancy is unresolved. Treat missing color as weak evidence. The central blue channel is not marked by default. Updates 8 and 10 explicitly include additional gray-shaded strips, so the algorithm also allows positive color beyond the ink outline.

## Evidence and controls

The private input packet contains Government of Malaysia operational updates 2, 5, 7, 8, 10 and 18. The first four PDF files came from work/markshipdays/reports, the later PDFs from work/markinfill/src/data. The first four raw JPEGs came from work/markearlymaps/src. The others were extracted directly. The nine analyzed images are the embedded streams on page 2, diagram 2, plus update 18 page 3, diagram 3. See pdf_check.py for the exact PDF image IDs. Overview maps and supplementary illustrations in raw are excluded. Only lat_grid and lon_grid were loaded from the supplied work/markgrid/src/raw/master_grid_2x2nm.npz. No target, posterior, ranks or other search layers were used. No other team's results were inspected. PLAN.md and raw inputs were committed at 065df28. The rules and control processing were committed at fada01f before evaluating grid values.

**Registration.** panels.py records manually screened point coordinates with zero-based pixel centers. Match graticule ticks and crosses to WGS84 UTM 46S at Site 1 and 47S elsewhere, a working assumption checked by held-out errors. Fit translations and independent scales to the projected axes, allowing stretched panels such as Site 2. With only four usable markers in update 7 and Site 4, assume equal horizontal and vertical scale magnitude to avoid near-singular leave-one-out fits. In checks.json each A matrix maps [easting_km, northing_km, 1] by right multiplication to [column, row]. The primary model's leave-one-out radial RMS is 0.37–1.37 pixels, compared to 2.11–6.33 under locally scaled longitude and latitude. The alternative free affine layer allows both axes to rotate and shear.

Update 7 inherits the graticule sequence from the labeled Site 1 panels. Its 13 outline landmarks match the March 18 panel to 1.79 km radial RMS. A universal landmark transfer would be misleading. The two extreme northern corners of February 25 versus May 27 differ by 7.65 km RMS while the other eleven differ by 2.04 km. Site 3 has cropped latitude labels. Rows at 29, 30 and 31°S were inferred from continuity with Sites 2 and 4. Moving those rows by one degree changes seam disagreement from 0.49–1.32 km to over 80 km. This continuity test informs the choice of rows, so it is no independent test of their absolute geolocation. Site 1 and Site 2 align to 0.34–1.11 km at the May join. Site 2–3 uses normal distances to the wider site's edge. The other two joins compare corresponding endpoints. These measures cannot exclude a common systematic shift.

**Color.** Each panel uses three visual 5×5 training patches. The primary mask requires RGB distance at most 26 from their median, G−R ≥19 and G−B ≥3. The alternate rule uses hue and saturation ratios. Clear map blue requires a positive B−G gap, distinct channel thresholds and no adjacent green under either rule. Exclude arrows, scale bars, text boxes, locally darkened strokes, uncertain colors and pale patches. Faint ink can remain. No polygon is filled by assumption. During preliminary screening an update 2 negative fell on a green strip and was moved from (237,357) to (237,390). Two update 5 patches were moved off ink from (119,430) to (119,438) and (433,187) to (433,177). These separate checks were visually screened before grid evaluation and represent legible interiors, not a random validation of all pixels.

Across 27 positive and 54 blue check patches, 98.5% and 99.8% of pixels respectively passed their own class. Zero crossed directly to the opposite class. Per panel, 16,384 random frame samples and 8,192 groups of wrongly displaced positive controls score lower than held positives. Synthetic controls inject 2,048 perturbed samples each of fill, ocean, dark ink, cream and neutral gray per image. These stress color discrimination alone. Details are in checks.json.

**Sensitivity.** The assumed per-axis translation sigma in pixels is sqrt(1 + radial_RMS²/2 + extra²), where extra is 2 pixels for the two cropped-label panels and 0 elsewhere. It ranges from 0.35 to 1.85 km per axis. Use a normalized discrete Gaussian kernel truncated at five sigmas, zero support beyond the frame and bilinear interpolation at each nominal center. A translation can move the entire map together. Never treat center uncertainties as independent trials. The wider variant doubles sigma. Each support value is the fraction of modeled shifts landing on a given color or frame. It has no empirical calibration to detection outcomes. audit.py independently sums the kernel over 18,432 sampled center and panel pairs including repeated draws and boundary oversampling. Maximum absolute discrepancy was under 3×10⁻⁸.

## Reuse

Use NumPy with allow_pickle=False on coverage.npz. The last two dimensions always follow the source (430,110) order. lat_grid and lon_grid permit direct coordinate checks. The leading axes are dates (six epochs) or names (nine panels, in chronological then site order).

* epoch and panel are unsigned integer labels. Code 0 means under 2.5% frame support, 1 means ambiguous including obscuration and mixed boundaries, 2 means at least 90% blue support, 3 means at least 90% green support. May uses priority 3, then 1, then 2, then 0 across panels. overlap is a 2D May green/blue conflict flag.
* green, blue, frame and hue are float32 panel supports. Ambiguous support is frame minus green minus blue, up to rounding. Outside support is one minus frame. pixel gives nearest-pixel classes before registration shifts.
* wide_ and affine_ prefixes give the corresponding alternative support, panel, epoch and overlap arrays. hue_panel, hue_epoch and hue_overlap use the alternate color rule at the original fit.
* results.json gives counts ordered 0 through 3. checks.json includes the controls and fitted matrices. Inter-panel landmark arrays give total, northern pair and other eleven RMS in km.

Run `sh replay.sh` inside a fresh private clone. The local defaults use an offline Python 3.12.13 environment with numpy 2.5.5, scipy 1.18.1, pyproj 3.8.0, Pillow 13.0.0 and a separate Python with pypdf 6.21.4. Override GEO and PDF with interpreter paths if needed. The script verifies SHA256SUMS, matches original PDF bytes, regenerates all derived outputs, audits labels and sampled scores and verifies RESULTS.sha256. Exact archives and floating point text may vary on another platform.
