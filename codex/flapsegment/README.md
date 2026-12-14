# First planar shoreline contact

Private C11 geometric routine. No drift results. Uses the read-only Level 1 full-resolution GSHHG 2.3.7 rings from the existing ../../flapcoastgeo study. All coordinates are decimal longitude east then latitude north, including negative southern latitudes.

## Usage

Compile coast.c alongside the caller and link -lm. Use double precision, avoid -ffast-math and prefer -ffp-contract=off for repeatability. Include coast_hit.h alongside the existing shore.h.

```c
double f = coast_hit_on(s, lon0, lat0, lon1, lat1);
if (isnan(f)) { /* invalid input */ }
else if (isfinite(f)) {
    double crossing_lon = lon0 + f*(lon1-lon0);
    double crossing_lat = lat0 + f*(lat1-lat0);
    /* caller decides what should happen at contact */
}
```

Here s points to a loaded Shore from ../../flapcoastgeo/src/shore.bin. This function has no global dependencies and is safe for parallel use with immutable shared data. Alternatively call coast_init(path_to_shore_bin) once before starting worker threads. Zero means success. Then use coast_hit(lon0,lat0,lon1,lat1) or coast_hits(n,lon0,lat0,lon1,lat1,out) on five contiguous arrays of doubles. Call coast_close() after workers finish. Neither init nor close may race queries.

Each function returns the earliest fraction in [0,1] of the **original whole step** reaching a recorded coastline in the closed rectangle 17–66 E, 37–2 S. Positive infinity means no contact in the rectangle. NaN means invalid input or missing initialization. A track may begin or end outside the rectangle. The rectangle itself contributes no shoreline edges. Starting on shore returns zero. Starting inland and leaving land returns the first boundary intersection. A segment wholly inside land has no shoreline contact. Tangencies and collinear overlaps count. For a transition only from water into land, caller must classify the start, decide tangency treatment and address repeated on-shore starts. Straight geographic-coordinate segments do not model curved trajectories, spatial uncertainty, tidal flats, shoaling or actual beaching.

## Method and verification

A slab intersection clips the lookup interval to the rectangle. Each interval between successive sample points has per-axis extent below 0.098 degrees. Every point within such a subsegment lies within 0.049 degrees along both axes of its midpoint. The existing 0.1° bins include every GSHHG edge with a bounding box overlapping a 0.05° padding in both axes. Each midpoint lookup is therefore conservative for the entire subsegment. Candidate edges are tested against the original line via cross products. Early stop occurs only after processing all bins through the first intersection. Inputs assume ordinary regional coordinates, without longitude wrap. The routine uses a 5e-13 degree arithmetic tolerance for near-edge cases. This is a numerical allowance, unrelated to actual shoreline accuracy.

Shapely STRtree uses independently read original shapefile edges. Comparison covers 129,983 segments in both directions, including 19,998 injected known crossings, 19,997 shortened negatives, displaced controls, 8,192 crossings through tiny islands, 8,192 interior exits, off-grid start and end, stationary starts and along-edge regression tests. Maximum nongrazing fraction discrepancy 1.06e-11 or less. Testing exposed instability for starts interpolated on an edge that differ in floating arithmetic by ulps. Near-parallel and endpoint tests now handle these before dividing by a tiny determinant. All 151,928 fully internal edges are tested for rounded collinear paths, stationary and random departure, and arrival contacts. check.c also compares 30,385 explicit versus global calls.

Performance with perf.py on one CPU for 1,000,000 steps of normal coordinate SD 0.18° per axis was 0.045 s over the region and 1.295 s when starts were within a Gaussian SD of 0.03° of random coastline vertices. These timings exclude initialization and creation of input arrays.

Replay with `sh replay.sh` inside a fresh sibling clone. Requires ../../env and the pinned GSHHG archive, source reader, coast.h, shore.h and shore.bin from ../../flapcoastgeo. Only local reads. The common raw polygon source means the tests validate geometry and implementation, without independently validating the mapped coastline.
