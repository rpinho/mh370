# Referee batch — MH370 stage 2 (16 studies)

Blind review, 2026-12-15. All reruns used `venv312/bin/python` on copies of the tree, not on the study folders (`../mh370_stage2_refwork/copy_{A,B,C,D}`). They went through a wrapper that allowed one rerun at a time, blocked network access (`sandbox-exec deny network*`) and killed any run at 150 s. No study folder was modified, no fetcher was run and no network was used.

**What limits every study.** Staging excluded raw downloads, large `.npz` arrays, TIFFs, PNGs and PDFs (see each `_STAGING.txt`). The referee venv also has no **shapely**, which many replay scripts import. For most studies, therefore, the imagery and terrain pipelines cannot be regenerated. Those studies were judged by:
- reading the code;
- recomputing the headline numbers independently (numpy/pyproj) from the result files that are present;
- checking the files against each other.

All verdicts below are made on that basis. Where a number was actually regenerated, the table says so.

**Packaging artefact (not a defect of the science).** In every study that ships `SHA256SUMS` or `expected.json` (blind_strip, review2022, shadow_check, fields, flat_search, south_maps, records, provenance), every CSV fails `shasum -c`. This is because staging converted CRLF line endings to LF. Restoring CRLF reproduces every listed hash; I checked this independently on `shadow_check/deliver/analysis/bands.csv`. Apart from that, the only hash failures are files that `_STAGING.txt` lists as excluded. No file has a real content mismatch.

