# Referee record: arcshape

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can the fixed earlier state reach SE at 501 s with flexible glides?
* Headline: Closest of 9 glides ends 448 m short; ≈0.91 m/s mean wind would cover it
* Numbers rerun: Full replay (controls, gates, search, C++ build, multi, refine, corrections, independent, comparison): all outputs byte-identical
* Referee notes: 448 m is the 10 s "stress" recovery (451 m at 12 s); optimum sits on bounds, so not a minimum (README says so)

## Referee detail

- **Full replay.sh sequence rerun** in the copy, each step under 10 s: controls.json, tests.csv, opt.json, fine.json and replay.csv all byte-identical. comparison.py passes 9 + 8 rows; corrections.py prints −1.2594 / 0.0231.
- **Checked:**
  - 3×3 table against reference.csv.
  - 5.68 s late / 505 m (tests.csv row 12 s, 70–170: 506.675 s, 504.9 m).
  - 1.995 g / 329 KCAS, with interpolated exceedances of 1.5e-5 g and 8e-5 kt.
  - 0.91 m/s = 448 m / 492.97 s.
  - All crossings within 0.0019 s of 501 s.
  - Controls: 3,072/3,072 injected, 0 random, 2 shuffled. Ramp: 4,096 checks, 1.47e-11, 3 shuffled matches.
- **Caveats:**
  - The 448 m minimum is the 10 s recovery, which PLAN.md labels a stress test; at the planned 12 s recovery the best is 451 m.
  - The terminal angle sits on its 0.05° bound. In the 12-knot fits the last two knots both do, and the bank hold is at 0 s for 10 and 12 s recovery. The optimiser is therefore bound-limited, and a larger control family does better (README cites 241 m in `../arc_referee`, absent).
  - 524.331 s appears here only as a test_flight.py constant.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
