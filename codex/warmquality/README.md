# Image quality around 399 simulated water contacts

**None of the 399 center windows or 3,192 matched neighbors tripped the [original](../native_ref/README.md) flatness, clipping, dark-patch or stripe screens.** The 25 × 25 windows overlap across locations. All 399 parent footprints form only three connected groups. A more permissive stripe cutoff of 15 instead of 30 flags two centers and ten neighbors. No window shows a row or column step meeting the additional 30-level screen.

## Two overlapping neighbors show low contrast

Two neighboring windows on the left-turn branch have a median absolute adjacent difference of 3. Row 16 at offset (+32, 0) and row 214 at (0, +32) share 360 of 625 pixels. Offsets run east and south. Their medians are 240 and 242, and no pixels in either window are saturated. Among eleven windows at median brightness 235 or higher the typical adjacent difference is 7. Moving the contrast cutoff to 2 flags none and moving it to 5 flags seven neighbors. No center reaches even that looser threshold. Across the 729 ways to move all members of each footprint group together to one of the nine offsets, 162 select one low-contrast window and none select two. These frequencies are descriptive because offsets need not be exchangeable.

The [previous 284-pixel patch](../darkcontext/README.md) shares no pixels with any of the 399 parent images. The nearest simulated point is 1,754 m from its nearest pixel. The two smooth windows are over 4 km from it. All 606 pixels shared with the wider context image agree. At thresholds of 80, 100 and 120 the largest eight-connected dark areas across the new footprints contain two, five and eleven pixels.

A follow-up using the [independent depth grid](../depthcontext/README.md) gives slopes of 7.94° and 4.98° at the two smooth windows. Moving each estimate by up to one grid cell gives ranges of 0.83–14.42° and 0.90–12.10°. The earlier steep patch measures 24.08° by the same method. One depth cell spans nearly the entire width of a test window. Terrain, acquisition and image processing remain possible explanations for low contrast. Nothing here measures the visibility of wreckage.

## How the tests fail

* The original stripe screen caught 4,083 of 4,096 aligned bars darkened by 60 units on matched backgrounds. A displacement of four pixels beyond its tested offsets reduced that count to 12.
* A median signed step of at least 30 levels, with 20 of 25 increments in the same direction, caught all 4,096 planted 60-level aligned steps on matched backgrounds. It missed every diagonal step and flagged 50 scrambled steps. Raising the sign requirement to 23 reduced that scrambled count to zero, although one and two synthetic shuffled cases still passed across two seeds.
* Low adjacent contrast alone flags shuffled blurred noise. The [added test](ADDENDUM.md) also requires a ratio of adjacent difference to median absolute deviation of 0.75 or less. This retains only row 16 at the cutoff. On matched backgrounds it caught 3,772 of 4,096 blur injections with Gaussian sigma 2 pixels and none of the corresponding shuffled examples. Constant regions also pass, so this cannot identify blur by itself.

Run `sh replay.sh` with NumPy, SciPy and pyproj beside warmnative, darkcontext and depthcontext. The [original tests](check.py) differ from native_ref only in file paths, hashes and sample count. See [plan](PLAN.md), [additional checks](quality.py), [terrain comparison](terrain.py), [window metrics](checks.csv), [extended metrics](extra.csv) and the [input imagery](../warmnative/README.md).

Derived from Geoscience Australia MH370 [Phase 1](https://pid.geoscience.gov.au/dataset/ga/122551) and [Phase 2](https://doi.org/10.4225/25/5b0cd3b139def), Governments of Australia, Malaysia and the People's Republic of China, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
