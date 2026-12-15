# Referee report: markprecision15

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: What numeric lattice/precision do the 10 Boeing end-of-flight CSVs have, and does it matter for finite-difference loads?
- Headline: Horizontal grid (0.34–0.68 m X, 0.42 m Y) is much finer than ±2 m; heights are integer ft with rounding not guaranteed; 2.48 g cap inconsistent with case 10 under nearest-grid assumptions
- Numbers rerun or recomputed: audit.controls() rerun: 32768/32768 const-cos fail, 16365 truncation, rho −0.49764, ratio 0.99816, 0.39294 all match checks.json; RESULTS.sha256 OK; loads.csv case 4/10 enclosures and effects.csv 0.895/0.910 m/s, 1272 m match README
- Referee notes: boeing.zip and extract.pdf are absent (listed in SHA256SUMS), so the lattice fit itself (15,669 rows, 37° parameter) and replay.sh (hard-coded external venv path) cannot be rerun; only synthetic controls and output consistency were checked. "Much finer than ±2 m" is ~3–6x. Conclusions about 2.48 g hold only under the stated nearest-grid assumption; README says so. 37° is inferred from one X value.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Re-parsed boeing.zip myself: 15,669 rows in 10 cases. Y index residual 0.0, X residual ≤2.9e-11 of a step, alt residual 0.0 in every case. loads.csv case 4 nearest = 2.151–2.438 g and case 10 = 2.645–2.900 g, matching the table.
- Rigor: Plan first (d3f4d17 before ce7b876). README admits the 37° parameter was noticed during exploration. Controls passed. Wording is careful: rounding to nearest is not guaranteed.
- Location relevance: NONE (data-precision audit)
- Dropped threads: None stated.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.pdf` ×1, `.zip` ×1, `dir:.git` ×1, `dir:__pycache__` ×1, `dir:tmp` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
