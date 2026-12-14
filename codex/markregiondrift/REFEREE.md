# Referee report: markregiondrift

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Does late (last 90 d) arrival within 100 km of Réunion distinguish a southern from a northern release circle?
- Headline: With BRAN+Stokes + 10 cm/s at 20° left of wind: 609 vs 375 of 12,288 releases, south ahead in all 6 seeds; with currents+Stokes alone 125 vs 268, north ahead in all 6; "any-time" counts 694 vs 696 (indistinguishable)
- Numbers rerun or recomputed: audit.py rerun (results.csv→paired.csv): paired.csv byte-identical. Recomputed sums from results.csv: native left20 strip late100 609/375 ✓, wave 125/268 ✓ (south_wins 0/6), coarse left20 ever100 694/696 ✓, south_wins 6/6 for all left laws
- Referee notes: Verdict flips with the assumed extra drift (leeway), so the "distinguishing" depends entirely on an unvalidated 20°-left, 10 cm/s term from a limited replica experiment; README says so. Trajectory runs (go.py, C code, BRAN/ERA5 fields) not rerunnable; results.csv sha256s per batch are the only link to them. Six seeds measure only simulation noise; endpoints differ in censoring (exit/dry counts differ strongly between regions: e.g. censored 456 vs 648). 100 km approach ≠ stranding.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Summed results.csv over 6 seeds: native left20 strip 609/375 ✓. wave 125/268 ✓. coarse left20 ever100 694/696 ✓.
- Rigor: Plan first (3329984). Paired seeds. Honest that the extra leeway is assumed.
- Location relevance: NONE (the discriminator flips sign)
- Dropped threads: None stated.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
