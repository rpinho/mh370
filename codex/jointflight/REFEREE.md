# Referee record: jointflight

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do any joined radio + fuel + water-contact routes survive?
* Headline: None of 313 primary / 36 selected passes the baseline fuel test; 146/286 and 9/27 at 94% flow and 29.01 μs
* Numbers rerun: `join.py` stress test reproduces 2048 accepted / 6144 rejected, then stops on missing `pressureearly`; every README count matches `counts.csv`; baseline "none" confirmed independently from `pressurefuel/cost.csv` (all margins negative)
* Referee notes: Denominators, 16/11 imagery counts and radio pass sets come from unstaged siblings; "no model survives 88.557 s" rests on a hard-coded 0 (`join.py:55`) plus an assert on unstaged data, so uncheckable; result is knife-edge at 29 vs 29.01 μs (disclosed)

## Referee detail

#### Question
When the early radio screen, fuel estimates (smooth/local, plus cubic curve/distance at 120 s), and water-contact routes are joined, do any primary terminal routes (313) or selected bank variants (36) remain feasible? How does this change with fuel-flow scaling (100/97/94%) and a radio tolerance of 29 vs 29.01 μs?

#### Headline
"None of the 313 primary routes or 36 deliberately selected turn variants passes the baseline fuel test." Under 6% lower flow and 29.01 μs, 146/286 (120 s) and 9/27 (240 s) pass both original fuel estimates. Nothing satisfies an 88.557 s hard deadline.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in the copy: counts.csv OK.
- Ran `runlocked.py <copy>/jointflight 120 -- venv312/bin/python -B join.py ..`, rc=1. The stress test printed "2048 permuted accepted, 6144 modified rejected", which matches README:9. The run then failed with FileNotFoundError on ../pressureearly/radio.csv. Not staged: pressureearly, flowcurve, terminalfootprint, terminalpressure. Only pressurefuel is present. counts.csv was not regenerated.
- counts.csv checked against every README number:
  - flow=1: all n_sufficient = 0 for primary and selected, both tols, all methods. OK.
  - 0.94/29/both: 0 at 120 and 240. OK.
  - 0.94/29.01/both: 146/286 and 9/27. OK.
  - 0.94/29.01/all at 120: 146. "Same 146" follows because all ⊆ both.
  - 0.94/29 curve and distance: 140. OK.
  - image_blank = 0 for every primary row. OK.
  - selected 0.94/29.01/all: 36, with image_blank 16 and outside_ATSB 11. OK.
  - At 0.97, only smooth is nonzero (146, 9, 36). OK.
- Partial independent check from pressurefuel/cost.csv (staged, SHA OK), step=2, 32 rows:
  - All baseline smooth and local margins are negative (-564 to -2971), so the baseline "none" is confirmed for both original methods.
  - local97 is all negative, consistent with "only smooth at 3%".
  - local94 is positive only for R2 (and R1 at 360 s), so `both` admits only R2. This is consistent with 146 at 29.01, and with smooth/curve alone at 29 admitting 140 "from the other weather field" (R1).

#### Checks done
SHA check, partial rerun (stress test), recount of all README numbers from counts.csv, cross-check of fuel signs against pressurefuel/cost.csv, and a code read of join.py, including the independent relational join and assert logic.

#### Notes/caveats
- Radio-screen inputs (pressureearly), cubic estimates (flowcurve) and route/water-contact data (terminalfootprint, terminalpressure) are not staged. The 313/36/286/27 denominators, the 16/11 imagery/ATSB counts and the radio pass sets cannot be recomputed here. They are taken from counts.csv.
- `hard_deadline` is hard-coded to 0 (join.py:55). It is backed only by `assert min(time)>88.557` (join.py:26) on unstaged data, so "No model here survives ... 88.557 s" cannot be checked here.
- The 29 vs 29.01 μs knife-edge means the R2 first-reading residual is in (29, 29.01]. The README acknowledges this sensitivity ("changes with a few metres of altitude"), but that claim cannot be checked here.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
