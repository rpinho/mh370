# Referee record: uniformfit

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does one uniform fit pass in all modes?
* Headline: 36 and 46 pass; 29 in held-out; 0 strict
* Numbers rerun: `check.py` passes; SHA OK; 36/46 from `results.csv`, 29 from `longwidth/fit.csv`
* Referee notes: `solve.py` needs unstaged `earlierarc`; "0.001 Hz" agreement exists only as an assert; counts sit on the cut-offs (15 failures miss 7 Hz by 0.03–0.25 Hz; 5 miss 29 μs by 0.01–0.38 μs)

## Referee detail

#### Question
Does the choice of fitting objective (least squares on hourly timings vs. minimax of hourly timing errors vs. minimax of joint scaled timing+frequency errors) change how many of the 51 longwidth starting states pass the screening checks?

#### Headline
README.md:3: "The same 51 starting states gave 29, 36 or 46 passing cases depending on which errors we minimized" (least squares / minimax timing / minimax joint), with 0 passing in every case when every late-call reading is required. The difference is explicitly not to be used to select a location.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `solve.py` NOT rerun: imports `earlier`/`verify` from `../earlierarc`, which is not staged (`ls earlierarc` -> no such directory). Judged from code + results.csv.
- `shasum -a 256 -c SHA256SUMS` (in copy groupE/mh370_w3b/uniformfit): results.csv OK.
- `check.py` run in copy (`venv312/bin/python -B check.py`): all asserts pass; output: timings 36 passed / 0 strict, joint 46 passed / 0 strict, all optimizer statuses (coarse, fine) = (0,0) for 102 fits; check_m max 0.0571 m (timings), 0.0075 m (joint); tmax timings 20.08–26.01 μs.
- Recomputed independently from results.csv: timings passed 36, joint passed 46; strict 0/0. The 29 comes from `prior` column = `longwidth/fit.csv` `bend_speed` `pass` (present in staged sibling): 29/51, row-for-row identical to `prior`; strict (max2314<=7) among those 29 = 0 (min max2314 = 7.34 Hz). All three table rows reproduce.
- Timing-mode failures: all 15 fail only on f2314 > 7 Hz ("late call then eliminated 15" — matches). Joint-mode failures: 5, each failing both tmax > 29 μs (29.01–29.38) and f2314 > 7 (7.003–7.091).

#### Checks done
- "all 51 fit the four delays within 29 μs" (minimax timings): max |t1941..t2241| = 26.01 μs, |t1828| <= 7.96 μs. OK.
- "Every solution passed the second geographic integration within 6 cm": check_m max 0.0571 m. OK.
- "first and second frequency calculations agreed within 0.001 Hz": enforced only by an assert in solve.py (`q['f_delta_hz']<.001`), not stored in results.csv; cannot be re-checked without earlierarc.
- Controls (4,096 synthetic epigraph objectives) exist in code (solve.py `controls()`); not rerunnable here.
- Pass rule in code (solve.py `run`): closure<0.1 m, max(tmax,|t1828|)<=29, max(|f1839|,fmax,|f2314|)<=7; matches PLAN.md.

#### Notes/caveats
- The fits themselves (solve.py) cannot be reproduced here: depends on unstaged `../earlierarc` (model, grids, verifier). Counts are verified only as consistent with the stored results.csv (hash-matched) and longwidth/fit.csv.
- Counts are highly threshold-sensitive: all 15 timing-mode failures miss the 7 Hz late-call limit by only 0.03–0.25 Hz (f2314 7.03–7.25); 32/51 timing-mode fits have f2314 within ±0.25 Hz of the cut. Joint-mode failures exceed 29 μs by 0.01–0.38 μs. The 29/36/46 spread therefore mostly reflects fits sitting on the cut boundaries; README properly disclaims selection use, but a reader should know the margins are this thin.
- The minimax-timing objective directly optimizes the pass criterion and the joint fit consumes the validation frequencies (disclosed in README:7 and PLAN.md), so higher pass counts are expected by construction.
- SLSQP maxiter=30; all statuses report 0 (converged), consistent with README.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
