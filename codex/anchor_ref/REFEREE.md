# Referee record: anchor_ref

**Verdict: PASS** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do the "eight passes" survive different handling of the two above-table early legs?
* Headline: Freezing those legs at the 500 kt rate turns 8 passes into 0 under both fuel laws
* Numbers rerun: Full audit.py rerun: tests.csv byte-identical, SHA OK; every number in the README checked
* Referee notes: Thresholds (roots.csv) are frozen from upstream; baseline cubic margin is only ~0.0005 in rate

## Referee detail

- Standard library only; reads only `inputs/`. Reran audit.py (0.3 s): tests.csv byte-identical, SHA256SUMS all OK.
- **Checked against tests.csv and inputs:**
  - All 16 table multipliers and their pass counts.
  - 53 min: legs 3 and 4 are 0.54 h + 0.34 h = 52.8 min.
  - FL300 table maximum is 500 kt.
  - Supported-leg cubic margin: 0.961437954 − 0.961435046 = 2.9e-6.
  - Excess fractions 97.46% and 90.09%; −0.5 kt → 4; Mach → 6 (cubic only, smooth stays 8); +0.24 kg keeps 8; +50 kg → 4/6.
  - 43,627.49 kg, 172.51 kg and 119.4 kg.
  - 59.4 lb and 95.9 lb (2 × 29.707 and 2 × 47.973); 10 lb still fails; 50 kg fuel field fails; elapsed clock keeps 8.
  - Recovery of the published early multipliers to 1.2e-8; gross multipliers within 5.9e-7.
- **Reader caveats:**
  - Downstream thresholds (roots.csv) are frozen upstream outputs, not recomputed.
  - The original cubic case passes all thresholds by only ~0.0005 in rate.
  - The wording is appropriately hedged.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
