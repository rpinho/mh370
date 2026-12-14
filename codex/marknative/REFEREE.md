# Referee record: marknative

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Does the stored mosaic layer misstate native GP image coverage in block (45,9)?
- Headline: The stored zero-mosaic cells in (45,9) have 152.75 km² of visible GP pixels; stored 27.9% vs native 72.4%.
- Numbers rerun / recomputed: Not rerunnable (rasters absent). Recomputed from `cells.csv` (125 cells), `summary.csv`, `historical.txt`: 18 zero cells, 8 above 90% and 13 above 50% visible, 5 blank, 152.746 km², block means .2793 / .7244 / .7317 / .28 / .99996; the 3 km-inward unions .852 / .8576 / .9635 and nominal .9905 / .9910 / .9992.
- Referee notes: Software cause explicitly unverified (the upstream layer is not present). The 2018 trace is third-party. The claim is a data-consistency finding, not a coverage finding.

## Referee FATAL-list items and release flags

- The study text contains a restriction, "No publication or network access", that conflicts with publication. Owner decision needed before release.
- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS, and finds an input bug
- Ledger check: summary.csv 45,9 mosaic_frac 0.2793 vs gp_area 0.7244. Zero cells 18, >50% 13, >90% 8. Cell (227,47): 546,090/547,483 visible pixels, but stored mosaic_frac 0.0, has_bathy 0, pod_atsb 0.
- Ledger rigor notes: Single commit (343e8d9), no plan. Descriptive audit with geometry cross-checks (≤0.16 pp).
- Location relevance (ledger): WIDENS/CHANGES ranking inputs. The upstream master_grid undercounts prior search at (45,9), so models that used it over-weight that block.
- Dropped threads: Software cause: "requires separate verification". markalltiles did the follow-up (1,168 cells affected; 45,9 rank 55 → 1 → 54 → 36). The root-cause fix in the upstream agy_swarm master-grid builder is not confirmed.


Ledger points added where the blind referee did not flag them:

- Ledger finding the referee did not frame this way: this is an input bug in the shared derived master grid (block (45,9) stored mosaic 27.9% vs native 72.4%); any ranking built on that grid should be re-run. The upstream fix is not confirmed.
- Ledger: no plan or freeze; a descriptive audit, not preregistered.

## Excluded from this staged copy

- Directories: `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: none (raw or cached data, images, PDFs, logs, raw web responses).
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
