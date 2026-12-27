# Referee report: MH370 Study 31 (unified posterior v2)

**Scope.** I read the five named files, the Wave 2 code, the residual generator (`forward.py`), and the Section 7 source list. I ran the script on a copy outside the study directory: it reproduced the JSON exactly, apart from `elapsed_s`. I recomputed the main quantities with separate code. I changed nothing in the study directory.

**Summary.** The copula, the trajectory reweighting and the two-burst likelihood are correct. The endpoint audit uses a cut-off arc and gets at least one endpoint badly wrong. C3 does not simulate what it claims, C4 passes only because of the cut-off arc, and two rows of the BFO table do not match the JSON.

## 1. Copula miss integral: correct

- **Formula and marginals:** the integrand matches the freeze, and single-pass pixels are unchanged by `rho`.
- **Accuracy:** compared with dense integration and the multivariate normal CDF, the relative error is below 4e-9 for `rho <= 0.5` and about 1.5e-5 at `rho = 0.75`. This is negligible here.
- **Limits:** `rho = 0` and `rho = 1` are separate code branches, so C2's limit checks never test the quadrature. At `rho = 0.95` the 32-node rule is off by 2 to 6% in cases with high POD on every pass. No reported result uses that value.

## 2. Trajectory reweighting: signs and sigmas correct

- **Sign:** residuals are (predicted - observed) / sigma, so subtracting `12/4.3` for 240 to 252 Hz is right. The opposite sign would give a mean of 32.12°S instead of 36.29°S.
- **Other variants:** my recomputation matches every 19:41 shift, the 19:41 drop, all four SDU shifts and the fuel-gate case, in both mean and ESS. The 7.0 Hz sigma for the 23:14 call is applied correctly.
- **Problem:** the search Bayes factors built on these priors are conditional on 32-40°S (MAJOR 4).

## 3. Final-descent BFO likelihood: algebra correct, claims too strong

- **Two bursts:** the sum/difference variances, zero covariance and unit Jacobian are correct. A direct 2x2 covariance calculation matches all 24 two-burst values.
- **OCXO:** the positive sign and the 12.90 Hz drop over 8 s are correct.
- **Joint combination:** subtracting `log10(BF_search)` is correct if the two data sets are independent given the hypothesis.
- **Single burst:** the "cal OCXO" column compares steep descent with zero OCXO against glide with +161.6 Hz. The like-for-like values differ by at most 0.11 dex, so this is a labelling fault.

## 4. Controls

| Control | Finding |
|---|---|
| C1 | Valid. Differences are about 1e-15 or smaller. |
| C2 | Valid as a code check. It simulates from the model it tests, so it is not evidence about AF447. |
| C3 | Not valid as described (MAJOR 2). |
| C4 | The positive control is valid. The negative control and its amendment are not (MAJOR 1). |

## 5. Report versus JSON

I compared Tables 3.2, 4.1, 4.2 and Section 5 with the JSON by script, and the Section 3.1 and summary figures by hand. The mismatches are in Table 4.2 (MAJOR 3), plus one C2 value (MINOR 1).

## Findings

### FATAL

None. The core posterior and the two-burst direction survive.

### MAJOR

**1. The arc is cut at 15.3°S, which corrupts the endpoint audit and C4.** `load_arc_full` drops every arc point north of 15°S, but `doc.kml` contains the ring up to about 44.8°N. The report does not flag the effect on endpoint classes. Against the full ring:

| ID | Endpoint | Reported offset | Full-ring offset | Consequence |
|---|---|---:|---:|---|
| 25 | Javanomaly | -427.3 NM, `OFF_ARC_FAR` | **-2.9 NM** | It is on the arc; should be `UNSEARCHED_NEAR_ARC` |
| 27a | Kristensen | +116.0 NM, `OUTSIDE_SEARCHED_CORRIDOR` | **+15.7 NM** | Should be `UNSEARCHED_NEAR_ARC` |
| 28 | Cambodia | -1649.1 NM | **-194.4 NM (360 km)** | Class stands, distance is wrong |
| 26 | Dall'Osto & Duncan | -2640.3 NM | -2410.3 NM | Class stands |
| 27b | Coppinger | -2325.7 NM | -2080.6 NM | Class stands |

The C4 negative control therefore fails both the original 5000 km threshold and the amended 2500 km one. The amendment blames mental arithmetic, but the distance it accepted is an artifact of the cut. The statement that no classifications were affected cannot stand.

*Required:* use the full ring, or label offsets "southern segment only" and stop using them to classify northern points. Correct the summary counts (near-arc becomes 8, outside or far becomes 11), withdraw Amendment 1's explanation, and disclose the C4 failure.

**2. C3 does not simulate empty-search worlds, and its 16.7% result is an artifact.**
- `true_p_miss` is never used, so worlds are not conditioned on non-detection. The search-only pick is always `glide_45nm`, so its accuracy is just how often that hypothesis was planted.
- With proper conditioning, search-only accuracy is about **36.7%**, not 16.7%. That fails the script's own `<= 0.25` pass rule. "Non-diagnostic" is wrong; "weakly diagnostic", the freeze's wording, is right.
- The BFO step uses a hand-set 13.5 Hz threshold and a 3.9 nat penalty, not the study's likelihood. The planted steep and glide ranges do not overlap, so 100% separation is nearly built in.
- With the real likelihood and the frozen kinematic ranges, I get 98 to 99% separation, so the qualitative claim survives.
- Joint top-1 accuracy is only **28.7%** in the JSON, and the report omits it. BFO data cannot tell the steep-descent hypotheses apart.
- The frozen Bias-Shift hypothesis was replaced by `1941_dropped` without an amendment.

