# Referee record: markaltarc

## Blind referee verdict: PASS-WITH-NOTES (derived-only)

- Question: Can the alternative-1005 component be reached from the first nominal arc under the archived chart histories and the joint radio constraints?
- Headline: Timing alone allows a match, but none of ten inherited chart histories reaches the opening under the joint radio constraints, even with 10 km extra travel, doubled timing tolerance and free chart phase.
- Numbers rerun or recomputed: `replay.sh` cannot run: it needs `../../markwide/src/*.npz`, `../../markradio15/src/*` and a non-staged Python (`<local>/…/.venv`). From `limits.csv`: minimum necessary continuation 19,029 m nominal (case 10) and 13,404 m at doubled tolerance (case 10), and `possible2km`/`possible10km` are 0 on every row. This matches the README's 19.029 and 13.404 km.
- Notes: The "ten histories" claim rests on the inherited coarse frequency gate. Only cases 3–6 and 10 appear in `limits.csv`, and only cases 4 and 10 have intervals in the ±60 s window. The other five were screened out earlier, in `markradio15`, which is not present. The README states this ("after the inherited coarse frequency screen"), but the headline is stronger than "conditional on the inherited gate" suggests. The geometry (45.4–56.9 km, 94.12% overlap, 22.83 km separation) and the example witness cannot be rechecked. The rejection holds only within the archived simulations and the radio model (stated).

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS (extended by markaltcontinue/markaltjoint)
- Ledger check: results.log signed distance outer 45.421-56.850 km, matching. timing.log floors 30.208/24.552 km (14 km cap), matching. limits.csv minimum continuation 19.029 km nominal and 13.404 km doubled (case 10), matching. Only cases 3/4/5/6/10 have BFO candidates.
- Rigor notes: Plan first (7848128). The example diagnostic was added after the screen and is labelled as such. Bounds are rigorous lower bounds.
- Location relevance: NARROWS (weakly). It excludes a small alternate-mask pocket under the simulated histories. The pocket exists only if DHJ zero counts as imagery.
- Open or dropped threads: None. Continuations beyond 10 km were done in markaltcontinue.

## What was staged and what was excluded

Staged from the study's `src/` folder: 17 files, 38 KB. Absolute local paths were replaced with `<local>/`. Excluded under the release rules (no logs, images, PDFs, raw or cached data, binaries, VCS or replay clones, or files over 500 KB):

- `check2.log`: excluded type .log (88 B)
- `controls.log`: excluded type .log (112 B)
- `dir ./.git`: hidden/replay clone, VCS, env or vendored
- `dir tmp/replay/check/.git`: hidden/replay clone, VCS, env or vendored
- `example.log`: excluded type .log (2455 B)
- `results.log`: excluded type .log (1511 B)
- `timing.log`: excluded type .log (1169 B)
- `tmp/replay/check/check2.log`: excluded type .log (88 B)
- `tmp/replay/check/controls.log`: excluded type .log (112 B)
- `tmp/replay/check/example.log`: excluded type .log (2455 B)
- `tmp/replay/check/results.log`: excluded type .log (1511 B)
- `tmp/replay/check/timing.log`: excluded type .log (1169 B)

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
