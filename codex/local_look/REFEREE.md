# Referee record: local_look

## Blind referee verdict: PASS-WITH-NOTES

- Question: Can the heading of an AUV survey line be recovered from the edges of the published AUV overview mask (site 13102 in particular), validated against GA headings from HUGIN filenames?
- Headline: The visible edges fail the heading check. Method agreement with listed HUGIN headings is 2 of 8 at 10 km (best 4 at 30 km), below the 6 required. At 13102 the nearest 5 km have no edges and the estimate moves from ~48° at 10 km to ~95° at 30 km.
- Numbers rerun or recomputed: `axes.py` (synthetic test) ran: 4,096/4,096 planted edges within 5° for all three methods (p99 0.65°/0.27°/0.55°). `fit.py` cannot run, because `auv.npz` (the mask) is not staged. I ran `judge.py` on the staged `fit.csv`. Its assert (<6) passed. HUGIN passes 0/2/2/2/4 at 5/10/15/20/30 km, other 8/12/12/16/13, constant-50° guess 6 of 8 HUGIN and 32 of 34 others. 13102 estimates at 10 and 30 km match the README (47.26/49.81/47.23; 95.13/93.78/94.45). `fit.csv` and `p2.geojson` hashes OK.
- Notes: Only the downstream judgement is reproducible. The mask-to-edge extraction (`../coverage_priority/extract.py`, `auv.npz`) is not available. The "fail" rests on the authors' own threshold (≥6 of 8, 36 edge cells, 10° agreement) and on the headings in GA's filenames, whose catalogue is dominated by ~50°. The README says that is a weak test. Two HUGIN headings are ~178°, so the 50° constant would not be uniformly right. The title "published AUV edges fail the heading check" is slightly stronger than the evidence, which concerns this display proxy. The README states this limit itself ("failure concerns the proxy"). No coverage-gap inference is made.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed from fit.csv with the stated rule (n >= 36, all three methods within 10 deg of each other and of the heading). HUGIN 0/2/2/2/4 and others 8/12/12/16/13 at 5/10/15/20/30 km match exactly. 13102 estimates 47.3/49.8/47.2 deg at 10 km and 95.1/93.8/94.5 deg at 30 km match.
- Rigor notes: Plan (e16b313) froze the 6-of-8 threshold before the run. A clean pre-registered negative.
- Location relevance: NONE.
- Open or dropped threads: None.

## What was staged and what was excluded

Staged from the study's `src/` folder: 11 files, 62 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `auv.npz`: excluded type .npz (500615 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
