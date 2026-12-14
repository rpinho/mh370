# Referee record: flapregistry

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** What does the Malaysian MoT debris catalogue (Dec 2018 update) say item by item, and how did classifications/dates change across five publications?
- **Headline:** 32 entries: 21 at least likely (3 confirmed, 7 almost certain, 8 highly likely, 3 likely), 11 unidentifiable; 135 version records; 20 likely+ rows with daily labels collapse to 17 place/date groups (2 Madagascar); earliest documented mainland evidence day 655 (#4)
- **Numbers rerun or rechecked:** Recomputed from registry.csv/versions.csv/sources.csv with stdlib: 32 rows; category counts 3/7/8/3/11; 21 likely+; versions.csv 135 rows and per-publication counts match the count-history table exactly (22/27/27/27/32 rows); every nominal_days and evidence_days = date − 8 Mar 2014 (0 mismatches); 20 likely+ rows with days; 17 groups, 2 for Madagascar; 10 items with "cited" drift modelling (7,8,9,11,12,15,18,20,26,27 ✓); items 28–32 added Dec 2018 with only #31 likely ✓; 43 source rows ✓. Scripts (verify/referee/catalog) not run: need 43 PDF snapshots in ../raw, PyMuPDF/pypdf – absent.
- **Notes:** Transcription from source PDFs is unverifiable here (PDFs absent); I only checked internal consistency and README↔CSV agreement. README wording on timing is appropriately hedged (find date = evidence of presence only). "20 daily-labelled" includes 2 rows flagged "conflicting days" (#10, #19) – README says so. Web-only claims (Reuters Saint-André, joint release 23 Jun) cannot be checked offline.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from registry.csv: categories {not identifiable 11, highly likely 8, almost certain 7, confirmed 3, likely 3}, 21 at_least_likely. drift-cited items = 7,8,9,11,12,15,18,20,26,27 (10). versions.csv has 135 rows. Item #4 evidence day 655 vs nominal 745, as stated.
- **Rigor notes:** Extraction was frozen first. Two independent PDF libraries, 4,096 substitution controls. Careful about dates as labels, not landfall times.
- **Location relevance:** NONE directly. It is the authoritative input list for any drift-to-origin study.
- **Open threads:** (1) flappaired notes a Nature's Valley item still unmatched. (2) Holding out the 10 drift-conditioned items should be checked in every downstream origin fit (flappaired uses 3+7). The 23 Jun 2016 ATSB web date for #19 was not reconciled.

## What was excluded and why

- Codex source: `work/flapregistry/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
