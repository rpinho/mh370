# Private check of Armada surface tracks in three grid blocks

Each block uses 25 grid centers from [5i,5i+4] × [5j,5j+4]. Times are UTC. Distances are nautical miles. All results refer to the supplied MH370-CAPTION.net KML snapshots only. They do not measure sonar or AUV effort.

| Block | Observed fixes inside | Interpolated track inside | Nearest interpolated track to center / edge | Nearest ≤5 kt interval to edge |
|---|---:|---:|---:|---:|
| 39,8 | 6 | 27.68 | 0.85 / 0 | 0 |
| 43,8 | 0 | 0 | 8.96 / 2.36 | 16.20 |
| 45,9 | 0 | 0 | 8.26 / 1.67 | 10.81 |

- Armada 78 06 Phase 1 made four apparent visits in (39,8) during February 2025. The eastward crossing on 23 February was mostly at 9.4 kt. Two westward clips on 24 February were near the northern edge, the first only 0.15 nmi. On 25 February the ship approached from the west at 7.61 kt, moved just 0.113 nmi from 07 to 08, then moved 2.70 nmi southwest before leaving southeast at 6.08 kt. This is consistent with station keeping, slow maneuvering or vessel operations. It does not identify any particular operation. Time inside on all four visits totals about 5.11 hours under constant-speed interpolation.
- The two consecutive 07–09 intervals on 25 February are the only ≤5 kt legs inside (39,8), intersecting two of 25 cells. At ≤8 kt this changes to nine cells. Including all speeds yields 15. The grid field oi2526_frac is positive in 18, with a mean of 0.425421. Only 11 of those 18 intersect any reconstructed track. This mismatch cannot test a remote vehicle's swath. No buffer width or detection probability is inferred.
- Both other blocks have zero grid oi2526_frac. The nearest reconstructed tracks are on the same 28 March 2025 Phase 2 northeast transit, at about 21° and 10 kt. The track is consistent with transit on the surrounding hours. No return pattern is apparent there. Armada 86 05 Phase 3 and the November–December 2026 track miss every edge by at least 10.81 nmi.
- KML labels align with travel into a fix. Across 3,258 normal intervals with numeric speeds at both ends, the end label differs by at most 0.101 kt, while 879 start labels differ by over 1 kt. Assigning start labels to outgoing intervals would count 8.40 slow nmi in (39,8), versus 2.81 with calculated speeds. Generic Armada 78 06 is identical to Phase 2 except a newline. Counting it would duplicate all 798 fixes. KML LineStrings repeat the Point coordinates. Four retained tracks give 3,274 distinct timestamps. Seven consecutive unchanged positions remain as time observations.

## Limits and independent checks

- Assumed WGS84 lon/lat. Cell corners are averages of the four surrounding centers in an azimuthal equidistant frame about each block center. The estimated block areas range from 99.73 to 100.26 square nautical miles. I clipped geodesics sampled at ≤0.075 nmi and verified lengths at ≤0.01 nmi. Independent 4,000-sample quadrature per nearby leg within a centered affine approximation gives 27.659, 0 and 0. Short corner clips depend on boundary assumptions.
- I excluded intervals longer than each file's median cadence of 1 or 0.5 hours and never linked missions. The 6-hour gap on 27 February 2025 from 00 to 06 could hide an excursion to (39,8). The shortest WGS84 paths via a common point on the estimated boundary require mean speeds of 8.00, 18.29 and 24.72 kt respectively. The other gaps of 9 and 2 hours are distant. The highest observed interval displacement rate across all files is 14.09 kt. It supplies context only.
- Even consecutive fixes leave room for unobserved turns. For the one-hour intervals starting 19 and 20 on 28 March, a boundary visit to (43,8) and (45,9) respectively would require only 11.19 and 10.52 kt on average, assuming an instantaneous turn. Thus absence of an interpolated crossing does not establish absence. No information on other missions, deployments or sensor status is added.
- Controls precede data processing. An independent axis-aligned slab calculation agrees with polygon intersection on 5,000 random pairs, 5,000 injected crossings and 5,000 displaced controls. The speed consistency test recovers 5,000 synthetic ten-leg sequences and rejects all 5,000 shuffled controls. These are software checks, independent of any classification of vessel activity.

## Reproduction

Frozen KML inputs are from <local>/agy_swarm_1213/mh370_joint_target_pinpoint/data/raw/armada. doc.kml is an area overlay and is unused. Grid input is from work/markgrid/src/raw/master_grid_2x2nm.npz. Only lat_grid, lon_grid and oi2526_frac are used. Run from the repository root on Python 3.14.9.

```sh
shasum -a 256 -c SHA256SUMS
uv venv --python 3.14.9
uv pip install -r requirements.txt
.venv/bin/python audit.py > reproduced.txt
cmp audit.txt reproduced.txt
```
