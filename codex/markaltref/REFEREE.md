# Referee record: markaltref

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: How sensitive is the radio-pair test at the fixed 1005 example to the position of the endpoint (along vs across the first timing contour)?
- Headline: Timing constrains the cross-arc direction much more strongly. A 120 m shift along the contour changes frequencies ≤0.0009 Hz and timing ≤0.000116 μs. All 34 witness centres within 120 m pass. The passing set is highly sensitive to the exact edges (±0.05 Hz moves it from 0 to 39,679 centres).
- Numbers rerun or recomputed: `run.sh`/`clone.sh` cannot run: inputs `../../markaltjoint`, `markradio15` zip and others are absent and the hash list points outside. Recount from the staged CSVs matches the README. `witness.csv` r=0.12 km gives 34/34 joint. Totals 757,002 timing, 191,436 Hermite joint, 16,899 linear and both, 0 at −0.05 Hz, 39,679 at +0.05 Hz, 757,002 at +1 Hz (`sensitivity.csv`). `cuts.csv` normal joint −1.113 to +0.683 km, first-contour joint −6.720 to +7.013, sea-level −7.177 to +7.310. `edges.csv` −41.133/+31.396 km. `sweep.csv` has 1,601 rows.
- Notes: The numbers agree with the files, and the model could not be rerun. The README stresses that the example sits within 0.05 Hz of the edges of the gate, which is why the passing set is so fragile. The 34 passing centres are not independent observations, as the README says. The conclusion that the radio pair "gives little leverage along the arc" holds only for this fixed trajectory, startup offset and gate widths. The 11.0 km farthest accepted witness shows the along-arc spread at the boundary. The supplementary controls (random substitutions passing 187/8,192) show a non-trivial pass rate for mismatched pairs.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: sensitivity.csv "both": -0.05 Hz gives 0, 0 gives 16,899, +0.05 gives 39,679, +1.0 gives 757,002. All match. witness.csv: 34/34 within 120 m pass. edges.csv limits -41.133/+31.396 km match.
- Rigor notes: Plan first (e3fdc59). FOLLOWUP.md attacks are post-measurement and labelled. Clear statement that the narrow strip is an optimiser-edge artefact.
- Location relevance: NONE. It shows the 1005 "precision" is illusory.
- Open or dropped threads: None.

## What was staged and what was excluded

Staged from the study's `src/` folder: 19 files, 162 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `challenge.log`: excluded type .log (1660 B)
- `controls.log`: excluded type .log (461 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.replay`: hidden/replay clone, VCS, env or vendored
- `scan.log`: excluded type .log (10293 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
