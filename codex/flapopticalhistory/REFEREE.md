# Referee record: flapopticalhistory

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Was MODIS Kd_490 in the box unusual during the five 8-day windows from 6 March to 14 April 2014?
* Headline: 2014 ranked first in all five windows. The five-window mean of 0.061135 m⁻¹ was 18.1% above the runner-up (2020) and 31.3% above the median.
* Numbers rerun: Independent recompute from composites.csv: per-window ranks, the five-window mean, runner-up, percentage over the median, the adg ranks and the 103/103 and 85/85 pairwise wins. Everything matches.
* Referee notes: Not rerunnable (../raw is missing). The title "Forty days of …" claims more than the data show. Two windows cover only 32–34% of the box. The strict spatial-balance test failed for 3 of 5 windows. On the 190 pixels seen in all five windows, the ranks fall to 3 and 2. The study was chosen after a prior 2013/14 look.

## Referee detail

- **Claim vs files.** From composites.csv: Kd ranks are 1 in all five windows, with the README's values. The five-window mean is 0.061135, 2020 is the runner-up at 0.051782 (+18.06%), and 2014 is +31.31% over the median. adg ranks are 7, 8, 3, 12 and 8, and 5 for the five-window mean (+5.84%). Pairs: 103/103, and 85/85 at ≥25% overlap. spatial.csv shows the common-footprint ranks of 3 and 2, and the 2022 runner-up margins. omit.csv shows rank 1 for every omission. challenge.txt and referee.txt match the stated control results.
- **Caveats.**
  - The title implies a continuous 40-day event, but the data are five 8-day composites. The body itself says they "do not establish a continuous event."
  - DOY 073 and 089 cover 32% and 34% of the box.
  - The strict 16-block balance test left 2014 unrankable in 3 of 5 windows.
  - Within the 190 pixels seen in all windows, the first two windows drop to ranks 3 and 2.
  - Selection effects apply: the study follows a prior 2013/14 look.
  - The ranking is robust to processing version (strict R2022.0 still gives rank 1).
- **Rerun.** Not possible: ../raw is missing.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 13 32dae3052f331ee34d628ef535709b301259a45df7c7522c4d35dcf49873f00b

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept, except one listed in `STAGING_CHANGES.tsv`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