## Summary table

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| blind_strip | Does texture in the public 5 m sonar display pick out GA's 2022 lower-detection-probability strip at held-out ends? | Negative. The frozen rule flagged 6 of 32 held-out stations; all 32 sections had an off-axis alert. | PASS-WITH-NOTES | `fit()` + `evaluate(dev)` on `development.npz`: `frozen.json` byte-identical to `original.json` (threshold 0.456689…, 39 stations, 2421 controls). `profile`, `repeated` and the six `dev_*` CSVs identical apart from CRLF. Held-out evaluation not rerunnable (`evaluation.npz` excluded); summary, matched, offsets, lines, secondary and thinning CSVs all match REPORT | Negative result stands. The held-out numbers can only be checked against the stored CSVs. The "6.6 km NW" line is post hoc and is labelled exploratory |
| review2022 | Can the public 5 m archive reproduce the footprint and quality markers of GA's 2022 review? | Footprint reproduced (4,885 km² vs GA ~4,900). Reliability is not reproducible: all 14 lower-detection-probability points show continuous imagery within 100 m. | PASS-WITH-NOTES | Independent recompute from `lattice.npz` (hash OK): radial areas 269.16 / 1052.81 / 2813.63 / 4884.86 km²; holes 9275 / 9.7525 km². Both match `radial.csv`, `holes.csv` and REPORT exactly. `replay.py` blocked (shapely, masks excluded) | Marker positions are digitised from figures at ~91–205 m per pixel, so "within 100 m" is close to the registration scale. Caveated in the report |
| shadow_check | Are the five dark patches at FE0086 consistent with sonar shadows from one look direction? | Contrast reverses between displays (each dark peak ≤6.1 m from a bright one). The shadow test is inconclusive, and the shipwreck positive control also failed. | PASS-WITH-NOTES | Nothing regenerable (all `DT_*.npz` and `Web_*.png` excluded). Correspondence, peaks, overlap, bands, recovery, sites and wreck CSVs are consistent with REPORT (max 6.02 m) | Unreported: reference site HH0023 reaches 3 pairs in the direction scan, which bears on the 3-pair bar. Two description controls are the same tile (identical hash) |
| tiles | What do the public 5 m layers show at Class 2 contacts FE0194 and FE0196? | FE0194: no returns within 1 km in any layer. FE0196 texture sits at the control median, so there is no basis for identification. | PASS-WITH-NOTES | FE0194 layer 0 rerun: 0/1234 cells ≤100 m, 0/123,581 ≤1 km, edge 1525.7 m, identical to `pixels.csv`. Other 7 crops excluded | Layers 2 and 3 are blank everywhere (at FE0196 too), so "all four layers" really rests on 2 layers. The report paraphrases the FE0196 catalogue text selectively (omits "long narrow object … not consistent with surrounding geology") |
| fields | Which of the 12 Phase 2 contacts at 33–36°S justify requesting the original sonar records? | FE0086 is the best extra request; FD0078 deserves a records check. No wreckage identified. | PASS-WITH-NOTES | No pipeline rerunnable (tiles, relief and grids excluded; shapely). `test()` assertions re-executed by hand: pass. `expected.json` 16/16 match after CRLF. All headline CSV values match | The FE0086 ranking is fragile: it reverses at 2.5 units; 68 of 483 all-terrain controls match; the ≤10 m relief cap was chosen after inspection. "311/11,236 px" exists only as console output |
| flat_search | Does a pre-specified screen of 659 Deep Tow tiles find a clustered dark field on flat seabed confirmed by AUV imagery? | No field reached follow-up. The one cross-instrument match failed the orientation challenge (stripes at a mosaic edge). | PASS-WITH-NOTES | `timing.nearest` rerun: 25.215 / 13.827 / 1.686 NM vs report 25.22 / 13.83 / 1.69. Attrition table exact against stats, passed5 and challenge5. Lock hashes OK. Screen itself not rerunnable | The plan was locked locally, not preregistered externally (stated). "218 MB" not verifiable. `masks.csv` missing from top-level `expected.json` |
| south_maps | Do 10 modelled southern impact points and their first-burst positions fall inside displayed Deep Tow coverage? | Yes, all 10. 99,070/99,070 pixels within 200 m of all 20 positions are positive; the nearest holes are single zero pixels. | PASS-WITH-NOTES | `tables.main()` rerun: `pairs.csv` byte-identical (SHA matches `expected.json`; internal asserts pass). `reproduce.py` blocked (npz excluded; shapely). `native200`, fusion, masks and terrain CSVs match REPORT | "Within the imagery" means a positive rendered display, not detection quality (caveated). The trajectory model behind `southern_starts.csv` is not included, so 82.45 km is an input |
| seabed | Which apparent gaps inside arniXIII's model core survive GA, WFS and OI coverage checks? | The western gap (35.70°S 91.24°E) has the most clearance (6.68 km); the SE gap is more robust to widening the OI boundary. Neither is evidence of the aircraft. | PASS-WITH-NOTES | No script rerunnable (TIFFs, `dist*.npz` and `../mh370/*.geojson` absent). DHJ/GoPhoenix WFS distances for all 14 `extra.csv` points recomputed: match to 4 dp. Stress and compare tables consistent | **Cross-study conflict not in the report:** north/`later.csv` puts W and SE 7.8 and 4.6 km *inside* the traced 2018 Site 1, against 6.7 and 44.5 km *outside* here. The SE robustness claim holds only under the arniXIII reconstruction |
| north | Are three northern points clear of native Phase 2 imagery and later searches, and which should be requested first? | Point A first (~2.00 km from the nearest Deep Tow pixel); B 0.97 km; C 2.18 km but only 1.58 km beyond the traced Site 1. Screening only. | PASS-WITH-NOTES | Scripts blocked (TIFFs and native npz excluded; shapely). `later.csv` distances and AIS proximities (335 fixes) recomputed exactly. From `extra.npz`, C nearest pixel 2183.26 m matches `replay.log` | Omits that A, B and C lie inside "left to search in OI's area" (`remaining` < 0). Omits a 2.33 km clearance point inside the GoPhoenix box. The A-vs-C margin (1.58 km) is close to the tracing RMS (~1.2 km), as the report says |
| records | Is the northern gap a terrain hole or a survey/product edge, and do public records show later coverage? | It looks like a swath edge on gentle ground (no slope >10° within 1 km of A or B); it connects to the map edges; no later swath record found. | PASS-WITH-NOTES | `fine.py:analyze` reimplemented on `fine_A.npz`: all 18 A/B/C rows of `connectivity.csv` exact. TN364 distances and GoPhoenix numbers exact. Other scripts blocked (`window_*.npz` excluded) | "Swath edge" and "diagonal strips" are interpretation drawn from the excluded `terrain.png`. The data support "connects to the map edges", not swath geometry as such |
| provenance | Do GEBCO type, source and depth codes show a trace of Ocean Infinity's 2018 data at the five sites? | No identifiable 2018 footprint; all five sites were already Phase 1 multibeam (code 11). GEBCO cannot tell whether an AUV later scanned them. | PASS-WITH-NOTES | `audit.py` and `verify.py` blocked (9 of 10 npz excluded). `transition.csv`, `log.txt` and `sites.csv` arithmetic re-added: all consistent (259,200 total; 40,252 cells already code 11; 586 cells 40→11) | The test cannot detect a change at these sites by construction, so the null is uninformative (the report says so). "Three independent checks" share the same grids and mask. "Original downloads are unnecessary" is false for this package |
| hindcast | Can objects drifting from the arc contacts reach the Pléiades objects of 23 March 2014? | At 1.2% wind drift, FD0078 ends 754 m from PHR4_19; the second wind dataset gives 6.67 km. The match is not robust. | PASS-WITH-NOTES | Trajectories not rerunnable (`velocity.npz` excluded; `../timing` absent). The disk row of `controls.csv` recomputed from `disk.npz`: exact (912/976/1038; 4/37/105). Wind-file hashes match | The buoy check ("157 and 373 km") has no code, data or log here, so it cannot be checked. The claim that the "included files suffice offline" is false. The match was selected post hoc from 12 × 3 × 70 combinations (disclosed) |
| pleiades | Transcribe and reconcile GA's 70 Pléiades observations and estimate the four scene outlines. | 70/70 accounted for. 12 are grade 5, 9 of them in the NE scene, and 4 of those 9 lie within 252 m of each other. None is identified as MH370. | PASS-WITH-NOTES | `build.py` → `objects.csv` exact. `frames.py` (shapely shim) → `footprints.csv` and `controls.csv` exact. Grouping → `blocks.csv` exact (251.29 m). Extent areas 1,728 km² | "All 70 inside the polygons" is largely circular: 58 of the 70 are the fit's own control points, so only 12 PHR4 points are a real test. Transcription accepted from `verification.log` (`GA.pdf` excluded) |
| navigation | From BTO/BFO geometry, which side of the 7th arc is the better sonar-audit target? | Audit east, near 35.65–36.05°S 92.2–92.8°E (~21–23° of turn vs ~112–115° for the west under a 25 NM cap), with a western counter-test. | PASS-WITH-NOTES | `navigation.py`, `doppler.py`, `descent.py`, `displacement.py` rerun: stdout and CSVs identical (CSVs differ only in CRLF). `gaps.py` and `robustness.py` blocked (`../mh370` absent; shapely) | The preference depends entirely on the 25 NM cap (nothing is feasible at 15 NM), and the area advantage flips at about −20 μs. `AUDIT.md` belongs to another study (seabed) |
| disposition | What happened to the 41 Level-2 contacts in the GA Phase 2 layer? | None is verified as wreckage. 13 of 41 have no follow-up code; 8 of those are >5 px from any investigation symbol in 2017 Fig. 66. | PASS-WITH-NOTES | Scripts blocked (PDFs, ship-track `*.js`, shapely). Recomputed from `p2.geojson` and `audit.csv`: 41/43 Level 2; code split 11/2/15/13; 10/8/7 beyond 1/5/10 px. December AIS column 86/86 match | "FD0177 second contact 370 m away" is unsupported by any file here. The report omits that FE0194 and FE0196 lie inside the OI2018 and ATSB polygons. FE0086 (6.43 px) is marginal at the 5 px threshold |

