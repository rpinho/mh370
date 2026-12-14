# Referee record: lightjoin

## Blind referee verdict: PASS-WITH-NOTES (not reproducible here)

- Question: If the reported 18:55:37 light is imposed as an aircraft position and the aircraft must also reach the 00:11 arrival state, how large does the worst hourly timing miss become?
- Headline: Worst hourly timing miss rises to 48.35–60.30 μs (1.67–2.08 × the assumed 29 μs σ) over 51 routes.
- Numbers rerun or recomputed: `replay.sh` cannot run: `both.py` imports `sumatra/light.py` and `earlierarc/earlier.py` (siblings, not staged, hard `assert`). Only `inspectfits.py` ran on `fits.csv` (102 rows = 51 routes × 2 settings). Its asserts passed and the ranges match the README: tmax 48.35–60.30, fmax ≤ 6.22 Hz, f1941 −6.22 to −5.99, f2315 5.76–5.83, arrival check ≤ 1.9 cm, light check ≤ 0.6 cm.
- Notes: The README's numbers are consistent with `fits.csv`, but whether `fits.csv` comes from the code could not be checked. The comparison baseline ("timing-only fit, miss under 27 μs") belongs to the absent `uniformfit` study. The 120 s "extra" rows are identical to the 0 s rows, consistent with the stated "bound already slack". The result is for one parametrisation (5 parameters, 4 hard constraints, a fixed 21:00 bend). It does not exclude the aircraft, as the README says. Wording is fine.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: fits.csv: 102 rows (51 sites x 2 turn bounds). tmax min/max = 48.351/60.300 us, pass_t = 0 for all, and fmax 5.99-6.22 Hz ("within 6.23 Hz" matches). Independent closure check_light <= 0.006 m and check_arrival <= 0.019 m, so "within 2 cm" is true.
- Rigor notes: Plan first (0ae229d). The plan itself calls the test post hoc (after 153 routes missed). Doppler was not fitted, as declared. Wording is appropriately weak: "cannot rule out the aircraft or identify the light".
- Location relevance: NONE. It weakens the light-plus-these-routes combination only.
- Open or dropped threads: None stated beyond the light's identity, which cannot be resolved from the data.
- Flag not in the blind referee's notes: Ledger adds: the 19:41 BFO miss here (-6.0 to -6.2 Hz) matches joint_ref and lightwind; see joint_ref.

## What was staged and what was excluded

Staged from the study's `src/` folder: 7 files, 39 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
