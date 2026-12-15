# Referee record: markcatalog

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Which of the 15 frozen centres were already present in prior local image/gap catalogs?
- Headline: 431 was partly mapped already (45% gap overlap). Only 671, 674 and 1357 lack a prior feature match. This is novelty relative to the checked records only, not evidence of missed coverage or a detection.
- Numbers rerun or recomputed: `verify.sh` cannot run: `match.py` reads many sibling trees (`../../markfullscan`, `simsmall`, `surveygap`, rasters), none staged. Recount from `matches.csv`: simsmall matches ≤50 m for 10 centres (205, 206, 600, 603, 723, 725, 931, 935, 1606, 1670) and ≤25 m for 7, as the README says. 671/674/1357 have simsmall distances 15.2/14.9/6.1 km. Centre 75's old automatic match is at 169 m (0.401 vs 0.399 km²). Centre 431's derived gap share is 44.998%. 1606/1670 are 84.657%/73.154% (README: ~85%/73%). No technical contact within 1 km. `expected.txt` controls: 4,096 hits ≤100 m, 0 beyond, 0 scrambled.
- Notes: The README's table is consistent with the staged `matches.csv`. The claim is scoped to "these local catalogs" and says that absence of a chart mark is weak evidence. 671 and 674 are neighbouring features, as the README says. Their agreement is not independent. Whether 431's partial overlap counts as a prior match is a judgement call (45% overlap, different boundaries). The 705-point historical comparison and nonspecific samples are controls only. The "frozen" claim relies on `FREEZE.md` and git history that are not staged.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: matches.csv: 671/674/1357 have every catalog distance >= 1.9 km (sim 15.2/14.9/6.1 km, local 24.8/24.8/5.4 km). The others match within 50 m (e.g. 206 sim 1.6 m, 935 local 4.4 m). 75 oldauto 169 m on the same blank. expected.txt thresholds: sim 7 at 25 m and 10 at 50 m, matching.
- Rigor notes: Freeze first (0e75e63). Thresholds fixed in advance. 75 relies on same-component rather than the <=100 m rule, which is disclosed.
- Location relevance: NONE. Novelty only relative to the local catalogs.
- Open or dropped threads: Unmatched 671/674/1357 were radio-tested in markradio15 (fail) and vessel-checked in markvessel15. Not dropped.

## What was staged and what was excluded

Staged from the study's `src/` folder: 9 files, 24 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./__pycache__`: hidden/replay clone, VCS, env or vendored

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
