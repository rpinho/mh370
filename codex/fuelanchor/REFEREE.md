# Referee record: fuelanchor

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Does the fuel calibration choice flip the verdict?
* Headline: All 8 routes pass with the Boeing calibration, none with gross weight
* Numbers rerun: `controls()` rerun; all README numbers recomputed from roots.csv and anchors.csv: match
* Referee notes: Cubic passes by as little as 18 kg; anchor_ref shows Boeing 8/8 → 0/8 when the above-table legs are capped

## Referee detail

- calibrate.py imports `../flowcurve/compare.py`, which needs `../pressurefuel` (absent). `controls()` rerun: passes. SHA OK.
- **Recomputed from roots.csv and anchors.csv:**
  - Linked roots 0.9445–0.9577 (cubic) and 0.9565–0.9686 (smooth); Boeing multipliers 0.9442 / 0.9531; gross-weight multipliers 1.0082 / 1.0520.
  - Boeing margins 18–656 / 163–733 kg; 70 kg leaves 4 cubic passes; 150 kg keeps 8 smooth passes.
  - Linked gross-weight deficits 2,467–3,156 / 3,959–4,589 kg; fuel-field calibration passes 0.
- **Caveats:**
  - Cubic "all eight" margins go down to 18 kg.
  - anchor_ref, fully rerun here, shows the Boeing-calibrated 8/8 becomes 0/8 when the 502 / 510 kt legs are held at the 500 kt edge. That should sit next to the headline.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