## FATAL items

**None.** In no study does the headline claim contradict the code or the stored results, and nothing that was rerun failed to reproduce. The material non-fatal issues are:

1. **seabed vs north:** the two studies place the 2018 OI boundary differently for the same points (W, SE: outside by 6.7 and 44.5 km vs inside by 7.8 and 4.6 km). seabed's robustness claim must be conditioned on its boundary reconstruction.
2. **hindcast:** the buoy-validation sentence has no supporting material in the package, and the offline-replay statement is false for the staged files.
3. **Most numbers are not regenerable from the staged packages** (raw inputs excluded; shapely absent). They were checked for consistency, not reproduced. Full replays were possible only in navigation, pleiades and parts of blind_strip, south_maps, tiles and flat_search.
4. **CRLF→LF staging** breaks every published CSV checksum. A digest-checking replay such as `shadow_check/analysis/replay.py` would fail on the staged copy for that reason alone.

---

## Detailed notes

### blind_strip — PASS-WITH-NOTES
- **Rerun:** the development fit reproduces exactly. `development.npz` has hash 4df9fafe…, which equals the hash recorded for the excluded test copy, and its 134 blocks match `train_blocks`. `frozen.json` is byte-identical to `original.json`: threshold 0.45668913860132676, 39 stations, 2421 controls, same 14 nuisance offsets.
- **Recomputed from CSVs, all matching REPORT:**
  - `summary.csv`: NE 5/15, median rank 0.9184, 63/833 alerts; SW 1/17, 0.8824, 67/1199.
  - `matched.csv`: pooled 0.843 of 2,032; same-tile 54/60.
  - `offsets.csv`: ±50/±100 m shifts give NE 38/36/33/15% and SW 24/12/6/6%.
  - `lines.csv`: −6600 m is the only majority offset at both ends (9/14, 14/17).
  - `secondary.csv`: full99 30/30.
  - `gates.csv`: sensitivity, percentile and same_tile marked failed.
