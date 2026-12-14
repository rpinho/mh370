# Referee record: flapshipflow

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Do Dec-2014 ship (FNCM) currents west of Réunion agree in sign with BRAN2023 and HYCOM at ~52 m?
- **Headline:** Ship measured westward mean flow where both models predict eastward; sign agreement 3/172 (BRAN) and 10/155 (HYCOM); agreement rises to 60/68 only after subtracting a 1,012 m reference current; no inference about drift route
- **Numbers rerun or rechecked:** From profiles.csv (907 rows; 173 local, 172 with a model value): obs east −0.118, 3 sign agreements, mean / obs / 0.2526; common.csv: −0.118/+0.037/+0.159 east means, 3 and 10 agreements of 155, errors 0.188/0.335 vs 0.258 zero; shear.csv near n=68: 3 → 60 agree at 1,012 m (2→65 of 137 at 244 m, 2→40 of 93 at 484 m); matched.csv 1/47 → 9, 24, 40 of 47 and error 0.189→0.204/0.186/0.122, UTC bins 0/2/5; scores.csv shifts_as_good = 3 of 48. OUTPUTS.sha256 12/12 files match. Scripts not rerun (need BRAN/HYCOM caches and ship data absent; INPUTS.sha256 103/104 files missing).
- **Notes:** One passage of one ship: the 155–172 "profiles" are autocorrelated stations along one transect, seven segments of one passage (README says so), so the effective sample is far smaller than n and sign agreement is not a frequency. Headline is worded as an observation, which is fine. The 3→60 improvement at depth is a reference-subtraction effect that README itself warns is conditional on reference depth (agreement 2→65, 2→40, 3→60 with depth) – do not read it as model skill. Cannot confirm inputs (observations) are not affected by ship-motion/tide handling.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** common.csv: n = 155, obs E −0.1176, BRAN +0.0366, HYCOM +0.1591. Sign agreement 0.0194×155 = 3 and 0.0645×155 = 10. Vector error 0.188/0.335. matched.csv: same sign 1 raw, then 9/24/40 for 244/484/1,012 m. All match.
- **Rigor notes:** Plan frozen, with later amendments (ALTERNATE, SHEAR) recorded in sequence. One transect only, stated.
- **Location relevance:** NONE. It validates currents near Réunion.
- **Open threads:** A reciprocal line or an independently calibrated same-depth measurement is needed to separate model error from ADCP heading error. Nobody did it (it needs data).

## What was excluded and why

- Codex source: `work/flapshipflow/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.das): 1
- excluded type (noext): 27
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
