# Referee record: markchordmap

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: If the blind kinematic screen (markchord) is applied, what happens to the grid ranking of the original leader (block (43,8)-type leader) and the families that drive it?
- Headline: Recovery family 35624 (432 descendants, turns −80.70° to −68.45°, min A-bound 12.856–14.243 m/s²) is excluded at 300 m/s, 9.81 m/s². Applied to recovery trajectories, 426 of 2,907 are kept, the original leader falls from 1st to 389th (mass 1.8245% → 0.02487%), the original ten drop from 14.434% to 9.768%, and the top block moves 186.36 km. Conditional on caps that the data do not select.
- Numbers rerun or recomputed: `replay.sh` cannot run (needs `markgrid` arrays and `flaphold` env). Recount from the staged `result.txt` and `summary.csv`: 432 descendants, root RMS 12.8556–14.2433, root angles −80.6967 to −68.4458, `normal` 426 kept / rank 389 / 0.000249 / 0.09768 / 186.36 km. `release_turn` retains 89 roots, leader 22nd. `straight_glide_screened` leader 420th. `loose` returns the leader to rank 1. `result.txt` shows 4,096 controls, scrambled retention 41–89 of 432.
- Notes: Every quoted number matches the staged outputs. The result is conditional by construction. Moving the caps by modest amounts (A 14.7 at 340 m/s, or 19.6) restores the leader, as the README says. The "release_turn" variant keeps 89 and returns the leader to 22nd, so "leader falls" depends on the terminal-turn assumption. Descendants are correlated optimiser outputs, and the scramble control is not a significance test (stated). The headline on "family supplies 46.16% of glide weight" was not recomputed.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt root RMS minimum 12.86-14.24 m/s2, matching. "normal ... rank 389 mass 0.0002487 ten 0.0977", matching. release_turn rank 22 and straight_glide_screened 420, matching. At 19.62/340, rank 1 again ("loose").
- Rigor notes: No plan. Explicitly "unblinded" after markchord. Rank depends entirely on unjustified caps, which the README says.
- Location relevance: WIDENS. The markgrid top square is an artefact of one optimizer family whose 45 s step needs >= 12.9 m/s2.
- Open or dropped threads: "A gradual turn starting later would need a new integration." No study does this.
- Flag not in the blind referee's notes: Ledger adds: no pre-registered plan; explicitly unblinded after markchord.

## What was staged and what was excluded

Staged from the study's `src/` folder: 10 files, 105 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
