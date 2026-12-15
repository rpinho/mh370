# Referee record: polar_se

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can the fitted performance polar reproduce the SE trajectory in R1/R2 weather?
* Headline: R1 fits miss SE by 0.35–0.41 m; R2 replay misses by ≈222 m (dt −0.26/−0.27 s); 20/20 ocean variants match
* Numbers rerun: `regress.py`, `tests.py`, `controls.py` pass; all README figures match the result CSV/JSON files; `result.csv` agrees with `times.csv`
* Referee notes: fit/extend/sweep need excluded `steeptime2.npz`; `evaluate.py` needs `gsw` (not installed); no SHA256SUMS; "0.37–0.41 m" is the air-integrator range only; fits sit at the 330 kt and 2 g limits (disclosed)

## Referee detail

#### Question
Can a clean-drag polar interpolated between two published B772 curves (OpenAP/Sun et al. 0.034+0.051 CL^2 and 0.024+0.047 CL^2; fraction 0 to 1), plus smooth control adjustments, make the previously modeled post-power-loss descent hit the preselected "SE" point at 501 s while passing speed, load, CL and BTO/BFO screens? And does the fit survive a second reanalysis (R2) with the controls frozen?

#### Headline
README.md:3: "Three tuned examples reach the same preselected SE point within half a metre at 501 seconds and pass the model screens. Replaying them with a second wind reconstruction moves the endpoints 221–223 metres from SE." Framed as counterexamples (tuned to a target that was known in advance), not as evidence for the location.

#### Verdict
PASS-WITH-NOTES. Every number in the README matches the result files present (polar.csv, extended.csv, sweep.csv, fits.json, extended.json, result.csv, times.csv). result.csv is consistent with times.csv, and regress.py passes on a rerun. But none of the trajectory results could be regenerated here. fit.py, extend.py and sweep.py load the excluded steeptime2.npz (family.py:16-17). evaluate.py needs `gsw`, which is not installed in venv312 (and there is no network). So the claims are checked for internal consistency only, not reproduced.

#### Numbers rerun
Workdir: mh370_w3b_refwork/groupC/mh370_w3b/polar_se (a full-tree copy). All runs went through runlocked.py with 120 s.
- `regress.py` (`.../venv312/bin/python tools/runlocked.py <wd> 120 -- .../venv312/bin/python -B regress.py`): rc=0, printed "All event and sensitivity regressions passed". It reads the existing CSVs and does not regenerate them.
- `controls.py` (duct ray-speed gates): rc=0. Worst speed error was 6.8e-13 to 9.1e-13. Recovered 1024/1024 for each of the three seeds. Scrambled matches were 9, 4 and 3, all within the ≤20 assertion.
- `tests.py` (dynamics gates plus 4,096 synthetic weather evaluations): rc=0. Printed "gates 4096 1.58e-09 1.1e-13 1 0" and "weather gates 4096 1.1e-13 1.3e-15 0".
- Drag-inversion gate from fit.checks(), run as a standalone snippet of the same code with seed 415: max error 2.0e-15 and 1 scrambled match. This matches README:18 "one scrambled match".
- `fit.py`, and `fit.checks()` via import (rapid.cpp compiled with clang++ -O2 into a separate lib dir): FAILED with FileNotFoundError 'steeptime2.npz'. extend.py and sweep.py import the same chain, so they were not rerun (blocked by the excluded input).
- `evaluate.py`: FAILED with ModuleNotFoundError: gsw (clock.py:1). Not rerun.
- fetch.py was not run (it uses the network).
- After all runs, `diff -rq` between the original and the copy showed no differences, because the runs that ran wrote no outputs.
- SHA256SUMS: none is shipped for polar_se, so file integrity cannot be checked. _STAGING.txt lists hashes only for the two excluded npz files.

