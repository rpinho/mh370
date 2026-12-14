# REFEREE_BATCH

Referee: Claude Sonnet 5.5 (blind to the studies' own conclusions; judged from PLAN.md, fetch.log, code and outputs; README_STAGED.md not relied on).

## What the 12 studies are

They are 12 half-hourly snapshots (00:00 to 05:30 UTC, 14 Dec 2026) of one pipeline.
- **Data.** The pipeline reads a tracker feed for the vessel `ARMADA 86 05`.
- **Frozen comparisons.** It measures that ship's distance to 53 fixed reference points (`bounds.csv`) and 1,273 further positions (`southern.csv`). That makes the 1,326 frozen comparisons (53 + 1273).
- **Questions asked.** Did the newest half-hour fix get closer than any earlier fix ("improved")? Is the launch/pickup timing between site A and sample 12062 feasible under speed caps (`timing.csv`, `sensitivity.txt`)? Is there a sustained eastward transit (`trend.py`)?
- **Common headline.** The PLAN wording is "Hold 1326 comparisons fixed ... Test handling caps at N consecutive times. No deployment inference." The recorded result in every snapshot is `improved 0` and southern `improvements 0 0`. The study makes no claim about search coverage.

Only N and the timestamp change between snapshots, apart from the fix04 and fix0430 changes noted below.

## How I checked

- **Environment.** There was no numpy or pyproj on the machine, so I built a venv under `_referee_tmp/` (Python 3.14.10, numpy 2.5.5, pyproj 3.8.0). On Python 3.9 `checks.py` fails, because `fromisoformat` there rejects the "Z" suffix. The code needs Python 3.11 or later.
- **Reruns.** I ran each study's `replay.sh` one at a time, in a scratch copy. Each took about 1 s and exited 0.
  - All 14 hash checks per study printed OK.
  - `bounds.csv`, `southern.csv`, `timing.csv` and `edits.txt` were byte-identical to the shipped files.
  - The `sensitivity.py | diff` step against `sensitivity.txt` was clean.
  - The key printed lines (fix count, max km/h, `improved`, speeds and headings, `1273 [...]`, the 0-22, 22-48 and 48-53 minimum and bound lines) match `fetch.log`.
  - The disk.py lines printed OK in every study.
- **Cross-snapshot chain check** (`_referee_tmp/chain.py`):
  - For every study k > 1, the `previous_min_km` of all 53 rows and the prior column of all 1273 southern rows equal min(prior, nearest) from study k-1, to within 1e-4 km.
  - `times` are an exact prefix extension each time.
  - The only changed track coordinates are one row, the 03:30 fix, in fix04.
- **Logic read.** I read the code: `bound` is the floor, the "improved" comparison, the windowing in `sensitivity.py`, and the `compare_previous` and `regression` code in fix0430 onward.

## Caveats that apply to every row

- **C1. Input provenance is not checkable here.** The raw feed snapshots, `clean/` and `refresh.py` were not staged. `fixes.npz` is therefore only checked against the study's own SHA256SUMS, and `source.txt` hashes raw files I do not have. Everything downstream of `fixes.npz` is reproducible; the feed-to-`fixes.npz` step is not. The `fetch.log` hash lines are the only evidence for it.
- **C2. "improved 0" means no sampled fix got closer.** It is not a statement about the ship's true path. The floor column assumes the path between consecutive fixes is at most 25 km (the code asserts under 50 km/h). In the group of 22 sites, the nearest sampled distance is 14.46 km but the floor is 1.96 km. At a 5 km radius, 17 of the 22 cannot be excluded between fixes (0 sampled, 17 possible, 5 excluded).
- **C3. Timing check assumptions.** The check uses a 15 h minimum, a 65 h lifetime and 3.665 kt, none of which is justified in the folder.
  - Under caps of 3 kt or below, the only feasible pickups are the three early ones: 13 19:30, 21:30 and 22:00. That is identical in every snapshot because the window is anchored at 13 19:30.
  - Under no cap (99), the feasible count simply grows with elapsed time (14 at fix00 up to 39 at fix0530).
  - `disk.py` prints negative "approach km" and "min pickup kt" values (about -36 to -110 km, and -39 to -120 kt) when the radius exceeds the distance. These are not speeds and should not be quoted.
- **C4. Dead assertion.** The pinned anchor `13 14:30 ... 3.75203778` in `timing.py` is never reached, because the windows start at 13 19:30. Only the live anchor in `sensitivity.py` (3.598961) is exercised, and it passes.
- **C5. Reading of the PLAN.** "Handling caps at N consecutive times" is ambiguous. I read it as the sensitivity window covering the last N pickup times. `sensitivity.txt` has exactly 4 caps x N rows in every study, so that reading is consistent.
- **C6. Sustained-transit control is weak.** The permutation null shuffles the order of steps, which destroys persistence by construction. It is therefore a weak null. The "permuted final" count rises with N (1 in fix00, up to 9 at fix0330). The study draws no inference from it, and none should be drawn.
- **C7. `README_STAGED.md` error.** It says `sensitivity.py` covers "the last 10 fixes". That is true only for fix00. N is 11 to 21 in the others.

## Verdict table

Common to all rows: improved 0 of 1326, replay byte-identical. "Southern" is the 1273-row `southern.csv` summary printed as `1273 [min prior, min current, min floor, min sphere]`.

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| fix00 | At the 00:00 fix (385 fixes), did the ship get nearer to any of the 1326 frozen points than before? Timing caps over the last 10 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 286.57 270.74 286.63]`, improvements 0 0. Max 17.64 km/h. Last step 9.52 kt, 80.64°. Sustained (cut 5): prior 7/382, new 1, permuted final 1. Cap<=4: 0 feasible at 00:00. Hashes and sensitivity diff OK. | C1-C7. The `bounds.csv` header still says `until2330_km`, which here means "before this snapshot". |
| fix0030 | Same, at 00:30 (386 fixes), 11 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 293.48 277.52 293.52]`, 0 0. Max 17.88. Last step 9.65 kt, 79.99°. Prior 8/383, new 1, permuted 3. | C1-C7. Same `until2330_km` header label. |
| fix01 | Same, at 01:00 (387 fixes), 12 pickups. PLAN adds "Relabel until2330_km as previous_min_km, formula unchanged." | No comparison improved; relabel only. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 300.49 284.48 300.51]`, 0 0. Last step 9.51 kt, 78.99°. Prior 9/384, permuted 3. Relabel confirmed: header changed and values equal min(prior, nearest) of fix0030 for all 53 rows. | C1-C7. |
| fix0130 | Same, at 01:30 (388 fixes), 13 pickups, plus sustained transit tested separately. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 308.06 291.77 308.05]`, 0 0. Max 18.59. Last step 10.04 kt, 78.10°. Prior 10/385 (cut 5), permuted 4. | C1-C7. The sustained-transit test is the same `trend.py` code used since fix00, only now named in the PLAN. |
| fix02 | Same, at 02:00 (389 fixes), 14 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 315.39 299.23 315.36]`, 0 0. Last step 9.56 kt, 77.65°. Prior 11/386, permuted 1. | C1-C7. |
| fix0230 | Same, at 02:30 (390 fixes), 15 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 323.16 306.77 323.11]`, 0 0. Last step 10.02 kt, 77.58°. Prior 12/387, permuted 1. | C1-C7. |
| fix03 | Same, at 03:00 (391 fixes), 16 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 330.55 314.36 330.48]`, 0 0. Last step 9.72 kt, 79.98°. Prior 13/388, permuted 3. | C1-C7. |
| fix0330 | Same, at 03:30 (392 fixes), 17 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 337.83 321.73 337.80]`, 0 0. Last step 9.60 kt, 79.41°. Prior 14/389, permuted 9 (highest). | C1-C7. **Stale input:** the 03:30 position was later revised by 966.445 m (see fix04). The latest-step speed and heading, and the 03:30 distances, are superseded. No minimum is affected (see chain check). |
| fix04 | Same, at 04:00 (393 fixes), 18 pickups. The upstream feed corrected the 03:30 fix, so the PLAN pins one correction at row 1068, preserves both snapshots, and asks for "distances before and after for all comparisons". | No comparison improved after the correction; the correction was 966.445 m and `edits.txt` records 03:30Z. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 345.22 328.63 345.16]`, 0 0. Max 20.09 km/h (03:30 to 04:00 step, which includes the revised point). Last step 8.56 kt, 79.34°. Prior 15/390, permuted 8. Chain check: all 1326 prior minima equal fix0330's min(prior, nearest). The corrected row 391 is the only changed coordinate row. Only the 03:30 row differs from fix0330's `fixes.npz`. | C1-C7. **The PLAN's before/after check on all 1326 comparisons is not implemented in the code and not shown in `fetch.log`.** Only the shift distance (966.445 m) is printed. The "prior" baseline is recomputed from the corrected history, so `improved` is not against the prior archive. My cross-folder chain check shows that no minimum changed, so the claim holds, but the study does not itself show it. The guard is pinned to a hash, a row and fields [1,2,4]. `initialfailure.log` shows the earlier strict guard stopping the first run, and `REVISION.md` documents the pin. Both raw archives are not here, so "preserved" is unverifiable. |
| fix0430 | Same, at 04:30 (394 fixes), 19 pickups. PLAN adds a guard: permit only a correction of at most 2 km to the last record on the same timestamp, reject any other edit, and recompare all minima whenever a revision occurs. | No revision this round (`revision metres 0.0`, `edits.txt` []). No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 352.49 336.36 352.41]`, 0 0. Last step 10.85 kt, 80.02°. Prior 16/391, permuted 7, median 1.0. `regression()` inside `proximity.py` runs on every replay and passes: it covers an edit to the last record (about 111 m), an unchanged record, a past edit, a timestamp change and a 111 km correction. Chain check clean; `xy` unchanged from fix04. | C1-C7. **Guard gaps in `compare_previous`:** a change to only the speed or heading fields of the last record gives delta 0 and logs `revision metres 0.0`, so it looks like "no revision". When a revision does occur, the code only returns its distance; nothing triggers the recompare of all minima that the PLAN requires. Nothing here exercises that path. The "preserve both archives" part is not checkable. |
| fix05 | Same, at 05:00 (395 fixes), 20 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 359.85 343.67 359.75]`, 0 0. Last step 9.58 kt, 79.97°. Prior 17/392, permuted 5. | C1-C7. |
| fix0530 | Same, at 05:30 (396 fixes), 21 pickups. | No comparison improved. | PASS-WITH-NOTES | `improved 0`. Southern `[227.68 367.29 351.07 367.17]`, 0 0. Last step 9.58 kt, 79.73°. Prior 18/393, permuted 5. | C1-C7. |

## FATAL items

**No item rises to FATAL.** No study fails. All 12 reproduce byte-for-byte from `fixes.npz` and the reference CSVs, and every claim as recorded ("improved 0", "no deployment inference") follows from the files present. These are the items a reader must not skip:

1. **The raw feed is missing (all studies).** The step from the tracker feed to `fixes.npz` cannot be audited. If the feed-to-track step matters to you, this is a blocker. Nothing in the folders lets you confirm that `fixes.npz` matches the feed.
2. **fix04: the PLAN's required before/after comparison of all 1326 comparisons is missing from the study itself.** It holds on my cross-check (fix0330 versus fix04 minima, zero changes at 1e-4 km), but a reader of fix04 alone cannot see that. If the standard is "the study must show it", this would be a FAIL for fix04.
3. **fix0330 is now stale.** Its latest-step speed, heading and 03:30 distances come from a position later revised by 966 m. Do not cite them.
4. **Fix-sample reading of "improved 0" (C2).** Do not quote it as "the ship never came within X km". The floor column says closer approaches between fixes are not excluded for 17 of 22 sites at 5 km.
5. **fix0430: the guard cannot see speed or heading-only revisions, and its recompare step is unwired (C-row note above).** This does not change the recorded result, since the study found no revision, but the guard does not do everything the PLAN requires.
