# Referee record: relief

**Referee verdict: PASS-WITH-NOTES**

- Question: Can terrain hide a point from two opposite survey passes?
- Headline: At 34.95072°S 92.40658°E (sample 13102) both views are blocked in 608 of 1,926 configurations. None of the other 21 points is blocked. The result depends on survey direction.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: Recomputed from `paired.csv` / `attack.csv` / `headings.csv`. Confirmed 608/1,926, 501/1,928, 517/4,086, 681/1,927, "250 m shift removes blockage in 11 of 24 directions" (100 m shift: 0 of 24), nearest record 15.73 km, headings 139–141°. All 21 other sites show 0 blocked at 1,700 m/100 m/slant. `local.npz` (terrain crops) absent: ray tests not rerun.
- Notes: The 50-m-altitude row at 13102 is 987 of 2,340, so the 608 figure is one chosen setting of altitude, spacing and slant cap (README says so). Count is of grid configurations, not probability. The 150 m grid can miss ridges.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: WEAKER
- Ledger check: paired.csv row 13102/1700/100 m/slant: both = 608, n = 1926, which matches. But "none of the other 21 points has such a configuration" is true only at 100 m altitude. At 50 m, six other sites also have double-blocked configurations (5854: 507/2340, 426/1980 with slant; 8030: 122; C, 6238, 12142, 12286). The README does not say this.
- Rigor notes: Freeze (4bfa84d) came before results. The paired-pass test was registered after seeing the single-direction counts, and this is disclosed. There are good synthetic controls.
- Location relevance: NONE. 13102 already failed the earlier flight-time test, and real headings defeat the shadow.
- Dropped threads: The README admits navigation and acceptance records are lacking. No later study had them. That is low priority.

Ledger flag not raised by the referee: "none of the other 21 points" holds only at 100 m vehicle altitude. At 50 m, six other sites also have double-blocked configurations (e.g. 5854: 507 of 2,340). The README does not say this.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `local.npz`: type excluded (.npz, 495205 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
