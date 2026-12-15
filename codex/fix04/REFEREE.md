# Referee report: fix04

## Referee verdict: PASS-WITH-NOTES (after restage under Amendment 1)

**Question (referee's reading):** Same, at 04:00 (393 fixes), 18 pickups. The upstream feed corrected the 03:30 fix, so the PLAN pins one correction at row 1068, preserves both snapshots, and asks for "distances before and after for all comparisons".

**Headline:** No comparison improved after the correction; the correction was 966.445 m and `edits.txt` records 03:30Z.

**Numbers rerun:** `improved 0`. Southern `[227.68 345.22 328.63 345.16]`, 0 0. Max 20.09 km/h (03:30 to 04:00 step, which includes the revised point). Last step 8.56 kt, 79.34°. Prior 15/390, permuted 8. Chain check: all 1326 prior minima equal fix0330's min(prior, nearest). The corrected row 391 is the only changed coordinate row. Only the 03:30 row differs from fix0330's `fixes.npz`.

**Referee notes:** C1-C7. **The PLAN's before/after check on all 1326 comparisons is not implemented in the code and not shown in `fetch.log`.** Only the shift distance (966.445 m) is printed. The "prior" baseline is recomputed from the corrected history, so `improved` is not against the prior archive. My cross-folder chain check shows that no minimum changed, so the claim holds, but the study does not itself show it. The guard is pinned to a hash, a row and fields [1,2,4]. `initialfailure.log` shows the earlier strict guard stopping the first run, and `REVISION.md` documents the pin. Both raw archives are not here, so "preserved" is unverifiable.

**Caveats C1–C7 that apply to every fix snapshot (from the re-referee):**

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

**Items the referee says a reader must not skip (series-wide; none FATAL):**

**No item rises to FATAL.** No study fails. All 12 reproduce byte-for-byte from `fixes.npz` and the reference CSVs, and every claim as recorded ("improved 0", "no deployment inference") follows from the files present. These are the items a reader must not skip:

1. **The raw feed is missing (all studies).** The step from the tracker feed to `fixes.npz` cannot be audited. If the feed-to-track step matters to you, this is a blocker. Nothing in the folders lets you confirm that `fixes.npz` matches the feed.
2. **fix04: the PLAN's required before/after comparison of all 1326 comparisons is missing from the study itself.** It holds on my cross-check (fix0330 versus fix04 minima, zero changes at 1e-4 km), but a reader of fix04 alone cannot see that. If the standard is "the study must show it", this would be a FAIL for fix04.
3. **fix0330 is now stale.** Its latest-step speed, heading and 03:30 distances come from a position later revised by 966 m. Do not cite them.
4. **Fix-sample reading of "improved 0" (C2).** Do not quote it as "the ship never came within X km". The floor column says closer approaches between fixes are not excluded for 17 of 22 sites at 5 km.
5. **fix0430: the guard cannot see speed or heading-only revisions, and its recompare step is unwired (C-row note above).** This does not change the recorded result, since the study found no revision, but the guard does not do everything the PLAN requires.

## Restage record (Amendment 1)

The first blind referee run gave FAIL: there was no README, and every number derives from `fixes.npz`, which the original staging rules excluded. Under Amendment 1 the study was restaged on 2026-12-14 with:
- `fixes.npz` (the ship track; the one result file allowed, about 6 KB, hash matching `SHA256SUMS`);
- `fetch.log` (Codex's run log, under 100 KB, paths scrubbed), and `initialfailure.log`;
- `README_STAGED.md`, written by the staging agent from PLAN.md, the code and the outputs only, and marked as such. After the re-referee pointed out that it said "the last 10 fixes" for every snapshot (true only for fix00), it was corrected to the plan's count (18).

The 12 snapshots were then refereed blind again, once, as a group, without these REFEREE.md files or the ledger. The re-referee reran `replay.sh` and reproduced every output byte for byte.

First-round referee record (superseded): **Question (referee's reading):** Hold-state snapshot of ship-to-site proximity for 53 locations and a launch/pickup timing check, 04:00 UTC, with an upstream correction to the 03:30 position and speed (`REVISION.md`, `edits.txt` = `["2026-12-14 03:30Z"]`).

**Headline:** No written headline.

**Numbers rerun or recomputed:** As fix00 (A at 58.52 km). The row index 1068 pinned in `REVISION.md` is the expected position of the 03:30 row. `southern.csv` differs from fix0330 as expected, but I cannot verify the size of the correction.

**Referee notes:** FATAL F1. The ≤2 km correction limit is stated only in the later `fix0430/PLAN.md`.

**FATAL item (shared by the 12 fix snapshots):**

**F1. fix00, fix0030, fix01, fix0130, fix02, fix0230, fix03, fix0330, fix04, fix0430, fix05, fix0530 (12 studies): not checkable, and no written claim.**
- Each folder has only a one-line `PLAN.md` and result CSVs. There is no README or statement of a question or headline, so nothing readable asserts a claim.
- Every number in `bounds.csv`, `timing.csv`, `southern.csv` and `sensitivity.txt` derives from `fixes.npz` (the ship's half-hourly track, 385–397 fixes). That file is not staged in any of the 12 folders. `replay.sh` fails its own SHA check, and `proximity.py`, `timing.py`, `trend.py` and `sensitivity.py` cannot run.
- The raw feed snapshots that `proximity.py build` hashes are also absent, so the track cannot be rebuilt.
- What I could check passes. `bounds.csv` is internally consistent in all 12 folders: floor ≤ nearest ≤ previous minimum, sphere within 0.14% of ellipsoid, no nonmonotone minimum across the 12 snapshots, and the 53 site rows are identical in the static files. The nearest-approach column never changes (A 22.31, C 16.18, FE0194 14.74 km), and only `latest_km` falls (A from 117.7 to 47.7 km over 00:00–05:30). These are consistent with a ship approaching but never closer than before.
- Fix before release: (a) ship `fixes.npz` (about 6 KB) in each folder, or one combined track file; (b) add a README stating what is tested (nearest approach and launch/pickup timing feasibility) and what is not inferred; (c) say why the 12 half-hourly folders are separate studies rather than one time series. Once those exist, each folder should re-grade. They would be at most PASS-WITH-NOTES, and the 12 folders are near-duplicates of one analysis, so a single study folder with a time series is easier to referee.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS (superseded by next snapshot). Location relevance: NONE.

The ledger had the ship-track file (fixes.npz) and confirmed this snapshot: 03:30 fix revised upstream by 966.4 m (9.601 to 8.558 kt); latest 10.849 kt, 0 improved minima among the 1,326 frozen site/endpoint comparisons, comparisons frozen in a commit before each fetch, no deployment inference. Ledger verdict HOLDS (superseded by the next snapshot, which agrees). The first run stopped on the upstream edit as designed (an integrity guard); the revision rule was made explicit in fix0430 before that fetch. Series-wide: the frozen comparison set excludes some sites.csv rows (see fix0530), so "no closer approach" applies only to that subset.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `fixes.npz` (6343 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

Restage added `fixes.npz`, `fetch.log` and `initialfailure.log` (see above). Still not staged: the raw tracker feed snapshots (`raw/`), the cleaned intermediate folder (`clean/`) and the refresh scripts kept outside `src/`.

## Credit

Some files had local paths replaced; `STAGING_CHANGES.tsv` lists each with its Codex and published SHA256. Checksum files keep Codex's original lines.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