- **Caveats:**
  - The held-out evaluation and `supplemental.py` cannot be rerun (`evaluation.npz`, `samples.npz`, `terrain.npz`, `purple.npy` excluded). The 120 test blocks' separation from training is therefore unverified.
  - The holdout is spatial within one feature, and the axis was fitted on all 14 marks. Both are disclosed.
  - The 6.6 km NW offset was found after inspection; it is labelled exploratory.

### review2022 — PASS-WITH-NOTES
- **Rerun:** independent recompute from `lattice.npz`, all matching `radial.csv`, `holes.csv` and the REPORT tables exactly:
  - Disk areas at 5/10/20/40 NM: 269.37 / 1077.54 / 4310.15 / 17240.36 km².
  - All four displays: 269.16 / 1052.81 / 2813.63 / 4884.86 km² (99.92 / 97.71 / 65.28 / 28.33%).
  - Holes: 9275 holes, 9.7525 km²; two-product proxy 39.13 / 31.98 km².
  - Blank area within 10 NM: 24.72 km², of which 23.19 km² in the SE quadrant.
- **Checked from CSVs, consistent:** `fine.csv`, `shifts.csv` (worst 100 m shift 98.88%; pink marks 53.2% unshifted vs 96.5% at a 1 km shift, reported as "97%"), `prior.csv`, `separation.csv` (10.49 NM), `alignment.csv`, and the Table 3 arithmetic.
- **Caveats:**
  - "Continuous imagery" means a positive display, not good imaging of the bottom (the report says this).
  - Marker registration is digitised from figures at ~91–205 m per pixel.
  - The GA_03/GA_04 discrepancy rests on digitised positions only.
  - `replay.py` itself is blocked by the missing shapely and the excluded masks and views.

### shadow_check — PASS-WITH-NOTES
- **Rerun:** no rerun possible; only `AUV_FS0056.npz` is staged (hash OK). Lock hashes for PLAN, ADDENDUM, WRECK and PROFILE are OK.
- **Consistency:** all REPORT numbers match the stored CSVs:
  - Correspondence distances 2.28 / 1.32 / 2.83 / 6.02 / 5.77 m.
  - Overlap correlations −0.76 … −0.91, and Deep Tow FS0056 −0.12.
  - FE0086 best = 0 pairs; the equal2p5 and relaxed variants each give 1 pair, on opposite sides.
  - Recovery 0 in unchanged controls.
  - Wreck sign flip at scale 0.651.
- **Caveats:**
  - The numbers can only be checked for consistency; they cannot be regenerated.
  - HH0023 (reference) reaches 3 pairs (`sites.csv` best = 3, axes3 = 19). This is not mentioned, but it matters for treating "three in one direction" as a bar.
  - "Distinct bright peaks" is not verifiable, because `correspondence.csv` carries no peak IDs.
  - `Web_FD0146.png` and `Web_FE0152.png` are the same tile, so the description controls are not fully independent.
  - The headline wording ("no basis for identifying debris or excluding real objects") is appropriately limited.

