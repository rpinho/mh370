# Referee record: singleradio

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can a single radio solution satisfy both final bursts and fuel?
* Headline: Example −28.87 vs +3.19 Hz, both within 58 μs; 150/250 kg fuel results
* Numbers rerun: `compare.py` regenerates byte-identical; example, count table and minimum deductions 222.4/203.1 kg reproduce from CSVs
* Referee notes: Radio scripts need unstaged `joint_ref`/`singlefuel`; the 250 kg allowance was chosen after seeing the results (README admits this)

## Referee detail

#### Question
Can a descent caused by an early first-engine failure escape detection in the 00:10:59.928 BFO/BTO? Specifically, if the descent ended before the measurement, how large is the residual frequency signature? Separately, how do coupled single-engine states fare against the radio tolerances and a thrust/fuel check?

#### Headline
README.md:3: "A descent that has already ended can leave very little frequency signature." Illustrative case: a 9,000 ft/300 s descent gives -28.87 Hz if the first failure was 600 s before the last, vs +3.19 Hz if it was 900 s before. Both are within the 58 us timing check. Sensitivity is about 3.51 Hz per m/s of sink. In the mechanical/fuel join, none of 1,920 variants passes with at most 150 kg fuel deduction. At 250 kg, 6 nominal and 18 other-law matches pass, all with a 60 s duration.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- check.py, match.py and braking.py were NOT rerun. They `chdir('../joint_ref')` and import its radio module and residuals.csv, and run.sh also `cmp`s against `../singlefuel/`. Neither folder was staged.
- `runlocked.py <copy>/singleradio 120 -- sh -c "venv312/bin/python -B compare.py > /tmp/groupD_compared.txt"` gave rc=0. Output is BYTE-IDENTICAL to compared.txt.
- `shasum -a 256 -c SHA256SUMS`: all 16 entries OK.
- Recomputed from staged result files:
  - examples.csv R1_tas,300 s,0 kt,linear: lead 600 gives -28.8721 Hz with delay -10.54 us. Lead 900 gives 3.185 Hz with delay -7.06 us. Both are within 58 us. Matches README.md:3.
  - result.txt: R1_tas 3.5053 Hz/(m/s), i.e. "3.51". OK.
  - Table (README.md:9-14) recomputed from joint.csv + states.csv as (n, within 58 us, also 7 Hz, also 14 Hz):
    - 600/orig: 20, 20, 4, 8
    - 600/slow: 20, 20, 4, 8
    - 900/orig: 20, 20, 16, 20
    - 900/slow: 20, 6, 6, 6
    - 60 s and 300 s: all 20/20/20/20 (controls)
    These exactly match the table and matched.txt.
  - Fuel join (tests.csv + joint.csv + braked.csv) gives 12 nominal and 48 other passes, all from braking (B-) states with durations 60 or 300 s. Both durations are less than 389.488 s, so the first failure falls after 00:11. OK.
  - Cap 150: 0. Cap 250: 6 nominal (2 ids: B-R1_mach-60-10-1, B-R1_tas-60-10-1) and 18 other (6 ids), all sec=60. OK.
  - Minimum deductions are 222.42 and 203.08 kg. OK.

#### Checks done
- Code review of check.py. dt = 19049.416 - 18659.928 = 389.488 s, which matches the stated last failure at 00:17:29.416. The descent elapsed time e = max(L - dt, 0) is consistent with the README's "seconds before the last". There is an analytic vs phase-difference agreement assert (<1e-4 Hz) and planted-rate recovery.
- The row counts in the README (160 states, 320 cases, 1,920 variants) are consistent with the files.

#### Notes/caveats
1. The radio residuals (joint.csv, braked.csv, examples.csv, intervals.csv) cannot be regenerated without ../joint_ref, and tests.csv/states.csv cannot be checked against ../singlefuel. The headline values are verified only as internally consistent, hash-matched outputs.
2. 3.185 is shown as "+3.19". Rounding the 4-decimal value, 3.18 is equally defensible. Trivial.
3. The headline example holds the horizontal track fixed and assumes level flight after the descent. The README states this (README.md:3), so it is an illustration, not a general result. The phrase "can leave very little" is appropriately hedged.
4. The 250 kg allowance was chosen after inspecting the results, which the README discloses (README.md:30). All passing fuel cases are 60 s durations from two flight profiles and are repeated scenarios, as the README notes.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
