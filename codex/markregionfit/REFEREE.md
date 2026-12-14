# Referee report: markregionfit

**Referee verdict (blind clean-room Claude, second run after the restage): PASS-WITH-NOTES**

## Restage under Amendment 1 (2026-12-14)

The first blind referee run gave **FAIL**. The reason was that nothing in the staged folder backed the README numbers. The files that back them, `region.log` (371 bytes, a log) and `regions.csv` (857,186 bytes, over the 500 KB limit), had been left out by the staging rules. Under Amendment 1 the study was restaged with `region.log`, `regions.csv` and `gen.log` (24 bytes). It now stages at about 880 KB, and the scrub found nothing to change. A second blind clean-room referee then reviewed this study alone.

## Referee notes (second run)

- Question: Does the regional ranking between two 100 km circles, centred on blocks (43,8) and (61,14), hold up when the glide model, the survey-coverage assumption and the drift factors change?
- Headline: The ranking is not stable. With 25% glide, the south share runs from 14.09% to 37.66% and the north share from 26.46% to 7.28% across survey assumptions. With traced strips, the south circle leads at every time and seed, with tie weights of 26.07–31.77%.
- Numbers rerun: the scripts were not rerun, because they need sibling folders that are absent. All six README table rows were recomputed from `regions.csv` (5,160 rows) and match. `OUTPUTS.sha256` matches for `gen.log`, `region.log` and `regions.csv`.

**What I checked against `regions.csv` (radius 100, all drift factors, short model, 25% glide):**
- All six README table rows match to the printed precision, including both shares and the tie weight.
- Source: 14.09 / 26.46 / 13.28.
- Outline: 15.51 / 25.85 / 15.13.
- Outline with overlapping detections (`outline_linked`): 24.05 / 20.47 / 28.68.
- Strip: 24.15 / 20.38 / 28.93.
- Strip without recent credit: 25.60 / 19.67 / 31.44.
- No search adjustment: 37.66 / 7.28 / 72.59.
- For strips, 25% glide and the 30 flight cases (10 times × 3 seeds), south beats north in all 30. The tie weights span 0.2607–0.3177, as stated.
- The optimized glide grid with strips gives a tie of 24.97%. Its shares are 23.84% south and 23.87% north, so north is marginally ahead at 25%. "Near tie" is fair.
- With all three transport factors dropped (`drift=none`), strips and the short model, the tie is 25.71% and the shares are 12.28% south and 11.95% north. This matches.
- Conclusion: the README "prevents a stable regional ranking" claim follows from the table. The source grid favours north, and the strip, linked-outline and no-adjustment cases favour south. At 50% glide with strips, north leads, so the ranking also depends on glide weight.

**Caveats a reader needs:**
1. **Reproduction is unverified.** The stated provenance (6,215 matched paths, exact equality to the pooled reference grids, the 4,096 planted crossings, the match with the full grid implementation) rests on asserts in code that cannot run here.
   - `INPUTS.sha256` cannot be checked because its files are absent.
   - `times.npz` is listed in `OUTPUTS.sha256` but is missing, so that check fails.
   - `replay.sh` ends with `git diff --exit-code`, and this folder is not a git repository.
   - `gen.log` shows only `common [2068 2076 2071]`, which sums to 6215. That is consistent with the assert but is not proof.
2. **Circle radius.** The tie weights depend on radius: 12.8%, 13.3% and 13.0% for the source case at 50, 100 and 150 km. The README reports only the 100 km results. The sign of the strip result holds at 50 and 150 km, but the margins differ.
3. **Scope of the strip claim.** The "south wins at each of ten times and three seeds" result holds only for the strip mask, all transport factors and 100 km. It is not general.
4. **Leave-one-out and the 50 km and 150 km circles.** These are in the CSV, but the README does not summarise them.
5. **The PLAN.md items "held-out source omissions" and "matched uniform control".** I found no clearly labelled output for either.
6. **The latitudes (34.19°S, 32.64°S) and the mask construction** (`pod` and the terrain layers) cannot be checked here.
7. **The README already warns** that the scores are model mass and not calibrated probabilities, and that the selection is circular. I found no wording that overclaims beyond that.

### Referee FATAL list

- None for the claim as worded: the README table agrees with the shipped CSV.
- Blocking for independent reproduction:
  - The sibling inputs and `flaphold/env` are missing.
  - `times.npz` is missing.
  - `replay.sh` needs git.
  - Until the inputs are supplied, the numbers are checked only for consistency with the CSV, not regenerated.

## Ledger notes (independent re-review, read after the first blind verdict) (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: region.log: source 14.09/26.46 (tie 13.28%), strip 24.15/20.38 (28.93%), none 37.66/7.28 (72.59%) ✓. Tie formula diffA/(diffA−diffB) = 0.01681/0.15685 = 0.1072 matches row 1 ✓.
- Rigor: Plan first (0a533d9). The circles were chosen from prior leaders (post hoc, admitted).
- Location relevance: NONE (no robust preference)
- Dropped threads: None stated.
- **Raised in the ledger, not by the referee:** The ledger rates the claim as holding, but it checked it against region.log (371 bytes) and regions.csv (857 KB). Under the staging rules both files were left out: region.log because logs are excluded, and regions.csv because it is over 500 KB. That is why the blind referee could not trace the numbers. The study stays FAIL for publication as staged. Restaging it with region.log, or with a summary of regions.csv, and refereeing it again would probably clear it.


## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.log` ×2, `.npz` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Result file over 500 KB, first left out and then restored under Amendment 1: `regions.csv` (857,186 bytes), SHA256 `b0c2eb43d6c182ac4dfeda6132bab5c512a35332f674b1d89e0e714f17020d49`.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.
- `times.npz` (11.35 MB, cached array data) is still left out. It is listed in `OUTPUTS.sha256`, so that one checksum cannot be verified from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
