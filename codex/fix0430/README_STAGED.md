> Written by the staging agent, not by Codex. It describes the files from PLAN.md, the code and the outputs only. It adds no findings.

# fix0430: ship-track snapshot at 04:30 UTC, 14 December 2026

**What this is.** One of a series of half-hourly snapshots of a surface ship's public tracker positions (vessel key `ARMADA 86 05` in the feed). Each snapshot refreshes the track and repeats the same frozen comparisons. Codex's plan, in full:

> Hold 1326 comparisons fixed at 04:30 UTC Dec 14. Test handling caps at nineteen consecutive times. No deployment inference. Test sustained transit separately.  Prior issue at 03:30. Permit and report a last-coordinate correction at most 2 km on the same timestamp only. Preserve both archives. Reject any earlier edit to the first five fields, any new timestamp change or larger correction. Recompare all 1,326 minima against prior archive whenever a revision occurs. Regression includes edits to past and most recent records. 

The plan says no deployment inference is made. This snapshot is bookkeeping about where the ship has been. It is not evidence about any search coverage.

**Inputs.**
- `fixes.npz`: the ship's half-hourly track (`times` in Unix seconds, `xy` as lon/lat), built from the tracker feed. Its hash is in `SHA256SUMS`. The raw feed snapshots are not included.
- `sites.csv`, `samples.csv`, `centres.csv`, `edges.csv`, `contacts.csv`: reference points. `proximity.py` (`coords()`) uses 5 named sites (A, B, C, FE0194, FE0196) and the samples with `old_keep=1` (22 points), plus core arc centres, gap edges and contacts, for 53 points in all. Not every row of `sites.csv` is in that set.
- `positions.csv`: further reference positions used by `trend.py`.

**What the scripts output.** `replay.sh` runs them in order and checks the hashes.
- `proximity.py`: synthetic checks, then `bounds.csv`. For each of the 53 points, it gives the minimum distance before this update (`previous_min_km`, called `until2330_km` in the earliest snapshots), the nearest distance, a lower bound (`floor_km`) for the last half-hour segment, a spherical cross-check, the latest distance and the time of the nearest approach. `fetch.log` prints `improved N`, the number of comparisons where the new segment could beat the earlier minimum.
- `trend.py`: speed and heading of the last two segments under three distance models, a sustained-eastward-transit count with permutation controls, and `southern.csv` (prior minimum, current and floor distances to each row of `positions.csv`).
- `timing.py`: `timing.csv`, a feasibility check of launch/pickup timing between site A and sample 12062 under fixed lifetime and speed assumptions.
- `sensitivity.py`: `sensitivity.txt`, the same timing check for the last 19 pickup times under several speed caps.
- `disk.py`: a printed launch-radius check for A and 12062.
- `checks.py`: shared helpers and synthetic tests.

`fetch.log` is Codex's run log for this snapshot. It holds the printed outputs above, including fix count, latest speeds and `improved`.

