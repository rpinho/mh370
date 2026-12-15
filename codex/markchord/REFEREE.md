# Referee record: markchord

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Can an aircraft (under illustrative speed/acceleration caps) move the specified horizontal distance and lose the required altitude in one 45 s step, entering on the old track and leaving on the new one?
- Headline: (No explicit headline.) The 2,907 distinct glide vectors are checked against analytic cone/dual/RMS bounds. At S=300 m/s, A=9.81 m/s², 2,481 of 2,907 are excluded (retained rows are only "unresolved").
- Numbers rerun or recomputed: `run.py` cannot run: it needs the external seed, `physics.py`, `engines.py`, `ncep_r2_20140307_08.npz` (hashes in `result.txt`) and `../../flaphold/env`. Recount from `certificates.csv` (2,907 rows): RMS bound > 9.81 gives 2,094 (= `result.txt`), cone gap >1 m gives 2,404 (=), union with dual/fine gap >1 m gives 2,484 (`result.txt`: combined 2,481, "fine dual exclusions 2,484"). The unrestricted-pressure case 2,444, the 2,508 exits above 400 hPa, the 4,096 controls and the 0.056 m glide check all appear in `result.txt`.
- Notes: There is no headline sentence, so the claim is inferred from `result.txt`. The README is a method note and is careful ("A row passing all tests has no demonstrated flyable trajectory"). The caps (S, A) are assumptions and the exclusion count swings from 2,907 (A=4.9) to 0 (A=24.5, S=340). The result is an analytic inequality evaluated in floating point, not interval arithmetic. The 2,481 vs 2,484 difference (primary combined vs fine-dual) is explained by "better witness per row". The step model (one 45 s Euler step, entry at cruise velocity, exit at glide velocity) is a modelling choice.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: result.txt "9.81 300 normal ... combined 2481". Gap > 1 m: 2481. All 2,145 turns >= 45 deg are excluded. At 4.905 m/s2 2,907/2,907 are excluded. At 19.62/340, 366. The scorecard number matches.
- Rigor notes: No plan file. Two commits (95d21ff, then a stratosphere-formula fix 8756b4a that changed the main count by 0). An analytic bound, with the proof written out. The caps are openly unjustified.
- Location relevance: NONE directly. It undermines the recovery-glide branch of the upstream grid model (see markchordmap).
- Open or dropped threads: No justified acceleration/speed cap was established anywhere.
- Flag not in the blind referee's notes: Ledger adds: no pre-registered plan file.

## What was staged and what was excluded

Staged from the study's `src/` folder: 7 files, 371 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
