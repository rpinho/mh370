# Referee record: fuelwidth

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does fuel to the start of descent vary along the line?
* Headline: NE end needs 217–313 kg less than SW, in every model and weather field
* Numbers rerun: verify.py passes; table recomputed from fueltest.csv: exact
* Referee notes: budget.py needs absent siblings; how km signs map to SW/NE cannot be verified here

## Referee detail

- budget.py needs `../fuelrange`, `../routeweather`, `../earlierarc`, `../uniformfit` (absent). SHA OK; verify.py passes (each of 4 series strictly decreasing over 16 steps).
- **Table exact from fueltest.csv:** differences 313 / 307 / 218 / 217 kg (0.7–1.0% of cruise fuel); Mach ≤0.8370; KCAS ≤298.35; step change ≤0.031 kg; no time outside the table.
- **Caveats:** the km sign → SW/NE mapping is defined in absent code. Minimum fuel to a partial-path cutoff with zero reserve (disclosed).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
