# Referee record: simfreq

**Referee verdict: PASS-WITH-NOTES**

- Question: Which simulated records reproduce both measured frequencies, not just the 184 Hz drop?
- Headline: Five of ten can produce the drop. Only three (cases 3,4,5) pass both absolute frequency and timing anywhere on the grid. All have <37 s of record left.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `rotations.csv`, `sweep.txt`, `main.txt` agree (remaining time 25.473 / 36.723 / 16.598 s; case 5 passes the tight ±6.5 Hz test; cases 3 and 4 do not; nominal `main.txt` counts show 3 and 5 pass with restart). Not rerun: `boeing.zip` absent.
- Notes: Passing requires a restart excess of 17–130 Hz plus ±13 Hz noise. The README calls it a necessary condition. Random swaps keep compatible corrections often, so passing pairs are "weak evidence" (the README says so). No impact-time or location inference.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: rotations.csv, recomputed: case 3 first 543.5–550.375 with max remaining 25.473; case 4 408.25–409.25 / 36.723; case 5 1866.375–1873.875 / 16.598. Only case 5 has eps = 6.5 (tight) rows. All match.
- Rigor notes: Locked plan came first. The first sweep used a shortcut that lost 73 of 574 witnesses. This was caught, fixed and documented (EXTEND.md).
- Location relevance: NARROWS, weakly. Sims give no support for the 557 s extra flight in the edgeprior scenarios.
- Dropped threads: None.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
