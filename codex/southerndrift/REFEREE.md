# Referee record: southerndrift

**Referee verdict: PASS-WITH-NOTES**

- Question: Do surface drifters distinguish the two sides of the southern image boundary?
- Headline: All 313 modeled water contacts and 36 bank variants share the same nearest NOAA drifter (629–811 km away). A 59 s vs 60 s bank changes none of the IDs seen within 10/25 km.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `support.csv`, `pairs.csv` agree: 313 primary + 36 variants; one nearest ID; 628.7–810.9 km; complete circles 220 / 211 / 147; 26 shared IDs with one new drifter at 25 km.
- Notes: The buoy is hundreds of km away, so it says nothing about the flow at the aircraft. IDs are counted across 1990–2024 tracks, not event-time. Complete-circle counts are truncated near the archive rectangle. `audit.py` needs the sibling `drift` data (not present), so not rerun.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS (a descriptive null)
- Ledger check: support.csv: one unique nearest ID, 300234060756420, at 628.66–810.95 km. Complete circles among the first 313: 220/211/147 at 10/25/50 km. pairs.csv −1 s rows offdiff 0 at 10 and 25 km and 1 at 50 km. All match.
- Rigor notes: Freeze came before results. No weights claimed.
- Location relevance: NONE.
- Dropped threads: None.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
