# Referee record: flapwet

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** When the BRAN current grid marks a near-shore cell dry, does moving with the nearest modeled water velocity predict a drifter's next 6–24 h displacement better than no motion (Réunion, 2014–15, plus historical extension)?
- **Headline:** One buoy (133651) crossed a dry cell ~7 km offshore; across 12 buoys 90 clean dry starts: nearest-water error 6.44 km vs 7.28 km for zero motion, with the bootstrap interval for improvement spanning zero (−0.37 to +2.17 km)
- **Numbers rerun or rechecked:** From extension.csv, matched.csv, sensitivity.csv, ids.csv, records.csv, crosscheck.txt (stdlib): 12 IDs/90 starts, errors 7.28/6.44/6.19/5.05 (zero/nearest/corner/previous) and gain interval −0.37…+2.17 ✓; 133651 miss 15.46 km (13.68 km with 1% wind), previous-motion 5.42 km ✓; 29 starts from one instrument (id 300234063998880) ✓; 76 starts/11 instruments with 24 h follow-up ✓; 46/16,384 date substitutions at least as accurate; 'lost-drogue' subset 1,600/16,384 and 7.45 vs 7.40 km ✓; unique wet starts 43 ✓; independent cross-check joins all 90 starts, 18 extra in looser screen, nearest 6.40, zero 7.28, previous 5.04, max displacement difference 0.0456 km (<46 m) ✓. OUTPUTS.sha256: 12/12 match. Scripts not rerun (INPUTS.sha256: all 41 inputs absent).
- **Notes:** Statement is worded correctly ("somewhat better … uncertainty spanning zero"); note the persistence baseline (previous motion, 5.05 km) beats the nearest-water forecast, which README reports but the abstract does not stress. The 90 starts come from only 12 instruments (29 from one), the date-shift p-like 46/16,384 is explicitly not an exchangeable significance test, and in the 10 drogue-lost IDs the date test shows no skill (1,600/16,384). Single Réunion example (133651) rests on one 6-h segment. Inputs absent so extraction from NOAA/BRAN cannot be rechecked.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** extension.csv dry/all: zero 7.283, nearest 6.445, corner 6.190, previous 5.048, gain CI −0.371..+2.166. crosscheck.txt: all 90 starts found in flapwetref, max displacement diff 46 m. Also, in its wet controls nearest-wet (6.86) is no better than zero (6.81).
- **Rigor notes:** Plan frozen. The extension was specified after the window count, and the README says so. Date-rotation controls are labelled non-exchangeable.
- **Location relevance:** NONE.
- **Open threads:** The wet-control result (BRAN near-shore currents at Réunion no better than zero motion over 6 h) is a model-skill finding that no drift study propagated into its error budget.

## What was excluded and why

- Codex source: `work/flapwet/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.das): 1
- excluded type (.html): 1
- excluded type (noext): 30
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
