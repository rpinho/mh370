# Referee report: fixflag

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** What does the sixth field in the ship tracker mean, and did any historical row change between snapshots?

**Headline:** The sixth field controls a green circle (0 = marker drawn). At 17:30, 297 of 1,049 rows are green, and 201 of those are below 1 kt but 7 exceed 5 kt. The only revision of a past row was the 15:00 flag, changed 1→0 in the 15:30 snapshot.

**Numbers rerun or recomputed:** Rerun: `check.py` (0.1 s) prints 297 flag-0 rows (valid speed 297, max 9.9, 201 under 1, 7 over 5) and 752 flag-1 rows (750 valid speed, 12 under 1, 613 over 5). Last flags `[0,1,0,0,0,0,1]`. The 4,096 controls pass.

**Referee notes:** The "flag controls a green circle" claim rests on the captured consumer HTML lines 598–610 and the pinned KML, which are not staged. `versions.z` is also missing, so `packed.py` cannot run, and the 7-snapshot hash chain in `revisions.csv` cannot be re-checked. The README correctly says the field's upstream construction is unknown. The link to `../fix1730` does not exist in this batch.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

The ledger read the raw consumer HTML (lines 598–610, hash matching EXTRACT.txt) and confirmed that field value 0 draws the green circle. That HTML is not staged here.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `versions.z` (99157 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
