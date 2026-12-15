# Referee record: powerwater

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Where do the surviving powered routes reach water, and is it inside mapped coverage?
* Headline: 35/39 starts pass; 105 water contacts at 477–576 s; all inside coverage
* Numbers rerun: All counts recomputed; SHA OK; `verified.csv` identical to `poweredjoin`'s copy; coverage flags all 1
* Referee notes: `ocean.py`/`verify.py` import unstaged `terminalfootprint`; the simulation, coverage masks, 4,096-case tests, 0.022 m check and "117–184 km" are uncheckable (staged pairs span 137.99–167.93 km)

## Referee detail

#### Question
Take the 39 "primary tight" states from poweredjoin (one minute on one engine, then two minutes unpowered, R1 weather) at the second final burst. Continue each with five prescribed post-burst control modes. Where do the trajectories reach the water? Do they pass the flight limits and stay airborne past the missed 00:21:06 call? How far apart are the left and right turn variants? Do the water contacts, and the area within 1 km of each, lie on visible Deep Tow / survey display coverage?

#### Headline
README.md:3: "The same last aircraft state allowed modeled water contacts 138–168 km apart, depending on the direction of a later turn. All 105 contacts passing the flight limits fall on visible Deep Tow imagery. All 136 comparison points within or at 1 km of each also have visible imagery." The README also says a visible pixel does not certify inspection.

#### Verdict
PASS-WITH-NOTES. All headline and body counts and ranges recompute exactly from flight.csv, mapped.csv, starts.csv and verified.csv, and SHA256SUMS verifies. The simulation itself, the synthetic-join tests, the coverage masks and the tighter-integrator check cannot be rerun: ocean.py imports `spatial` and `overlay` from ../terminalfootprint, which was not staged. The comparison with terminalfootprint ("117–184 km") is uncheckable.

#### Numbers rerun
- `verify.py` (`runlocked.py <copy>/powerwater 120 -- env MH_ROOT=<copy root> .../venv312/bin/python -B verify.py`): rc=1, ModuleNotFoundError 'spatial' (from terminalfootprint, not staged). ocean.py has the same dependency, so not rerun.
- `shasum -a 256 -c SHA256SUMS` in the copy: all 7 files OK (ocean.py, verify.py, flight.csv, mapped.csv, starts.csv, verified.csv, replay.sh).
- replay.sh step `cmp verified.csv ../poweredjoin/verified.csv`: identical. poweredjoin's own SHA256SUMS also verifies.
- No files changed in the copy (`diff -rq` was empty).

#### Checks done (recomputed with venv312 + pyproj)
- Starts: the verified.csv filter (tau=12, tight=1, passed=1) gives 39 rows (21 tas, 18 mach). starts.csv has 39 rows, and source ids and h1 match row for row.
- flight.csv: 195 rows = 39 × 5 modes. recover, left and right each passed 35 times; steep and shallow passed 0. The pass set is the same 35 states for all three modes. The 4 failing states are i = 18, 19, 20 and 38. This matches README:9.
- Max energy err = 0.01552 m, which matches "0.016 m" (README:15).
- mapped.csv: 105 rows, all passed=1. Time is 477.34–576.47 s, matching "477–576 s". All |height| < 1e-12, i.e. at sea level.
- Left/right pair distances (WGS84 geodesic): 35 pairs, 137.99–167.93 km, matching "138–168 km".
- Coverage flags: display, dt and dt_vector are 1 for all 105 rows, as is atsb. display_1km, dt_vector_1km and atsb_1km are all 136 (= 72 circle + 64 interior), matching "all 136". oi18, oi25, auv, ph and dhj are 0 for all rows.
- Airborne at 00:21:06: the minimum time is 477 s, against the 89 s threshold asserted in verify.py (00:21:06 minus the second burst). The claim holds with a wide margin.
- Tighter integrator: a[::11] over 195 rows gives 18 cases, which matches "18 checked". The 0.022 m figure cannot be recomputed.

#### Notes/caveats
1. The generating simulation (terminalfootprint/spatial.py), the coverage overlay (terminalfootprint/overlay.py and its mask rasters), the 4,096 synthetic-join tests and the tighter-integrator 0.022 m check all depend on an unstaged sibling. The result files are internally consistent, but the physics and mask lookups are unverified here.
2. "The same last aircraft state allowed … 138–168 km apart": this is a per-state left/right separation, and the 138–168 km range spans 35 different states. No single state spans that range. The wording is slightly compressed but not wrong.
3. The "117–184 km" figure for the earlier experiment (README:11) is uncheckable because terminalfootprint/mapped.csv is absent.
4. The "Deep Tow imagery" coverage claim rests on display/dt flags computed by unstaged code. The README itself states that coverage does not equal inspection.
5. The wording is otherwise well hedged ("conditional examples, not a probability map", no claim about control or survey effort).

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
