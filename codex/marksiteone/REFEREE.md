# Referee report: marksiteone

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do two model blocks (39,8) and (43,8) sit inside the shaded 2018 Site 1 survey legs in Malaysian update charts, and inside earlier ATSB sonar coverage?
- Headline: Both blocks lie between shaded Site 1 legs (0/25 shaded samples; nearest green 7.5–12.8 km) and within the broad band of earlier sonar coverage (ATSB Fig 53/65, via morphological closing); no inference of usable sonar
- Numbers rerun or recomputed: audit.py/controls.py not rerunnable (chart images, blocks.npy, GeoJSON absent; replay.sh only diffs against audit.txt/controls.txt). Read shipped audit.txt/controls.txt: April dense/25-sample distances 17.38/17.55, 9.87/9.58, 7.52/7.70; May 19.28/20.41, 11.42/12.83, 9.56/10.93 ✓; LOO RMS 0.69 px (UTM) vs 1.17 quadratic vs 5.62 affine ✓; corner perturbation 0.791 / 1.012 km (README 1.02) ✓; alt-model max 1.229 km (README 1.23) ✓; 5000/5000 recoveries; GA deep-tow 5/25 and 0/25 ✓
- Referee notes: The 'between the shaded legs'/'within earlier coverage' wording rests on color classification of generalized charts. ATSB-coverage support needs a 5×5 closing that "also erases genuine 2 px gaps" and the unclosed direct yellow reading is only 20/25 and 16/25; with a 3×3 closing 22/25 and 19/25 — i.e. not full coverage. Swapped red/blue noise still classifies as swatch in 3,302–3,753 of 5,000 trials (classifier is colour-ambiguous). April and May drawings likely share a base map (correlated). Registration error ~0.5–1 px (≈1 km).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: audit.txt UTM46S LOO RMS 0.69 / 0.46 px ✓. RGB<45 dense min 7.52 / 7.70 km (April) ✓. 0/25 at every threshold ✓.
- Rigor: Single commit, no plan. Registration controls (5,000 jitter / permutation) passed. Honest about cartographic limits.
- Location relevance: NONE directly. Corroborates markrivals: the 2018 credit at the rivals is suspect, but earlier ATSB credit is real.
- Dropped threads: Same: dated swaths needed.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.npy` ×1, `.pdf` ×2, `.png` ×2, `dir:.git` ×1, `dir:.venv` ×1, `dir:__pycache__` ×1, `dir:tmp` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Result file over 500 KB, left out: `phase2_sss_deeptow.geojson` (6,600,246 bytes), SHA256 `4ca5a992291f82ff7a7acca34f55ffe4e86c068e0066f4f1fc29440f67134aa6`.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
