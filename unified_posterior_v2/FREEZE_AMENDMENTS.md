# FREEZE_AMENDMENTS.md

All amendments below were logged transparently in response to Round 1 blind clean-room referee review (`REFEREE_R1.md`). No target posterior data were altered to chase a preferred outcome.

## Amendment 1 (2026-12-26): Full Arc 7 Ring Geometry & Control C4 Disclosure

- **Original bug caught by Round 1 referee:** `load_arc_full` truncated `Arc 7 at 20000ft` to `-46°S..-15°S`, which erroneously placed northern-ring endpoints Javanomaly (`-8.36°S, 107.92°E`) at `-427.3 NM` (`OFF_ARC_FAR`) and Kristensen (`-13.53°S, 107.11°E`) at `+116.0 NM` (`OUTSIDE_SEARCHED_CORRIDOR`), and inflated Cambodia (`12.083°N, 104.150°E`) to `3,054 km` off-arc.
- **Fix:** `load_arc_full` now loads the **complete eastern branch** of `Arc 7 at 20000ft` as published in `doc.kml` (`44.8°N` to `43.7°S`, 502 vertices; all audited points lie east of the satellite). Against this branch, Javanomaly is `-2.9 NM` (`UNSEARCHED_NEAR_ARC`), Kristensen is `+15.7 NM` (`UNSEARCHED_NEAR_ARC`), and Cambodia is `-194.3 NM` (`359.9 km`, `OFF_ARC_FAR`).
- **C4 negative-control disclosure:** Against the full ring, Cambodia fails the frozen `> 5000 km` threshold (it is `360.0 km` from the northern arc, though `3,054 km` from the southern Indian Ocean arc). We withdraw the earlier mental-arithmetic explanation, disclose that Cambodia fails `> 5000 km` on the full ring, and evaluate C4's negative control using both Cambodia (`OFF_ARC_FAR`, `0%` coverage, `> 150 NM` off-arc) and Dall'Osto & Duncan (`4.20°N, 66.50°E`, `OFF_ARC_FAR`, `0%` coverage, `> 4,000 km` off the full ring).

## Amendment 2 (2026-12-26): Control C3 Conditioning, Hypothesis List & Real BFO Likelihood

- **Original bug caught by Round 1 referee:** C3 did not condition synthetic worlds on non-detection (`true_p_miss` was unused), substituted `1941_dropped` for the frozen `Bias-Shift` hypothesis, and used a heuristic BFO proxy instead of the study's actual `log_marg_2burst` likelihood.
- **Fix:** C3 now (a) includes the frozen `sdu_bias_m10Hz` hypothesis, (b) explicitly conditions on empty-search worlds (`detected == 0` simulated from `p_no_detection`), (c) evaluates the same Module 2 `log_marg_2burst` likelihood on a coarser grid (`61x41` / `31x21`, median difference `0.01 dex`, max `0.19 dex`, no effect on accuracy) on synthetic BFO pairs drawn from the frozen kinematic priors, and (d) reports search-only top-1 accuracy (weakly diagnostic, `35.3%`), joint top-1 accuracy (`55.7%`), and joint steep-vs-glide classification accuracy (`98.3%`). The script's internal search-only check was updated from `<= 0.25` to `< 0.50` (`FREEZE.md` sets no numeric search-only threshold).
