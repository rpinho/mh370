# Referee report: markref

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Does markreach's January/December single-vehicle exclusion survive a tighter, independently verified bound (15 kn, 0.1 m/s² scalar accel, 20 min stationary before each event)?
- Headline: January minimum shortfall 154.47–155.22 s; fragile: 142 m per-fix radius still ≥0.925 s short, 144 m permits 0.487 s spare; 18 s clock error still ≥4.28 s short, 19 s permits +3.31 s
- Numbers rerun or recomputed: verify.py not rerunnable (phase3.zip/KML inputs absent). Cross-checked README against shipped txt: verify.txt −154.46817 s (0 m), −0.9255 s (142 m), −4.27636 s (18 s); construction.txt 0 m optimized −2.58695 min = −155.217 s ✓; 144 m +0.008124 min = +0.487 s ✓; 19 s +0.0552633 min = +3.32 s ✓; 143 m −0.0099 min; 18 s construction −5.0 s ≥ bound 4.28 ✓ (bound ≤ witness)
- Referee notes: Result is an interval [154.47, 155.22] s between a lower bound (proof.csv certificate, 272 pieces) and a witness; I could not rerun the certificate. Both rest on CAPTION tracker reconstructions, a scalar (not vector) acceleration cap, a 20 min stop requirement that is a stress choice, and the ten fixed centroids; the README says the scenario is fragile (sub-150 m position error or ~19 s clock error removes the exclusion). "Exclusion holds" ≠ no vehicle could have worked these marks.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: verify.txt relaxed bound −154.468 s. 142 m gives −0.926 s, 18 s gives −4.276 s ✓. construction.txt 0.1 m/s² optimized witness −2.58695 min = −155.2 s. 144 m gives +0.008124 min = +0.487 s, 19 s gives +0.0553 min = +3.31 s ✓.
- Rigor: Plan first (3c4a5eb). The proof uses rational vectors checked without an optimizer. Honest that the result is fragile.
- Location relevance: NONE
- Dropped threads: Supersedes markreach's Jan stop case (agrees, tighter). Same caveat: the 3 h/site workload is arbitrary (markstrip).

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.js` ×2, `.kml` ×1, `.zip` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
