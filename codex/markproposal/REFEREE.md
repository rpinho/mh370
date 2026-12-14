# Referee report: markproposal

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Posterior of Arc-7 latitude under an importance sample of cruise states (ex-Arc 7 BFO)
- Headline: Mean Arc-7 lat −33.483° (95% −37.02 to −31.21), ESS 78,128; sensitivity to noise model (−34.12 doubled var, −34.44 shared BFO bias) exceeds between-seed spread
- Numbers rerun or recomputed: no rerun possible (ncep_r2 npz and samples.npz absent; run.py needs them). Checked summary.json/referee.json sha256 match checksums; README numbers (ESS, mean, quantiles, per-seed −33.466..−33.495, broad ESS 19,990, quadrature −33.494/−33.472, logI −19.006/−19.007/−19.015, halved-step 11 flips) all match JSON
- Referee notes: Distribution is conditional on inherited model, independence and priors; README states this. Mean lat is descriptive, not a location claim. Not independently reproduced; samples.npz hash unverifiable.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Loaded samples.npz: Σw = 1, ESS = 78,127.8, weighted mean lat −33.4833, quantiles −37.024/−33.222/−31.214. weight_wide mean −34.1175. All match summary.json and the README.
- Rigor: No PLAN.md. The code commit f390f3b came before the doc, so there was no pre-registration. Analytic-target and scramble controls passed (0 scramble accepts, 4 random-pair accepts). The README states the model dependence honestly.
- Location relevance: POINTS-TO about 33.5°S on Arc 7 (model-conditional). Its own sensitivity runs shift this by about 1° south, which is larger than the seed noise.
- Dropped threads: Terminal-phase draws "must preserve parent mass": no downstream study found that uses samples.npz for terminal sampling.
- **Raised in the ledger, not by the referee:** Ledger: there was no pre-registration (the code commit came before the write-up). The study's own sensitivity runs move the mean about 1° south, more than the seed noise.

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `.gitignore` ×1, `.npz` ×2, `dir:.git` ×1, `dir:__pycache__` ×2. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
