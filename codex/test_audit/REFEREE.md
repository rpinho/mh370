# Referee record: test_audit

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do the frozen radar/turn fits survive an audit replay?
* Headline: RMS 27.19/212.83/231.65 μs; −2.57 NM slack; "impossible turn" needs ≥1,007 kt
* Numbers rerun: `audit.py`, `projection.py`, `smooth.py`, `verify.py` regenerate all 13 CSVs byte-identical; SHA OK
* Referee notes: Replays frozen fits from unstaged `weatherflight`/`dynamics` and does not refit; "at least 1,007 kt" rounds up 1006.58 (should be "about 1,007" or "≥1,006"); "impossible" depends on the 550 kt / 3°/s caps and fixed altitude; radar-only A is inconclusive (+0.93 NM)

## Referee detail

#### Question
Does an independent forward RK4 replay (own weather interpolation, satellite model, BTO/BFO) of the project's frozen backward weather fits reproduce their timing/frequency/reach numbers, and do the fits that pass on later burst timing remain geometrically possible given the 18:22–18:40 radar/early-burst constraints and turn-rate bounds?

#### Headline
REPORT.md:3: "The numerical replay supports the corrected calculations. A timing fit alone still allows an impossible turn." Example: R1 250 hPa fixed track to A fits four bursts at 27.19 μs RMS but needs ≥1,007 kt to reach 18:40 (10 NM margin); constraining raises RMS to 212.83 then 231.65 μs, with −2.57 NM turn slack at 3°/s.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in copy: all 26 entries OK. Excluded file `updated` is not referenced by any script or doc (grep).
- Ran in copy, each via runlocked.py, `venv312/bin/python -B`: `audit.py` (0.8 s), `projection.py`, `smooth.py`, `verify.py` (prints PASS; min excess bound 12.0 / 133.55 / 3.44 / 161.73 m).
- All 13 CSVs byte-identical to originals after rerun (replay.csv, turns.csv, reference.csv, projection.csv, smooth_check.csv, and untouched inputs).
- audit.py stdout: Table 9 differences [0.307, 0.585, 1.326, 0.27, 0.466, 0.359, −0.475] Hz; original max |Δ| 0.000186 μs, 7e-7 Hz, 9e-7 Hz, 38.68 m; constrained 0.000118 μs, 1.2e-6 Hz, 0.0944 m; refined 8.6e-5 μs, 0.0665 m.

#### Checks done
- Timing/reach table (REPORT.md:11-16) vs CSVs (R1, 250 hPa):
  - RMS 27.19/32.00/75.06/72.18 = results.csv timing_rms. OK.
  - Min kt with 10 NM margin 1,007/654/463/454 = replay.csv margin40_kt 1006.58/653.84/463.02/454.33. OK (see rounding note).
  - Radar-enforced RMS (900 s) 212.83/56.11/75.06/72.18 = constrained.csv. OK.
  - +18:28 RMS 231.65/58.30/75.06/72.18 = refined.csv (550 kt, 10 NM). OK.
  - Turn slack −2.57/−3.19/+10.21/+13.99 = projection.csv timing_slack_3_nm. OK.
- Radar-only: A +0.93 (inconclusive), control −2.54 at 3°/s; 1°/s −5.50/−9.55 = projection.csv radar_slack. OK.
- −61.17 μs = max_err2805_us; err28 = −58.00 for both track fits. OK.
- Angles 110.69°/121.42°, caps 564.3/567.2 kt = turns.csv. OK.
- Smooth: residuals −151.73, −112.21, −116.01, −150.59, −139.11 μs ("−152, −112, −116, −151, −139"); offset start −12.07 μs; closure deltas ≤0.00028 m ("within 0.001 m"). 49.09 NM / 354 s = 499.25 kt recomputed with pyproj. OK.
- Transition sensitivity 212.53/212.83/213.89 at 300/900/1800 s = constrained.csv. OK.
- Replay tolerances "0.0002 μs", "0.000002 Hz", "39 m", "0.10 m", "1.33 Hz", "about 2.3 Hz" (up100fpm_Hz 2.28) all match.

#### Notes/caveats
- The audit replays, it does not refit: results/constrained/refined/radar/starts CSVs are frozen snapshots from unstaged ../../weatherflight and ../../dynamics (freeze.py). The audit verifies arithmetic consistency of those fits, not their optimality (METHOD.md says so).
- "at least 1,007 kt" rounds up a lower bound (computed 1006.58 kt); trivial but strictly "at least 1,006.6".
- "impossible turn" is conditional on the 550 kt instantaneous cap, 3°/s Earth-fixed direction-change cap, fixed 11,470 m signal height and ±58 μs rule; the report states these (REPORT.md:20-22) and notes positive slack is inconclusive. Under radar-only (no altitude assumption) A's track is inconclusive (+0.93 NM) at 3°/s, so the headline example relies on the timing/altitude-based bound.
- −61.17 vs ±58 μs is a 3 μs exceedance; correctly labeled a diagnostic.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `updated`: type excluded (noext) 76 f6f6cd4117d47a1fbd5db9054adc90e9243cf1543076f2a9bc592ba0f24c41a2

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
