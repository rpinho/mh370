# Referee record: mh370_coverage_audit

**Referee verdict (blind): PASS-WITH-NOTES**

Staged from the `mh370` folder on coordinator instruction. That folder holds a copy of another author's repository (arniXIII/mh370 v1.2) and is HELD. Only Codex's own files are here: `boundary.py`, `checks.txt`, `audit.csv`, plus `README_STAGED.md`, written by the staging agent.

## Referee notes
- Question: how much of the area that most of the 16 arniXIII v1.2 posterior runs agree on lies outside the reconstructed seabed coverage (ATSB, OI 2018, OI 2025), and how does that change as the coverage edge is buffered by 0 to 10 km?
- Headline: of 5,237 km² in ≥12/16 runs, about 1,045 km² is outside coverage at 0 km. That falls to 599/312/131 km² at 1/2/3 km, 0.75 km² at 5 km and 0 at 10 km. The residue is edge fragments near 35.68°S 91.25°E.
- Checked from `audit.csv` against `checks.txt`, all matching: vote-threshold areas 9,058/5,237/1,538/358 km²; whole-cell-clear areas [595,0,0,0], [96,0,0,0], [80,0,0,0], [0,0,0,0]; top-4 clearance cells (max 1.80 km). `boundary.py` was not rerun because it fetches its inputs from the network.
- Caveats: the "outside" areas, buffer sweep and fragment geometry depend on coverage polygons that are not shipped and are unverified offline. Coverage is a reconstruction, not actual survey tracks: the full OI 2018 envelope counts as searched, with "allow inferred gaps" (1,086 km² at 0 km) the only check on that. The 16 runs share assumptions, so votes are not independent. The buffer sweep uses coverage clipped to the core envelope plus 15 km. The 0.04° grid is coarse compared with the buffers tested. At 16/16 agreement, 245 of 358 km² lies outside at 0 km. The result says the unsearched remainder is a thin edge sliver; it does not say the high-probability area was searched.
- FATAL: none.

## Ledger notes (independent re-review, read after the verdict)
- Ledger verdict on the Codex coverage audit: HOLDS. audit.csv vote areas and whole-cell counts match checks.txt.
- Location relevance: POINTS-TO edge slivers only. The largest leftovers are near 35.68°S 91.25°E and 35.94°S 92.34°E, all gone at a 5 km margin, so they depend on survey-edge accuracy.
- Dropped thread: the 35.68°S 91.25°E edge fragment was possibly never checked against native sonar edges.

## What was excluded and why
From the source folder: the third-party README, the GeoJSON outputs (`posterior_runs`, `atsb_coverage`, `oi_coverage`, `oi2018_gaps`), API and page listings (`tree`, `res`, `services`, `ga`, a 403 page) are another author's work and are not republished. `boundary.py` fetches the GeoJSON from the pinned commit 56af9a4. The generated `coverage.html` was not staged because HTML is not in the include list.

---
Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
