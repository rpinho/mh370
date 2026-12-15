# Referee record: nearpoint

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does the radial screen near the point separate passing and failing tracks?
* Headline: Radial-bin table: 2048 tested, 1014 later, 1013 full
* Numbers rerun: `screen.csv` table reproduced exactly; `early.csv` 8120 rows, 0 mismatches, max gap 0.025 m
* Referee notes: `late.csv` excluded from staging (>500 KB, so the SHA check reports it missing); 82.67/82.61 μs counterfactuals and the 120-vs-480-step agreement (README:15,17) are uncheckable

## Referee detail

#### Question
Within the inner 10 km disk around the reported light-sighting coordinate (omitted from the earlier lightcall comparison), how many of 2,048 uniform random points pass the same later-timing, early-observation and full first-call radio screens?

#### Headline
README.md:3 - 1,013 of 2,048 alternatives passed the full screen; the model accepts the centre and many other points, so it cannot identify the source.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- inner.py / check.py: NOT rerun - import ../displaced (move.py, displaced.csv) and light.py (inner.py:4-6, split.py:2), not staged; check.py also needs late.csv, which was excluded (>500 KB, _STAGING.txt).
- shasum -a 256 -c SHA256SUMS: early.csv OK, screen.csv OK, late.csv FAILED (missing - excluded from staging).

#### Checks done
From screen.csv (2048 rows, max km 9.998): bins 0-2/2-4/4-6/6-8/8-10 = tested 85/261/395/555/752; later 84/190/262/250/228; early 84/190/262/250/228; full 84/190/262/250/227 - exactly matches README.md:9-13; totals later 1014, full 1013. early.csv: 8120 rows = 1015 ids (1014 later-passers + centre) x 8 (4 models x 2 smooth); set of ids equals screen later=1; per-id all(pass1) and all(pass1 & allcall<=7) reproduce screen early/full with 0 mismatches (only id 1227 drops at full). Max gap_m 0.02503 (< 0.026 claim README.md:17). Centre rows all pass1=1, allcall ~5.1 Hz.

#### Notes/caveats
- The "later timings" column (58 us screen) depends on late.csv, which is not present; it is cross-consistent with early.csv but the delay values themselves cannot be checked.
- Counterfactual-route worst misses 82.67 and 82.61 us (README.md:15), "no later timing decision changed between 120 and 480 steps" and "every early decision agreed, including the previous outer experiment" (README.md:17) come from late.csv / ../displaced and are uncheckable here.
- Centre advantage acknowledged; wording ("cannot identify the source") does not overclaim.

#### FATAL items
none (headline and table verified from present files; secondary statements in README.md:15,17 uncheckable)

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `late.csv`: over 500 KB 1044454 4bab9ef1a289793eb652238249dc47ba694e2e673f75cb11a2449ce5eec811e9

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
