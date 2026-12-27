# Referee report, Round 2: MH370 Study 31 (unified posterior v2)

**Scope.** I read the six named files. I reran the script on a copy outside the study directory: `REPORT.md` came back byte-identical, and the JSON differed only in `elapsed_s`. I then rechecked the ring geometry, BFO likelihoods, C3, four native endpoints and the report tables with separate code. I changed nothing in the study directory.

**Summary.** The numerical defects from Round 1 are fixed. Five of the six MAJOR items are resolved in substance, although MAJOR 6 carries a false label. MAJOR 4 is only partly resolved because the new "upper bound" column is not an upper bound. The remaining problems are in labels, disclosure and wording, and no headline number has to be recomputed.

## MAJOR findings from Round 1

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Arc 7 ring and C4 | **Resolved** (edit 4) | My great-circle segment code matches all 32 offsets to within 0.41 NM: Javanomaly -2.89, Kristensen +15.66, Cambodia -194.35, Dall'Osto & Duncan -2410.3, Coppinger -2080.6. Counts of 10 / 1 / 9 / 2 / 10 are correct. The failed 5000 km bar is disclosed in the amendment and in the C4 row. |
| 2 | C3 | **Resolved** (edit 5) | Worlds are conditioned on non-detection, Bias-Shift is restored, and the Module 2 likelihood is used. Exact search-only accuracy is 35.9% (reported 35.3%). With 4,000 worlds I get 54.3% joint top-1 and 99.1% steep-vs-glide (reported 55.7% and 98.3%). |
| 3 | Table 4.2 | **Resolved** | All 12 rows are present, and the one-burst OCXO columns are like-for-like. A direct 2x2 covariance calculation matches every BFO value to rounding. I compared 445 table cells with the JSON and found no mismatches. |
| 4 | Domain conditioning | **Partly resolved** (edit 1) | The inside-domain fraction and both factors are reported, and the arithmetic is right. The "upper bound" label is wrong. |
| 5 | Glide sink-rate ceiling | **Resolved** (edit 6) | I reproduce +5.378, +0.187 and -0.475. The two-burst preference survives: its 12-row minimum is still +9.5 at a -5000 fpm ceiling, before the search factor. |
| 6 | POD, radius, disclaimer | **Resolved in substance** (edit 2) | I recomputed coverage and POD for endpoints 01, 06, 07 and 24a at both radii, and all agree to within 0.0001. The `COVERED` disclaimer is in the report header. The "published radius" label is false. |

## MINOR findings from Round 1

- **Resolved:** 1 (C2 value 0.0122), 2 (2 SE rule), 3 ("AF447-motivated"), 4 (0.51 pp at uniform `rho = 1`), 5 (calibrated two-burst column), 6 (grid-sum caveat), 8 (Blelly & Marchand at 15 km), 9 (19:41 source and the +2.63 Hz replay mean), 10 (status labels and the stale comment).
- **Partly resolved:** 7. The UWA range is handled, and I confirm 91.4% of its on-arc range is inside the OI 2018 trace. The JIT/IG range is not handled (edit 3).

## Required edits

**1. `BF_uncond_upper` is not an upper bound.**
- It is below `BF_in_domain` in 12 of the 19 non-baseline rows. For example, `glide_45nm` is 4.181 against 4.423, and `sdu_bias_p5Hz` is 0.949 against 1.013.
- The cause is that outside mass is treated as unsearched in both the variant and the baseline. That raises the denominator as well as the numerator.
- Round 1 used the same calculation and the same label, so this error is partly the referee's.
- *Fix:* rename it, for example `BF_uncond (outside mass unsearched)`, and remove "upper bound" from the summary, Section 4.1 and the 19:41 sentence.
- If a true cap is wanted, assume the baseline's outside mass was fully detected. This gives 4.83 for `sdu_bias_m10Hz`, 2.60 for `sdu_bias_m5Hz`, 2.52 for `archive_240hz_10nm`, 1.13 for `1941_shift_p8Hz` and 4.50 for `glide_45nm`.

**2. "Published radius" is false for almost every entry.**
- The source ledger (`PRIOR_ART.md`, Section 7) gives an explicit radius only for Godfrey (30 km). The 15 km values, and the 30 and 50 km values for the boxes, are the study's own choices.
- Godfrey lies outside the native domain, so the 30 km radius is stored but never evaluated. No published radius is therefore used anywhere.
- *Fix:* call it "audit radius", and state Godfrey's result. I find 0% OI 2018 traced coverage within 30 km, so its class stands.
- Also state that endpoints 19, 22a and 24b are `COVERED` by a point-in-polygon test only, with no POD.

**3. JIT/IG (24b) is `COVERED_OI2018` on the strength of one midpoint.** Only **51%** of its 20.6-32.7°S on-arc range is inside the trace, which ends near 26.3°S. Give this figure beside the UWA one, and note that the 10 "covered" entries include two ranges judged at their midpoints.

**4. The ring is not "complete".** The KML line has 502 vertices and is open. It is the eastern branch, from 44.8°N to 43.7°S. All audited points lie east of the satellite, so no class changes. Say "complete eastern branch as published in `doc.kml`".

**5. Finish the C3 disclosure.** The script's search-only pass limit was loosened from `<= 0.25` to `< 0.50`, and Amendment 2 does not say so. The freeze sets no numeric limit, so this breaks no frozen rule, but it must be stated. Also replace "exact" with "same likelihood on a coarser grid". The code comment claims agreement below 0.1 dex, but I find differences up to 0.19 dex (median 0.01), with no effect on accuracy.

**6. Two grids are mixed in the one-burst result.** The same -3000 fpm case appears as +5.249 in Table 4.2 and +5.378 in the ceiling table. The summary then runs from +4.60 (coarse grid) to -0.46 (fine grid). Use +4.73 in that sentence, or explain the difference. Also state that the one-burst joint value against the 45 NM glide is negative in **8 of 12** rows with minimum OCXO.

## Optional improvements

- The `PASS` entries for C1 to C4 are fixed text, so a failed C2, C3 or C4 would still print `PASS`. All four do pass now. Several prose figures (`~91%`, `54.5%`, `0.51 pp`) are also typed in, although those I checked are correct.
- C4's pass test does not check the 0% coverage it reports for the negative controls. I confirmed it from the JSON.
- The study directory is untracked in git, so only local file times support the claim that the freeze came first. Commit it before release.

## Recommendation

The Module 1 results, the reweighted priors, the two-burst preference for steep descent under the stated model, and all 32 endpoint classes can stand, with 24b qualified as in edit 3. Edits 1 to 6 are required before release. They change labels and text only, so a check of the revised wording is enough and no third full review is needed.

VERDICT: ACCEPT_WITH_EDITS
