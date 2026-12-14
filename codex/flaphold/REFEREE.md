# Referee record: flaphold

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** On held-out GDP drifters with 90-day tracks, do current / +1.2% wind / +Stokes-wave simulations pick the true start over a displaced rival at the A–SE (119.87 km) spacing better than chance?
- **Headline:** Waves 50%, current and wind 62.5% at A–SE (16 IDs); waves don't clearly beat wind (9/19 buoys, −9 km median gain); pre-declared calibration requirements failed; no origin inferred
- **Numbers rerun:** Stdlib check of summary.csv, gain.csv, rank.csv, reliability.csv (new cohort, 90 d, h=0.25): medians 719/629/600 km, within-120 km 0/2/0, bearing 21.3/9.0/8.3°, <90° counts 17/18/17 ✓; waves-vs-wind 9/19 wins, gain −8.98 km (−46.5…+40.3) ✓, date resampling −52.5…+29.1 ✓, vs current 13 wins +194.8 km (−23.4…+409.5) ✓, bearing +4.82° (1.16–15.14), −0.14° (−1.51…+1.36) ✓; rank.csv forced-choice A–SE 62.5/62.5/50/53.1 (n=16), C5–C6 52.6/52.6/52.6/50, C5–C8 68.4/50/55.3/50, C5–C7 69.4/61.1/50/50, C5–C4 62.5/68.8/68.8/56.3 ✓; directional 56.25/43.75 ✓; wave-minus-wind −12.5 pp (−25…0) ✓; 30-day A–SE 64.1/67.2/68.8 (n=32) ✓. My own re-derivation from cases.csv with a simple filter gave 17 (not 16) IDs and slightly different rates, so the n=16 selection rule was not independently reproduced. SHA256SUMS: ocean.npz, wave.npz and other listed inputs absent, so inputs not hash-verified. flow/score/paired scripts not rerun (numpy, raw drifter/BRAN absent).
- **Notes:** Claim is a hedged negative and is supported by the shipped tables. Reader should know: n=16 means a ±12.5 pp = 2 IDs swing; 62.5% vs 50% is not distinguishable (README says no significance assumed), and the no-motion comparator scores 53.1%, so the discrimination test has little power. The test displaces starts around buoys, not at the crash hypotheses. Cohort selection excluded earlier IDs and may bias toward short lifetimes (README admits). Several headline contrasts (waves vs wind) are not stable across date resamples (2 of 5 dates). Results that "failed calibration requirements" are in PLAN.md, which is not in this folder.

Referee environment caveat (applies to the whole batch): no numpy/scipy/netCDF4 and no raw inputs were available in the clean room, so model and processing scripts were not rerun; checks used the shipped CSV/TXT outputs, hash lists and stdlib recomputation of the final arithmetic.

## Ledger notes (independent re-review on the full source folder, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger key check:** From cases.csv (new, first, 90 d, 0.25 step), common 19 IDs: median errors 719/629/600 km. Waves beat wind 9/19, median gain −9 km. Forced choice on common IDs: A_SE 16 IDs 62.5/62.5/50.0/53.1%, C5_C7 69.4/61.1/50.0/50.0%. All match exactly.
- **Ledger rigor notes:** PLAN 91f9f64 comes before scoring. Predeclared calibration gates failed, and the README says so. JITTER (10,240 perturbations) is labeled post hoc. The cohort-selection bias toward short lifetimes is disclosed.
- **Location relevance:** NONE. A 120 km origin ranking is not supported by drift.
- **Dropped threads:** The README says the next informative test needs separately tracked objects with measured windage in the southern Indian Ocean. No such data exist. JITTER.md results are not in the README (perturb.csv was not checked by me).

**Flagged by the ledger, not in the referee notes:** The ledger notes that the JITTER.md results (10,240 perturbations, labelled post hoc) are not summarised in the README.

## What was excluded and why

- Only the study's `src/` folder was staged. Rerun clones (`fresh/`, `check/` outside src), run logs and downloaded raw data beside it were not.
- Excluded folders (git history, virtual environments, vendored dependencies or caches): `.git`.
- Excluded file types (raw or cached data, logs, binaries, images, documents): 2 x .npz.
- Excluded as over 500 KB each (path, bytes, SHA-256):
  - `localplus.csv`, 4364328, `7a923b9d87459702bbd948dbe31d3366a809e00b99bf867b8b9d78a9c62990c2`
  - `local.csv`, 1417609, `37a0946f9105702b423966d4b6f6ca8513d322968b1f503affd2340c0915f693`
  - `paths.csv`, 2761730, `19115a45b2b863497a35f79d1c4a1784da78999b320a04683d640ca71b07a8e6`
- Under the 10 MB cap; nothing dropped for size beyond the above.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
