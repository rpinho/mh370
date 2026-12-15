# Referee record: radioweight

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: How does reweighting the radio channels change the cost ranking?
* Headline: Ratios ≈1.1965/1.2006/1.2006; the ±40 ends are always the extremes
* Numbers rerun: All 36 ratios recomputed from `cost.csv` reproduce `summary.csv`; `validate.py` passes
* Referee notes: `score.py` needs unstaged `twocalls`/`earlierarc`/`allchannels`, so the costs themselves are unverified; "independent reconstruction within 1e-6" needs unstaged `../cbias`

## Referee detail

#### Question
Do seven selected BFO (frequency) readings separate the 17 candidate endpoints along an 80 km stretch of the 7th arc (-40..+40 km), under 7 Hz Gaussian errors with one shared bias that is integrated out (N(0, 25 Hz) prior)?

#### Headline
README.md:3: "The largest frequency likelihood was only 1.20 times the smallest across 17 positions in each wind field" (primary family: timing-only worst-error routes). The sensitivity table (README.md:13-18) and the alternative families (README.md:20: least squares 1.203-1.208, joint 1.209-1.248) back this up.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `score.py` NOT rerun: it imports `../twocalls` (compare.py, calls.csv), `../earlierarc` (earlier.py) and reads `../allchannels/common.csv`. None of these were staged in mh370_w3b. `longwidth/` and `uniformfit/` are present.
- `validate.py` rerun in the copy: `runlocked.py <copy>/radioweight 120 -- venv312/bin/python -B validate.py` gave rc=0. Its asserts pass: 153 rows, worst |err| < 7 (max 5.98), 36 summary rows, timings/seven ratio in (1.196, 1.201). The `../cbias/results.csv` branch could not run because cbias was not staged.
- `shasum -a 256 -c SHA256SUMS`: cost.csv OK, summary.csv OK.
- I recomputed summary.csv from cost.csv. Within each family×weather group, ratio = exp(max cost - min cost). All 36 values reproduce summary.csv. Timings/seven: ERA5 1.1965, R1 1.2006, R2 1.2006. Fixed bias: 1.2295/1.2348/1.2346. Means: 1.2096/1.2137/1.2136. No calls: 1.0953/1.0965/1.0969. bend_speed/seven: 1.2031-1.2078. joint/seven: 1.2095-1.2477. These match README table and text after rounding.
- In all 36 groups the maximum cost (lowest likelihood) is at site -40 and the minimum at +40. So "the ends give the extremes" holds, and plus_vs_minus equals ratio. That ratio is above 1 and favors +40, which matches "ratios above one favor [the positive] end".
- In cost.csv, `seven` and `quad` are identical in every row (max diff 0.0), which is consistent with the 1e-9 agreement claim.

#### Checks done
- I read the code. scalar() is the closed form for marginalizing a shared Gaussian bias (score.py:7-10). matrix() factorizes the 49I+625 covariance. quad integrates over b. controls() runs 4096 planted shared offsets with k=5 and k=7, scrambled permutations and pattern shifts. All of this matches the README description.
- 17 sites × 3 weathers × 3 families = 153 rows, as stated.
- The fixed-bias row uses tau=0, i.e. the bias is fixed at the tarmac-calibration-centered residual offset. That is consistent with the label.

#### Notes/caveats
1. cost.csv cannot be regenerated here. The residuals depend on unstaged twocalls/earlierarc/allchannels: the observed BFO values, the satellite model and the 00:11 terminal check. The headline ratios are verified only as arithmetic on the hash-matched cost.csv.
2. README.md:26: "A separate reconstruction using a different frequency calculation agrees to within 0.000001 in cost" depends on `../cbias/results.csv`, which is not staged. Uncheckable here.
3. The orientation claim ("positive end is northeast") cannot be checked from staged files.
4. Ratios are conditional on post-selected routes that already used the satellite data. The README says this itself (README.md:7, 20-22). The wording "little reason to focus a search on one end" is an interpretation of the ~1.2 likelihood ratio. It is not overclaimed.
5. The README links ../preflight and ../cbias, which are absent from this bundle.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
