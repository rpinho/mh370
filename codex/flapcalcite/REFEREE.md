# Referee record: flapcalcite

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Was MODIS PIC (calcite) in 89–94°E, 37–39°S during 22–29 March 2014 anomalous against 2003–2023?
* Headline: No. Z = +0.555 and rank 9/21.
* Numbers rerun: Independent recompute of Z, the population-divisor Z, the rank, the reference mean and SD, and the valid count from annual.csv. All match to 1e-12.
* Referee notes: Not rerunnable (../raw is missing). Leap-year windows start one day earlier. Processing versions differ for 2021–23. 2020 covers only 22.7% of the box. The result is a null descriptive rank, and the wording matches it.

## Referee detail

- **Claim vs files.** From annual.csv: Z(ddof=1) = 0.5554392122, Z(pop) = 0.5698686, rank 9, reference mean 1.60499e-4, SD 7.00860e-5, 94,439 valid values, 5,743 in 2014. The sensitivity table matches sensitivity.csv. The mask-loss ranks (8–9 at 1%, 5–9 at 5%) and the random 5% drop (rank 9 in all 4,096 runs) match control.txt.
- **Caveats.**
  - Equal-weight annual means include 2020 at 22.7% coverage. Excluding it gives Z = 0.509.
  - The common footprint is only 46 cells, where Z = 0.115 and the rank is 11.
  - The reference years mix R2022.0, .0.1 and .0.3.
  - The window is DOY 81, which starts 21 March in leap years.
  - The wording is restrained and claims nothing beyond the rank.
- **Rerun.** Not possible: ../raw is missing.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 13 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b

`SHA256SUMS`: 64 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
