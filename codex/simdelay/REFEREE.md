# Referee record: simdelay

**Referee verdict: PASS-WITH-NOTES**

- Question: How late would the two satellite messages have to be after power loss?
- Headline: None of 10 records supports a 90–150 s delay (upper bound 71.34 Hz nominal, 123.61 Hz including case-5 second visit, vs 132 Hz needed).
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `result.txt` matches the README table (71.34/138.01/167.10; 105.52/138.01/158.42; 123.61/146.92/158.42; 210.37 s for 152 Hz). Rerun of `elapsed.py` failed immediately: `boeing.zip` is absent, so `replay.sh` as shipped cannot pass.
- Notes: Conditional on the chart-derived clock origin (from simclock) and the 132 Hz necessary condition. The 704 combinations are not independent observations (README says so). The 180 s window leaves case 4 unresolved, and the README says so.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt: nom 150 s 71.34; common 105.51; all-704 123.60; delay132 167.11 (nom) / 158.42 (aff); delay152 210.37. All match the table.
- Rigor notes: Plan (6c4cc3d) came 1 min before results. Post hoc in spirit (it opens with "we know the nominal reference fails"), but the plan was fixed before this calculation.
- Location relevance: NONE.
- Dropped threads: The README says cases 4 and 6 at 180–220 s are not shown to fit both frequencies together. No later study ran a joint fit at those delays (simjoint uses the chart radius instead). Still open.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
