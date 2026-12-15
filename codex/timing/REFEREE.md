# Referee record: timing

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: How much do timing probes shrink the feasible area?
* Headline: Area 260/69 → 93/90 km²; turn ≥106°
* Numbers rerun: `timing.py` + `envelope.py` regenerate cases/probes/motion/envelope CSVs and log byte-identical; `run.txt` matches except area lines
* Referee notes: The headline areas come from `overlay.py` (needs unstaged `../navigation` + shapely), so they match the stored `overlay.csv`/log only; "at least 106°" rounds up 105.86°

## Referee detail

#### Question
How does adding the 00:19:37 R1200 burst (with the N×7,820 μs anomaly correction) to the 00:19:29 R600 burst shift the final timing arc and the signed distances of three candidate probe sites, and how does that change the inward/outward unsurveyed area within 15/25 NM strips; can the sites be reached under descent/turn bounds?

#### Headline
REPORT.md:3: "The second signal removes most of the apparent advantage of the southeastern strip in one reconstruction" — at 25 NM / 2 km margin, outward 260 vs inward 69 km² (R600 alone) becomes 93 outward / 90 inward with both signals. Also (REPORT.md:5): the northern site is closest to the arc (−13.16 NM) but needs a large heading change.

#### Verdict
PASS-WITH-NOTES

#### Numbers rerun
- No SHA256SUMS in this study.
- `runlocked.py ... python -B timing.py` (1.1 s): cases.csv, probes.csv, motion.csv byte-identical; stdout identical to run.txt except the 12 "area" lines, which are only produced when ../navigation/sweep.csv exists (unstaged), so area.csv was not regenerated (stored copy left untouched).
- `runlocked.py ... python -B envelope.py` (4.2 s): stdout identical to envelope.log; envelope.csv byte-identical.
- `overlay.py` NOT rerun: imports `gaps` (footprints, arc line) from unstaged ../navigation; also requires shapely (absent from venv312). overlay.csv/overlay.log judged as stored.

#### Checks done
- Probe table (REPORT.md:11-16) = probes.csv/run.txt: West −22.97 / −20.90 / −24.59..−17.21 / −21.70; SE +23.22 / +25.29 / +21.60..+28.98 / +24.50; North −15.21 / −13.16 / −16.85..−9.47 / −13.93; North2 −14.52 / −12.47 / −16.16..−8.78 / −13.24. All match.
- σ thresholds: SE to 25 NM 0.08σ; North to 15 NM +0.50σ; West to 15 NM −1.60σ. Match.
- Adjustment table (REPORT.md:42-50) = cases.csv: −19.74/35.52, −19.54/35.33, −18.07/25.41, −24.34/42.08, −14.47/44.55, +0.73/35.52, −12.99/35.52. Match. Δ +8.94 μs, z −0.38; motion grid −22.60 to −14.06; reversed −9.59; whole-second effect 0.02 μs (simple8 −19.722). Match.
- Reach: 126.9 s, 17.63 NM, 11,860/10,510/18,470 ft/min (11,859/10,506/18,468), 5 km case all < 14,600 (6,180/4,523/10,263). Match. Direction change 106°/78° (105.86/78.48).
- Envelope: north shortfall 7.36 / 1.84 / −0.00 at 1/2/3°/s; 2°/s failure removed by 225° (−1.52), 11.5 km (−0.31), −1σ (−1.85). Match.
- Overlay (overlay.csv, 25 NM/2 km): first 68.65 in / 260.18 out; pair 89.51 / 92.66; −1σ 96.35/0; +1σ 46.54/260.18; 1 km 252.14/180.92; 3 km 40.89/19.89; 15 NM/2 km pair 0/0. All text values match overlay.csv and overlay.log. area.csv (separate interpolation from navigation/sweep.csv) gives 68.67/260.34 and 89.33/93.89, consistent.
- Gate-check arithmetic (−504,245; 6,336 vs 14,920, off 8,584; direct 14,902, off 18) consistent with asserts in timing.py main().

#### Notes/caveats
- The headline area numbers (260/69 -> 93/90) come from overlay.py, which depends on unstaged ../navigation (footprint coverage polygons, nominal arc) and shapely; they could not be regenerated here. They are verified only as matching the stored overlay.csv/overlay.log and the independent-but-also-unstaged-input approximation in area.csv. Everything else (probe distances, adjustments, reach and envelope) reproduces byte-for-byte.
- "at least 106°" rounds up a minimum of 105.86°.
- Result CSVs/run.txt (19:35) postdate REPORT.md (18:44) and timing.py (18:41); the rerun shows they are consistent with the current code.
- Distances/areas are conditional on a single assumed reference trajectory (due south, 473 kt, 14,400 ft/min) and DST noise scales; the report states this and the ±1σ ranges are not full uncertainty.
- "Whole seconds change the fitted adjustment by about 0.02 μs" refers to the simple8 sensitivity (start 0, dt 8 s). OK.

#### FATAL items
none

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
