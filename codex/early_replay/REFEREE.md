# Referee record: early_replay

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Can the 18:22–18:28 timings reach the CAPTION 18:28 point?
* Headline: Yes with a course change: 7 timings within 1.01 widths
* Numbers rerun: geometry, early, straight, external, verify and optional fit.py rerun: all 12 CSVs byte-identical; verify PASS
* Referee notes: Endpoint imposed; 1.01 is just over the 1-width screen; 18:27 frequencies missed by 15–19 Hz

## Referee detail

- Self-contained. SHA OK. Reran geometry, early, straight, external, verify and the optional fit.py (all under 3 s): 12 CSVs byte-identical; verify prints PASS. extract_log.py (needs ../log.pdf and PyMuPDF) was not run.
- **Checked:**
  - 49.09 NM in 354 s gives 499.25 kt.
  - Two-turn path: 63.37 s turns, 319.96° middle course, 0.83°/s.
  - Height table: 25.64 NM; 4.78 / 4.96 / 5.23 widths; 1.01 / 1.19 / 1.47 widths.
  - Climb: 7.2 m, 1.18 widths.
  - Residual column t0–t7 exact.
  - Grid: 281 × 56 = 15,736; 3,610 within 2 widths; 299 within 2 NM (312.5–317.0°, 480–520 kt); no case meets distance and 1 width at any height.
  - Shifts 10.89 / 20.20 / 25.67 / 15.97 NM; 6-knot fits 0.76 / 0.74.
  - Frequency residuals −19 / −18 / −15 Hz; CAPTION vector −9 / −8 / −5 Hz, 7.91 NM, 1.63°/s, 1.95 widths.
  - Stress: 1.39, 1.29 and 1.70 widths.
  - T offsets: median 5,000 μs, range 4,931–5,031, 18:28 value 4,950.
- **Caveats:**
  - The CAPTION endpoint and velocity are imposed, so arrival is by construction.
  - 1.01 widths is just over the planned 1-width screen; the text correctly says "within 1.01".
  - The two-turn path misses the 18:27 frequencies by 15–19 Hz. Attributing that to a log-on transient is untested.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):



Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
