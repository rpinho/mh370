# Referee report: markkinbound

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

**Question.** In one fixed Case 04 geometry, what peak vertical jerk is necessary to meet the 132 Hz contrast under both satellite interpolants?

**Headline.** Certified lower bounds on peak |jerk| (shared fit): cap 6 m/s2: 23.85 (exact heights), 7.878 (+/-0.499 ft), 7.859 (+/-0.5 ft); cap 8: 16.44/7.183/7.167; no cap: 15.17/7.180/7.165 m/s3. Separate-model fits give lower values (e.g. 20.83 linear, 21.57 Hermite at cap 6, exact).

**Numbers rerun or checked.** kernel.py (stdlib exact check of duals.json/radio.json) not rerunnable: it opens ../../markradio15/src/boeing.zip (absent); geometry.log and regression.log not shipped. OUTPUTS: radio.json, duals.json, bounds.csv hash OK. bounds.csv vs README table: 23.85255, 7.87806, 7.85866, 16.43769, 7.18255, 7.1672, 15.17178, 7.18046, 7.1651 and the separate 20.83436 / 6.53108 / 21.56987 / 6.86555 all match; 25.08601/23.85255 = 5.2 % bracket checked.

**Referee notes.** Lower bounds, not optima, for one inherited geometry; they assume a shared offset across both interpolants and a vertical-only relaxation, and the 6 m/s2 cap is an assumption (README notes it fails over the whole chart). The specificity control is poor, and the README says so: 3,369 of 4,096 shuffled pairs pass the one-sided contrast, so the frequency gate does not discriminate. The 'old 18.819 bound' comparison and the Arb-interval radio envelopes were not checked here.

**Referee FATAL-list mentions (none falsify the claim):**

6. **markkinbound**: shuffled-pair specificity is 3,369/4,096 passing; the frequency gate therefore carries no discriminating power, as README says; do not cite it as supporting any location.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: bounds.csv cap 6, hermite/linear, 0, mesh 256: (129.7182019-127.39982601)/0.097196128 = 23.853, matching the lower of 23.85255.
- Ledger rigor notes: PLAN 0e134c3 came 12 min before. Exact-rational kernel plus Arb intervals. The README discloses that shuffled pairs pass 3,369/4,096, so the gate has no specificity. Honest.
- Location relevance: NONE
- Dropped threads: Inherits the 132 Hz threshold, which is sensitive to ephemeris (markephem). Not re-run under perturbed ephemeris.
- Ledger general caveat: the "frozen" plans were written by the same agent, usually 1 to 5 minutes before the result commit, after earlier sibling studies had already shown the data. They record intent; they are not blinding.
- Ledger: inherits the 132 Hz threshold, which is sensitive to ephemeris precision (markephem); not re-run under perturbed ephemeris.

## What was staged and excluded

Staged from the study's `src/` folder: 12 files, 345,363 bytes, with absolute local paths replaced by `<local>` placeholders. Excluded under the release rules:

- `__pycache__/`: excluded dir (vcs/cache/replay clone)
- `.git/`: excluded dir (vcs/cache/replay clone)
- `geometry.log`: type not published (.log), 1,069 bytes
- `regression.log`: type not published (.log), 779 bytes
- `.gitignore`: type not published (no ext), 13 bytes

Raw and cached inputs (for example `boeing.zip` and sibling-study folders named in INPUTS or SHA256SUMS) are not included, so full replays need those inputs fetched separately.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
