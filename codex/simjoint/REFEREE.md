# Referee record: simjoint

**Referee verdict: PASS-WITH-NOTES**

- Question: Do the radio and the chart agree at the plotted alignment?
- Headline: At the plotted reference (±60 px, ±8.027 s) the modeled drop is too small in all ten records (≤120.69 Hz vs 132 Hz needed).
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `result.txt` matches (120.69 Hz at 40 and 60 px, 34.53 Hz at 10 px, 64.76 px minimum separation, 73.26 px for the nominal fit, 364.78 Hz at 80 px). Not rerun: `boeing.zip` absent.
- Notes: Depends on identifying the plotted reference with the transmission epoch. At 80 px the bound (364.78 Hz) no longer excludes anything, and the README says so. The 132 Hz requirement includes generous noise and restart. Heading-rotation assumptions change the bound (simbound notes a 138.38 Hz variant).

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt hz40/hz60 = 120.6876 (case 5). px132 minimum radius 64.76 px (free4 fit). hz10 = 34.53 at ±8.027 s. All match.
- Rigor notes: Rule fixed 1 min before results. Depends on equating the plotted reference with the transmission epoch, which is stated.
- Location relevance: NONE. It weakens using the sim endpoints as analogues for the final messages.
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
