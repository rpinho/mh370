# Referee record: closed_clock

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do weather-adjusted flights that match the sound also reach SE?
* Headline: Six flights match the sound within 1 s but end 7.81–8.03 km from SE
* Numbers rerun: preflight → gates.txt identical; confirm.py reproduces all table ranges; range/bearing recomputed (≤5e-7)
* Referee notes: Acoustic travel times (evaluate.py) not rerun: `gsw` missing. The 501 s target was chosen from the sound

## Referee detail

- **Not rerun:** evaluate.py needs `gsw` (listed in requirements.txt, absent from the venv, not installed because that would need the network). The acoustic travel times were therefore not recomputed.
- **Rerun with an import-only gsw stub:**
  - preflight.py: gates.txt identical (4,096 recovered; 2 of 4,096 permutations; all 1-s impostors pass).
  - confirm.py: all assertions pass. It prints every table range:
    - 501 s: 96/120 variants, −0.99..−0.54 s, 7,807–8,033 m.
    - 504.37 s: 36/120, +2.43..+2.89 s, 7,459–7,669 m.
    - Later group: 0/80, 82.19–83.30 s, 0.35–293 m.
    - Air/ground gap ≤4.1e-5 s; bearing offset 0.36–0.37°.
- I independently recomputed range, bearing and fixed-1485 for all 16 rows from check.csv: max difference 5e-7.
- **Caveats:**
  - The 501 s schedule was chosen from the sound, so "predict within one second" is consistency, not prediction (the README says so).
  - The "six flights" are 3 control modes × R1 / R2-transfer, not independent.
  - R2 transfers cross sea level 0.29–0.36 s early.
  - check.csv is frozen from `../weather_control` (absent).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
