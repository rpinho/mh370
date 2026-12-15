# Referee record: longwidth

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do the five-parameter fits survive leaving out one timing epoch?
* Headline: 0, 0 and 29 of 51 pass held-out; misses 54–135 μs
* Numbers rerun: `inspect_tracks.py` reruns and reproduces `summary.txt` byte-identical, asserts pass; endpoint closure ≤0.0099 m; one check at 0.135 m
* Referee notes: Fits need unstaged `earlierarc`; the omitted epoch is always the worst residual

## Referee detail

#### Question
For 17 endpoints (5 km apart on locationwidth's 48 deg line) x 3 winds, can an earlier cruise track from the 18:28 state reach the required 00:10:59.928 state and fit the hourly timing/frequency observations, and does the best route model predict a held-out hourly timing?

#### Headline
README.md:3 - 29 of 51 trials pass under course+speed adjustment (0/51 fixed, 0/51 course-only); in leave-one-out, no omitted timing was predicted within 29 us (misses 54-135 us).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- testtrack.py: NOT rerun - needs ../earlierarc (earlier.py, verify.py; testtrack.py:7-11), not staged (also fastcheck/reach25 via locationwidth/model.py).
- inspect_tracks.py: `<local> <local> <local> 120 -- <local> -B inspect_tracks.py > /tmp/gB_lw_summary.txt`; diff against summary.txt: byte-identical; all asserts passed ("Verified end-to-end").
- shasum -a 256 -c SHA256SUMS: states.csv, fit.csv, hold.csv OK.

#### Checks done
From fit.csv: tmax ranges fixed 202.555-287.349 (0 pass), bend 43.586-75.160 (0), bend_speed 24.541-31.756 (29 pass; 22 exceed 29 us) - matches table README.md:9-11. Passing set = all 17 ERA5 + R1/R2 sites +15..+40 (README.md:13). All 29 passes have max2314 > 7 Hz (min 7.345) -> "requiring every reading removes all 29" holds. hold.csv: |held| by omission 110.19-130.86, 102.67-134.63, 53.54-69.34, 56.60-75.52 (README.md:17 values correct); only check_m >= 0.1 is site -10 ERA5 omit 2 (21:41) at 0.1348 m (matches "0.135 m"). Max check_m over 153 fits = 0.00993 m (<1 cm). states.csv 51 unique, all score < 1.

#### Notes/caveats
- Fits themselves can't be regenerated (earlierarc unstaged); verification is of internal consistency of result files and the README's summary of them.
- "Five route parameters ... three adjustable directions remain" (README.md:19) is a model-structure statement not checkable here.
- In every hold row the held-out residual equals tmax, i.e. the omitted epoch is always the worst; the leave-one-out shows sensitivity, not an independent test (README acknowledges observations were used in development).
- Wording otherwise appropriately hedged ("do not exclude geographic locations").

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
