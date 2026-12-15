# Referee record: hotwater

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does a warm-up oscillator model change accepted descents and contacts?
* Headline: 262 new states, 399 contacts all within 1.87 km of the 105 earlier ones; L/R turn moves endpoint 142–164 km
* Numbers rerun: Every part of test.py not needing ../powerwater rerun: identical to results.txt; flight.csv pass counts checked
* Referee notes: Headline 1.87 km (and the "39 replaced") need absent ../powerwater and ../warmref

## Referee detail

- process.py and water.py need `../poweredjoin`, `../terminalfootprint` and `../finalheight`; test.py needs `../powerwater/mapped.csv`. All absent. SHA OK.
- **Rerun:** every part of test.py that doesn't need powerwater, identical to results.txt:
  - 262 / 399 / 1,310 rows; energy residual max 0.0218 m; all 136/136 imagery samples.
  - Times 487–564 s; paired L/R 141.7–164.0 km.
  - Offset counts 17: 58/45 … 50: 27/2, 60: 12/0, 80: 0.
  - Percentiles of sink, height and acknowledgement offsets.
- From flight.csv: 133 states pass left/right/recover; 129 pass none; steep and shallow pass 0. Refinement delta max 0.0116 Hz. "17 to 130 Hz" is the allowed search bound in process.py; realised offsets were 17.0–73.8 Hz.
- **Not checkable:** the headline "within 1.87 km of the 105 earlier contacts", the 3.18 km reverse distance, the per-mode nearest distances, and "replaces all 39". The figures do match results.txt.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
