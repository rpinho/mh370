# Referee record: markouterref

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Are there enclosed blanks beyond the GP footprint, with a 120 m clearance disk?
- Headline: Four distinct enclosed regions support 120 m disks outside GP. Positive witnesses only.
- Numbers rerun / recomputed: Not rerunnable (native GeoTIFFs absent). Recomputed from `base_witness.csv`, `alt_witness.csv`, `checks.txt`, `boundary.txt`: bounds 122.80/122.69, 123.14/122.97, 135.26/135.03, 348.57/348.51 m; 4 distinct enclosed (base) and 2 (alt); 96 extra cells at max 115.406 m; the 92.6719E opening is excluded.
- Referee notes: Existence of blanks under one value convention (0 and 256 treated as absent). The alternate convention gives 2 regions, which the README reports. The 120 m rests on conservative per-degree scales; the 4 centres are not optimal (stated). Consistent with markouterzero (same A/B) and markouterprior (373 vs C4).

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: checks.txt geodesic lower bounds 122.69 / 122.97 / 135.03 / 348.51 m, base distinct enclosed 4, alt 2 (all match). base_witness.csv certified = 1 for all four, 0 for the excluded 92.6719E opening.
- Ledger rigor notes: Freeze 656b7f8. Two independent bounds. FOLLOWUP frozen before the challenge (8278502).
- Location relevance (ledger): POINTS-TO four enclosed imagery holes (largest at 37.94S 87.83E). They are holes in an image product only.
- Dropped threads: The 92.18350E −36.05325 region, sealed only when DHJ zeros count as present, was left as a topology sensitivity with no follow-up (markouterzero addressed DHJ zeros generally).


## Excluded from this staged copy

- Directories: `.git/`, `tmp/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: (noext) (1) (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
