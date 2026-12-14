# Referee record: sonarorientation

**Referee verdict: PASS-WITH-NOTES**

- Question: Does the dark region's orientation match the nearby sonar texture?
- Headline: Background texture runs near 60°; the dark region near 118° (106° with a joined extension); 46–59° apart.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `results.txt` agrees with every table entry (58.71/54.94, 59.54/59.21, 50.19/58.74; 2.9/3.7/12.9% dark fractions; boundary percentiles 43.9 and 2.5; 24 and 21 tiles). Not rerun: `../darkcontext/context.npz` absent.
- Notes: Weak anisotropy and few tiles. The "vote" estimates differ from the means by up to ~5°. The match with FD0302 (55.9°) is non-specific (35 of 42 headings are within 10°), and the README says so. The 50.19 Fourier axis in the long band is the outlier. Makes no cause claim.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: results.txt mean axes 58.71/59.54/50.19 (Fourier) and 54.94/59.21/58.74 (gradient). Region axes 118.23/118.01/106.15. Nearest contact FD0302_ROV at 13.297 km, heading 235.92°. All match.
- Rigor notes: Plan came 2 min before results. A random-direction control (70/4096 pass support alone) and planted-line recovery 4096/4096. Overclaims nothing.
- Location relevance: NONE.
- Dropped threads: None.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `axis.log`: type excluded (.log, 1019 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
