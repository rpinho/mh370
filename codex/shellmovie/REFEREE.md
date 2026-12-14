# Referee record: shellmovie

**Referee verdict: PASS-WITH-NOTES**

- Question: Can the supplemental-movie trajectories be found among the 50,000 February particles?
- Headline: Only green matches (ID 1115, 2.56 px RMS). Blue, purple, orange and red best fits are 9.35–14.27 px. The five published IDs are 40–71 px off.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `fit.csv` agrees with the text (40.30–70.75 px, 9.35/12.89/14.27/10.25 px, hold-out 3.70–76.54, orange and red each ≥2 misses >10 px). Not rerun: `../positions.npy`, `../Feb25_animation.mp4` and `marksstref/` are absent; `replay.sh` also points at sibling envs.
- Notes: Hand-digitised markers (`points.csv`, 12 frames) were taken with early and late frames visible before the train/test split. The README says so. Red train fit (12.5 px) is worse than its hold-out (3.70 px), so hold-out range is not a clean "poor fit" statement. One colour matches closely, so "not found" is true for four of five. The 4096-pair control only tests alignment arithmetic. Marked "Keep private" (see FATAL).

Batch FATAL items naming this study:

- 5. **Privacy labels**: shellmovie ("Keep private"), simmap ("Keep private, noncommercial, local only") and several others say "Private". The READMEs also contain internal cross-references to sibling directories that are not part of this release (`../early_check`, `../endurance`, `../darkcontext`, …). Dead links must be fixed or removed before any public listing.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS for the negative. WEAKER for the green "match".
- Ledger check: fit.csv: best_named 56.1/69.4/40.3/70.8/62.2 px gives the 40–71 range. Green best_rms 2.5622. Holdout 3.70–76.54. Red/orange min_misses_10px = 2. All match.
- Rigor notes: Plan commit came before the result. Digitisation was manual with frames seen before the split, which is disclosed. The green "close match" is the best of 50,000 candidates on only 7 points, and there is no look-elsewhere null (the controls are only random and shuffled pairs). So ID 1115 could be a chance best fit.
- Location relevance: NONE.
- Dropped threads: Add a best-of-50,000 null (scramble day order, then take the min RMS) before treating ID 1115 as a link. Not done.

Ledger flag not raised by the referee: the green ID 1115 "match" is the best of 50,000 candidates on 7 points with no look-elsewhere null, so it may be a chance best fit.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
