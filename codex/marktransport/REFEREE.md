# Referee record: marktransport

**Referee verdict (blind, after restage under Amendment 1): PASS-WITH-NOTES**

## Restage record (Amendment 1)
The first blind pass gave FAIL only because `run.log`, the study's sole result file, was excluded as a log. Under Amendment 1 it was restaged with `run.log` (1,770 bytes; SHA256 ece5a4fe70e8fdf564534eb4780e19a770a6df79328adca7c9fe58c36e3ef760, matching `OUTPUTS`) and refereed again, alone, in a fresh clean room. First-pass verdict: FAIL (no result file present).

## Second-pass referee notes
- Question: does making the chart velocity the derivative of the WGS84-projected motion change the 1005 radio-fit frequency margin?
- Headline: predicted-frequency changes are below 0.016 Hz; the minimum margin falls from 0.050 to 0.036 Hz; the example still passes.
- Numbers checked against `run.log`, all matching: surface −0.00875734/−0.00665128 Hz; with height −0.01413/−0.01588 Hz; spherical −0.00877718/−0.00666635 Hz; minimum slacks 0.0500, 0.0412, 0.0359, 0.0412 Hz; 4,094 of 4,096 shuffles rejected; injection errors < 2.3e-4 m/s; translated disagreements < 2e-7 m/s; displacements about 50 km. `transport.py` was not rerun: it needs `../../markaltref/src/model.py`, `boeing.zip` and other sibling files.
- Caveats: `model.py` was not available, so the predictor, slack definition and the frozen 18/−28 Hz offset window are taken on trust. The original 0.050 Hz margin is the distance to a preset limit, not an uncertainty. "< 0.016 Hz" is the script's own assertion threshold and holds only with the height variant (< 0.009 Hz without it). The curvature check prints nothing, so `run.log` does not show it ran. This is one example with two bursts. The two unrejected shuffles are not explained. Nothing here bears on location.
- FATAL: none for the claim as worded. It cannot be regenerated from this folder, only checked against the hash-pinned output.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: run.log: Hz changes −0.00876/−0.00665 (surface), −0.01413/−0.01588 (with height). Slacks 0.04124 and 0.03587 Hz. 4,094 shuffled rejected. Matches.
- Rigor: Precommit c465dea is 1 min before. Small, clean numerical check.
- Location relevance: NONE.
- Dropped threads: None.
- Added note: Staging note: the ledger reviewer read run.log in the source folder and found every README number matches it (−0.00876/−0.00665 Hz, −0.01413/−0.01588 Hz, slacks 0.04124/0.03587 Hz, 4,094 shuffles rejected). The FAIL is about this package, not about the analysis.


## What was excluded and why

Excluded by the staging rules: .git history, .gitignore and the sibling or raw inputs (`markaltref` model, `boeing.zip`, CSV inputs) that live outside the study. `run.log` is now included under Amendment 1.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
