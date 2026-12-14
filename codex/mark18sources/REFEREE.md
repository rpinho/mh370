# Referee record: mark18sources

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Why do the two "2018" search-area outlines (site boxes/progress vs. residual-map envelope "other18") disagree at alternative component 1005?
- Headline: The conflict comes from the outlines themselves, not a time cutoff. Malaysia already showed much of the area as surveyed by 28 Jan. Whether the example point was actually surveyed is unresolved.
- Numbers rerun or recomputed: `run.sh` cannot run: `INPUTS.sha256` lists sibling-study sources (`../../markaltarc/src/...`) and archived PDFs, none staged. Recounts from the CSVs match the README: web18 94.1174%/94.2263%/1,137,939 inside, other18 0% at 22.828 km, CAP_outer 21.191, CAP_band 22.809, progress 99.6794%/1,199,581, web18-vs-progress local 0.29/41.89 km². Chart fractions per update match (87.32, 92.31, 88.27, 91.17, 91.38, 93.58, 90.07). Sensitivity span 69.59–97.69% over the six planned panels, shift 3 km min 61.51%, 6 km min 34.76%. Operator 100%/99.997%, 90.68–92.85% tight. Annulus 88–94% vs 9%. 6 of 3,182 ship rows. The example is positive only twice (2-5 and 7-33, relaxed readings).
- Notes: The core logic (the two outlines are different objects, with `other18` ending at 35.646°S before reaching 35.76°S) follows from `geometry.csv`. The "dated originals" fractions are pixel counts that do not rise with date and depend on legend, linework and colour thresholds (66–98% spread). The README says so. The example-point test was added after the area measurement, and "no resolution of sensor activity" is the right reading. Operator-graphic results rely on terrain texture and 133–134 pixels. Ship rows are public surface tracks. Wording is careful. Reproduction needs the absent sibling studies and archived reports.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: geometry.csv: web18 0.9411742, other18 0 at 22.83 km, progress 0.99679, matching. example.csv primary (axes, 30): 0/7 shaded, nearest 0.676-1.783 km (README 0.68-1.78). Only 2 of 42 relaxed readings are positive (affine 50), matching "two relaxed affine".
- Rigor notes: Plan first (c0646dd). The point test was added after the area result, and the README says so. Sensitivities (3/6 km shifts, thresholds) are reported.
- Location relevance: NONE (the 1005 pocket is very likely surveyed by the progress maps). It slightly NARROWS the "unsearched pocket" idea.
- Open or dropped threads: Same as mark18ind (AUV nav/quality masks).

## What was staged and what was excluded

Staged from the study's `src/` folder: 26 files, 50 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `charts.log`: excluded type .log (1598 B)
- `controls.log`: excluded type .log (239 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.replay`: hidden/replay clone, VCS, env or vendored
- `dir ./__pycache__`: hidden/replay clone, VCS, env or vendored
- `geometry.log`: excluded type .log (879 B)
- `lineage.log`: excluded type .log (265 B)
- `operator.log`: excluded type .log (248 B)
- `tmp/u1.jpg`: excluded type .jpg (29990 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
