# Referee record: singlefuel

**Referee verdict: PASS-WITH-NOTES**

- Question: Could an earlier single-engine period reconcile the fuel clock?
- Headline: No tested descent meets both the thrust ceiling and the 0–150 kg adjustment. The answer changes at 250 kg (6 nominal, 18 alternative cases pass).
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: Recomputed from `tests.csv` (1,920 rows; 320 trajectories). Nominal/alternative counts 12/36, 0/12, 0/0, 0/0 and fuel counts 0/6/32/20 match. Smallest deductions among thrust-passing cases 222.42 and 203.08 kg. At ≤250 kg: 6 nominal and 18 alternative.
- Notes: The 250 kg step was added after seeing the shortfall (README says so). Single-engine thrust is a crude scaled-drag assumption without validation. Counts are of grid cases, not probabilities. `solve.py` needs weather inputs via `MH_ROOT`, which are not present.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: tests.csv recomputed, 1,920 rows: by single-engine time 60/300/600/900 s, nominal 12/0/0/0, alt 36/12/0/0, fuel-only 0/6/32/20. Lightest deductions 222.42 kg (nominal) and 203.08 kg (alt). ≤250 kg gives 6 and 18. All match.
- Rigor notes: The plan and the deceleration addendum were committed before the force and fuel numbers. 250 kg is clearly flagged post hoc. The thrust law is admitted as not validated.
- Location relevance: NONE.
- Dropped threads: "Needs a new terminal flight and radio test". singleradio and poweredjoin cover this, so it is not dropped.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
