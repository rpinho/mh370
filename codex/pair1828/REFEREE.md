# Referee record: pair1828

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Do the two 18:28 BTO/BFO readings fit the assumed common start and discriminate between routes?
- Headline: Both readings fit (errors −20.57/−7.96 µs; −2.81/−1.72 Hz at +9 Hz) and scarcely distinguish routes.
- Numbers rerun or recomputed: RECOMPUTED from `pair.csv` (checksum OK): 153 routes per offset, errors as stated, second-reading spread 0.00022 Hz (README says 0.00023), shift range −0.68 to −0.27 Hz and SD 2.32 Hz at +9 Hz, and ±(8, 11) Hz offsets stay within 4 Hz. **Not rerun**: `pair.py` needs `../earlierarc`, `twocalls`, `cbias`, `longwidth` and others, all absent.
- Referee notes: "Fit" is relative to an unstated tolerance. The Hz errors are 1.7–2.8 Hz against the 2.3 Hz conditional SD, so "fit" means about 1 SD, not a tight test. The two close readings are not independent, and the README notes this. The comparison to the earlier seven-frequency diagnostic ("moves toward zero") and the "17 worst routes < 0.20" claim cannot be checked.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: pair.csv afc = 9 (153 rows): shift −0.680 to −0.269. Second Hz −1.7228 to −1.7226 (spread 0.00022). first_us −20.565. Matches.
- Rigor: Freeze b435862 is 1 min before. Notes the double counting of two close samples.
- Location relevance: NONE.
- Dropped threads: None.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