#### Checks done (recomputed from result files)
- Headline, R1 free cases (extended.csv): miss 0.408 / 0.372 / 0.386 m with the air integrator and 0.362 / 0.353 / 0.372 m with the ground integrator. All are under 0.5 m. passes=True, burst=pass and flight_pass=1, and fit_both=1 for exactly these three rows (result.csv).
- R2 replay: miss 222.78 / 221.16 / 223.21 m, which matches "221–223 m". dt is −0.259 / −0.273 / −0.273 s, which matches "0.26–0.27 s" at README:11. R2 rows still have passes=True and burst=pass, which matches "still passes the signal and mechanical checks".
- Fractions in extended.json: 0.63811, 0.65086 and 0.66141, which matches "0.6381–0.6614". Clock |dt| is at most 0.00063 s, so "under 0.001 s" holds.
- Peak CAS is 329.500 kt against the 330 cut, and maxload is 1.985–1.998 against the 2.0 cut. Both are disclosed (README:10).
- Initial 'solve' fit (fits.json mix 0.65288, polar.csv): miss 0.42 m (air) / 0.38 m (ground), CAS 348.743 kt, maxload 2.0191, bfo8 −30.126 Hz. All match README:9.
- 0.0fixed: miss 7755 m with along_m −7755, i.e. short. This matches "fell short by 7.76 km". 1.0fixed: status "Iteration limit reached" and CAS 331.5 > 330. Matches.
- sweep.csv: mix+0.01 (0.6481) gives miss 48.18 m and passes=False (CAS 330.20). mix−0.01 gives miss 48.09 m and passes=True, but dt=+0.99 s. Fixed curves give dt +61.5 s (frac 0) and −63.1 s (frac 1), so "over a minute" holds.
- Ocean timing: matches=20 for all six free-mode rows. Primary residual is +0.672 s (R1) and +0.286 to +0.294 s (R2), matching README:12. For all 22 rows, min/max/matches/ocean/max_difference in result.csv agree with times.csv (880 rows) to within 1e-5.
- Code: the drag interpolation in rapid.cpp:38 and verify.py:131 matches the stated coefficients. Mass 174369 and S=427.8 are in dynam.py:12-13. The screens are casmax<330, mach<.85, load<2, CL<1.2, minload>.1 and |BTO|<63/43, |BFO|<13 (combine.py:16-26).

#### Notes/caveats
1. Not reproducible from this package. The trajectory outputs depend on steeptime2.npz, which was excluded (family.py:17). challenge.py also loops over steep2.npz. The upstream inputs weather_control and closed_clock are siblings that were not staged, and timing.csv/fields.npz are local copies of their outputs. The README:16 statement "repeated all runs in a clean local clone … byte for byte" cannot be verified here.
2. "within half a metre" holds for both integrators. However, README:10 "0.37–0.41 m" is the air-integrator range; the ground integrator gives 0.35–0.37 m.
3. The fits sit on the constraint boundaries (CAS 329.50 against a 330 cut, load up to 1.998 against 2.0), so "pass the screens" is by optimizer construction. This is disclosed.
4. "Subtracting 0.01 yields a similar miss": the miss is similar (48 m), but that case still passes the flight screens. It fails only the 0.01 s timing cut (dt ≈ +1 s). The wording is acceptable but slightly loose.
5. The ocean-timing claim was not independently recomputed because gsw is missing. It is only checked as consistent with times.csv.
6. The wording is otherwise suitably hedged ("counterexamples", "finite search cannot exclude other valid solutions", "no independent empirical support").

#### FATAL items
none (but note that nothing beyond the gate tests could be regenerated: steeptime2.npz is excluded and gsw is unavailable)

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `steep2.npz`: array over limit 32620 896c92a94e2400df8d1c5677ffbbaf2ed5be04f2afa13103ac2cb8a49496de03
- `steeptime2.npz`: array over limit 32620 f3131d9d76763720531b6f613563d9df184926a574b9991511e6fc278f69931e

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
