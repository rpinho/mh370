# Checking the Australian map service independently of the survey outlines

**The live 5 m tiles and the downloaded display products agree at 420 of 420 simulated water contacts.** The [native product test](../turncomplete/README.md) had identified 51 blank centers. All 51 have transparent central pixels on the web map. The other 369 have opaque pixels and local intensity variation. Eight blank centers are on tiles with some visible pixels. The distinction between an empty pixel and an empty tile matters at the display boundary.

For 39 points already known to have a kilometre of empty imagery, even the whole containing web tile is transparent. This is an independent delivery check of closely related products. The match cannot establish that an area was unsearched, that an operator accepted a pass, or that the model was close to the aircraft.

## Western comparison

A separate team reported that the public map shows imagery in an area where a published survey outline suggested a gap. Their summary was known in advance. We sampled a regular 7 × 3 grid inside 86.7–87.7°E, 38.4–38.9°S, west of our endpoint set. **All 21 centers show opaque imagery, with variation in each 5 × 5 window.** We do not have the claimed gap polygon in this analysis. This is a point comparison, not a verification of all 690 square kilometres.

## Replay

Run `sh replay.sh` with NumPy, Pillow and pyproj. [Frozen plan](PLAN.md) · [Per-point checks](comparison.csv) · [Tile URLs and SHA-256](manifest.csv). All 288 unique requests returned HTTP 200. Pixel mapping agreed under direct spherical Mercator equations and EPSG:3857 in 4,096 random injections, with zero coincidences after shifting the comparison list by a row. The 5 × 5 windows were clipped to each tile. A check caught that the table for the 370 overview-positive points alone omitted the earlier 50. The replay now requires disjoint sets spanning every index. No web/native discrepancies required checking another zoom.

Derived from [Geoscience Australia, Australian, Malaysian and Chinese governments, Phase 2 imagery](https://doi.org/10.4225/25/5b0cd3b139def), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Public images are display products. All endpoints are conditional scenarios and the rows are correlated.
