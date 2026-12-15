# Referee record: referee13102

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does sample 13102's terminal descent survive dynamic shear and force checks?
* Headline: Shifts and crossing times in the table; CL ≤1.089, load ≤1.905 g
* Numbers rerun: **Fully self-contained**: `test.py` + `integrate.py` regenerate `budget.csv` and `dynamic.csv` byte-identical
* Referee notes: CL max is 1.08818, so "at most 1.089" is a valid bound; the README cites only the ERA5 peak imbalance (31.95 kN) while R1/R2 reach 39.81/42.46 kN; results depend on the 13102 boundary condition (disclosed)

## Referee detail

#### Question
Is the frozen 200-second, 217-kt still-air descent example anchored at sample 13102 (34.950723S 92.406581E) physically self-consistent when replayed through ERA5/R1/R2 wind shear? If airspeed is freed, where does it reach the sea, and does it still pass the radio checks?

#### Headline
README.md:3: "The frozen air trajectory needs extra forces in the reconstructed shear. Releasing the speed constraint leaves nearby sea crossings and passing radio fits, with a large bank-control caveat." The table (README.md:9-14) gives the numbers: between-burst mean imbalance of 24-29 kN in the reanalyses vs 0.0014 kN in still air, sea crossings 49-478 m from 13102, and radio scores 0.58-0.73 (<1 passes).

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
The study is self-contained: replay uses the frozen locked.npz, which is hash-checked.
- `runlocked.py <copy>/referee13102 120 -- venv312/bin/python -B test.py` gave rc=0 in 0.4 s ("4096 planted signed balances, zero controls and wind fixtures passed").
- `runlocked.py <copy>/referee13102 120 -- venv312/bin/python -B integrate.py` gave rc=0 in 3.0 s. Its output: glide injections, midpoint identities and Doppler derivative checks passed.
- After the rerun, `shasum -a 256 -c results.sha256` gave locked.npz, budget.csv and dynamic.csv all OK. `cmp` against the originals: budget.csv and dynamic.csv are BYTE-IDENTICAL.
- README numbers checked against the CSVs:
  - Table, mean abs kN (budget.csv, 0..8.027, stride 1): 0.001427/24.071961/25.887176/28.798224. OK.
  - sea_s (dynamic.csv, start -120, stride 1): 199.99719/200.43488/207.44156/210.00792. OK.
  - sea_m: 0.189/48.69/382.53/477.64. OK.
  - score: 0.58136/0.60546/0.71142/0.73248. OK.
  - sec_rate: 4.692/29.830/4.696/5.176. OK.
  - Peak still 0.016267 and ERA5 31.953107 kN. OK.
  - mean_abs_cd ERA5 0.007375 ("about 0.0074"). OK. Powered segment 193.11 kN. OK.
  - Blur widths 23.28/17.59. OK. Raw rate 53.5 (stride 4) vs 329.6 (stride 1). OK. One-second rate 27.59 vs 29.83. OK. Start at 6.99 s. OK.
  - dv2 -1.25/-2.79/-3.04 kt. OK. dsink2 -70/-155/-170. OK. final_h 1.05/17.56/23.29 m. OK. Horizontal 59/222/334 m. OK.
  - Stride 1 vs stride 4 crossing-distance change: 0.08, 2.75 and 2.75 m (<3 m). OK.
  - max_n 1.90535 ("1.905 g"). OK.

#### Checks done
- Every staged numeric claim in README.md was cross-checked as listed above.
- The radio score uses the same selection data as the original witness. The README discloses this (README.md:16).

#### Notes/caveats
1. Minor numeric mismatch: README.md:22 says "CL reaches at most 1.089". dynamic.csv max_cl has a maximum of 1.08818 (R2, stride 4, -120), and 1.08803 at stride 1. Both round to 1.088. Immaterial.
2. README cites only the ERA5 peak imbalance (31.95 kN). R1 and R2 peaks are larger (39.81 and 42.46 kN, budget.csv rows 0..8.027). This is not misleading, just incomplete.
3. locked.npz is the frozen input. Regenerating it (extract.py) needs the unstaged flight13102 package and reach25 wind files (anchors.txt). The input provenance is therefore hash-referenced but not verifiable here.
4. "passing radio fits" means score < 1 under the reused conventions. The bank-rate statistic depends on the step size (54 to 330 deg/s raw), which the README flags. The crossings are conditional on the 13102 anchor. The README limits its claims appropriately and makes no wreckage inference.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
