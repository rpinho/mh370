# MH370 Study 31: Unified 252 Hz + Calibrated-POD Posterior v2

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25672405.svg)](https://doi.org/10.5281/zenodo.25672405)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

> **Disclaimer:** Conditional model calculation only. This analysis does **not** locate MH370 and provides no basis for claiming a wreckage location. Coverage classifications mean imaged or traced in public layers, not cleared of wreckage.

**Referee status:** Independently audited across 2 rounds by a blind clean-room AI referee (`Claude Opus 5.6`, **`VERDICT: ACCEPT_WITH_EDITS`** (edits applied); see [`REFEREE_R1.md`](REFEREE_R1.md) and [`REFEREE_R2.md`](REFEREE_R2.md)).

## Summary

Extends the Wave 2 unified MH370 posterior (`196,353` `252 Hz`-corrected trajectories paired with `7,634,953` calibrated ATSB steep-ground POD seabed pixels across `32°S-40°S`):

1. **Correlated Sonar Misses (`rho` in `{0, 0.25, 0.50, 0.75, 1.0}`):** Across `166,847.7 km²` of modeled searched seabed, only `4,971.3 km²` (`2.98%`) has multi-campaign overlap. Gaussian-copula correlated misses boost overlap-seam posterior share `2.38x-5.04x` but shift total searched-core share by `< 0.3 pp` for `rho <= 0.75`.
2. **Joint Empty-Search x `00:19 UTC` Final-Descent BFO Bayes Court:** Conditioned on both `00:19:29 (+182 Hz)` and `00:19:37 (-2 Hz)` BFOs, steep accelerating descent beats `45 NM` glide across all 12 sensitivity rows. Dropping `00:19:37 (-2 Hz)` flips `8/12` sensitivity rows negative under min OCXO, documenting single-burst sensitivity.
3. **28-Endpoint Coverage Audit (`32` Coordinates):** Audits all 28 previously unchecked bibliography entries against the complete eastern branch of Arc 7 (`doc.kml`) and calibrated POD (`10` covered, `1` partial, `9` unsearched near-arc `<= 45 NM`, `2` outside corridor, `10` far off-arc).

## Contents

- [`REPORT.md`](REPORT.md): Full refereed technical report.
- [`FREEZE.md`](FREEZE.md) & [`FREEZE_AMENDMENTS.md`](FREEZE_AMENDMENTS.md): Pre-registered protocol (`SHA-256: 098b9ae4f295ab8a784f0d4129a04a579ad363813e0720f1fcfe823583e30fa8`) and amendments.
- [`scripts/run_unified_v2.py`](scripts/run_unified_v2.py): Reproducible analysis script.
- [`results/unified_posterior_v2.json`](results/unified_posterior_v2.json): Full machine-readable posterior and endpoint audit tables.
- [`REFEREE_R1.md`](REFEREE_R1.md) & [`REFEREE_R2.md`](REFEREE_R2.md): Independent 2-round blind referee audit trail (`VERDICT: ACCEPT_WITH_EDITS`, edits applied).

## Citation

```bibtex
@dataset{pinho_2026_mh370_unified_v2,
  author       = {Pinho, Ricardo},
  title        = {{MH370 Study 31: Unified 252 Hz + Calibrated-POD Posterior v2 (Correlated Sonar Misses, Final-Descent BFO Bayes Court, and 28-Endpoint Audit)}},
  month        = dec,
  year         = 2026,
  publisher    = {Zenodo},
  version      = {1.0},
  doi          = {10.5281/zenodo.25672405},
  url          = {https://doi.org/10.5281/zenodo.25672405}
}
```
