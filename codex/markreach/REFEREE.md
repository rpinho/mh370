# Referee report: markreach

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Could one hypothetical vehicle (3.665 kt, ≤65 h, 3 h overhead, 3 h work per mark) visit all ten marked gaps in a given tracker window and return?
- Headline: Feasible only in Feb–Mar 2018 (sc2: 118 of 10,170 time pairs); 0 pairs in other windows incl. Dec 1–13 2026; January bounds 2.81 h/mark (straight) but a 15-kt between-fix route gives 3.14 h, so January is not excluded without a handling rule
- Numbers rerun or recomputed: scripts not runnable (need ../../fix21, ../../surveyinfill track files and pyproj; absent). Compared README table to routes.csv: 10,170/118/4.627; 14,490/0/1.079; 5,600/0/−0.527; 1,127/0/−2.257; 27,850/0/−4.517 all match; bound.txt "Jan straight 65 2.8093", all orders 129.5856, stop.txt/tight.txt figures consistent with README
- Referee notes: Track reconstructions are inputs not raw observations (not present, only SHA256s). Exclusions are model-conditional (speed, life, 3 h work, one sortie). January result is explicitly not an exclusion: waiting 20 min leaves 29 s slack; the acceleration-cap exclusion margin is ~2 s and reverses with ±300 m position uncertainty. Reader should not read "0 pairs" as evidence about any vehicle's actual tasking.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: routes.csv ellipsoid cap 3, life 65: sc2 feasible3 = 118, max 4.6273. sc3 1.0794. phase1 −0.527. phase2 −2.2566. phase3 2.6642. tracking −4.5165. Shortest internal route 31.209 NM. All match.
- Rigor: Plan first (1eb807c). Exhaustive 3.6M-order check, 4,096 DP validations. An early pruning bug was found and the method discarded (disclosed).
- Location relevance: NONE (survey logistics)
- Dropped threads: The 3 h/site workload was later shown to be arbitrary (markstrip: one view fits with 11.5 h spare). The Jan 0.1 m/s² stop case is undecided at ±300 m (taken up in markref).

## What was excluded and why

- Only the study's `src/` folder was staged. The rerun clones (`fresh/`, `clean/`, `replay/`, etc.) and the run logs next to it were not.
- Left out by type, as the release rules require (raw or cached data, logs, figures, docs, vendored or scratch directories); counts by extension or directory: `dir:.git` ×1. Scratch directories (`tmp/`, `raw/`, `.replay/`) hold replay copies and raw inputs.
- Absolute local paths were replaced with `<local>/` placeholders. Nothing else was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