### tiles — PASS-WITH-NOTES
- **Rerun:** FE0194 layer 0 reproduces `pixels.csv` row 1 exactly. `compare.py` cannot run (7 of 8 crops excluded). `extract.py` is a network fetcher and was not run.
- **Consistency:** `comparison.csv` "above" counts and target values match. At 75 m the median std is 15.391 against the target's 15.387. The `windows.csv` axis-angle and contrast-flip numbers match.
- **Caveats:**
  1. Layers 2 and 3 are uniformly blank at both sites (identical crop hashes), so they carry no information. The FE0194 claim rests on layers 0 and 1, and the layer-3 crop also depends on a heuristic offset recovery (`extract.py:19-37`).
  2. The REPORT paraphrases the FE0196 record as distortion under the vehicle. The catalogue text (`p2.geojson` CONTACT_DE) also says "long narrow object … not consistent with surrounding geology" and should be quoted in full. The display-only conclusion still stands.
  3. Some across-track control offsets are missing ("where coverage permits").
  4. FE0196's ring contrast at 75 m (0.99) is below 15 of 16 controls, so "median" holds for std only.

### fields — PASS-WITH-NOTES
- **Rerun:** no pipeline rerunnable. The `test()` assertions were re-executed by hand and pass. `expected.json` 16/16 match after CRLF. deliver/SHA256SUMS: 29 OK, 16 CRLF-only, 227 excluded, 0 bad.
- **Consistency:** 43 features, 12 in the latitude band. FE0086 relief 4.9 m (minimum of the 12), arc distance −12.33 NM. FE0086 6 dark patches vs control max 4 at 3 units, 4 vs 10 at 2.5 units. FD0078 peak 4.18, with 5 of 8 controls above it. Regional 6/97, flat 261/15/0 of 4,416, validation 26/12/3. All match.
- **Caveats:**
  - Every imagery number can be checked only against the stored CSVs.
  - "311 of 11,236 pixels" exists only as console output.
  - The FE0086 ranking is threshold-fragile, and the ≤10 m relief cap was chosen after inspection (a 25 m cap gives 43 and 9 matches). "Best additional request" is a records-request judgement, not a statistical result; the report says so.
  - Site1 = MH370 Map feature 6 is asserted, not verifiable offline.
  - The 150 m Web Mercator relief caveat is not repeated next to "flattest".

### flat_search — PASS-WITH-NOTES
- **Rerun:** `timing.nearest` reproduces 25.215 / 13.827 / 1.686 NM. Lock hashes are OK, `expected.json` 16/16 match after CRLF, and `tests()` passes by hand.
- **Consistency:**
  - Attrition table exact: 659 tiles; 1,582,259 → 65,356 positions; 135 → 83 → 11 → 4 → 1 → 0.
  - Coverage 700/659 tiles, 4,495.3 km².
  - Top candidate: 3 matches within 15 m; 28 of 3,600 rotations as good; adjusted 0.0856; 4-unit version 0.5225.
  - Sector power 0.7188, with all 4 AUV peaks within 30 m of an edge.
  - The PLAN.md rules match the code.
- **Caveats:**
  - The candidate pipeline is not reproducible from the package.
  - The plan was locked locally, not preregistered externally (stated).
  - "218 MB" is unverifiable (ranges.csv totals 390 MB).
  - `masks.csv` is absent from the top-level `expected.json`.

### south_maps — PASS-WITH-NOTES
- **Rerun:** `tables.main()` regenerates `pairs.csv` byte for byte (SHA matches `expected.json`), with all 66 + 120 internal asserts passing. deliver and check SHA256SUMS: 25 OK, 16 CRLF-only, 11 excluded.
- **Consistency:**
  - `native200.csv` 99,070/99,070 positive.
  - Separation 82.451–82.457 km.
  - 38.1°S table exact.
  - Inside the Deep Tow boundary by 1.909–23.49 km.
  - Deep Tow alone gives 0.868 and 0.760 at the 38.4°S and 38.7°S bursts.
  - Hole tests: single zero pixels.
  - December AIS nearest 78.8 km.