*Required:* rerun with conditioning and the real likelihood, report top-1 accuracy, and amend the freeze.

**3. Table 4.2 has values that do not match the JSON and omits the least favorable rows.**

| Row (`sigma_BFO`, `sigma_df0`) | Column | Report | JSON |
|---|---|---:|---:|
| 10, 1.52 | 1-burst, cal OCXO | +76.33 | **+72.20** |
| 10, 30 | 2-burst | +34.50 | **+34.85** |
| 10, 30 | Joint vs 25 NM | +34.13 | **+34.48** |
| 10, 30 | Joint vs 45 NM | +33.85 | **+34.20** |
| 10, 30 | 1-burst, min OCXO | -0.12 | **-0.08** |
| 10, 30 | 1-burst joint vs 45 NM | -0.77 | **-0.72** |
| 10, 30 | 1-burst, cal OCXO | +5.95 | **+7.76** |

- The frozen `sigma_BFO = 20 Hz` rows were computed but left out without comment. The joint two-burst minimum is **+9.99**, not the stated +33.9.
- The claim that glide becomes competitive only if `sigma_df0 >= 15 Hz` is false. At `sigma_BFO = 20 Hz` and `sigma_df0 = 1.52 Hz`, the one-burst joint value already favors glide (-0.21 vs 25 NM, -0.49 vs 45 NM).

*Required:* generate the table from the JSON, show all 12 rows, and correct the range and the "only" claim.

**4. `BF_search` ignores trajectory mass outside 32-40°S.** Each prior is renormalized inside the domain, and the excluded share is not reported. That share is 45.2% for `sdu_bias_m10Hz`, 19.0% for `sdu_bias_m5Hz` and 18.1% for the 240 Hz case. If the outside mass is treated as unsearched, which is an upper bound because OI 2018 covered some of it, the factors change:

| Variant | Reported | Upper bound |
|---|---:|---:|
| `sdu_bias_m10Hz` | 1.256x | 4.49x |
| `sdu_bias_m5Hz` | 1.058x | 2.42x |
| `archive_240hz_10nm` | 1.046x | 2.34x |
| `1941_shift_p8Hz` | 1.000x | 1.05x |

A -10 Hz bias could therefore rival the 45 NM glide. *Required:* add the inside-domain fraction, label the factor as conditional, and give bounds.

**5. The one-burst steep preference depends on the glide sink-rate limit.** Without OCXO, +182 Hz needs about -4,250 fpm, just beyond the frozen -3,000 fpm limit. On a fine grid at 4.3/1.52 Hz, `log10 BF` falls from +5.4 to **+0.2** at a -4,000 fpm limit and to **-0.5** at -5,000 fpm. *Required:* disclose this beside the +4.60 to +4.89 claim.

**6. Frozen endpoint outputs are missing.** The freeze requires calibrated POD per endpoint and use of published radii. No POD is output, and `rad_km` is never used. "COVERED" therefore means imaged or traced, not cleared. *Required:* add both, or amend the freeze and state this limit next to the Ulich & Bodin and Hardy results.

### MINOR

1. C2 at `rho = 0.50` is 0.01219, which rounds to 0.0122. The report repeats the freeze's 0.0124.
2. The C2 code allows `z < 2.5`, while the freeze says 2 SE. The result (1.07) passes both.
3. "AF447-calibrated" is unsupported, since no `rho` is fitted to AF447 data. Use "AF447-motivated".
4. The `< 0.3 pp` headline holds for `rho <= 0.75`. At uniform `rho = 1` the 25 NM shift is 0.51 pp.
5. Zero OCXO is not always a conservative lower bound. At 4.3/30 Hz the two-burst value is 174.1 with zero OCXO and 163.2 with calibrated OCXO. Report the calibrated two-burst column.
6. Likelihoods called "exact" are grid sums. An 8x finer grid moves 387.5 to 388.9. Values this large also reflect Gaussian tails and should not be read as literal odds.
7. Several published ranges are audited at one point. The JIT/IG range of 20.6-32.7°S is reduced to 26.65°S. For UWA, about 91% of the on-arc range is inside the OI 2018 traced area, which would be a better statistic than the midpoint.
8. For Blelly & Marchand, the 0% ATSB and OI 2018 figures apply only within 5 km. Within 15 km they are 6.3% and 4.7%, and total coverage is 54.5%.
9. The "unexplained 6-8 Hz" 19:41 residual is not what this replay shows: its weighted mean is +2.6 Hz. Cite the source of the larger figure.
10. Some status labels differ from the frozen list, and a code comment describes a 5 km ring check that does not exist.

## Recommendation

The Module 1 results, the reweighted priors and the two-burst preference for steep descent under the stated model can stand. The endpoint classifications, C3, C4 and Table 4.2 cannot stand as written. All six MAJOR items must be fixed, and the changed sections re-refereed, before any release.

VERDICT: ACCEPT_WITH_EDITS
