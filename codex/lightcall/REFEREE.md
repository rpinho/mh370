# Referee record: lightcall

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do the early records and 18:39 call discriminate the light origin from 126 displaced alternatives?
* Headline: Six alternatives 10.2–13.8 km away fit all 51 call readings under both profiles and all four models
* Numbers rerun: From `early.csv`: 15/28/14 common, 6 all-call (ids 85, 320, 401, 429, 642, 1545), origin passes 8/8, pass flags 0 mismatches, k=2 overlap 24/22
* Referee notes: 10.2–13.8 km (needs `displaced.csv`), "51 readings" and injection tests are uncheckable; "24 and 22, respectively" is ambiguous; max closure 0.972 m vs 1 m limit

## Referee detail

#### Question
Requiring a continuous early track (speed and direction continuous, 214 s turn, constant or cubic profile), can the 18:28 records and the 18:39 call distinguish the proposed light position from 126 displaced alternatives that already passed the later timing screen?

#### Headline
"Six alternatives 10.2 to 13.8 km away fit all 51 readings from the call under both turn profiles and all four later flight models." The origin also passes, so the radio records alone cannot discriminate.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS`: early.csv OK.
- `early.py` and `audit.py` NOT rerun: they need ../lightkin, ../lightwind and ../displaced/displaced.csv, none of which is staged. `figure.py` NOT rerun: it needs displaced.csv.
- Recomputed from early.csv:
  - Rows and keys: 1016 rows = 127 ids x 8 (4 models x 2 profiles), unique keys.
  - Pass flags: pass1 and pass2 recomputed from the speed bounds, |first|,|second| ≤ 29k and |freq1|,|freq2|,|call| ≤ 7k. 0 mismatches.
  - Origin: passes in all 8 runs (worst 0.872).
  - Alternatives passing in all 4 models:
    - k=1, first reading: constant 15, cubic 28, common 14 (README: 15, 28, 14 OK).
    - k=1, all call readings (allcall ≤ 7): common 6 (OK). Ids 85, 320, 401, 429, 642, 1545.
    - k=2: common 24 (first) and 22 (all call). These match README "24 and 22, respectively".
  - gap_m max 0.97245 m (README "0.973 m"; this rounds to 0.972, a trivial difference).
- The figure.py:23 assertion [1922, 112, 8, 6] is consistent with 2048 = 1922 + 126 and 126 = 112 + 14, 14 = 8 + 6.

#### Checks done
SHA check, recount of all pass counts and the overlap from early.csv, recomputation of pass flags, and a code read of early.py, audit.py and figure.py.

#### Notes/caveats
- The distance range 10.2–13.8 km needs displaced.csv (`r` column, audit.py:34), which is unstaged. It is uncheckable here.
- The count "51 readings" in the call is the length of L.fobs in the unstaged lightkin. It is uncheckable here.
- The injected-recovery numbers (0.00087 kt, 0.00047 s), the scrambled-longitude result and the 0.024 m finer-quadrature result are stdout-only and not in any staged file. They are uncheckable here.
- The README's "Doubling ... gives 24 and 22, respectively" is ambiguous. The values are the overlap counts (first reading / all call), not the constant/cubic counts (25 / 33 at k=2).
- Closure max is 0.972 m against a 1 m acceptance threshold, which is close to the limit.
- "Radio records alone cannot tell what produced the observed light" is somewhat broader than what is tested (positional discrimination at ≥10 km, with the inner 10 km excluded by design). It is acceptable as a hedged statement.
- alternatives.png was excluded from staging, so the README image is broken here.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `alternatives.png`: type excluded (.png) 246815 01d245e9022b4c12e225577fe3d40c01db2edd003fa6422ce8fbf12f4f5fe767

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
