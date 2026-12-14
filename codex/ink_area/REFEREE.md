# Referee record: ink_area

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** FAIL
- **Question:** Does the public 40 m AUV overview hide survey coverage (Fugro Equator/Supporter/Harmony), i.e. can a blank overview show an area was unsearched?
- **Headline:** Fugro contact FE0194 lies 7.91 km from the nearest visible pixel; A, B, C, 12062 are 6.02/4.89/10.88/5.06 km from the nearest positive cell yet inside the Figure 65 Equator region; ink area ≈33,516 km² (24,690–49,451 by threshold) vs 16,624 km² positive overview; one-pixel-south registration
- **Numbers rerun or rechecked:** Checked from area.csv, offsets.csv, sites.csv, record-zones.geojson (stdlib): middle-criterion union 33,516 km², range 24,690–49,451 ✓ (union rows for min_span 50/32/76); 33,516/2.0162 = 16,623 ≈ 16,624 ✓; implied 2.37 km²/line-km (Equator) and 1.63 (other two) ✓; Table 3.6 sum 5,491+7,431+5,234 = 18,156 and 2 km width ⇒ 36,312/34,312 km² ✓; all 12 offset estimates dx=0, dy=1 ✓; 22 zones in record-zones.geojson ✓ (A, B, C, FE0194, FE0196, 17 samples incl. 12062). SHA256SUMS: 10 present OK; fig65.jpg, survey.png, auv.npz absent. Scripts not rerun (area.py needs fig65.jpg; register/records import it).
- **Notes:** FAIL = the lead claim cannot be checked from this folder: the 7.91 km distance and the 6.02/4.89/10.88/5.06 km nearest-positive-cell distances appear in no file here (they need auv.npz – the Geoscience Australia cell runs – which is absent), and the contact's file/ping/date comes from ../contacts/REPORT.md, also absent; FE0194 only appears as a coordinate in sites.csv. The secondary ink-area/registration/length numbers do reproduce from the CSVs, so the part of the study that is checkable is internally consistent. Additional notes: ±1 pixel (~1.5 km) registration conclusion rests on 12 correlated estimates; "nearly doubles" is 2.003× (24,690→49,451); 17,156 vs 18,156 km line-length mismatch is acknowledged and unresolved; the study asserts the public overview "alone cannot establish an unsearched area" – a reasonable inference only if the 7.91 km figure holds.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** Independent haversine recomputation from auv.npz: FE0194 7.92 km, A 6.01 km (README 7.91, 6.02). area.csv union middle 33,516 km², range 24,690–49,451. Overview 16,624 (33,516 / 2.016). Equator 12,422 / 5,234 = 2.37 km² per line-km. All match.
- **Rigor notes:** Plan frozen and the palette-control failure retained in history. Registration is a held-out test (12 correlated estimates all give a 1 px shift).
- **Location relevance:** WIDENS (uncertainty): it cannot confirm AUV coverage at A/B/C/12062, which sit in public-image blanks inside a "searched" campaign marking.
- **Open threads:** RECORDS.md holds an unsent records request (vehicle nav/acoustic files, data holidays, acceptance reports for blocks 13A/13C, and whether FE0194's line is in the mosaic). Sending it is Ricardo's decision. It is the main open thread.

Ledger vs referee: the ledger marked this HOLDS. Recomputing from `auv.npz` independently gave FE0194 7.92 km and A 6.01 km (README: 7.91, 6.02). The referee could not check this because `auv.npz`, `fig65.jpg` and `survey.png` were excluded at staging under the data and image rules. No small summary table of the distances exists in the source. Under the release rules the FAIL stands: the lead claim cannot be checked from what is published. Fix before re-review: add a small distance table, or `auv.npz` plus the FE0194 contact record from the sibling `contacts` study.

## What was excluded and why

- Codex source: `work/ink_area/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.jpg): 1
- excluded type (.npz): 1
- excluded type (.png): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

## Restage under Amendment 1 and second blind referee (2026-12-14)

The first FAIL came from files left out at staging, so the study was restaged under Amendment 1 and refereed blind again, once, on ink_area alone.

- **Added:** `auv.npz` (500,615 bytes, sha256 72b59ba03f1de481d3649d1e9efc39a29553efa23eb8a81ba2bc40f8f539fd0b). These are positive-cell runs derived from the Geoscience Australia MH370 Phase 2 AUV visualisation layer (2018, CC BY 4.0). `regress.py` computes the distances from this file and `sites.csv`, `offsets.csv` and `area.csv`, which were already staged.
- **Removed:** `RECORDS.md`, an unsent draft records request addressed to an archive holder, excluded by the coordinator's instruction (sha256 8a8a87e1fbbcc591aa709b3b602862eeaa4e82b6d98cb1cb999648321bfdedec). Moved to the macOS Trash from the staging copy only. The Codex source is untouched. The README still links to it.
- **Still not staged (third-party figure images):**
  - `fig65.jpg`, sha256 44478b606fd1cacab7df07720c3be40eb42664f60b27d19f1693bda9b67c4672. This is Figure 65 as embedded in ATSB, *The Operational Search for MH370* (3 Oct 2017), https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf#page=97
  - `survey.png`, sha256 a249354133281b71d9cdb5b9d42dce10d81b80876b68a70f9f9b15ff0ad0e2f6. This is Codex's chart from `plot.py`, which overlays ATSB Figure 65 on the GA layer.
- **Second verdict: FAIL.** The headline distances now reproduce exactly from `auv.npz`: A 6.0227, B 4.8909, C 10.8758, FE0194 7.9102 and 12062 5.0632 km. So does the positive overview area (16,623.5 km²), along with the 4,096-case geodesic and translation controls. The referee still failed the study on these grounds:
  - Without `fig65.jpg`, `area.py`, `register.py`, `plot.py` and `replay.sh` cannot run. The ink area (33,516 km², range 24,690–49,451), the 12/12 one-pixel-south registration and "all four inside the Equator region" can only be checked as internally consistent stored CSVs.
  - FE0194's file, ping and date rest on the sibling `contacts` study, which is not here.
  - The fits barely improve registration (correlation 0.705 to 0.717), and the 12 fits are correlated.
  - The assignment of Table 3.6 line kilometres to vessels cannot be verified offline.
- **Outcome:** this stays a FAIL under Amendment 1, which allows one re-referee. The remaining blocker is the third-party figure, which the release rules exclude. The fix would be to ship the ATSB URL and SHA256 as a fetch step and judge the Figure 65 claims on that basis, or to drop them from the headline. That decision belongs to the coordinator.

## Third blind referee, coordinator-authorised exception (2026-12-14)

The coordinator authorised one more referee run as an exception. Before it, two files were added (neither changes Codex's text):

- `FETCH_FIG65.md`: the ATSB report URL, page 97, the figure's SHA-256 (44478b60...4c672) and steps to extract the embedded JPEG. Those steps were not executed at staging, because the PDF was not downloaded.
- `README_STAGED.md`: marks three claims as depending on the external input `fig65.jpg`: the ink area, the 12/12 registration, and "all four inside Equator". It also marks FE0194's file, ping and date as coming from the sibling `contacts` study.

The referee was told to judge the distance claims on the staged files. It was to check the Figure 65 claims against the stored CSVs and give a note, not an automatic FAIL.

**Verdict: PASS-WITH-NOTES. No FATAL items.**

- **Distances:** reproduced independently with a spherical haversine: FE0194 7.923, A 6.011, B 4.880, C 10.900, 12062 5.074 km. These are within the expected sphere-vs-ellipsoid gap of the WGS84 values. The second run had already reproduced the WGS84 values exactly with `regress.py`: 7.9102, 6.0227, 4.8909, 10.8758 and 5.0632 km. The positive overview area is 16,623.5 km².
- **Stored CSVs:** internally consistent. `offsets.csv` has 12 rows with dx=0, dy=1 and all core flags 1. The `area.csv` union rows are 33,516 / 49,451 / 24,690 km². The ratios are 2.37 and 1.63 km² per line-km.
- **Caveats for readers:**
  1. The ink area, the registration and "inside Equator" are external-input claims. Without `fig65.jpg` they can be checked only as stored outputs. The Equator mask itself is not stored.
  2. The registration gain is small in places (e.g. 0.5256 to 0.5282), and the 12 fits are correlated. The README says so.
  3. The FE0194 file, ping and date come from the `contacts` study, which is not here.
  4. The assignment of Table 3.6 line kilometres to the campaigns cannot be checked offline. The 1,000 km gap is left unresolved.
  5. The title "What a blank public image can hide" is stronger than the content. The study shows a mismatch, not hidden coverage. "Blank" means the nearest positive cell is about 8 km away.
  6. `SHA256SUMS` lists `fig65.jpg` and `survey.png`, which are not shipped. The other 11 files verify. `replay.sh` needs `fig65.jpg`.
- **Outcome:** PASS-WITH-NOTES, so the study was moved out of `_failed/` back into `batch_03/`.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
