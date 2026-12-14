# Referee record: joint_ref

## Blind referee verdict: PASS-WITH-NOTES

- Question: Do the four prescribed cruise tracks pass a hard ±7 Hz screen at 19:41 and at the last call?
- Headline: All four miss ±7 Hz at 19:41 (−7.65 to −7.82 Hz). No shared offset rescues the six-reading set (best worst-error 7.08–7.27 Hz).
- Numbers rerun or recomputed: `sh verify.sh` (4.6 s) ran to VERIFIED. Output equals RECEIPT.txt exactly. Matches the README on 19:41 error, +6.51 to +6.72 Hz last call, minimax 7.079–7.269 and 8.233–8.428, timing miss 53.02–53.29 μs, RMS 4.37–4.49, 286 primary/93 seeds, 36 selected/4 seeds.
- Notes: The minimax margin over 7 Hz is only 0.08–0.27 Hz. The "hard screen" is the authors' own, set at one σ of the published model, and the README says so. It is a conditional rejection of these examples, not of routes. The "last call alone drives" claim is true (the last reading is the maximum). The README links ../cbias and cites a clean clone (cbf861c) that is not here. Reproducing the 72 count rows needs the copied `input/` files, which are present and hash-listed in SHA.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: RECEIPT.txt and residuals.csv give 19:41 BFO -7.785/-7.823/-7.650/-7.698 Hz and timing -53.0 to -53.3 us. I recomputed the minimax as half the range of the six readings: R1_tas (6.627+7.785)/2 = 7.206. It matches. Counts 286 primary/93 seeds and 36 selected/4 seeds are in RECEIPT. The fresh replay printed VERIFIED.
- Rigor notes: Plan first (a0a0eab). The README is careful that 7 Hz is 1 sigma and not an exclusion. It reuses sibling fuel and contact calculations and does not redo them.
- Location relevance: NONE. The tracks are conditional examples, and the README says so.
- Open or dropped threads: 19:41 BFO bias. The same -6 to -8 Hz miss at 19:41 appears in lightwind (-7.6 to -8.0) and lightjoin (-6.0 to -6.2). It looks systematic across these studies. No study in this batch tests whether the cause is the 19:41 bias/model or the routes (the README defers to cbias).
- Flag not in the blind referee's notes: Ledger adds: the same -6 to -8 Hz miss at 19:41 appears in lightwind and lightjoin; it looks systematic (a 19:41 bias/model issue rather than a route issue) and no study in this batch tests the cause.

## What was staged and what was excluded

Staged from the study's `src/` folder: 28 files, 1065 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
