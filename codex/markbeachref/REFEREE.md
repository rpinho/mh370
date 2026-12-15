# Referee record: markbeachref

## Blind referee verdict: PASS-WITH-NOTES

- Question: Does the absence of any reported, attributable WA recovery, against the western Indian Ocean finds, disfavour the far-southern arc (drift-proxy likelihood audit)?
- Headline: A model of the WA/WIO split may weakly disfavour the far-southern arc. The records do not distinguish 32–36°S at 2° resolution and give no calibrated positional likelihood. Likelihood ratios range from 1.14 to 124.8 depending on assumptions.
- Numbers rerun or recomputed: Reran `audit.py` and `check.py` in /tmp on the staged extracts (1.5 s; `check.py` exit 0; the optional `full` step needs NOAA data and was not run). All numbers match: counts (144,1,31)/(52,0,9)/(139,10,22), Fisher p 0.0575/0.1801/0.0776, year-stratified p 1/7 (0.14448), competing-risk .11715/.44568, LR 124.79/14.35/12.22/3.26/2.38/1.14, 34v40 16.56 (proxy) / 16.43 (groundings) / 1.07 (physical) / 0.76 / 0.86, 34v32 0.86/1.02/0.91, controls 1.30%/0/19.84%/99.19%/0.261731.
- Notes: The claim is hedged well. Caveats a reader needs: the headline LR ranges over two orders of magnitude, and the favoured values (14–125) assume independent thinning, while dependence drops it to 3.3. p-values .06–.18 are not significant at conventional levels, and they were chosen in an exploratory audit. Only 5 years inform the stratified test. The tail drifter proxy is limited by a daily cache that stops at 120°E, below the classifier's 125.25°E boundary. 229 of 335 drifters stopped transmitting. The "physical" and "empirical" proxies share inputs and cannot be multiplied (stated). `extract.py`/`fetch.sh` (full replay) were not rerun.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: Recomputed one-sided Fisher p from the table: 100 km 0/9 vs 10/22 gives 0.0575, 150 km 0.1801, 200 km 0.0776, matching. Recomputed the K = 18, R = 1 ratio by Beta(0.5, 9.5) vs Beta(10.5, 22.5) moments: 124.79, matching.
- Rigor notes: No PLAN/FREEZE file and a single commit (49270d0). Radii and groups were "chosen during the audit", which the README says. The likelihood range (1.14-124.8) shows the result is dominated by assumptions. Wording is suitably hedged.
- Location relevance: NARROWS, very weakly (against 38-40 S vs 32-36 S). Not robust to recovery-efficiency R.
- Open or dropped threads: Only 1 drogued drifter and no undrogued analogues near 32-40 S in the event window. No follow-up.
- Flag not in the blind referee's notes: Ledger adds: no PLAN/FREEZE file and a single commit; radii and groups were chosen during the audit (the README says so). The likelihood ratio spans 1.1-125 depending on unverifiable assumptions, so treat "weakly disfavors 38-40 S" as exploratory.

## What was staged and what was excluded

Staged from the study's `src/` folder: 16 files, 400 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `attributes.das`: excluded type .das (14621 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
