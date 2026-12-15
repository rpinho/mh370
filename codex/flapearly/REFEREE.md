# Referee record: flapearly

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Was surface POC in the FD box already elevated before 8 March 2014 (1 Jan–5 Mar)?
* Headline: Yes. About +20.4% over same-date medians, rank 2/22, with the west and north boxes ranked 1.
* Numbers rerun: Independent recompute from weekly.csv: level ratio and rank for all 5 boxes, the pixel-median variant, all 8 leave-one-date-out results, the revision splits, the 2014 table and the paired 20/21. Everything matches.
* Referee notes: The study's own preregistered anomaly rule **failed**. The README says so in its body, but not in the bold headline. Under the null, rank ≤2 occurs about 9% of the time. Power at a true ×1.2 is 34%. Version and year effects cannot be separated. The data end 5 March, so the March 8 sentence only says the elevation predates that date.

## Referee detail

- **Claim vs files.** From weekly.csv I reproduce:
  - Center ratio 1.20413, rank 2/22 (2021 first). Pixel median 1.2066, rank 2.
  - West 1.2558 (rank 1), east 1.1069 (4), north 1.3153 (1), south 1.0464 (6).
  - Leaving out date 1, 9, 41 or 49 gives rank 3. Strict R2022.0 (2003–20) gives rank 1; 2007–24 gives rank 3.
  - The 2014 per-date table.

  From the other files: north was rank 1 on 7 dates and rank 2 on 1; the contrast ranks are 15, 7, 21 and 1; paired positive 20/21 (+0.009% vs 2020, and 2021 below); nulls.csv gives 4.38%, 2.30%, 98.5%, 33.9%, 8134/8192, 64.9% and 13.2%.
- **Caveats.**
  - By the study's own frozen rule, 2014 is *not* anomalous (the top-two stability check failed). "Elevated" here means a descriptive +20% and a rank of 2/22. That rank occurs by chance about 9% of the time.
  - "Regional" is fair for the west and north boxes. East ranks 4 and south ranks 6.
  - Processing-version and year effects cannot be separated.
  - The data end 5 March. The sentence about explanations "starting on March 8" holds only on the premise that a later elevation exists.
- **Rerun.** Not possible: raw/ is missing.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `raw/`: excluded dir (vendored/cache/git/raw)  
- `axes.dods`: type excluded (.dods) 2158 eb5a1121ac059224b26eb86618e4a4150e625a7f717627b78a881d1a6e363087
- `dimensions.dds`: type excluded (.dds) 326 91a4d9f2868f8e3993d71a339e04655be13b434d1d4d41e993df2631e3c1d57f
- `metadata.das`: type excluded (.das) 4840 c1b3dee23c081715b538cfa42db879d94c602988a2d238b8c3b9dbbf3c3867f7
- `sample.dods`: type excluded (.dods) 23956 8959292126a74d6daa52f5ee7061396be0373eed5808555e01fbded625c29423

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept, except one listed in `STAGING_CHANGES.tsv`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
