# Referee report: driftwide

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** After widening the NOAA query, how many historical buoys visited all three alternative water contacts within 10/25/50 km?

**Headline:** No buoy within 10 km of all three for any of 102 starting states. At 25 km 87 of 102 share a buoy, at 50 km all 102. The nearest actual 8 Mar 2014 drifter is 629–811 km away.

**Numbers rerun or recomputed:** Not rerun: `audit.py` needs `wide.csv.xz` (unstaged) and the sibling `drift`, `terminalfootprint` and `southerndrift` folders. Recomputed from `triples.csv` and `support.csv`: 10 km 0/102. 25 km 87/102 (all-3 range 0–2). 50 km 102/102 (all-3 range 5–12; off-drogue 4–9 and all ≥4). 349 support rows (313+36) with 1,047 circles all populated. Nearest actual drifter: 628.66–810.86 km.

**Referee notes:** The 54,206-fix/17,073-overlap match and the 1,000/1,047 spherical-vs-ellipsoid agreement are asserted in the README but cannot be re-verified here. Only `pairs.csv`, `support.csv` and `triples.csv` match their SHA-256 entries. "Shared buoy" pools 35 years of fixes, so it counts neighbourhood visits, not coincident trajectories. The README says so.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

Plan frozen first. Pooling 35 years of fixes is a weak test, and the README says so.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `wide.csv.xz` (250608 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
