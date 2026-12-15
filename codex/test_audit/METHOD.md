# Replay and turn geometry

## Independent numerical route

No weatherflight code is imported. The snapshots contain 18 original fixed true track, fixed true heading and fixed ground speed fits at A and control 36, 54 radar-constrained fits at three transition durations and 36 waypoint fits under two speed and margin pairs. We reuse fitted parameters and terminal states. The audit does not optimize, test global optimality or independently reconstruct the terminal glide.

Time increases from 19:00 UTC March 7, 2014. The weather axes begin at 18:00 UTC and use six-hour intervals. We interpolate manually across time, latitude and longitude. Speed of sound is sqrt(401.87 T) m/s with T in kelvin. A fixed heading adds the wind to the air vector. Fixed ground track cancels transverse wind by modifying heading. Classical fourth-order Runge–Kutta steps of at most 10 s move backward in time using height-adjusted WGS84 curvature. Products [R1](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html) and [R2](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis2.html) use the same project source snapshots.

Satellite ECEF positions are evaluated from the published cubic Hermite endpoint data using polynomial basis functions. The burst timing offset in microseconds is 2×10⁶ times the two slant distances in metres divided by 299,792,458 m/s, minus 495,679 μs. Burst frequency offset in hertz uses centered ±0.1 s finite differences of range, with the nominal correction geometrically subtracted from the aircraft leg. Uplink and downlink scale factors are 1,646,652,500 and 3,615,152,500 Hz divided by light speed. Add 150 Hz and the epoch-specific combined correction in Ashton Table 9. Residuals are prediction minus observation. The rounded reference aircraft states use 10 km altitude. The calculations share published constants and model conventions, including a level aircraft, reception epochs and the approximation for call channels.

## Upper bound on progress in a given direction

Let e be a fixed unit vector in Earth-fixed Cartesian coordinates. Assume surface speed ≤V and the direction of the moving surface tangent changes no faster than ω radians/s. The direction constraint must hold through any slow interval. Let θ be the angle from e to the terminal surface velocity. At time s before arrival the maximum speed projected onto e is at most

    V max(0, cos(max(0, θ − ωs))).

This even permits stopping to avoid negative progress. For a leg of duration T ≥ θ/ω, integrating gives

    attainable projection ≤ V [T − (θ − sin(min(θ, π/2))) / ω].

The calculation uses the fitted final course as the surface tangent. At 11.47 km, differing east and north curvature scale factors change that direction by under 0.001°. The effect is immaterial to the highlighted multi-mile deficits. The radar-only test points e along the surface ECEF chord from the nominal radar fix to the fitted 18:39 position, allowing the full radar error radius along e. The frozen waypoint variant uses the second-leg chord. For the 550 kt fixed track examples the latter angles are 110.69° at A and 121.42° for control 36. The fixed waypoint requires speed caps at least 564.3 and 567.2 kt at 3°/s. Slack is upper bound minus required projection.

## Allowing every 18:28 waypoint

Use a single test direction e along the originally fitted second-leg chord. This direction remains fixed as the waypoint varies. Write P for the nominal surface radar fix, U its unit outward normal, d the surface ECEF displacement to the unknown 18:28 point, D the first-leg speed distance plus radar error radius, and R = a(1−e²) the minimum WGS84 curvature radius, where e² here denotes squared eccentricity.

1. The chord satisfies |d| ≤ D. The ellipsoid equation gives −D²/(2R) ≤ U·d ≤ 0. Indeed for M = diag(1/a²,1/a²,1/b²), expansion gives U·d = −dᵀMd/(2|MP|), where |MP| ≥ 1/a and the largest eigenvalue is 1/b².
2. Across a surface geodesic of length ≤ D the normal changes by at most D/R. At height h the displacement from P+hU therefore differs from d by at most c = hD/R.
3. Let the satellite relative to P+hU be Lq with |q|=1. The 12,480−58 μs lower timing limit implies a minimum aircraft slant distance m after subtracting the ground-station range. Squaring the range inequality gives q·d ≤ [L²+(D+c)²−m²]/(2L)+c. Dropping the other timing limit only enlarges the feasible set.
4. Project q and e onto the local tangent plane. Give both constraints the most favorable allowed vertical component independently. The remaining problem maximizes a linear function on a disk of radius D cut by a half-plane. Use the unconstrained disk maximizer if it passes, otherwise the better end of the cut chord. Subtract this upper bound on e·d from the projection of the entire radar-to-call chord. This gives a lower bound on required second-leg projection.
5. For unknown altitude from 0 to 13 km, testing just the lower timing constraint at sea level is conservative. The satellite range decreases with height throughout the ball. projection.py checks this using the same normal bound. The separate radar-only result is independent of the timing observation.

verify.py samples 131,040 polar grid points for each cap and height combination and checks all retained points against the bound for every tested direction. A grid test is an implementation check. The inequality provides the continuous bound. Reported numerical precision is for replay, not flight accuracy. No statistical confidence level is assigned.
