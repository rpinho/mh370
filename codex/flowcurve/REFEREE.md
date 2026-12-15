# Referee record: flowcurve

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does interpolation choice explain the fuel deficit?
* Headline: Cubic inverse endurance gives the lowest held-out error and a 1,472–2,154 kg deficit; −3% short, −6% passes
* Numbers rerun: `controls()` rerun; full table recomputed from holdouts.csv and stress.csv: exact
* Referee notes: Main script needs ../pressurefuel and ../pressureheight; only 5 held-out rows; 6% stress is post hoc

## Referee detail

- compare.py needs `../pressurefuel` (runpf.py, cost.csv) and `../pressureheight/results.csv`. Only `controls()` was rerun (passes). SHA OK.
- **Recomputed:**
  - Mean / max absolute flow error: 1.88 / 3.05, 1.03 / 1.58, 1.17 / 2.11, 1.55 / 2.37 %.
  - Deficits 1,896–2,745, 1,472–2,154, 1,440–2,087 and 987–1,585 kg.
  - Cubic: all 16 rows short at 0.97, all positive at 0.94.
  - Linear overestimates on all 5 held-out rows; smooth underestimates on both FL400 rows.
- **Caveats:**
  - "Eight routes" is 8 cases × 2 turn variants (16 rows).
  - "Wins" is based on 5 held-out points.
  - The 6% stress is post hoc (disclosed).
  - Agreement with pressurefuel/cost.csv is asserted in code but cannot be checked here.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
