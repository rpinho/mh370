# Referee record: simdisk

**Referee verdict: PASS-WITH-NOTES**

- Question: What can the enclosed 5.73 km² blank in the public mosaic tell us?
- Headline: The blank is verified in AUV and Deep Tow overview data (5.730865 km², nearest positive pixel 1,029.60 m). A favourable free-time radio example (case 4) survives; all ten paths fail when tied to the plotted reference within 60 s.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `bound.txt` agrees with the README (1029.599 m, local max 1029.5744–1029.6431, layer 2 = 256 at all 4,194,304 samples, layer 3 3,043,514 zeros). Not rerun: `tiles.npz` absent.
- Notes: The site was chosen after the larger simmap scan (README: "retrospective"). Zero is treated as no-data by convention, and layer 3 is 97% zeros. The radio witness depends on a chosen height rounding and fails under random 4,096 draws. The blank lies inside two approximate 2018 outlines, which the README mentions. The study does not establish any coverage failure.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: shapes.txt: area 5.730865 km², closed, no holes. Dropping layer 0 or 1 (AUV/DT) opens it to the clip edge. Erosion 1030 m gives 0 area. bound.txt centre 1029.599 m.
- Rigor notes: Plan came before results. Retrospective selection is disclosed (simmap found it). The gap was already marked on mh370map. The case-4 witness needs chosen ±0.49 ft altitude tweaks, which is admitted.
- Location relevance: Points to 34.561°S 93.203°E only as a known survey-mosaic gap. It adds no aircraft evidence because the radio fit fails the chart clock.
- Dropped threads: Acceptance or sensor logs for the gap. marknav later added 2018/2025 surface-track proximity, but accepted-swath records remain unobtained.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `footprint.png`: type excluded (.png, 1043401 B)
- `boeing.zip`: type excluded (.zip, 281237 B)
- `tiles.npz`: type excluded (.npz, 2700627 B)
- `component.wkb`: type excluded (.wkb, 35261 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
