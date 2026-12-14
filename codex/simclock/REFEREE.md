# Referee record: simclock

**Referee verdict: PASS-WITH-NOTES**

- Question: Which archive second corresponds to the plotted reference in ATSB Fig. 6?
- Headline: Frequency matches (cases 3,4,5) occur far later than the alignment: reference at 246.4 / 244.4 / 969.6 s, minus 120 s, vs frequency windows 543–550 / 408–409 / 1866–1874 s.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: Cross-checked `fit.txt`, `controls.txt`, `verify.txt`, `clock.csv`. Matches README (246.43, 244.37, 969.6, window distances 256.3/89.0/241.75, perturbation 242–251, 11,250 and 3,990 ft/min, 78.57 px). Not rerun: needs `boeing.zip` and the chart JPEG.
- Notes: The chart alignment is registered by hand-tuned fits with a scale (18.7–19.1 px/NM) that disagrees with the chart's bar (~16.8). The README says the reason is unresolved. Case 4 is 51% obscured (residual 46.9 px at 95th percentile). The "minus 120 s" origin is an assumption, not an event time. Controls do not prove uniqueness (67/4096 coincident matches after permutation).

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: clock.csv reference_s 246.43/244.37/969.60. verify.txt minimum separation 255.26/89.82/240.63 px, with 78.57 px worst case after a ±8.027 s shift. Common point RMS 0.598 (7 traces) and 0.688 (10). All match.
- Rigor notes: Plan commit came first and the frequency windows were supplied before the test. Exploratory alignment is kept and labelled. The scale mismatch is unresolved and disclosed (fitted 18.7–19.1 px/NM against a scale bar of 16.8).
- Location relevance: NONE. A timing convention, not a location.
- Dropped threads: Why the fitted scale differs from the chart scale bar (18.7–19.1 against 16.8 px/NM) was never resolved by a later study.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `extract.pdf`: type excluded (.pdf, 168294 B)
- `chart33.jpg`: type excluded (.jpg, 82664 B)
- `boeing.zip`: type excluded (.zip, 281237 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
