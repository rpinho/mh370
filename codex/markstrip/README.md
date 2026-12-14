# A single January trip could fit all ten equipment gaps in a strip model

**Private. No aircraft contact or evidence a survey occurred.** The earlier 30 hours of assumed work made hidden ship turns necessary. That conclusion depends on the workload. One geometric pass over all ten mapped holes plus a 50 m buffer takes 15.12 hours in a simple model. Even returning to each center after every line leaves **11.52 hours** in the January 20 19 UTC to January 23 12 UTC example. Continuous paths with 100 m turn radii and five extra minutes per line leave 10.39 hours. No exceptional ship detour is needed to make those times fit. Navigation records and accepted sensor footprints are still decisive.

## Data and distinction

The original [2022 review, Figure 3](https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf#page=9) and [public imagery product](https://researchdata.edu.au/the-search-flight-images-visualisation/3436437) are the sources for surveygap. See that study for registration limits. gp.blocks and gp.json are its selected Go Phoenix 5 m raster blocks with extraction metadata. All 30,378 connected zero cells in ten marked components were re-extracted. Neither true bottom coverage nor a guarantee of valid pixels follows. The [archived hourly track](https://github.com/trise5631/trise5631.github.io/blob/7526b134208b6ef508f2b0b88752ab18f898e104/phase3.js) is a reconstruction. The January pair and order are selected from the previous markreach study for good timing. They are not a prediction of the operating window.

## Sensitivity

Transit over 129.5856 nautical miles through the ten centroids at 3.665 kn plus three hours overhead leaves 26.642 hours of the assumed 65. Each local frame uses WGS84. One side of a line covers 40 to 160 m, with at least 20% overlap, 250 m at each end to settle and no credit for turns or travel between marks. This hypothetical contiguous strip and 3 kn speed are assumptions. [Manufacturer data for a related vehicle](https://www.kongsberg.com/globalassets/kongsberg-discovery/autonomous-and-uncrewed-solutions/hugin/documents/110-0047668-b-hugin_3000_datasheet.pdf#page=2) give context only. No specific vehicle or sensor assignment is claimed. Actual endurance, pitch, terrain, positioning uncertainty, usable swath, sound speed, slope shadows, current, handling, operational windows and quality requirements are unknown.

| Fixed-order example | Lines | Local path km | Additional min per line | Hours left |
|---|---:|---:|---:|---:|
| One view, center returns | 32 | 69.21 | 5 | +11.52 |
| Two orthogonal views, center returns | 95 | 175.32 | 5 | −12.83 |
| Two views, 25 m turns | 95 | 109.57 | 2 | +3.75 |
| Two views, 50 m turns | 95 | 138.47 | 0 | +1.72 |
| Two views, 50 m turns | 95 | 138.47 | 2 | −1.45 |
| Two views, 100 m turns | 95 | 186.81 | 0 | −6.98 |

Negative margins reject that route only. Even at the assumed 20 min stationary before each endpoint the other 40 min suffice for the two preceding hourly surface chords below 4 kn, under freely chosen speed up to 15 kn. Actual stops are unknown. A second pair at Jan 20 19 UTC and Jan 23 08 UTC has preceding legs below 0.30 kn, still with 5.73 hours left in the simple one-view model. Holding the working strip to 40–100 m makes the disconnected one-view plan 2.58 hours too long under the primary timing. The simpler calculation allows instantaneous heading changes, charging five minutes per line. The curved version explicitly models the turns and charges extra time separately.

The connected extension was added after seeing the center-return results. It joins each line by two tangent circles with a straight segment between, trying both directions and all four turn combinations. Line order is fixed. A reversed line needs the opposite sensor side. The linked paths preserve incoming and outgoing transit directions. The north mode is a local benchmark with free changes at centroids. These are local-plane examples, not global minima or operational plans. Only the linked 160 m outer bound and 50 m padding cases have independent full trajectory checks. See results.csv, paths.csv and the earlier budgets.csv and lines.csv.

## Verification

Run sh replay.sh with Python 3 and the versions in requirements.txt. A separate queue fill and Earth-centered tangent plane reconstruction checks all centers, corners and padded hulls in 240 groups, then removes every line once. All 1,574 deletions break the corresponding padded geometry. Independently reconstructed arc endpoints and directions close within numerical tolerance. The controls include 4,096 injected connections and 4,096 moved endpoints plus 4,096 inside and 4,096 blind-side strip tests. These are numerical checks, not a test of real survey detection rates.
