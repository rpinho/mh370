# Referee record: deadline

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release; rerun once with its sibling inputs under Amendment 1)

The first referee run failed it only because the helper it imports, `../timing/timing.py`, wasn't staged ([`appeal_1215_omitted_w5.md`](../referee/appeal_1215_omitted_w5.md)). The rerun added `../timing` and `../navigation` and got byte-identical results ([`appeal_1215_deadline.md`](../referee/appeal_1215_deadline.md)).

* Question: Suppose the missing in-flight entertainment (IFE) log-on expected at about 00:21:06 UTC means impact came first. Could the aircraft still have reached each probe site from the second-burst (R1200, 00:19:37.443) locus in the remaining 88.557 s?
* Headline: Under the reference motion (10 km, 180°, 473 kt), the straight-line minimum average ground speeds are A 566, B 538, C 706, W 882 and SE 996 kt. A and B exceed an illustrative 500 kt ceiling, but a −1σ timing shift brings them under it (416 and 388 kt). Reaching sea level requires an average sink of at least 20,923 ft/min. The point estimates do not rule areas in or out.
* Numbers rerun: `bounds.py` rerun in `_scratch_r2/work/deadline` (0.8 s). `minimum.csv` is byte-identical, all 135 rows, max abs diff 0. Every report-table value, plus 88.557 s, 12.30 NM, 587 m and 20,923 ft/min, checked against the rerun. An independent grid scan of the locus (±3° latitude, 0.01° step) confirms that `nearest()` finds the global minimum to within 0.005 NM for all 15 probe × timing cases.
* Referee notes: The opening claim that "all our long-glide examples" are still airborne at 00:21:06 can't be checked: no glide examples are in any staged folder. The A/B speed exceedance depends on starting height and on the approximate 00:21:06 time. Probe C has undocumented coordinates, and A/B are not tied to the named probes in the report. No SHA256SUMS/INPUTS.

## Referee detail

**What was checked**
- The code (`bounds.py`) imports `Case`, `pair`, `nearest`, `sites` and `save` from `../timing/timing.py`. For each of 5 probes × 3 starting altitudes (5, 10, 11.5 km) × 3 tracks (135/180/225°) × timing z ∈ {−1, 0, +1}, it finds the minimum geodesic distance from the second-burst position on the two-burst locus. It then divides by 88.557 s (= 00:21:06 − 00:19:37.443). That makes 135 rows, matching the text.
- Rerun output is byte-identical to the committed `minimum.csv`. The `pair(-35)` helper reproduces `../timing/cases.csv` (lon 92.83694, h2 9,412.8 m, conditional σ 35.516 μs), so the imported helper matches the timing study's own results.
- Report table (10 km, 180°): A 13.93/566/416, B 13.24/538/388, C 17.38/706/556, W 21.70/882/732, SE 24.50/996/1,146. All match `minimum.csv` after rounding. Also checked: 500 kt × 88.557 s = 12.30 NM, sink over 8.027 s = 587 m, 9,412.8 m / 88.557 s = 20,923 ft/min.
- Minimizer check: a brute-force latitude scan gives the same minima as `nearest()` (differences ≤ 0.005 NM). The bounded ±1° search is not stuck at a local minimum or at a bound.

**Caveats a reader needs**
1. **The motivating claim can't be checked.** The report says "All of our long-glide examples still have the aircraft airborne then" and, in bold, "all those examples fail". It also refers to "the recovered glide examples". None of these examples is in `deadline/`, `../timing` or `../navigation`. `navigation/descent.csv` is a reachability grid, not glide trajectories. That statement is unsupported by the files here. The conditional logic is trivially valid; whether the examples really are airborne at 00:21:06 is not shown.
2. **"A and B exceed the 500 kt ceiling under the nominal reconstruction" holds only for the 10 km reference motion (and 11.5 km).** At a 5 km starting height the nominal speeds are A 468–482 kt and B 440–453 kt, both under 500 kt. C falls under 500 kt at 5 km with −1σ (458–471 kt). The table's footing (10 km, 180°, 473 kt, 14,400 ft/min) should be stated next to that sentence. Speed and sink in the grid are fixed at 473 kt / 14,400 ft/min; only height, track and timing vary.
3. **The deadline itself is soft.** The report itself says 00:21:06 is "about". The A/B result flips if the true deadline is a little later. At 500 kt, A needs 100.3 s (deadline ≈ 00:21:17.8) and B needs 95.3 s (≈ 00:21:12.8). A 7–12 s later expected log-on removes the nominal exceedance, which is a similar effect to the ±1σ timing shift. Receive timestamps are used as event times with no propagation or scheduling allowance, as the report says.
4. **The ±1σ asymmetry is direction-specific.** "−1σ" lowers the inward probes (A, B, C, W) but raises SE (996 → 1,146 kt). Both z = ±1 are in the CSV. The table shows only −1σ, which is the favourable direction for A/B.
5. **Probe identities.** In code, A = `north` (34.81045°S 92.69278°E) and B = `north2` (34.81773°S 92.70389°E) from timing.py. C = (34.78569°S, 92.62271°E) appears only in `bounds.py`, and no source or coordinates are given in the report. The report should list probe coordinates.
6. **Physical idealisations, acknowledged.** The bound is a straight-line, no-wind, instantaneous-turn, ground-speed minimum. The 500 kt figure is illustrative. The required 20,923 ft/min mean sink is reported but not used to rule anything out. The wording ("No conclusion about actual aircraft capability follows", "do not rule entire areas in or out", "no probability assigned") is suitably limited.
7. **Sources and inputs.** The ATSB page-14 citation for the 00:21:06 expectation, and the other cited timestamps, were not checked (no network). The study has no SHA256SUMS or INPUTS manifest, so input integrity rests on the staged copies of `../timing` (only `timing.py` is actually used; `bounds.py` reads no data files).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):



Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