- **Caveats:**
  - "Within the search imagery" means a positive rendered display, not accepted coverage or detection quality (repeatedly caveated, but the bold headline needs that qualifier).
  - The pixel and hole results depend on excluded npz files.
  - The trajectory model behind `southern_starts.csv` is absent, so its `x`/`y` columns are unexplained. They are unused.
  - `adjacent.py` stores one neighbour per point; this is correct here only by circumstance.

### seabed — PASS-WITH-NOTES
- **Rerun:** none possible. The TIFF hashes in `_STAGING.txt` equal those hard-coded at `replay.py:15`. WFS distances for all 14 points recomputed from `dh.geojson` and `ph.geojson` match `extra.csv` to 4 dp.
- **Consistency:**
  - `compare.csv` and the global and area stress tables match: 6.68 / 5.88 / 5.68 / 5.68 km; +5 km tie 5.676 vs 5.673.
  - 508,464 samples = 321 × 36 × 44.
  - SE envelope distance 44.49 km.
  - Vessel-track figures match.
- **Caveats:**
  - **Cross-study conflict:** north's traced Site 1 (`north/later.csv`) puts W and SE *inside* the 2018 outline by 7.83 and 4.58 km. This report puts them *outside* the reconstructed envelope by 6.69 and 44.49 km. The SE "less sensitive to widening" claim holds only under the arniXIII reconstruction, and the 0–10 km stress test does not span this ~49 km disagreement. The report must state this.
  - The core area (5,237 km²) and the "top in ≥12/16 runs" assertion (`globalcheck.py:12`) are unverifiable here.
  - `inputs.py`, `atsb.py` and `captions.py` are unused third-party files (`captions.py` fetches from an unpinned `main`).
  - Point E has DHJ = 0 at the point itself (disclosed).

### north — PASS-WITH-NOTES
- **Rerun:** `later.py` exited on the missing shapely. Independent recompute: `areas.geojson` and `ais.json` hashes match `replay.py:14`. All `later.csv` distances for A, B, C, W, SE and N1 are exact, as are AIS proximities (A 22.303, B 23.575, C 16.169 km). From `extra.npz`, C's nearest pixel is 2183.26 m, with 0 positive pixels within 2 km.
- **Consistency:** `native.csv` 2001.12 m and 973.74 m; CAPTION distances match `track.csv`.
- **Caveats:**
  - A, B and C all lie inside MH370 Map's "Left to search in OI's area" (`remaining` −2.00, −1.10, −1.58 km). The current contract may cover them, and the report omits this.
  - `replay.log` shows a larger clearance (2.33 km) inside the GoPhoenix box, where blank tiles are ambiguous. It is not mentioned.
  - The "Modeled 2025–26 edge" is an AIS-loitering proxy, not a swath record.
  - Ranking A over C rests on a 1.58 km margin against a ~1.2 km RMS tracing error (acknowledged).

### records — PASS-WITH-NOTES
- **Rerun:** `fine.py:analyze` reimplemented on `fine_A.npz` (hash OK) reproduces the 18 A/B/C rows of `connectivity.csv`. GoPhoenix (17,310.1 m; WFS 2,000.0 m) and TN364 distances (A 30.593 … SE 139.716 km) are exact.
- **Consistency:** the terrain table matches `terrain.csv` (maximum slope 7.11° at A and 8.97° at B; SE p95 27.58°). `deliver/REPORT.md` is identical to `REPORT.md`.
- **Caveats:**
  - "Edge of a swath" and "diagonal strips" are interpretation based on the excluded `terrain.png`. The numbers support only "connects to the map edges, gentle slopes".
  - The `meta.xml` link is broken in the package.
  - The `test.py` → `plot.py` replay cannot run from what is staged.

### provenance — PASS-WITH-NOTES
- **Rerun:** none possible (only `B27.npz` is staged). Arithmetic re-added and consistent:
  - Transitions sum to 259,200; the in-Site-1 column to 41,725.
  - 40,252 cells already code 11, leaving 1,473 (3.53%) that could change.
  - 586 cells changed 40→11, 0 of them in Site 1; 547 of the 586 overlap the Investigator register.
  - Patches of 440 and 108 cells.
