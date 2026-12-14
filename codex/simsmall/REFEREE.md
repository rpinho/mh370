# Referee record: simsmall

**Referee verdict: PASS-WITH-NOTES**

- Question: Which enclosed display blanks outside later outlines fit the radio data?
- Headline: Four selected centres (C5–C8) fit both messages with no assumed travel beyond the simulation, outside both later estimates. A fifth (C10) needs a 2 km extrapolation. None pass when tied to the plotted reference ±60 s.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `results.csv`, `pairs.csv` and README checked for consistency (e.g. C5/C6 at 1868.25/1868.5 s, case 5). Not rerun: raster caches and `boeing.zip` absent.
- Notes: **Wording ambiguity:** the headline says "no assumed travel beyond the simulation" but the scorecard says "narrow with linear continuation" for C5, C6, C8. Say which. The radio test is the free-clock one, not the both-calibrations timing test of simmap/simendref. simmap says none of 10,605 permissive centres pass B alone, so the two studies use different tests. Four centres were picked from 266 enclosed groups after the shapes were visible. Zero is a display convention. C10 is fragile (clearance 121 m → 119 m).

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.
- 8. **Cross-study tension to resolve (not fatal)**: simsmall says four centres outside the later outlines fit both radio messages with no travel past the endpoint. simmap says none of 10,605 and 9,932 permissive outside centres pass calibration B alone. They use different radio tests (free clock vs both timing calibrations), so they do not contradict. A reader should not take simsmall's "fit" as passing simmap's screen.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS (as an image-product finding). The radio support is explicitly nonspecific.
- Ledger check: native.csv clearance C5 209.1, C6 213.7, C7 149.0, C8 160.8, C10 121.1, C3 356.8 m. outline.csv 2018 distances 4.18/4.99/13.03/4.05/17.20/16.45 km. All match the table. Displaced-location radio passes 1,827/4,096 etc., so the fit is plainly not site-specific, as the README says.
- Rigor notes: Primary scan pre-registered (88cf1ac). Pair analysis registered after the gallery, and this is disclosed. Good 4,096-mask controls.
- Location relevance: NONE for the aircraft (radio is nonspecific). It lists survey-gap records to check at C5/C6 (34.17°S 93.83°E), C7 (33.41°S 94.85°E) and C8 (33.99°S 94.06°E).
- Dropped threads: Operation logs, channel or quality masks and infill records for the paired segments. Not done by simstrip or markcatalog/markrepeat, which only re-matched the features.

Ledger agrees the radio fit is explicitly nonspecific (displaced-location passes 1,827/4,096).

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `gallery.png`: type excluded (.png, 903789 B)
- `boeing.zip`: type excluded (.zip, 281237 B)
- `display.npz`: type excluded (.npz, 928891 B)
- `tiles.npz`: type excluded (.npz, 8159182 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
