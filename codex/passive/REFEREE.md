# Referee record: passive

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: If the prescribed descent is replaced by force-driven zero-thrust response, how many of 39 selected states still match both messages?
- Headline: One of 39 matches (fixed lift coefficient from the first message). Release 0.25 s earlier and none match.
- Numbers rerun or recomputed: RECOMPUTED from `passive.csv` (checksum OK): the table (1/0/13; 12/1/26; 0/0/0; 0/0/0) matches. Index 2925 has load 0.307 → 0.415, sink 74.0 → 65.3 m/s and frequency 6.7 → 36.7 Hz. Leads 2/5/10/20/120 s have no matches. Distinct states (39, 33, 17, 17, 2) match. At 0.25 s, 14 constant-load cases match under −10 Hz. **Not rerun**: `passive.py` needs `poweredjoin` and `routeweather`.
- Referee notes: The single "pass" is a knife-edge model result, as the README says. It is not evidence for any pilot action. The README's "−10 Hz" column shows the outcome is sensitive to the assumed bias. Rows reuse earlier branches.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: passive.csv grouped: lead 0 const_cl passed 1, tight 0, m10 13. const_load 12/1/26. relax_3 and relax_10 0. lead 0.25 const_load m10 14, else 0. All leads ≥ 0.5 are 0. Matches.
- Rigor: Registration 3971a68 first. Short-release check separated as post hoc (e4cf168). Results depend on the oscillator bias (−10 Hz rescues 13–26).
- Location relevance: NONE (a negative result for the constructed trajectories).
- Dropped threads: 6-DOF/pitch-moment model named as missing. flapwindobs and lifehrot cite it.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
