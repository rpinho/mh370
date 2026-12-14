# Referee record: marktailsref

**Referee verdict (blind): PASS-WITH-NOTES**

- Question: In the RAT glide simulation, how much horizontal displacement is missed if only the normal projection is used?
- Headline: Median outward projection is 11.91 NM, but median endpoint distance is 30.50 NM (positive bank) and 44.81 NM (negative bank). The signed tangent matters.
- Numbers rerun or recomputed: **RERUN** `audit.py` (about 4 s) gives output byte-identical to `results.txt`. RECOMPUTED: README tables, 195 strip / 84 disk, 129 / 16, 26.01 NM, slope +0.771 NM/deg, shuffle interval 43.14–48.74 NM and site means all match.
- Referee notes: (1) `audit.py` checks the stored `paired.csv`. The full simulation regeneration (`replay.sh`) was not run, and its source is a private checkout pinned by hash. (2) Headings and sites are imposed inputs, one static wind column per run, and end lat/lon is illustrative. (3) The +0.771 NM per degree latitude slope applies to six fixed profiles at one time. The README says so. (4) No flight data were used.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: paired.csv: medians across/along_sw/range = 11.91/21.79/30.50 (pos), 11.60/−35.82/44.81 (neg), 11.68/−7.78/37.89 (all). 129 rows with abs(across) ≤ 10 NM, of which 16 have range ≤ 10 NM. Pearson(across, along) = 0.030. All match.
- Rigor: No PLAN file (2 commits, 1 min apart). Analysis is descriptive and the controls pass (calm-wind symmetry to 4e-13 NM, step halving < 8e-5 NM). Wording is careful: "no geographic likelihood".
- Location relevance: WIDENS: a glide endpoint can sit 20–70 NM along-arc from its start, not just across it. A strip-width-only search band is too narrow under this simulator.
- Dropped threads: Sensitivity to initial heading, varying bank and along-route wind was not run (stated as limits). markalong did a paired projection afterwards, so this is only partly open.
- Added note: Ledger: no PLAN file (2 commits, 1 min apart). Sensitivity to initial heading, varying bank and along-route wind not run.

## What was excluded and why

Excluded by the staging rules: .git history, virtual environments, __pycache__/lint caches, rerun/scratch copies (.replay/, tmp/), .gitignore, logs, raw or cached data archives, and any file over 500 KB.

Most replay scripts check inputs from sibling study folders or raw archives that are not part of this package, so they stop at the first checksum here.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
