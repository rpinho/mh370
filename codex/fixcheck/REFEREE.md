# Referee report: fixcheck

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Does the ship tracker's displayed speed and bearing come from the previous half-hour displacement, and so tell us nothing independent about a possible detour?

**Headline:** Almost every published speed can be reconstructed from the previous and current positions. The displayed values give no independent reason to prefer a straight path or an excursion.

**Numbers rerun or recomputed:** Not rerun: `checks.py` and `audit.py` need `motions.npz` and the two `tracking.js` snapshots (unstaged). Recomputed from `errors.csv`, `endpoints.csv` and `detours.csv`: `nm_ending` matches 865 of 867 early speeds (0.99769), peak error 0.0503998 kt, 706 of 706 bearings. 174 of 174 speeds and 40 of 40 bearings for 10–13 Dec. WGS84 ending-time matches 33 of 40 pairs (0.825). Detour averages 10.799 and 17.003 kt vs 0.4 and 3.2 kt displayed. The endpoint check gives 1.865 vs 1.9 kt.

**Referee notes:** (1) "Starting and centered windows each match zero of the 40 pairs" is true for the 60 NM/degree and sphere models but not for ellipsoid-centered (1 of 40, `both`=0.025). (2) The "largest difference 0.050400 kt" slightly exceeds the stated 0.05 tolerance, which the README discloses. (3) The permutation and shift counts (25, 4, 38, 0) and the 4,096 controls cannot be re-run without `motions.npz`. (4) The "no independent evidence" conclusion is an inference about the display, not the ship, as worded. The detour paths come from `../mission_reality` (absent).

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NONE.

Comparison locked before the result. The ledger also confirms the 33/40 ellipsoid figure.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `motions.npz` (146747 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
