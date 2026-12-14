# weightref: referee record

## Blind referee verdict: PASS-WITH-NOTES

- **Question:** Can the ACARS gross-weight and fuel fall over the last five minutes decide the route?
- **Headline:** Simple rounding of the gross weights cannot rescue a route, but also cannot reconcile them with the fuel readings.
- **Numbers rerun / recomputed:** **`check.py` rerun (Python 3.15) and diffed: output identical to `results.txt`.** Lattices 40 lb gross, 100 kg fuel. Table: 580.598 / 700 / −119.402; 1,469.639 / 1,600 / −130.361; 2,558.261 / 2,700 / −141.739; 3,900.894 / 4,000 / −99.106; 5,406.821 / 5,400 / +6.821; first 5 min +105.927. 40 lb × 0.45359237 + 100 = 118.14 kg; excess 1.26 (last pair) and 30.42 (148.56 span). Z 174,054.8–174,203.3 vs load sheet 174,369 → 166–314 kg lower. EHM 193.06 / 331.12 vs 200 / 360 lb. Thresholds 59.41 and 95.95 lb. Offset case 75.3 / 82.1 / 91.2 kg; 0 / 4 / 8 and 0 / 0 / 4 passes. 4,096 controls pass.
- **Notes:** (1) Tables were **hand-transcribed** from web renderings of the Malaysian reports (the PDFs are not shipped), so transcription cannot be checked here. (2) The 118.14 kg bound assumes nearest-grid rounding as the only error, simultaneous readings and constant zero-fuel mass. Update lag, bias and non-simultaneity are explicitly not modeled. The README says "neither supplies a validated error bound". (3) The rescue counterexample (±76 / ±92 kg and ±50 lb allowances) is illustrative and unweighted. (4) Needs Python ≥3.10 (`zip(strict=True)`). The README says 3.11. The system Python 3.9 fails.

Batch-wide referee limits: the clean-room referee had no NumPy, SciPy or pyproj, so only `sumatra/check.py` and `weightref/check.py` were actually rerun. For the other studies the referee recomputed the README numbers from the shipped result files (a consistency check, not a replay). Several studies also depend on sibling Codex studies not staged in this batch. No study received a bare PASS for that reason.

## Independent re-review ledger notes

- Ledger verdict: **HOLDS**
- Ledger check: Recomputed: 1,280 lb = 580.60 kg vs a 700 kg fuel drop, i.e. −119.40 kg. The rounding bound is 40 lb × 0.45359 + 100 = 118.14 kg, exceeded by 1.26 ✓. Inferred zero-fuel span 148.56 kg ✓. Passes are 0 at 0 lb extra error and 8 cubic / 4 smooth at 50 lb ✓.
- Rigor notes: Plan e8d63c2 came first. Lattice inference is presented as precision, not accuracy. The counterexample errors are labelled illustrative. Inputs were transcribed by hand from PDF renderings (stated).
- Location relevance (ledger): NONE directly. The fuel-anchor route count depends on about 30–50 lb of gross-weight error per endpoint.
- Dropped threads: The ACARS gross-weight and fuel encoding (precision, update lag) was never found. No later study found it.
- **Added from the ledger (referee did not raise this):** The ACARS gross-weight and fuel encoding (precision, update lag) was never found; about 30-50 lb of gross-weight error per endpoint flips the fuel-anchored route count.

## What was excluded from this staged copy, and why

Staged from Codex's `src/` folder: 9 files, 12,531 bytes. Raw/cached inputs, binary arrays, logs, version-control data and files over 500 KB were left out under the release rules; their SHA256 is recorded where available. `SHA256SUMS` in this folder still lists some of these files, so `shasum -c` reports them as missing; every file that is present matches.

- `dir:./.git`: vcs/env/cache/scratch duplicate dir

Dropped for the 10 MB cap:
- none (study under the 10 MB cap)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
