# Referee record: flapreturn

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Does first-day (24 h) drifter motion predict local grounding at Madagascar/Mozambique better than shore distance, and how does a 15%/day hazard rule do (incl. Réunion)?
- **Headline:** Yes on the two large coasts (24 h AUC 0.807 motion vs 0.669 shore; Brier 0.142 vs 0.168); daily-resolution gain over distance only 0.014 AUC; transfer to Réunion unvalidated
- **Numbers rerun or rechecked:** Recomputed/compared from scores.csv, hazards.csv, uncertainty.csv, challenge.csv, once.csv, bounds.csv with stdlib: every number in both README tables matches (97/417, .487/.543, .179/.181/.180; 96/412 .669/.807 .179/.168/.142; 83/369 .724/.806; day 3556 .886/.900; Réunion 1/400, 1/66, 4/616, 4/119; 15% totals 159.45, 30.30, 533.40, 60, 9.90; 7 flags in 2,291 outside days); block AUCs .799/.789/.831, Madagascar .779, Mozambique .839, CI .760–.849, Brier gain .014–.039; challenges .726/.788/.801, once-only .793, bounds .747 vs .703 and ≥.0158. RESULTS.SHA: 12 of 14 files match. No script rerun.
- **Notes:** Not regenerable: raw GDP/coast archives absent (raw/ holds 2 small json), and windows.csv and pred.csv (features/predictions, listed in RESULTS.SHA and README) are missing, so scoring from predictions cannot be re-run. Wording caveats a reader needs: only 96 positives (≈ 359–391 drifters); per-block AUC varies widely and README only quotes pooled Mozambique 0.839 (per-block Mozambique 0.91, 0.83, 0.71 in scores.csv; Madagascar 0.74–0.84); the "Yes" headline holds for 24h/48h landmarks but at entry both AUCs ≈0.5 and daily-origin gain over distance has a bootstrap interval including zero; model under-predicts Mozambique flags (13.3 vs 37 daily). 15% rule badly over-forecasts Réunion (60 vs 1) which README states.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Recomputed from pred.csv (forward, L1, both large coasts, known labels): n = 412, positives 96, motion AUC 0.807, shore 0.669, entry-distance 0.469, motion forecast sum 89.3. All exact.
- **Rigor notes:** Protocol frozen (e066da7) before results. Adversarial stress tests were added after seeing results, and the README labels them so. Honest about interpolation leakage and survival-cohort differences.
- **Location relevance:** NONE. It concerns beaching-rate calibration for drift models, not an origin.
- **Open threads:** Réunion transfer is untested (4 positives in the whole archive). The README says the 15% rule cannot be judged for real wreckage. No later study recalibrated the beaching hazard used in the arrival models.

Ledger vs referee: the referee reports `windows.csv` and `pred.csv` as missing. They exist in Codex's source but were excluded at staging because each is over 500 KB (see below). The ledger recomputed the headline AUCs (0.807 vs 0.669) from `pred.csv` and they match exactly.

## What was excluded and why

- Codex source: `work/flapreturn/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.gz): 1
- excluded type (.sha): 2
- excluded type (.zip): 2
- `windows.csv`: over 500 KB (997474 bytes, sha256 1c117151567074f130cb27da9503443034903afb9b249a236b977677b5bde373)
- `pred.csv`: over 500 KB (1356652 bytes, sha256 b26244373443b0bddc7fcde1c181302de23382c40d7d4ad8be0792fd143a6efb)
- `.SHA` checksum lists were added after the first pass (kept).
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
