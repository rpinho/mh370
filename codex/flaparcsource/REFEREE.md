# Referee report: flaparcsource

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** What are the 31 nominal seventh-arc longitudes (25–40°S, 0.5° steps) from the Geoscience Australia map line, and how do they differ from a physical timing reconstruction?

**Headline:** A literal-line `grid.csv` at 40,000 ft with 356 m interpolator spread. The Ashton-based reconstruction (12,192 m) lies 4.43–7.96 km west of it. A 20.09–20.16 µs timing gap is about one 20 µs GES increment, and rounding cannot explain it.

**Numbers rerun or recomputed:** Not rerun: `meta.py`, `arc.py` and `geometry.py` need the unstaged PDFs and `requests`/`pymupdf`, and the `RAW.SHA` PDFs are missing. Recomputed: `grid.csv` equals linear interpolation of `vertices.csv` to 1.2×10⁻⁹°. The max `spread_m` is 355.7 m (at 40°S). 29 of 31 rows are inside the described 20–39°S band. Published vs spline offsets of 86/186/179/355 m match. `diagnostic.csv`: same-latitude offset −4.43 to −7.96 km, satellite-bearing offset 3.861–3.872 km, 0 m height a further −11.3 to −20.3 km, interpolation shift ≤22.2 m. `rounding.csv`: raw range gap 3.0116–3.0220 km, worst-case rounding 0.6263 km, 0 of 5,000 zero crossings. `source_residuals.csv` gives 20.09–20.16 µs (33 target-band rows). Withheld-vertex errors 1,493/249/5.7/794 m (linear/PCHIP/cubic/geodesic) and the synthetic 22% within 1 km under a 0.03° ripple match.

**Referee notes:** (1) The README quotes a worst-case rounding bound of 0.627 km, but `rounding.csv` has 0.6263 km (trivial). (2) The satellite position uses 00:19:29 exactly (t=569/600), not 00:19:29.416, which explains the 393.078 vs 393.044 km z-coordinate difference from `flaparcref`. The effect on longitude is small (about tens of metres) but is a consistency gap between sibling studies. (3) The 20 µs "coincidence" is explicitly not causal. (4) The 39.5°S and 40°S rows are flagged as outside the metadata band. (5) Altitude, 40,000 ft on the GA line and 12,192 m in the reconstruction, is an assumption, as the README says.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

Caution for readers: "distance from the arc" numbers elsewhere depend on which arc is used, since the GA line and the Ashton reconstruction differ by 4–8 km (about 20 µs). Dropped threads: two ATSB PDFs timed out (used as context only, disclosed) and the ~20 µs GA-versus-Ashton offset is unexplained.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `raw/inmarsat.pdf` (1348124 bytes): type not published (data/binary/other)
- `raw/operational.pdf` (41685870 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
