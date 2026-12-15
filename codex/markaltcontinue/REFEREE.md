# Referee record: markaltcontinue

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Can a trajectory extend beyond 10 km to alternative 1005 under the radio model?
- Headline: Yes in one hypothetical recovery model if the clock or startup correction is relaxed (free phase +165.1 s, or 9.9 Hz first-only startup). With the original ±60 s clock and 6 Hz first-only limit, 1005 is rejected even with 100 km of continuation. The narrowest margin is 0.17 Hz.
- Numbers rerun or recomputed: `replay.sh` cannot run: it needs `../../markaltarc`, `markwide`, `markradio15` inputs and a non-staged interpreter. Recount from staged CSVs: `trajectory.csv` (279 rows) has duration 221.94 s, end distance √(14033.66²+34536.34²) = 37.279 km, minimum height before the climb 13.03 m (t=4.625 s), 8.6 s below 100 m, min speed 140.96, end speed 151.12 m/s. `altered.csv` rows 9.9 Hz (rounding 0) and 6.55 Hz (0.499 ft) match the README. `enclosure.csv` case-4 bound 131.751 (Hermite) and 131.830 (linear) Hz, under 132. `witness.csv` has the free-phase errors at 409.5 s.
- Notes: One discrepancy: the README says the path climbs to 1,795.86 m, but the maximum in `trajectory.csv` is 1,795.75 m (0.11 m, immaterial, probably finer-than-0.125 s sampling). The rejection under the original gates rests on a 0.17 Hz margin in an upper bound that uses inherited allowances, which the README says it depends on. The pullout is a point-mass, aggressive 2.49 g response that ends only ~3 m above the 10 m floor, and is constructive only. Both "Yes" cases need relaxed clock or startup assumptions with no physical support. The README states all this, so the wording is sound.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: trajectory.csv: endpoint 37,278.7 m at t = 221.94 s, max z 1,795.7 m, min v 140.96 m/s, matching. enclosure.csv max padded bound case 4 131.751 (Hermite) and 131.830 (linear) against 132 Hz, case 10 124.56, matching. witness.csv BFO errors -20.56/+10.13 Hz, matching.
- Rigor notes: Plan (e51de4f). EXTENSION.md is an adaptive challenge, declared. The maneuver is aggressive (2.49 g, 3 m floor margin), as flagged. The 0.17 Hz exclusion margin rests on +-0.5 deg yaw and interpolation allowances. Caveat: markaltjoint later shows the broad -28/+18 Hz gate used for the "pass" rows accepts 66% of shuffled pairs.
- Location relevance: NONE.
- Open or dropped threads: "Why a startup packet would occur so late" was not examined. Independent startup or clock-reference measurement was not done anywhere.

## What was staged and what was excluded

Staged from the study's `src/` folder: 43 files, 254 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir tmp/replay/check/.git`: hidden/replay clone, VCS, env or vendored
- `enclosure.log`: excluded type .log (115 B)
- `pilot.log`: excluded type .log (2958 B)
- `scenarios.log`: excluded type .log (1725 B)
- `terminal.log`: excluded type .log (66 B)
- `tmp/replay/check/enclosure.log`: excluded type .log (115 B)
- `tmp/replay/check/pilot.log`: excluded type .log (2958 B)
- `tmp/replay/check/scenarios.log`: excluded type .log (1725 B)
- `tmp/replay/check/terminal.log`: excluded type .log (66 B)
- `tmp/replay/check/verify.log`: excluded type .log (957 B)
- `verify.log`: excluded type .log (957 B)

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
