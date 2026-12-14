# Referee record: powernative

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Does native-resolution Deep Tow imagery around 105 modelled contacts contain no-data pixels?
- Headline: All 105 windows have varied imagery and no zero (no-data) pixels. 512,877 of 1,071,105 pixels are distinct, with repeats agreeing exactly.
- Numbers rerun or recomputed: RECOMPUTED: 105 windows × 101² = 1,071,105; repeats 558,228 = difference; `mapped.csv` has 105 rows. `audit.py` logic checked by reading (zero = no-data, ptp = 0 = uniform) and it matches the README definitions. **Not rerun**: `native.npz` (the pixel data) is absent, so the pixel counts in `results.txt` (min 22, max 255, ≥69 unique values, 3.2534 m) cannot be recomputed.
- Referee notes: The only evidence is a 3-line `results.txt`. "No zero-valued pixels" means no exact 0, which is the stated no-data convention. It is not proof of adequate coverage or image quality, as the README says. The 15 raw byte-range hashes are listed but their files are absent.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: results.txt: 1,071,105 / 512,877 / 558,228 repeats. no-data 0, uniform 0, range 22–255, min unique 69. Max center offset 3.2534 m. Matches.
- Rigor: Freeze e784fca first. It is a data-presence check only and says so.
- Location relevance: NONE: imagery exists but nobody inspected it for debris here.
- Dropped threads: Visual or algorithmic inspection of the 105 windows for targets: later native studies (warmnative, turnnative, darkcontext) cite it. Confirm they actually inspected.
- Added note: Ledger dropped thread: this only shows imagery exists at the 105 windows; confirm later native studies actually inspected them.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
native.npz (pixel data) and raw/ not staged.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
