# Referee record: displaced

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: How specific is the light-constrained route to its start point?
* Headline: 126 of 2,048 displaced starts pass all four models
* Numbers rerun: summarize.py logic recomputed from displaced.csv: every count matches
* Referee notes: move.py needs ../lightwind and ../weather; the crossing was chosen to suit the centre

## Referee detail

- move.py needs `../lightwind` and `../weather` (absent). SHA OK. I recomputed summarize.py's logic from displaced.csv (2,049 rows; r = 10.06–49.95 km).
- **Matches:**
  - 290 / 256 / 263 / 304 within 58 μs; joint 126 at both resolutions; 0 within 29 μs in all four.
  - 33 / 29 (fine) and 34 / 30 (coarse).
  - Maximum resolution change 0.042 μs.
  - Best 47.72 μs at 10.53 km, azimuth 32.25°, against 52.00 μs at the centre; Doppler +0.08 Hz.
  - No control beats the centre on all three measures.
- **Caveats:** the centre row cannot be checked against lightwind/wind.csv here. The crossing was chosen to favour the centre (disclosed).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
