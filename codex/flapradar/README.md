# Early offshore radar and microwave check

Private Codex, 13 December 2026. **Unresolved.** No usable archived synthetic aperture radar in the public subset checked. Two independent satellites actually sampled the area in microwave salinity. Both lack the power to choose a current model. The strongest local timing, approximately 00:06 UTC March 8, is **before** the hypothetical 00:20 release.

## Archived radar

[Copernicus contributing missions](https://documentation.dataspace.copernicus.eu/Data/Others/CCM.html) supplied 434 worldwide records with sensing starts in 8–14 March 2014 UTC. Of these, 257 RADARSAT-2, 28 COSMO-SkyMed and 22 TerraSAR-X radar polygons were individually checked. No polygon intersects 89–95°E, 38–32°S, enclosing 200 km around FD0078 and both supplied daily trajectories. The separate spatial CCM query returned zero. The local query across collections returned 570 records, none SAR. Alaska Satellite Facility returned zero locally, with two records on a capped same-period global check and 85 locally for the same dates in 2020. Recheck against [archived requests](receipts.json) with [independent geometric audit](archive.py).

This archive covers a subset, including a northern bias. All 22 TerraSAR-X entries lie north of 58°N. Canadian RADARSAT-2 raw metadata required authentication. Old Airbus link failed, the ESA catalog and e-GEOS timed out. No attempt was made to order data, enroll or bypass permissions. What would help is an actual dated raw or calibrated local acquisition with known geometry plus a second epoch, or calibrated radial velocity and wind corrections. A roughness boundary alone could be wind, rain or surface film.

## Two other sensors

I used [NASA Aquarius v5](https://podaac.jpl.nasa.gov/dataset/AQUARIUS_L2_SSS_V5), the same measurements reprocessed using [CAP](https://podaac.jpl.nasa.gov/dataset/AQUARIUS_L2_SSS_CAP_V5), and 14 daily ascending and descending [SMOS L2Q RE08](https://data.catds.fr/cpdc/Ocean_products/GRIDDED/L3OS/RE08/) files from CATDS, operated for CNES by IFREMER. No altimetry or optical matching in this test. Ocean salinity is a tracer, not a direct current measurement. The hypotheses use [GOFS 3.1](https://www.hycom.org/dataserver/gofs-3pt1/reanalysis) and [BRAN2023](https://doi.org/10.25914/2wxj-vt48) reanalysis fields at 0 and 2.5 m respectively and differ in time sampling too. I found no affirmative evidence these specific L-band retrievals were assimilated. Strict independence is unverified. [Aquarius](https://www.mdpi.com/2072-4292/10/7/1121) uses Argo reference fields and [BRAN2020](https://essd.copernicus.org/articles/13/5663/2021/) describes in situ salinity assimilation. Inputs and corrections may overlap. Never treat CAP as a second satellite.

Primary equal-pass, within-pass centered root-mean-square residual in practical salinity units. Within Aquarius each beam first receives equal weight in its pass. Lower is better.

| Source within 200 km of launch | Passes | Centers | HYCOM | BRAN |
|---|---:|---:|---:|---:|
| Aquarius 120 km | 3 | 187 | 0.16246 | 0.16046 |
| CAP 120 km | 3 | 187 | 0.23720 | 0.23438 |
| Aquarius native oriented ellipse | 3 | 187 | 0.16014 | 0.16017 |
| CAP native oriented ellipse | 3 | 187 | 0.23420 | 0.23397 |
| SMOS 50 km | 7 | 1,103 | 0.59862 | 0.60038 |
| SMOS rain corrected | 7 | 1,103 | 0.59864 | 0.60022 |

The tiny SMOS preference for HYCOM reverses when excluding the partial pass with only 15 centers at least 153 km away. At both 100 and 150 km BRAN has smaller residuals for both retrievals and all three sampling widths around the launch and either moving path. These nested subsets share observations. At 100 km, the synthetic classification test succeeds only about 61–62% for realistic-scale correlated perturbations. The local hint cannot validate a trajectory.

At the closest SMOS grid center, 11.469 km from launch, March 8 00:06 UTC, measured salinity 34.698 had estimated random uncertainty 0.723. Model predictions 35.202 and 35.239 differed by 0.037. Timing is approximate because the files store float32 days. First-hour comparisons pin positions at launch until the start of the supplied tracks. Excluding the first pass leaves 6 qualifying comparisons at 200 km. The largest separation between predictions for the northward salinity slope per pass was only 0.15 of the assumed correlated slope error there. The March 13 evening comparison within 50 km of each path gives a 0.444 difference with simulated error scale 0.355, using four shared points out of 12 per path. It flips to −0.014 within 100 km. [Direct checks](verify.txt). The instruments' coarse spatial response and correlated errors preclude counting adjacent cells as independent observations.

## Referee and replay

[Domain](PLAN.md), [paired test](TEST.md), [beam sensitivity](FOLLOW.md) and [SMOS test](SECOND.md) frozen in sequence. Strict Aquarius zero flags retained no eligible groups because of superseded flag bits. Primary ignores only retired flags 10 and 11 per [NASA specification](https://salinity.oceansciences.org/docs/AQ-014-PS-0018_AquariusLevel2specification_DatasetVersion5.0.pdf#page=11). Both retrievals must pass, CAP flag zero. SMOS good flag 0, valid SSS and rain-corrected counterpart and positive estimated uncertainty. [SMOS sampling guidance](https://documentation.marine.copernicus.eu/QUID/CMEMS-MOB-QUID-015-014.pdf#page=4). Retained sample counts omit short clusters. The 273 Aquarius and 1,256 SMOS rows before final group selection use the union of 200 km disks. SMOS stores only valid rows here, Aquarius includes rejected rows. Nearest unfiltered and filtered Aquarius position to the HYCOM path differed, 21.3 vs 33.8 km.

Four thousand ninety-six injections per model perturb each prediction by quoted errors. Exponential spatial correlation at 100 km for Aquarius or 50 km for SMOS is a sensitivity assumption. Additional model error ignored. [Aquarius](score.txt) recovered 63–65%, [SMOS](independently.txt) 72–73%, well under the 95% requirement. Independent noise still fails. Shared pass offsets mostly subtract out. Tenfold separated controls recover at least 99.9% for the primary correlated test. Equal-midpoint simulations split evenly. Scrambling real data favors lower-variance HYCOM even with no structure, so a single win has little force. The 120 km Gaussian quadrature vs independent grid integration check differs by 0.010 practical units RMS, already material for small residual differences. The [beam control](ellipse.txt) uses the opposed pairs of four recorded 3 dB edge points, approximate orientation and Gaussian taper. Sampled shape and wind-induced surface effects remain uncertain.

A first spherical distance check failed 0.6 km tolerance because sphere and WGS84 differ by up to 0.662 km here. The regression keeps a 0.8 km sphere guard and a stronger independent ellipsoid chord calculation within 1 m. Scalar trilinear checks recover all 3,058 center predictions to 1e-10. All scoring uses WGS84. Run sh replay.sh in a sibling clone beside ../raw and ../local with ../../env. Pinned request and response evidence in receipts.json and raw hashes including failed attempts. Prior Codex input copied from work/flapfront/src/timing.csv. No claim of detection or recovered aircraft.

The March 7 control returned 31 CCM records and no radar spanning into March 8. A broader end-date query captured static DEM products and was truncated to 1,000 of 168,597. It is excluded. Tested with Python 3.12.13, SciPy 1.18.1, NumPy 2.5.5, Shapely 2.2.0, pyproj 3.8.0, h5py 3.16.0.
