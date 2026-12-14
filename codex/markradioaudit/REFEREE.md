# Referee report: markradioaudit

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Independent re-derivation of markradio15's exclusion of the 15 native centers (timing + BFO difference)
- Headline: No false exclusion under the specified model; ±60 s/10.12 km free travel fails the 132 Hz difference test at the three focal sites, smallest margin ≈0.125 Hz (max 131.875 Hz); no interval through ±163.9 s at 2 km
- Numbers rerun or recomputed: not rerunnable (ZIP/orbit inputs absent, run.sh needs them). Read results.txt: 120/120 independent bounds below originals, tile upper 131.875068 (→0.125 Hz margin ✓), 96 pullout scenarios 43 refined all ≤131.861, earliest floors 163.97–164.13 s, inf at 431/600/1357 — consistent with README and with markradio15/bounds.csv
- Referee notes: The 0.125 Hz margin is thin and the README itself shows a 9.75 Hz first-burst startup allowance (vs 6 Hz) flips it (witnesses at 671/674). "No false exclusion" means only that no counter-witness was found within one shared physical model/inputs (same ZIP, clock references as markradio15; not independent data). Not machine-verified interval arithmetic. Shuffle control rejects only 2,914 of 8,192; weak. Cannot exclude any physical site (README says so).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: results.txt: "tile upper 131.875068" vs the required 132, so the margin is 0.125 Hz ✓. 120/120 independent bounds below the originals. Pullout 96 scenarios, 43 reach stage 2, max 131.861 Hz ✓.
- Rigor: Plan first (c3594c5). Independent code that does not import the original except in witness.py. 8,192 injections passed. Floating point only, not interval arithmetic (disclosed).
- Location relevance: NONE. Shows how fragile the exclusion of sites 671/674 is.
- Dropped threads: Whether a startup excess of ≥9.75 Hz is physically plausible (handed on to markstartup15 and markstarttrade).

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `dir:.git` ×1, `dir:.replay` ×1, `dir:__pycache__` ×1, `dir:tmp` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
