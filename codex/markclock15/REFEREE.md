# Referee record: markclock15

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: What is the earliest chart time (relative to the reference clock) at which a position-independent Doppler screen allows the two bursts to occur, for the ten inherited chart histories?
- Headline: At least 48.59 chart seconds later than the reference (free orientations, 2.5% velocity margin), or 57.73 s under one common rotation with no padding. Case 4 sets both limits. Only cases 3, 4, 5, 6 and 10 survive any screen. These are necessary inequalities, not a joint solution.
- Numbers rerun or recomputed: `replay.sh` cannot run: `boeing.zip` and the Python environment are unstaged. Recount from `offsets.csv` (min over six interpolators of `earliest_lower_s`): case 3 190.721/190.700/190.700/189.998, case 4 57.736/57.301/48.596/46.177, case 5 822.724/822.720/822.720/748.793, case 6 99.773/99.760/99.760/44.929, case 10 —/—/52.357/49.611, cases 1, 2, 7, 8, 9 none. This matches the README table exactly. `bounds.json` matches the quoted ranges (0.6087–0.6521, 167.70–277.56 Hz, 0.010914, 0.617 Hz).
- Notes: The headline numbers are truncated rather than rounded (48.596 → "48.59", 57.736 → "57.73"). This is conservative and immaterial. The result is relative to a chart reference clock, and the README states that ±10/±30 s of reference uncertainty weakens 48.59 to 38.59/18.59 s and ±60 s removes the separation. The "no earlier time survives" claim is also conditional on 400 m/s, the ±570 μs enclosure, and the chart interpolators. It cannot constrain an arbitrary interpolant (stated).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: offsets.csv minima: case 4 free 48.596, shared 57.736, drift 57.301, extra10 46.177. Case 10 free 52.357. Case 6 shared 99.773. Case 5 822.72. Cases 1/2/7/8/9 empty. All match.
- Rigor notes: Plan first (725aef3). "Preliminary timing diagnostics preceded the synthetic checks" (disclosed). The README says a +-60 s reference error removes the guarantee.
- Location relevance: NONE.
- Open or dropped threads: The chart reference timing error (+-60 s) decides everything here and in markaltcontinue. No study pins it down.

## What was staged and what was excluded

Staged from the study's `src/` folder: 27 files, 71 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `boeing.zip`: excluded type .zip (281237 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./__pycache__`: hidden/replay clone, VCS, env or vendored
- `dir tmp/check/.git`: hidden/replay clone, VCS, env or vendored
- `tmp/check/boeing.zip`: excluded type .zip (281237 B)
- `tmp/last.log`: excluded type .log (668 B)

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
