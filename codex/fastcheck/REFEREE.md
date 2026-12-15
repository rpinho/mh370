# Referee record: fastcheck

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can the last two transmissions fit an 88-s flight to the water?
* Headline: Only under specific assumptions: 10 km approach fails an energy bound; a low approach works at A and B and at 11 relocations
* Numbers rerun: 7 of 8 scripts rerun (timing stub): 8 CSVs byte-identical, path_B matches staged hash, stdout = verification.txt
* Referee notes: signals.py needs absent ../timing. Nit: bound is 6.70 km, text says 6.71 km. Low-approach examples tuned to z = −1

## Referee detail

- Reads `../dynamics` and `../frontier/paths.csv` (present) and `../timing` (absent).
- **Rerun with an import-only `timing` stub:** modified, bounds, examples, controls, sensitivity, validate and scan all ran (each under 6 s). Bounds, earlier, examples, grid, modified, path_A, relocated and sensitivity are byte-identical. The regenerated path_B matches the staged hash. Stdout is identical to verification.txt from "Running modified.py" onward. signals.py (conditional.csv) needs `timing.Case`/`pair` and was not rerun.
- **Checked:**
  - Southwest example: 6 Hz twice, 18,397 μs; repaired signals give 251.1 Hz and z −1.010 / 3.1°/s.
  - 9.61 km of height left; 549 KCAS at contact; 52.4° bank at 1.64 g; 407 KCAS for the 5 km start.
  - Energy bound: x ≤ 4.4163, D/W ≤ 0.1964, 302.87 m/s, 5.234 km and 1.470 km, 184 s and 162 s.
  - Low-approach example table and controls: 36.17 / 30.26 s; 165.74 / 167.06° → 280.13 / 267.73°; 1,517 m; 16,326 ft/min; 3.464°; 326.83 KCAS; 4.71°/s, 2.66°/s; 0.173–1.816 g.
  - Pullout sensitivity: 94.9 s / 774 m and 81.3 s / 780 m / 330.7 KCAS.
  - Heading sweep: z −2.31 / −2.13; C −1.80, W −2.97, SE +5.76.
  - Earlier fit: 48.8 / 47.6 and 74.5 / 72.7 μs; trend 41.8 / 41.1 μs. C6 call +4.48 / +4.40 Hz, controls 1.71–6.26 Hz.
- **Nit:** bounds.csv gives a maximum second-burst height from rest of 6,702.6 m, so the threshold is 6.70 km, not "6.71 km". The statement is still true, just slightly weaker than it could be.
- **Caveats:**
  - The energy bound holds only for the chosen clean polar and the screens (the REPORT says so).
  - The low-approach examples are heavily tuned (headings, holds and glide fitted to targets) and target z = −1, not 0.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `path_B.csv`: over 500 KB 597833 03aa30e2f7079f6d5f32a97288fec38c10d0e8ca53f85cfffc3bd730183ae97e

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
