# Referee record: radarclock

**Referee verdict: PASS-WITH-NOTES**

- Question: Which clock (Boeing 18:01:19 vs DST 18:01:49) fits the radar segment?
- Headline: First three Boeing Table 3 rows give 18:01:48.51 (bounds 18:01:37.87–18:01:59.19), matching DST; cannot prove a typo.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: **Rerun** `check.py`: output identical to the first 19 lines of `result.txt`. Hand-checked 3197 s = 17:06:43, 18:02:05.80 decimal-hour sum, 18:27:31.06 total, 1223 s vs 0.34 h. `map.py` NOT rerun: `points.npz` is absent although `replay.sh` and SHA256SUMS require it.
- Notes: Inputs `d,q,s,w,h` in `check.py` are hand-copied from the Boeing PDF and cannot be checked here. The bold headline gives the 18:01:48.51 centre; the ±10 s bound is in the next paragraph. Coastline-fit distances (169.90 / 171.93 / 172.08 NM) match `result.txt` but are unreproducible here. As shipped, `sh replay.sh` fails on the missing `points.npz`.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt middle row cumulative = 108.51 s after 18:00 (18:01:48.51), range 97.87–119.19 s, which matches the README. 1223 s / 3600 = 0.3397 h, so it rounds to the printed 0.34 h. 1253 s = 0.348 h, so it does not. The five legs sum to 1651.06 s (18:27:31.06). Map fits give 169.90, 171.93 and 172.08 NM, which matches.
- Rigor notes: PLAN commit (c52f0da) came before the results commit. The second timeline and image test were added later and are labelled as such. Synthetic controls test arithmetic only. The wording is careful: it says it cannot establish a typo.
- Location relevance: NONE. Clock bookkeeping only.
- Dropped threads: README asks to rerun the earlier endurance/fuel numbers with both clocks and the final leg varied separately. Only clocklink (route link) used both clocks. No fuel study re-propagated them. Still open.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `points.npz`: type excluded (.npz, 32219 B)
- `.scratch/fig.png`: type excluded (.png, 913882 B)
- `.scratch/atc.pdf`: type excluded (.pdf, 771636 B)
- `.scratch/page5.png`: type excluded (.png, 213421 B)
- `.scratch/page4.png`: type excluded (.png, 290610 B)
- `.scratch/page3.png`: type excluded (.png, 757276 B)
- `.scratch/page2.png`: type excluded (.png, 854171 B)
- `.scratch/fresh/.git/`: excluded dir (vendored/cache/git)
- `.scratch/fresh/points.npz`: type excluded (.npz, 32219 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
