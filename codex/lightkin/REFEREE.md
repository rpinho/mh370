# Referee record: lightkin

## Blind referee verdict: PASS-WITH-NOTES

- Question: Can a constant-speed route with one turn reach the reported Sumatra light position (18:55:37) and pass the early radio checks? Is that test selective?
- Headline: Four speeds (478–481 kt) reach the reported point and pass the early checks. 7 of 16 displaced controls (20 or 40 km) also pass, so the radio data cannot identify the light. All passing routes fail a later hourly timing.
- Numbers rerun or recomputed: `sh replay.sh` (12 s, offline, self-contained) ran fully. All four SHA256SUMS entries were OK, so regenerated routes/grid/border/classes are byte-identical to the staged files. Independent recount from the csv files: 132 passes, 117 pass all call records, 0 pass all three later hourly timings, 376 rechecks. Reported-site rows 478–481 kt match the README table exactly (e.g. 480 kt: −10.64 μs, −6.87 Hz, +81.44 μs). Two-speed near miss 7.73 Hz and the 481.64 kt/7.034 Hz solution reproduce. 6,644 = 22 × 2 × 151 speeds.
- Notes: The 19:41 frequency passes by only 0.03–0.33 Hz (−6.67 to −6.97 vs 7). The README says that threshold-crossing cannot exclude a route. The 7 Hz and 29 μs gates were chosen after seeing the near miss, which the README admits. The "7 of 16" count is the count of displacement tags with ≥1 pass (4 at 20 km, 3 at 40 km). The first reported-site two-speed model failed by 0.73 Hz. The headline is carefully worded and does not claim identification. No wind, fuel or roll dynamics.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: grid.csv: reported/constant passes = 4 at 478-481 kt and smooth = 0. Passing displaced tags: 20 km N/NE/E/SE plus 40 km NE/E/SE = 7 of 16. Total passes sum to 132. late = 0 for every row ("none passes all later hourly timings unchanged" matches).
- Rigor notes: Plan first (c7fceeb). EXTEND.md is openly labelled as written "after seeing the near miss" (7.034 Hz), and the README says so. The controls are the strong part.
- Location relevance: NONE. The test is explicitly non-specific.
- Open or dropped threads: None. The later-route question is covered by lightwind and displaced.

## What was staged and what was excluded

Staged from the study's `src/` folder: 12 files, 163 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
