# Private terminal travel check

**A 2 km cutoff can exclude case 4 trajectories compatible with the tested mechanics.** For case 10, even a generous 5g net upward acceleration cap gives less than 1.18 km across the specified perturbations. Both statements assume a flat, still-air point mass, chart altitude above the contact datum and nonincreasing specific mechanical energy. They do not establish what an actual aircraft could command or survive.

| Last-record estimates | Case 4 | Case 10 |
|---|---:|---:|
| Height m | 147.52 | 344.73 |
| Horizontal speed / downward speed m/s | 307.64 / 59.13 | 245.01 / 215.04 |
| Dive / heading change per second | 10.88° / 2.56° | 41.27° / 0.54° |
| Net upward acceleration m/s² | 7.92 | 13.72 |
| Spatial radius of curvature km | 6.16 | 5.51 |
| Ballistic / constant velocity / constant acceleration travel m | 653 / 768 / 985 | 379 / 393 / 434 |
| Net upward acceleration needed to arrest descent by datum | 1.208g | 6.839g |

These are backward quadratic estimates from three 1 Hz samples. terminal.csv checks 1–8 s secants and longer fits. The continuation examples in the table illustrate model sensitivity.

**Bound.** For height H, downward rate d, speed s and net upward cap a, altitude is at most H−dt+at²/2. If 2aH ≤ d², contact must occur by 2H/(d+√(d²−2aH)). Multiply by √(s²+2gH) for an upper bound on horizontal travel. Otherwise this argument gives no finite deadline. Case 4 at 1g gives 1.121 km. At 1.5g its critical descent angle is 12.14°, just 1.26° steeper than estimated. Case 10 at 5g gives 710 m nominal, 1,175 m rounding up after independently allowing ±5° dive, ±2% speed and ±15 m height. Traces and cap thresholds are in limits.csv. Acceleration limits are conditional assumptions.

**Counterexample.** witness.csv specifies case 4 displacement and derivatives at knots. Linearly interpolate net acceleration and integrate twice. It starts at the estimated terminal velocity and acceleration. Over 1.8 s the transverse force tilts upright from 37.7°, followed by a pullout and seven seconds descending at 0.2 m/s before descent steepens. Peak non-gravitational specific force is 2.48g, versus 2.29g initially. Energy decreases throughout, checked by the extrema of the cubic power on each segment. Displacement is 3.43 km at 11.16 m height, 3.84 km at a 10 m floor and 4.44 km at datum. This aggressive response is hypothetical. No lift, drag, structural, attitude or control envelope was supplied.

Across ±60 chart seconds, the earlier-position to last-record chord spans 12.94–16.42 km and 7.73–13.29 km respectively. Rotating that chord by 1° changes its endpoint by up to 287 or 233 m. phase.csv keeps that effect separate from travel after the record ends.

Run `sh replay.sh` in a private clone with GEO set to Python with NumPy and SciPy if needed. The clean replay verified all five hashes. Tests included 8,192 random threshold checks, 6,956 finite contact cases and independent numerical integration within 0.004 mm of the analytic endpoint. The numerical agreement measures computation only.
