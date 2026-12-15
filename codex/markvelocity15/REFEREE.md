# Referee record: markvelocity15

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: Can a 2 km terminal-travel cutoff exclude case 4/10 trajectories, under flat still-air point-mass mechanics?
- Headline: A 2 km cutoff can exclude compatible case 4 trajectories (witness reaches 3.43–4.44 km). Case 10 at a 5 g cap is below 1.18 km.
- Numbers rerun or recomputed: RECOMPUTED: bound formula applied to README inputs gives case 4 at 1 g = 1.1206 km (README 1.121); case 10 at 5 g = 710 m; critical angle at 1.5 g 12.09 deg from my formula vs 12.14 deg in `results.json` (small difference, probably from the speed definition used). `witness.csv`: energy strictly decreasing, peak specific force 2.480 g vs 2.292 g initially, 3.426 km at 11.16 m, 4.4415 km at datum all match. `limits.csv` max case 10 at 5 g is 1.131 km; `results.json` gives 1.174 km (the README's 1,175 m). **Not rerun**: `audit.py` needs `boeing.zip` (absent).
- Referee notes: The README's 1,175 m comes from a separate envelope rather than the 27-case grid in `limits.csv` (max 1,131 m). Both stay under 1.18 km. The counterexample needs an aggressive 2.48 g pull-out. The README says this and that no aerodynamic or structural envelope was supplied. The bounds assume flat, still air and non-increasing energy.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed the 1 g bound for Case 4 from results.json: H = 147.52, d = 59.13, s = 313.27 → t = 3.527 s, travel = 1,121 m (matches 1.121 km). floor10_m = 3,835; uniform_5g = 1,174 m. Matches.
- Rigor: Plan 9eb7c3a is 3 min before. The counterexample is hand-constructed and labeled hypothetical. Point-mass, still-air.
- Location relevance: WIDENS (slightly): the Case 4 end could be ~4 km past the last record, not ≤ 2 km.
- Dropped threads: No aerodynamic/structural envelope check of the 2.48 g pullout. That is stated, and no study did it.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.
A .zip input archive and the tmp/ check copy not staged.
Scrub: a local interpreter path in replay.sh was replaced with `<local>/...`.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
