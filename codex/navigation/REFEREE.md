# Referee record: navigation

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: From BTO/BFO geometry, which side of the 7th arc is the better sonar-audit target?
* Headline: Audit east, near 35.65–36.05°S 92.2–92.8°E (~21–23° of turn vs ~112–115° for the west under a 25 NM cap), with a western counter-test.
* Numbers rerun: `navigation.py`, `doppler.py`, `descent.py`, `displacement.py` rerun: stdout and CSVs identical (CSVs differ only in CRLF). `gaps.py` and `robustness.py` blocked (`../mh370` absent; shapely)
* Referee notes: The preference depends entirely on the 25 NM cap (nothing is feasible at 15 NM), and the area advantage flips at about −20 μs. `AUDIT.md` belongs to another study (seabed)

## Referee detail

- **Reruns:** `navigation.py`, `doppler.py`, `descent.py` and `displacement.py` reproduce stdout and CSVs identically (the CSVs differ only in CRLF).
- **Consistency:**
  - Probe distances and direction changes match `points.csv` and `displacement.csv`.
  - Descent reach 19.84 NM.
  - Fit RMS 6.99 vs 7.16 km.
  - Doppler: Table 9 reproduced within 0.74 Hz.
  - Area table, `gaps.csv` and the −22/−20 μs crossover match the stored logs.
- **Caveats:**
  - `AUDIT.md` belongs to another study (Deep Tow tiles, `globalcheck.py`, `work/seabed`). It is unreferenced and should be removed or labelled.
  - The eastern preference depends entirely on the 25 NM cap: all probes sit at 22.8–23.4 NM, and none is feasible at 15 NM.
  - The coverage-area preference flips at about −20 μs.
  - The best-fit latitude sits at the 27°S grid edge. This is consistent with "cannot pick an endpoint".
  - `gaps.py` and `robustness.py` inputs (`../mh370/*.geojson`) are absent, so the area figures come from logs only.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
