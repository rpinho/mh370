# Referee record: markclockdata

## Blind referee verdict: PASS

- Question: Can the released predeparture log-on bursts calibrate a common frequency correction to 0.05 Hz for the final pair?
- Headline: No. There are no predeparture R600 requests, no predeparture R traffic on the final channel unit, and only one pre-pushback same-class R pair near the final 8.027 s lag. Two similar 6.5 s pairs have means 2.5 Hz apart (selected extreme of 62 comparisons).
- Numbers rerun or recomputed: Reran `controls.py` (0.3 s) and `analyse.py` (0.3 s) on a /tmp copy. `controls.log` and `analysis.log` hashes equal OUTPUTS (4303e687…, e2c1d3b8…). `contrasts.csv`, `summaries.csv`, `trains.csv` and `corrected.csv` are byte-identical to the staged copies. From `messages.csv`: rows 34/38/42/47 are 86, 87, 89, 89 Hz at 16:06:46.906/53.406/59.406/05.906 (means 86.5/89.0). Exactly 62 raw same-class comparisons, maximum | contrast | 2.5 Hz. Pre-16:30 channels contain only R1200 and T1200, with no R600. Adjacent-equal R 20/36 vs 14.09 (92/8192), T 18/23 vs 11.86. Controls: 8,192 recovered, 51/8192 shuffled feasible.
- Notes: `read.py`, `text_check.py` and `contrast.py` (PDF parsing, satellite-geometry sensitivity) need the unstaged PDFs, so the transcription of the 597 log rows and the 0.037–0.305 Hz geometry bounds are not rechecked. The 2.5 Hz figure is a selected extreme of 62 overlapping comparisons (the README says so), and its cause is unresolved. The README carefully limits the conclusion to "this log cannot establish 0.05 Hz".

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: contrasts.csv: 62 same-class comparisons per trend. Maximum contrast detrended 2.452/2.423/2.433 Hz, rows 34/38/42/47, matching. messages.csv values 86, 87, 89, 89 Hz, matching. (Raw maximum 2.5 uses row 43, a tie at 89 Hz. Immaterial.)
- Rigor notes: Plan first (5da3670). CONTRAST.md was added after the census and declared. The README correctly says the 2.5 Hz is a selected maximum and not an error floor.
- Location relevance: NONE.
- Open or dropped threads: Needs independent startup/trajectory measurements. Not available.

## What was staged and what was excluded

Staged from the study's `src/` folder: 20 files, 318 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `analysis.log`: excluded type .log (3592 B)
- `audit.log`: excluded type .log (283 B)
- `contrast.log`: excluded type .log (1763 B)
- `controls.log`: excluded type .log (247 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir ./.replay`: hidden/replay clone, VCS, env or vendored
- `pairs.csv`: over 500 KB (1429694 B) sha256=502d6ed2e35fd065492053f8bcbf467b2c54545c5b3743b9e454c41f160a9318
- `read.log`: excluded type .log (619 B)
- `tmp/pdfs/p1.png`: excluded type .png (120580 B)
- `tmp/pdfs/p2.png`: excluded type .png (52332 B)
- `tmp/pdfs/p3.png`: excluded type .png (136992 B)
- `tmp/pdfs/p39.png`: excluded type .png (165269 B)
- `tmp/pdfs/p4.png`: excluded type .png (155428 B)
- `tmp/pdfs/p41.png`: excluded type .png (125268 B)
- `tmp/pdfs/pc11.png`: excluded type .png (16255 B)
- `tmp/pdfs/pc12.png`: excluded type .png (14969 B)
- `tmp/pdfs/pc9.png`: excluded type .png (16324 B)
- `tmp/pdfs/pi10.png`: excluded type .png (118908 B)
- `tmp/pdfs/pi12.png`: excluded type .png (164591 B)
- `tmp/pdfs/pi16.png`: excluded type .png (172672 B)
- `tmp/pdfs/pi5.png`: excluded type .png (138471 B)
- `tmp/pdfs/pi6.png`: excluded type .png (257500 B)
- `tmp/pdfs/pl10.png`: excluded type .png (143100 B)
- `tmp/pdfs/pl11.png`: excluded type .png (145089 B)
- `tmp/pdfs/pl4.png`: excluded type .png (155428 B)
- `tmp/pdfs/pl43.png`: excluded type .png (154236 B)
- `tmp/pdfs/pl8.png`: excluded type .png (148184 B)
- `tmp/pdfs/pl9.png`: excluded type .png (144617 B)
- `tmp/pdfs/pr332.png`: excluded type .png (159075 B)
- `tmp/pdfs/pr47.png`: excluded type .png (160333 B)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
