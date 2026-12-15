# Referee record: windclock

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does a wind-corrected clock make the early cases consistent with both checks?
* Headline: None of 16 cases passes both checks; early cases 4.0–9.6 s early; matches 71→109 with 0 overlap
* Numbers rerun: `preflight.py` + `verify.py` regenerate `gates.txt`/`shift.csv` byte-identical (with an import-only `gsw` stub, never called); `summary.csv` recomputed from `combined.csv`; SHA OK
* Referee notes: `combine.py`/`clock.py` need `gsw` and were not rerun; `weather.csv` is frozen from unstaged `arc_weather`; "exceeds 2 g" is marginal (2.024–2.030 g)

## Referee detail

#### Question
If the frozen weather-replay flight endpoints (arc_weather) are used instead of the still-air SE endpoint, what is the predicted acoustic arrival at H01W relative to the selected 00:49:58 event, and do any weather cases pass both flight continuity and load checks?

#### Headline
README.md:3: "None of the sixteen weather cases passes both the flight continuity and load checks." The four early-onset cases pass radio timing/frequency screens but exceed 2 g and predict arrival 4.0–9.6 s early; recomputing at the actual endpoints turns 71 two-second matches into 109, none overlapping, all with a ~24 m/s discontinuity.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- `shasum -a 256 -c SHA256SUMS` in copy: all 20 entries OK.
- venv312 lacks `gsw` (required by clock.py, imported transitively by preflight/combine/verify). No network, so not installable. I used a stub `gsw` module (groupE/stubs/gsw.py, raises on any use) only to satisfy the import; preflight.py and verify.py never call gsw.
- `PYTHONPATH=../../stubs runlocked.py ... python -B preflight.py > gates_rerun.txt` -> byte-identical to gates.txt (recovered 4096, max errors 1.19e-8 s / 1.57e-10 deg; permuted 20 2; far 0 0; close 4096 4096; controls table seeds 172/4321/2026 identical).
- `... python -B verify.py` -> all asserts pass; shift.csv byte-identical; printed: integrator disagreement 0.000282 s, gaps 49.05–61.61 km, matches 71 -> 109, changed 180/320, shift range −6.331 to −0.862 s.
- NOT rerun: combine.py (computes combined.csv/summary.csv/agreement.csv via gsw sound speed) and clock.py (timing.csv) — gsw unavailable. Instead I recomputed summary.csv from combined.csv: primary/min/max/matches agree for all 18 scenario rows (0 mismatches).

#### Checks done
- 16 non-calm scenarios (summary.csv): advection/wind/air have jump=1 (speedjump 24.16/24.11 m/s, weather.csv) and screening_load=1; ground/early have jump=0 and screening_load=0. None has jump=0 & load=1. Headline holds.
- Early cases: burst=pass for all 4; maxload 2.024–2.030 g (> 2.0 cut; only maxload fails—cas, mach, cl, minload pass); arrival errors over 20 ocean variants −4.00 to −9.58 s -> "4.0–9.6 s early" OK.
- Table rows (README:9-16) all match summary.csv to 0.01 s (e.g. calm +4.04; advection +0.14/+0.17; wind +3.10/+2.12; air +2.61/+1.62; ground −2.07/−2.39; early −4.02/−4.41; hits 504.37, 509.54/508.76, 509.05/508.25, 499.12/498.83, 497.79/497.54). 501 s schedule: calm +0.61, early −7.44/−7.83 OK.
- agreement.csv: 12 pairs, max 0.000282 s OK.
- shift.csv: 320 rows, 71 SE-path matches, 109 endpoint matches, overlap 0 ("None of the 71 survives" OK); all 109 in jump=1 scenarios with speedjump 24.11–24.16 m/s OK.
- Missing-profile fill 49.05–61.61 km ("49–62 km") OK; bearing offsets of non-calm cases 0.276–0.379° ("0.28–0.38°") OK.
- Gates: "Twenty shuffled pairs matched the clock and two also met 0.25°" = permuted 20 2; "None of the 20-second impostors" = far 0; "Every one-second impostor passed" = close 4096 4096. OK.

#### Notes/caveats
- The core acoustic computation (combine.py, clock.py; WOA-derived sound speed via gsw) was not rerun here due to the missing gsw dependency; numbers are verified as internally consistent (summary vs combined, verify.py asserts tying combined.csv to timing.csv prior SE times and hit/range/required identities) and hash-matched, not regenerated. "A fresh local clone reproduced all tables" (README:31) could not be independently confirmed.
- weather.csv is a frozen input from unstaged ../arc_weather; load/jump/burst flags are taken as given.
- The 2 g failure of the ground/early cases is marginal (2.024–2.030 vs 2.0; calm runs at 1.990), so "Peak exceeds 2 g" is literally true but by ~1–1.5%.
- "Every one-second impostor passed" refers to preflight's geodetic control (4096/4096); the separate controls.py channel test shows 1002–1009/1024 one-second impostors — wording applies only to the former.
- 2 s window and offsets are uncalibrated (disclosed).

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
