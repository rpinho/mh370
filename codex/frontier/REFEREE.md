# Referee record: frontier

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can an early impact reach any mapped opening?
* Headline: Depends on the approach; centred timing at 10 km falls short at 500 kt; −1σ passes the straight test but fails the turn test at 3°/s
* Numbers rerun: None runnable (needs ../joint and shapely); all tables recomputed from straight.csv, turn.csv, paths.csv, robustness.csv: match
* Referee notes: 2-D only; the 10 km counterexamples conflict with fastcheck's energy bound (REPORT says aerodynamics unchecked)

## Referee detail

- **Nothing runnable:** earliest.py imports `../joint` (masks, gaps, timing) and shapely.
- **Recomputed from CSVs:**
  - Straight table: 520 / 512 kt at 0 km²; −1σ 370 / 362 kt, 14.03 km²; +1σ 670 / 662 kt; 5 km 431 / 424 kt, 12.53 km².
  - 3.48 s slack; nominal = strict; projection error ≤1.52 m.
  - Turn test: 16.81 km needed, 15.32 km available → 1.49 / 1.14 km shortfalls, or 0.87 / 0.52 km with zero minimum speed. At 4°/s with a 200 kt floor the shortfall is −0.37 km (passes); with a 473 kt floor it is still +0.27 km.
  - Refinement shifts ≤5.2 m.
  - Counterexamples: 28.91 / 22.57 s turns, 43.6 / 39.0 m ellipsoid miss, 21,056 ft/min.
- **Caveats:**
  - Mask labels ("reference" = strict, "without rectangle" = edge) are defined in absent code.
  - The 225° counterexamples are 2-D only. fastcheck's energy bound says a 10 km second-burst height needs ≥184 s, so they are not flyable under that model. The REPORT does say aerodynamics are unchecked.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):



Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
