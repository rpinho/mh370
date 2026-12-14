# Tests and log

Private, 2026-12-13. PLAN.md fixed the sites, data source and geometric probes before inspecting their depth samples. ROBUST.md added explicit subgrid perturbations and untracked depth tests after seeing the initial interpolation. MARGIN.md added the support point and time sensitivity after observing a few center range misses under the alternative slant interpretation.

## What is resolved

setupgrid.py reconstructs the connected 4-neighbor Go Phoenix components and checks counts and centroids. Local coordinates are WGS84 azimuthal equidistant for each fixed site, with line endpoints as in the supplied file. Orthogonal projection of each pixel center gives candidate observer points on the straight segments with directed horizontal range 40–160 m. Geodesic checks agree within 1 mm. Pixel centers, corners and padded shapes are different sets. Rays test the centers only. padding.py tests one additional extreme point per site.

rough.py computes elevation spread and cardinal neighbor slope within geodesic 1 km disks using the actual distance between the native grid centers. Only pairs with both ends in the disk enter. 512 independent random azimuth and area-uniform radius draws at 2–6 km per site supply spatial controls. All 10 target disks complete, 5,086 of 5,120 controls complete. Omitted windows had missing values. No assumption of independent sampled depths. linescan.csv samples each line at ≤5 m spacing only to evaluate the interpolant. The 5 m step confers no measured detail. No crossings on transit or turns were assessed.

## Exact obstruction test on interpolants

Let t run from the target at 0 to the observer's nadir at 1, and z(t) denote elevation along the straight segment in projected coordinates. A line of sight to the target requires observer height H exceeding

    sup_{0<t≤1} [z(t) − (1−t) z(0) − t z(1)] / t.

rays.py splits at every crossed cell edge or triangle diagonal. The numerator is quadratic within each piece. The quotient has the form A/t+B+Ct, whose maximum is an endpoint limit or an interior critical point. For each target choose the best ray, then take the worst target. Full table rays.csv contains 10 sites × 2 views × 3 interpolants × 5 shifts × 3 heights. Distances use the local ellipsoidal geometry. Rays use straight projected chords over ≤160 m. Sound-speed structure, finite beam width, curvature, propagation, vehicle attitude, processing thresholds and frame uncertainty are omitted. No uniform accuracy bound is given by this depth grid.

If an unobserved perturbation is Lipschitz with slope m along a segment of length D, its excess above its endpoint chord is at most 2mDt(1−t). This follows by bounding the two differences from the interior point separately and adding with weights (1−t) and t. A tent attains the bound at the chosen t. blind.py inserts this worst-case term before computing critical heights, independently per ray. On the primary unshifted bilinear model at 20 m height, a residual slope no greater than 0.0564 m/m suffices across sites for at least one clear ray per center under this restricted geometric criterion. There is no evidence actual residual slopes satisfy this limit. The value is a conservative allowable slope, not the true maximum over all spatially correlated multi-ray surfaces.

For a converse example use one center with a sole candidate line. A compact perturbation of amplitude ±5 m with radial shape max(0,1−r²/R²)² has zero derivative at its support boundary. Put the positive lobe on the ray and the negative lobe off it. Both disks fit inside the same projected pixel, miss its center and leave endpoints unchanged. Equal projected area integrals cancel. blind.csv gives the explicit pairs and original sightline clearances. Every one is positive but below 5 m. This is a nonuniqueness construction, not a reconstruction of the native bathymetric sounding process.

## Controls

* 8,192 random planes and interior ridges tested for all three surfaces, with clear and obstructed probes straddling each analytic threshold. 8,190 non-fixed shuffles rejected, two permutation fixed points correctly retained.
* Independent pyproj projection and SciPy sample check at 8,192 random points, 8,189 finite and no equal finite values under a one-position shift. The 4,096 real rays checked with independently coded 1,024-step interpolation per surface agree within 0.009 m on critical heights. A finite-grid lower approximation is expected.
* 8,192 random Lipschitz bounds, tight examples and independent flat-surface limiting cases. The zero-altitude flat budget regression agrees with 69.21462 km of local loops. H=0 is only a horizontal-range benchmark, never a physical observer.
* Replay from a fresh checkout, including all 30,378 mask centers, both views, exact block digests and 95 line profiles. No statistical inference about absence or detection is attempted.
