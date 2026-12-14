# Private Boeing chart precision audit

**The horizontal grid is much finer than ±2 m. Height codes are integer feet, but the archive does not guarantee rounding to nearest.** Treat ±2 m as a conservative sensitivity assumption for digitization. It cannot bound errors in datum, physical simulation, coordinate convention or interpolation. A ±0.5 ft error about the supplied height requires nearest rounding. Reconstruct velocity from shared position errors whenever taking multiple finite differences.

## What is in the archive

The local Boeing ZIP, SHA-256 e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db, is the copy referenced by [the simulation archive article](https://mh370.radiantphysics.com/2018/08/19/end-of-flight-simulations-of-mh370/). That link records provenance only. No external documents were fetched. The ZIP contains ten CSVs dated July 18, 2018. Their four-column header gives time in seconds, X and Y in nautical miles and altitude in feet. Comments are empty, and the only ZIP extra field type is 0x000a. No export precision contract, simulator data type, geographic origin or rounding convention is included. The supplied local [ATSB extract](extract.pdf), printed pages 7–8 of the search and debris update, describes the manufacturer simulations and Figure 6 alignment. It does not document the CSV conversion.

All **15,669 rows** obey the following lattice to floating-point precision, with integers i,j and cosine in degrees.

    Y_nm = 60 i / 2^18
    X_nm = (60 j / 2^17) cos(37 − Y_nm/60)
    Alt_ft = integer

A single nonzero X from case 1 identifies 37° under the candidate angular grid and a 32–42° reference magnitude. This parameter was first noticed during exploratory inspection of early samples. Replay reconstructs it from one example and checks every case. This is consistent with angular quantization but does not prove the internal representation, origin or hemisphere. Maximum X residual is under 3×10⁻¹¹ of a step and Y is exact. Coarser integer sublattices fail because each case has gcd 1 for the changes in each index. Constant cosine fails on 15,659 rows. Opposite latitude slope or a reference offset of 0.1° fails on 15,661. Individual cases are in lattice.csv and alternatives.csv.

The steps are **0.65995–0.67707 m X, 0.423889 m Y and 1 ft height**. If the latent angular pair was rounded once to nearest with exact reference, evaluating the four corners of each cell gives bounds of **0.339 m X and 0.212 m Y**, including latitude dependence. A full step in either direction gives 0.678 m and 0.424 m. Some first Y values are −4.663 m, so imposing a common (0,0) origin without accounting for the stored coordinates could already exceed 2 m.

## Consequence for finite differences

For one-second intervals the error in velocity is eᵢ₊₁−eᵢ. With independent equal-variance position errors, adjacent velocity errors have correlation −½ and nonoverlapping increments are uncorrelated. Neither independence nor an error distribution is established by these files. A sum of eight increments telescopes to two endpoint errors. In 32,768 seeded trials, adjacent correlation was −0.498 and the eight-step sum had 0.998 times the one-step RMS. Independent resampling of increments put 39.3% of sums outside the possible endpoint box. Apply the joint position model first. Intervals eight seconds apart using distinct inputs need not share this adjacent covariance.

The one-second horizontal velocity error bound falls from 5.657 to 0.799 m/s under nearest-grid assumptions. The corresponding height difference error is at most 1 ft/s (60 ft/min). Fixed downward truncation of positive heights also bounds the difference by 1 ft/s because the unknown errors all occupy an interval of width 1 ft, even though absolute errors can exceed 0.5 ft. A symmetric ±1 ft stress allowance permits 120 ft/min and is more permissive than a fixed truncation rule.

The last three samples give a force proxy from the second position difference plus gravity. For smooth motion this is a triangular average of specific-force vectors over two seconds. Its norm is a lower bound on peak specific force. It cannot establish a peak ceiling. Conservative independent boxes give the following enclosures in units of g.

| Case | Recorded proxy | ±2 m and ±0.5 ft | Nearest grid and ±0.5 ft | Nearest grid and ±1 ft |
|---|---:|---:|---:|---:|
| 4 | 2.292 | 1.834–3.091 | 2.151–2.438 | 2.101–2.486 |
| 10 | 2.770 | 2.402–3.439 | 2.645–2.900 | 2.590–2.953 |

Under nearest-grid assumptions a 2.48g cap is inconsistent with case 10 over those two seconds, and case 4 passes this necessary check only. Both are ambiguous with ±2 m. The ±1 ft stress case for case 4 straddles 2.48g by a small margin. Full precision and additional cases are in loads.csv.

Two larger effects deserve care. First, comparing a one-second vertical secant with a centered two-second one at the same row gives peak differences of 870 and 1,350 ft/min for cases 4 and 10. Curvature and the half-second difference in effective time can dominate digitization. Second, the changing X scale matters. Converting longitude increments to local eastward distances on a 60 NM/degree sphere and comparing them with chart X differences gives peak east-speed differences of 0.895 and 0.910 m/s. Replacing the chart cosine with a fixed 37° factor changes some positions by up to 1,272 m across all cases. These are coordinate-convention comparisons, not corrections to the supplied data. See effects.csv.

## Replay

Run `sh replay.sh` in a private clone with GEO set to a Python interpreter with NumPy if overriding the local default. PLAN.md predates analysis at d3f4d17. The replay checks both source hashes and all six outputs. The synthetic controls recovered every injected pair, rejected constant and scrambled latitude factors on all 32,768 controls and demonstrated truncation errors above half a foot on 16,365. The clean replay reproduced all six hashes.
