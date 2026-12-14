# Referee report: markradio15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Could any of 15 unmatched/native display gaps fit the radio (timing+BFO) screen of the 10 simulated Boeing paths, within ±60 s and 2 km travel?
- Headline: None of 15 passes; earliest chart offset >163.9 s with 2 km travel; centers 431, 600, 1357 have no surviving interval; a 2 km cap is not physical (case 4 can travel 4.44 km) but the actual case-4 pullout vector leaves 0 intervals in 96 comparisons
- Numbers rerun or recomputed: not rerunnable (boeing.zip, ../../env, sibling READMEs absent). Recomputed from bounds.csv: min lower_s at 2 km = 163.97 (hermite)/163.99 (linear), inf for 431/600/1357; pullout_test.csv 96 rows all `first=inf`; bisected.csv 3.250/3.350/8.075 km; distances.csv 12.36/13.15 km match
- Referee notes: Conclusion is conditional on the inherited link model and on those ten simulated paths: it says nothing about where the aircraft went. A finite surviving interval is "unresolved", not feasible. Authors admit the random-recombination negative control rejects nothing (ineffective); only reversed-message control is discriminating. README says halving the descent floor removes the travel contradiction, i.e. the 2 km-based result is assumption-sensitive. The "difference-only" test leaves case 4 at up to 133.85 Hz (unresolved) — not a rejection. Several cross-links point to folders not present.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: WEAKER
- Ledger check: bisected.csv linear case 4 joint = 2825/2950/7950 m ✓. distances.csv 671/674/1357 = 12.36/13.15/0.41 km ✓. pullout_test.csv has 96/96 rows with first = inf ✓.
- Rigor: Plan first (9e88355). Controls passed. The "unshifted" negative control was ineffective, which the README admits.
- Location relevance: NONE. Weakly argues against these 15 gaps as Boeing-case endpoints, nothing more.
- Dropped threads: The headline rests on two caps that sibling work showed are not hard limits. The 2 km travel cap is beaten by a 3.835 km pullout (markvelocity15). The 6 Hz startup cap is not a measured bound (markstartup15), and 9.75 Hz flips 671/674 (markradioaudit). Weaker claim that holds: "no fit under a 6 Hz startup cap, a common translation and these 10 histories". The differential test stays unresolved for case 4 (133.85 vs 132 Hz).
- **Raised in the ledger, not by the referee:** The ledger rates this study WEAKER than its headline. "None of the 15 gaps passes" depends on the 2 km travel cap and the 6 Hz startup cap, and sibling studies show neither is a hard limit: a 3.835 km pullout exists (markvelocity15), the 6 Hz cap is not a measured bound (markstartup15), and a 9.75 Hz startup excess admits sites 671 and 674 (markradioaudit). The weaker claim that holds is: no fit under a 6 Hz startup cap, a common translation and these 10 Boeing histories.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.log` ×10, `.zip` ×1, `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
