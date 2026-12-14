# Referee record: flapviirs

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Was the elevated Kd490/POC signal in the 89–94E, 37–39S box (seen by Aqua in March 2014) already present before 8 March in independent VIIRS data?
- **Headline:** Yes: Kd and POC both rank 1st of 15 years in three consecutive windows wholly before 8 Mar (Feb 10–17, 18–25, Feb 26–Mar 5); "rules out March 8 as the beginning of the broad regional anomaly"
- **Numbers rerun or rechecked:** From ranks.csv (+periods/comparisons headers): every cell of the README table (means, ranks, coverage, e.g. 0.05852/81.52/50.6%, 0.06558/91.90/100%, Apr 15–22 and Apr 23–30 POC 73.302 vs 73.301 – distinct values, different runner-up) reproduces; matched-location wins 14/14 for each of the 8 composites Feb 10–Apr 14 and 3×14 = 42/42 for the three pre-8-March windows; 'pre' (to DOY 57) Kd/POC rank 1 of 14; five-window means 0.06427/86.735 rank 1 ✓; January Kd ranks 2,2,10,4 ✓; POC median-rank 2 for Feb 26/Mar 6 windows ✓. verify.txt (stored): 690 products, 3,974,400 matched cells, 30 ranks reproduced. SHA256SUMS: 28 present files OK, 4,477 raw files absent. Scripts not rerun (raw VIIRS absent).
- **Notes:** Raw data absent so ranks cannot be regenerated, only audited. Caveats: Feb 10–17 has only 50.6% coverage and Feb 2–9 61.8%; with 15 years and ranks of the same year across adjacent overlapping composites "three consecutive firsts" are strongly dependent (README says no independence/significance inferred). "Rules out" is justified only for the window-average level; onset can't be dated (January ranks 2–10) and the daily corroboration days were chosen after inspecting 2014 (README says so). Same ocean-colour lineage as flapprior/flapspace.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** ranks.csv: periods 41/49/57 (Feb 10, 18, 26) rank 1 of 15 for both Kd_490 (0.05852/0.05818/0.05970) and POC (81.52/83.35/82.05). matched_wins 14/14 each. Jan Kd ranks 2, 2, 10, 4. All match.
- **Rigor notes:** Plan frozen before fetch. The daily "anchor" days (Feb 19, Mar 5) were picked after looking at 2014 coverage, and the README says so. The main 8-day result does not depend on them.
- **Location relevance:** NONE, but significant as a negative: it removes the "anomaly starts at the crash" reading of Tetrick's optical signal. It agrees with flapprior (Aqua Feb ~80.5) and flapearly (Jan–Mar 5 +20%).
- **Open threads:** Precise onset is unassignable. A cause for an anomaly that predates March 8 was never sought (e.g. a regional bloom). Low priority for MH370.

## What was excluded and why

- Codex source: `work/flapviirs/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (noext): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
