# Referee record: pressurefuel

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Do smooth vs local fuel-flow models agree on FL380 tracks?
* Headline: The models disagree by 901–1,170 kg on the same track
* Numbers rerun: Deficit table, 3%/6% admissions, step sensitivity 0.165 kg and speed error 0.0017 m/s recomputed from `cost.csv`; I independently confirmed 901.06–1170.05 kg at 00:17:29
* Referee notes: **The 901–1,170 kg range holds only at 00:17:29, which the headline sentence omits; across all four cutoffs it is 876–1,184 kg.** `runpf.py` needs unstaged siblings; R2 rejection "by <0.005 μs" is uncheckable; SHA covers `cost.csv` only

## Referee detail

#### Question
Use the eight pressureheight tracks crossing 37.75°S: R1/R2 weather × tas/mach × two turn shapes, with flight at constant pressure level FL380 (206 hPa). Integrate fuel backward from four assumed ends of powered cruise (00:13:29–00:19:29) with a smooth fuel-flow fit and with a local-interpolation fuel model. How large are the deficits? How much do the two models disagree? What do 3% and 6% fuel-flow reductions admit?

#### Headline
README.md:3: "At FL380, the two fuel models disagree by 901–1,170 kg on the same track." It also gives a deficit table by cutoff (README:5-10) and says the 3%/6% stress results and the early timing screen are knife-edge. It concludes "no basis for identifying an aircraft or excluding a crossing".

#### Verdict
PASS-WITH-NOTES. Every number from cost.csv recomputes exactly: the table, the 901–1,170 kg range, the 3%/6% admissions, the step sensitivity under 0.17 kg and the 0.0017 m/s maximum speed error. verify.py's cost.csv section runs and agrees. However, cost.csv cannot be regenerated: runpf.py imports southfuel, pressureheight and pressureearly, none of which was staged. The early-timing claim (rejection by less than 0.005 μs; 29 → 29.01 μs admits the R2 cases) depends on pressureearly/radio.csv, which is absent, so it is uncheckable.

#### Numbers rerun
- `verify.py` (`runlocked.py <copy>/pressurefuel 120 -- env MH_ROOT=<copy root> .../venv312/bin/python -B verify.py`): the cost.csv part ran and printed dv 6.0e-14, gap 0.0025, verr 0.001693, up 0.0564. Per-cutoff admission counts [94, 97, 100, 103]: 360 smooth [8 4 0 0] / local [8 0 0 0]; 240 smooth [8 4 0 0] / local [4 0 0 0]; 120 smooth [8 4 0 0] / local [4 0 0 0]; 0 smooth [8 0 0 0] / local [4 0 0 0]. Per-case discrepancy at 120 s was 901.06–1170.05 kg. All assertions up to that point passed. The script then stopped with FileNotFoundError ../pressureearly/radio.csv, which was not staged.
- `runpf.py`: not rerun (imports `check`, `local`, `fit` and `run` from unstaged southfuel/pressureheight/pressureearly).
- `shasum -a 256 -c SHA256SUMS`: cost.csv OK. This is the only file covered; code files are not hashed.
- No files changed in the copy.

#### Checks done (recomputed from cost.csv)
- 64 rows = 8 tracks × 2 steps × 4 cutoffs. Margins are negative for deficits.
- Step = 2 s deficit ranges (−margin), smooth / local:
  - before 360 (00:13:29): 564.4–1153.0 / 1447.5–2293.5. Table: 564–1,153 / 1,448–2,293. Matches.
  - before 240 (00:15:29): 776.1–1368.8 / 1671.5–2519.3. Matches.
  - before 120 (00:17:29): 986.6–1584.7 / 1895.8–2745.4. Matches.
  - before 0 (00:19:29): 1195.5–1800.4 / 2119.5–2971.0. Matches.
- smooth − local: 901.1–1170.1 kg at 00:17:29, but 876.3–1142.9, 888.6–1156.4 and 913.4–1183.6 kg at the other cutoffs.
- At 00:17:29: 97% admits the four R2 (smooth) and none under local; 94% admits all eight (smooth) and the four R2 under local. This matches README:12. Nominal is negative for all rows (asserted).
- Step 10 vs 2: max |Δmargin| = 0.165 kg, which matches "< 0.17 kg". verr max = 0.001693 m/s, which matches "0.0017 m/s".

#### Notes/caveats
1. The headline "901–1,170 kg" is the model disagreement at the 00:17:29 cutoff only, which README:3 does not say. Across all four cutoffs the disagreement is 876–1,184 kg. This is a minor precision or wording issue.
2. cost.csv cannot be regenerated here, because the fuel-model code, track inputs and controls live in unstaged siblings (southfuel, pressureheight, pressureearly). The following are all uncheckable from this package: the "4,096 synthetic … cases" controls, the 58 μs timing screen, the "smooth fit underestimates by up to 5.75%" figure (fuelrange), the 33,524 kg start fuel and the comparison with the geometric-height calculation ("concealed how much …").
3. The early-timing claim (README:12: R1 kept, R2 rejected by < 0.005 μs, admitted at 29.01) is asserted in verify.py:26-28. That assertion only checks counts and could not run because radio.csv is missing.
4. The wording is otherwise appropriately hedged (stresses "with no probability attached", "no basis for … excluding a crossing").

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
