# mh370_coverage_audit

**Written by the staging agent, not by Codex.** This note only describes the files. The analysis, code and outputs are Codex's.

## What this is

An exploratory audit (dated 2026-12-12) of a third-party MH370 reconstruction: arniXIII/mh370 v1.2, pinned at commit `56af9a46c34eb6349385c6e5fbec6ea43a856124`. That repository's files are not included here.

Question: the reconstruction publishes 16 posterior runs. How much of the area that most runs agree on lies outside the reconstructed seabed search coverage (ATSB, Ocean Infinity 2018, Ocean Infinity 2025), and how does that change as the coverage edge is buffered by 0 to 10 km?

## Files

- `boundary.py`: Codex's script. It downloads four GeoJSON layers from the pinned commit (`posterior_runs`, `atsb_coverage`, `oi_coverage`, `oi2018_gaps`), counts how many of the 16 runs contain each 0.04° grid cell, and measures each cell's distance to the union of the coverage layers. It writes `audit.csv` and prints the numbers saved in `checks.txt`. It also writes an HTML page, which is not included here.
- `audit.csv`: per-cell output: lon, lat, runs_of_16, cell_km2, min_clearance_km.
- `checks.txt`: the script's printed output.

## Reproducing

It needs Python with numpy, shapely ≥ 2.1 and pyproj, plus network access to raw.githubusercontent.com. The inputs are fetched from the pinned commit rather than shipped, because they are another author's outputs. Without the inputs you can only check the vote-threshold totals and per-cell counts in `checks.txt` against `audit.csv`.

## Not included

The parent folder also held the third-party repository's README, its GeoJSON outputs and API listings, a fetched results page, an error page and Codex's generated `coverage.html`. Those files are held back from publication because they are another author's work.
