# Referee record: flapfront

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Could along-track altimetry tell HYCOM and BRAN drift paths apart before they diverged?
* Headline: No. The paths were already 61 km apart by 14 March, before the first retained altimeter pass within 100 km of either moving position.
* Numbers rerun: Consistency check of every README table value and timing statement against score.csv, timing.csv, inventory.csv, measurements.txt, controls.txt, breakdown.csv and repeat.csv. Everything matches.
* Referee notes: Not rerunnable (../raw and ../../flapnative are missing). The "before" claim depends on the 100 km threshold: there were passes 115–142 km away on 8 and 13 March. The model–observation comparisons favor BRAN only in some subsets and are fragile. Both models assimilate altimetry.

## Referee detail

- **Claim vs files.** Every README table row matches score.csv:
  - FD ≤200: 18 passes, 3.384 vs 3.352, 10 wins. FD ≤100: 8, 3.861/3.870, 5.
  - H ≤100: 9, 4.871/3.402, 7. B ≤100: 7, 4.532/3.919, 5. H gap ≤30: 6, 4.567/2.376, 6.
  - The sensitivity rows: H 150/200 gives 7/20; B 50/100 gives 1/6.

  Other figures:
  - Geostrophic MAE 2.33/3.44 cm/s and model currents 9.28/4.95 cm/s match.
  - Separation of 61.35 km at 144 h (14 March 00:20) matches timing.csv.
  - The first within-100 km retained samples (FD 69.5 km and B 92.9 km on 14 March at 10:06; H 89.2 km on 15 March) match.
  - Closest sample: CryoSat-2 c2p0747 at 6.81 km. SARAL 494 at 26.19 km.
  - The breakdown figures (143.8 + 6.5 vs 150.06 km; 157.3 at 30 km; 160.4–86.9 across radii) match breakdown.csv.
  - The two Jason repeats split between the models.
- **Caveats.**
  - The headline's "before" depends on the 100 km threshold. A SARAL pass was 114.7 km from FD on 13 March, and a Jason-2 pass 141.7 km from the BRAN particle on 8 March.
  - "Retained" means after quality flags.
  - Altimetry is assimilated by both models (stated).
  - Pass-level results are fragile to dropping one pass at the fixed site.
- **Rerun.** Not possible: the raw RADS, HYCOM and BRAN files and ../../flapnative are missing. SHA256SUMS pins only raw inputs.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

`SHA256SUMS`: all 68 lines name inputs not published here, so the file was left out.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