- **Caveats:**
  - By construction the test cannot detect anything at the five sites: they were code 11 before the first grid compared. "No footprint" is therefore uninformative rather than negative (worded acceptably).
  - 1,466 Site 1 cells are still code 40 in 2026. This is weak evidence against OI multibeam ingestion, and it is not quantified in the report.
  - "Three independent checks" share the same grids and mask.
  - "Original downloads are unnecessary for the included check" is false for the staged package.

### hindcast — PASS-WITH-NOTES
- **Rerun:**
  - `verify.py` fails without `velocity.npz` (excluded), and `arc.py` needs the absent `../timing`.
  - The disk row of `controls.csv` was recomputed from `disk.npz` and is exact: 912/976/1038 end in a scene; 4/37/105 end within 754 m of the target, any grade-5 object and any object; 607 and 1414 end within 5 and 10 km.
  - Wind-file hashes match `challenge.log`.
- **Consistency:**
  - The REPORT table matches `endpoints.csv` and `overlap.csv`.
  - 754 m and 6.67 km appear in `wind_test.csv` and `challenge.log`; the independent integrator in `verify.log` agrees to 0.007 m and 1.5 m.
  - Timing and wind-drift sensitivities: 2.26 / 1.24 km and 2.29 / 1.03 km.
  - Exactly one of 36 runs ends inside a scene.
  - Step-halving changes endpoints by ≤11.5 m.
- **Caveats:**
  - The buoy validation ("157 and 373 km") has no code, data or log in the folder, so it is unverifiable.
  - The "included files suffice offline" statement is false (`velocity.npz`, `grid.csv`, `tracks.npz` and `../timing` are missing).
  - "Sixteen current values matched" and "125 intervals" cannot be checked.
  - The match was selected post hoc from 12 contacts × 3 wind settings × 70 objects. This is disclosed, and the conclusion (not robust) is appropriately cautious.
  - Inherits the pleiades footprint caveats (the files are byte-identical).

### pleiades — PASS-WITH-NOTES
- **Reruns, all exact:**
  - `build.py` → `objects.csv`, grade counts [2, 12, 17, 27, 12].
  - `frames.py` (with a shapely stand-in) → `footprints.csv` and `controls.csv`.
  - Grouping → `blocks.csv`: points 2–5 span 251.29 m, points 3–5 span 67.05 m.
  - Extent areas 456.96 / 436.62 / 413.29 / 420.85 km².
  - PHR2_12 held-out residual 37.71 m (report "38 m").
- **Caveats:**
  - "All 70 inside the four polygons" is largely circular: 58 of the 70 are fit control points, so only the 12 non-control PHR4 points test it.
  - Absolute geolocation is unknown (stated).
  - The transcription check relies on `verification.log` (`GA.pdf` excluded).

### navigation — PASS-WITH-NOTES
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

### disposition — PASS-WITH-NOTES
- **Rerun:** none possible (PDFs and ship-track `*.js` excluded; shapely). The input hashes in `sources.csv` match. Recomputed:
  - 43 rows, 41 Level 2.
  - Follow-up codes: 11 ROV only, 2 AUV+ROV, 15 AUV only, 13 blank.
  - Distances: FE0194–FE0196 8.957 km; GP-038 39.74 NM from the 2022 review centre.
  - `audit.csv`: all 30 coded rows within 0.78 px of investigation ink; 10/8/7 blank rows beyond 1/5/10 px.
  - December AIS column: 86/86 match.
- **Caveats:**
  - "FD0177: second contact 370 m away" has no supporting file.
  - The page and pixel columns rest on the PDFs, accepted from `checks.log` and `replay.log`.
  - FE0194 and FE0196 are inside the reconstructed OI2018 and ATSB polygons (`tracks.csv`). This is unreported, and it weakens the "open records question" framing.
  - The 5 px (~5.5 km) "well clear" threshold is arbitrary; FE0086 at 6.43 px is marginal (flagged in the report).
