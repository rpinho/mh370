# Referee record: markprearc

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: How much does an earlier descent perturb the Arc 7 BTO and the cruise likelihood?
- Headline: A 120 s vertical ramp adds 5.13 µs (0.119 of the 43 µs SD); a sustained sink adds 10.26 µs; the largest compound stress adds 40.98 µs. A small effect on the smooth likelihood, appreciable under a tight hard cut.
- Numbers rerun / recomputed: Not rerunnable (`../../markproposal` `samples.npz` absent). Recomputed from `cases.csv`, `checks.json`, `trajectory.json`: 5.13, 10.26, +40.98 / −20.45 µs; mean residual 29.55 → 34.68 (baseline weights) / 32.95 (scenario weights); ESS 78,128 → 78,010; latitude shift +0.0016° vs a 0.0294° seed span; gate flips 0.33% / 7.61% / 0.75% (and 1.66 / 30.87 / 5.94 for +20 µs); dv/turn range −8.27 to +18.52 µs; the trajectory 4.87–4.88 (TAS) and 5.48 (Mach) µs. Baseline residual +29.55 µs is consistent with marklasttime's +29.75 median.
- Referee notes: The "ESS ≥ 75,845" for the dv/turn combinations was not located (the table minimum is 51,253, for other cases). Assumed scales, not evidence of real clock or flight-path errors. The source orbit and timing calibration are shared, so a common systematic error is not testable (stated).

## Referee FATAL-list items and release flags

- Claim(s) with no supporting output file in this folder, read as unverified: "ESS >= 75,845".
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: cases.csv ramp_120 mean_shift 5.1308 µs, plateau_120 10.2617, ESS 78,009.6. 5.13/43 = 0.119 (match). Stress ±: README +40.98 / −20.45.
- Ledger rigor notes: Single commit, no plan. Sensitivity study with an independent trajectory integration (4.87–5.48 µs).
- Location relevance (ledger): NONE. Confirms the Arc 7 BTO is insensitive to a late descent.
- Dropped threads: None.


Ledger points added where the blind referee did not flag them:

- Ledger: no plan or freeze; a descriptive audit, not preregistered.

## Excluded from this staged copy

- Directories: `__pycache__/`, `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1), .npz (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `ncep_r2_20140307_08.npz` bc944d63c8fe73de877c1d608a80f0dd721e2c49359916d3777ca1bf3e9a4c6a (71,586)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
