# MH370 Wave 4 Worker 6: Master 3-Harness Fork A Target Unification & NCI `iy57` (pending NCI `iy57` data request) Verification Package

- **Generated (UTC):** 2026-12-14
- **Harnesses Unified (Zero Drop):**
  - **Antigravity (`10` targets + `50 m` GMRT pockets):** `MH370-H01..H10` (`11_top10_holiday_pinpoint`), Armada 2025–2026 Phases 1–4 sustained AUV-dwell filter (`17_armada_2025_2026_post_posterior`), and `50 m` GMRT geometric sonar ray-tracing (`20_fork_a_sonar_raytrace`).
  - **Claude (`9` targets):** `CLAUDE-L1` (`359.1 km²`), `CLAUDE-L2` (`51.7 km²`), secondary z13 blank blobs `CLAUDE-B3..B8`, standalone GA 5 m AUV COG `part_b.json`, and `CLAUDE-EQ-175` Equator AUV unsupported cluster (`s34_35_coverage` R4 PASS + `auv_widen`).
  - **Codex (`26` targets):** All **19** enclosed native 4-product blanks `≥120 m` radius (`markwide` / `markfullscan` / `markcatalog`), alternate-only topological enclosure `1005` (`-36.1608°S`), alternative opening `1005` (`-35.8236°S, 92.4071°E`), Fork A sites `A` (`-34.8105°S`) & `12062` (`-34.8324°S`), `FE0194` (`tM165`) and `FE0196` (`M167`), plus mandatory positive control `U2b` (`CODEX-CTRL-U2B`).
- **Total Raw Targets Ingested:** **45** (`10` Antigravity + `9` Claude + `26` Codex) → **26 Deduplicated Master Clusters (`U-01`..`U-26`)** + `1` mandatory positive control (`CODEX-CTRL-U2B`).
- **Deliverables:**
  - [unify_3harness_targets.py](src/unify_3harness_targets.py)
  - [verify_nci_iy57_package.py](src/verify_nci_iy57_package.py) (GIS coverage and gap verifier)
  - [unified_3harness_targets.geojson](unified_3harness_targets.geojson) (all 45 features, RFC 7946)
  - [results.json](results.json)
  - [test_unified_fork_a_targets.py](tests/test_unified_fork_a_targets.py)

---

## 1. Headline 3-Harness Convergences & Triple-Criteria Winners

Cross-matching all 45 targets across all 3 harnesses against the **4 native 5 m GA Phase 2 GeoTIFFs** (`gp.tif`, `dhj_full.tif`, `phase0.tif`, `phase1.tif` — explicitly enforcing Codex's `markalltiles` check under BOTH DHJ-zero conventions), **50 m GMRT geometric sonar ray-tracing**, and **Armada 2025–2026 sustained AUV-dwell tracks** surfaces **4 independent multi-harness convergences** and **2 triple-criteria Fork A targets**:

1. **`U-01` (Consensus Rank #1 — 2-Harness `Antigravity + Codex`, TRIPLE-CRITERIA VERIFIED):**
   - **Antigravity's #1 ranked target `MH370-H01`** (`-34.5151°S, 93.8486°E`, `13.1 NM E`, `55.67 km²`, `69.2°` max GMRT slope, `1,444 m` relief) **directly contains Codex's enclosed native 4-product blank `CODEX-B568` (`markcatalog #1357`)** at **`-34.51631°S, 93.89190°E`** (`14.7 NM E`, `0.4106 km²`, radius `172.4–173.6 m`, `100.0%` blank under BOTH DHJ-zero conventions).
   - **Sub-kilometer GMRT Shadow Match:** `MH370-H01`'s **#1 Phase-Invariant Dual-Look 50 m GMRT Blind Pocket (`-34.51317°S, 93.88521°E`, `171.5–477.5 m` local relief)** lies just **`0.706 km` (706 meters)** from `CODEX-B568`, with `10.7%–19.0%` native Phase 2 mosaic blank pixels directly inside the pocket's 250 m window (and `MH370-H01` Dual-Look Pocket #5 at `-34.47208°S, 94.03966°E` is **`100.0%` blank** in all 4 native Phase 2 sonar layers).
   - **Armada 2025–2026:** **`0.0%` Official Phases 2–4 overlap** (`min_dist = 30.23–32.31 km`; `0.0%` Phase 1 pre-contract at `CODEX-B568`, `1.2%` edge touch on `MH370-H01`).

2. **`U-02` (Consensus Rank #2 — ONLY 3-HARNESS CONVERGENCE: `Antigravity + Claude + Codex`):**
   - **Geometry.** U-02 groups the L1 lane, H10, B3, B7, Site A, 12062 and FE0196. Site A and 12062 lie inside southwestern L1. The **FE0196 catalog point lies about 134 m outside L1** (34.7605047° S, 92.7915425° E). Its 500 m comparison disk overlaps L1 by **33.93% of the disk area**. That overlap explains the grouping. The disk represents neither a measured swath nor a contact footprint.
   - **Evidence.** Fugro Equator recorded FE0196 on 12 January 2017 (M167, ping 87831). The public AUV mosaic shows imagery at the contact. Within the comparison disk, 4.99% of AUV pixels on the L1 side and 94.76% on the other side are visible. These native pixel counts cover the disk. The 6.61% blank figure in the Study 28 export uses a separate 250 m × 250 m sampling window around the point.
   - **Limits.** The L1 grid is about 201 m across per cell. The 134 m offset describes the mapped edge only. Figure 65 indicates Equator operations, but the contact is 10.60 km from Site A and 13.68 km from 12062. **Accepted coverage remains unknown** at both sites and at the contact. See the [independently checked boundary map and counts](../../docs/sonar-coverage/README.md#u-02--the-point-the-circle-and-the-lane) and [source-grid reconstruction](../../docs/sonar-coverage/METHODS.md#optional-local-reconstruction).

3. **`U-04` (Consensus Rank #4 — 2-Harness `Claude + Codex`, `0.150 km` exact match):**
   - **Codex's Northern `5.73 km²` Omission `CODEX-B673` (`34.56129°S, 93.20250°E`, `r = 1,026 m`, `C1`)** and **Claude's `CLAUDE-B5` (`5.3 km²`, `34.560°S, 93.202°E`)** match to **`0.150 km`**, paired with **`CODEX-B692` (`1.64 km²`, `r = 427 m`, `C2`)** / **`CLAUDE-B6` (`1.3 km²`)** at **`0.380 km`**. Both are **`100.0%` blank** under both DHJ-zero conventions, **`7.1 NM W`** of the 7th arc, with **`0.0%` Official Armada 2025–26** (`min_dist = 54.6–56.9 km`) and **`0.0%` Phase 1 pre-contract**.

4. **`U-03` (Consensus Rank #3 — 2-Harness `Claude + Codex`, `0.101 km` exact match):**
   - **Codex `C5`/`C6` (`CODEX-B438`/`B439`, `-34.169°S / -34.176°S, 93.828°E / 93.832°E`)** matches **Claude's `CLAUDE-B8`** to **`0.101 km`**, right on the 7th arc (`1.9 NM W`), **`100.0%` blank** (both DHJ-zero conventions), **`0.0%` Armada 2025–26**.

5. **`U-05` (Consensus Rank #5 — TRIPLE-CRITERIA VERIFIED): `MH370-H04` (`-34.8554°S, 92.5000°E`, `18.0 NM W`, `84.13 km²`):**
   - **`0.0%` Official Armada Phases 2–4** (`min_dist = 14.84 km`), **`0.0%` Phase 1 pre-contract**, **`100.0%` blank** in all 4 native Phase 2 GeoTIFFs, AND **proven 50 m GMRT dual-look shadow pockets** (`0.196 km²`, all 3 top pockets `100.0%` blank), sitting just `3.71 km` edge-to-edge SW of `CLAUDE-L1`.
   - **Mandatory `U2b` Positive Control Caveat:** Because `MH370-H04` is an OI 2018 site-box gap outside ATSB Phase 2, Codex's documented 2018 geological contact **`CODEX-CTRL-U2B`** (`-35.29500°S, 91.89238°E`, UTM 46S `399289.58 E, 6093679.66 N`, `57 m` from the edge of `MH370-H03`, a `246.8 km²` region whose listed centroid is `23.168 km` away) had **`0/42` green map readings and `0` slow AIS reports (`≤5 kt` within 5 km)** — proving missing green shading + missing slow AIS is **necessary-but-NOT-sufficient** to certify an unsearched 2018 OI hole without OI 2018 AUV line files.

---

## 2. Master Deduplicated 3-Harness Fork A Target Table (`U-01`..`U-14`)

| Unified ID | Rank | Tier | Harness(es) | Representative `(Lat, Lon)` | 7th Arc Offset | 50 m GMRT Shadow? | Phase 2 Mosaic Blank? (`markalltiles`) | Armada 2025–26 (Official P2–4 / Pre-Contract P1) | Member Target IDs |
|---|---:|---|---|---|---|---|---|---|---|
| **`U-01`** | **1** | **TIER 1 (Triple-Criteria)** | **Antigravity, Codex** | `-34.5151, 93.8486` (B568: `-34.5163, 93.8919`) | `13.1 NM E` (`14.7 NM E`) | **YES** (Phase-Inv Pocket #1 `0.71 km` from B568) | **YES** (`H01` 14.0%, `B568` **100.0%**, both DHJ0) | **`0.0%`** (`30.2–32.3 km`) / `1.2%` (`0.0%` at B568) | `MH370-H01`, `CODEX-B568` |
| **`U-02`** | **2** | **TIER 1 (3-Harness!)** | **Antigravity, Claude, Codex** | `-34.4607, 93.0789` (L1: `-34.597, 92.975`) | `15.7 NM W` (`13.3 NM W`) | Not raytraced (H10 `45.8°` slope) | **YES** (`L1` **98.1%**, `H10` 58.1%, `A`/`12062` **100%**, FE0196 point imaged) | **`0.0%`** (`22.6–48.6 km`) / `29.6%` (`0%` at A/12062) | `MH370-H10`, `CLAUDE-L1`, `CLAUDE-B3`, `CLAUDE-B7`, `CODEX-M167-FE0196`, `CODEX-SITE-12062`, `CODEX-SITE-A` |
| **`U-03`** | **3** | **TIER 1 (2-Harness)** | **Claude, Codex** | `-34.1756, 93.8323` | `1.9 NM W` | Not raytraced | **YES** (**100.0%**, both DHJ0; `C5`/`C6`) | **`0.0%`** / `0.0%` | `CODEX-B439`, `CODEX-B438`, `CLAUDE-B8` |
| **`U-04`** | **4** | **TIER 1 (2-Harness)** | **Claude, Codex** | `-34.5613, 93.2025` | `7.1 NM W` | Not raytraced | **YES** (**100.0%**, both DHJ0; `5.73 km²` `C1` + `C2`) | **`0.0%`** (`54.6–56.9 km`) / `0.0%` | `CODEX-B673`, `CLAUDE-B5`, `CODEX-B692`, `CLAUDE-B6` |
| **`U-05`** | **5** | **TIER 2 (Triple-Criteria)** | **Antigravity** | `-34.8554, 92.5000` | `18.0 NM W` | **YES** (`0.196 km²` dual-look) | **YES** (**100.0%**, OI 2018 box gap; `U2b` caveat!) | **`0.0%`** (`14.8 km`) / `0.0%` | `MH370-H04` |
| **`U-06`** | **6** | **TIER 2 (Slope Shadow)** | **Antigravity** | `-35.2504, 92.3898` | `4.2 NM W` | **YES** (`0.385 km²` dual-look, `57.0°` slope) | **NO (`0.0%` blank)** — Imaged steep-slope shadow only | **`0.0%`** (`29.1 km`) / `0.0%` | `MH370-H02` |
| **`U-07`** | **7** | **TIER 2 (Partial Armada)** | **Antigravity** | `-35.4356, 91.7039` | `18.3 NM W` | **YES** (`0.235 km²` dual-look) | **YES** (**100.0%**, OI 2018 box gap; `57 m` edge-to-edge to `U2b`; centroids `23.168 km` apart) | **`45.0%`** (`10.2 km`) / `0.0%` | `MH370-H03` |
| **`U-08`** | **8** | **TIER 2 (Mosaic Blank)** | **Claude** | `-34.4810, 93.2960` | `7.4 NM W` | Not raytraced | **YES** (`95.4%` blank; AUV COG `0.16%` imaged) | **`0.0%`** (`66.9 km`) / `67.1%` | `CLAUDE-L2`, `CLAUDE-B4` |
| **`U-09`** | **9** | **TIER 2 (Records Proof)** | **Codex** | `-34.6816, 92.7710` | `16.6 NM W` | Not raytraced | **YES** (**100.0%** blank; `7.91 km` from a visible AUV overview pixel) | **`0.0%`** (`18.1 km`) / `92.9%` | `CODEX-M167-FE0194` |
| **`U-10`** | **10** | **TIER 2 (Alt Opening)** | **Codex** | `-35.8236, 92.4071` | `21.9 NM E` | Not raytraced | **YES** (`97.5%` blank; high-jerk & shuffle caveats, see note below table) | **`0.0%`** (`28.5 km`) / `0.0%` | `CODEX-SITE-1005` |
| **`U-11`** | **11** | **TIER 3 (Slope Shadow)** | **Antigravity** | `-35.0645, 92.7451` | `0.6 NM W` | Not raytraced (`37.2°` slope) | **NO (`0.0%` blank)** — Imaged steep-slope shadow only | **`0.0%`** (`46.7 km`) / `0.0%` | `MH370-H07` |
| **`U-12`** | **12** | **TIER 3 (Slope Shadow)** | **Antigravity** | `-34.6514, 93.5504` | `8.7 NM E` | Not raytraced (`34.9°` slope) | **NO (`3.8%` blank)** — Imaged steep-slope shadow only | **`0.0%`** (`44.0 km`) / `0.5%` | `MH370-H08` |
| **`U-13`** | **13** | **TIER 3 (Equator Band)** | **Claude** | `-34.6390, 92.7850` | `17.9 NM W` | Not raytraced | **YES** (spans parts of the corridor with mixed imagery) | `6.1%` / `12.1%` | `CLAUDE-EQ-175` |
| **`U-14`** | **14** | **TIER 3 (Slope Shadow)** | **Antigravity** | `-34.8003, 93.5101` | `13.7 NM E` | Not raytraced (`37.8°` slope) | **NO (`3.4%` blank)** — Imaged steep-slope shadow only | **`0.0%`** (`33.5 km`) / `0.0%` | `MH370-H06` |

**Note on `U-10` and `U-22` (1005), added 2026-12-15.** The `23.85 m/s³` vertical jerk above uses the supplied epoch. Codex's [marktimesweep](../../codex/marktimesweep/README.md) shows that a shift of about `0.4 s` lowers it to about `8` (about `4.45` with half-foot height uncertainty). The shuffle control still failed (`2715/4096`), so 1005 stays a conditional sensitivity case. The `1,220,191`-cell alternate enclosure (`U-22`) was screened against the first arc in [markaltarc](../../codex/markaltarc/README.md), although the markwide referee note says it never was.

### Zero-Drop Annex: Targets Outside Fork A (`U-15`..`U-26`) & Positive Control
- **North of Fork A (`32.9°S–34.0°S`, Codex 4-product native blanks surviving both DHJ0 conventions, `0.0%` Armada):** `U-15` (`CODEX-B384`/`B383`, `C8`, `-33.989, 94.057`), `U-16` (`B121`/`B122`, `C7`, `-33.410, 94.848`), `U-17` (`B349`/`B365`, `-33.926, 94.266`), `U-18` (`B57`, `-32.990, 95.421`), `U-19` (`B316`/`B317`, `C3`/`C10`, `-33.874, 94.454`), `U-21` (`B238`, `-33.766, 94.844`).
- **South Transition (`36.0°S–37.0°S`, Codex):** `U-22` (`CODEX-1005-ALT-ENC`, `-36.161, 92.032`, alternate-only topological enclosure), `U-25` (`B1136`, `-36.689, 91.332`, DHJ0-sensitive), `U-26` (`B1120`/`B1119`, `-36.578, 91.704`, DHJ0-sensitive).
- **Diamantina (`37.0°S–38.0°S`):** `U-20` (`CODEX-B1302`, `C4`, `-37.942, 87.828`, `100%` blank), `U-23` (`MH370-H09`, `-37.390, 89.108`, `0.0%` mosaic blank — imaged steep-slope shadow only), `U-24` (`MH370-H05`, `-37.703, 88.450`, `0.0%` mosaic blank — imaged steep-slope shadow only).
- **Mandatory Positive Control (Not a Target):** `CODEX-CTRL-U2B` (`-35.29500, 91.89238`, `18.5 NM W`, `86.4%` Armada Phase 4 overlap, `0/42` 2018 green map readings, `0` slow 2018 AIS fixes).

---

## 3. Explicit `markalltiles` Enforcement Summary (Antigravity `MH370-H01..H10`)

Sampling all 4 native 5 m GA Phase 2 GeoTIFFs (`gp.tif`, `dhj_full.tif`, `phase0.tif`, `phase1.tif`) directly resolves Codex's `markalltiles` warning:
- **Confirmed Phase 2 Mosaic Blanks (NOT merely missing bathymetry):** `MH370-H03` (`100.0%`), `MH370-H04` (`100.0%`), `MH370-H10` (`58.1%` polygon / `86.8%` centroid), and `MH370-H01` (`14.0%` polygon, containing `100.0%`-blank `CODEX-B568` & `100.0%`-blank Pocket #5).
- **Imaged Steep-Slope Acoustic Shadow Zones (0%–3.8% mosaic blank):** `MH370-H02` (`0.0%`), `MH370-H05` (`0.0%`), `MH370-H07` (`0.0%`), `MH370-H09` (`0.0%`), `MH370-H06` (`3.4%`), `MH370-H08` (`3.8%`). These remain valid steep-slope geometric shadow / low-POD targets (e.g., `H02` has `0.385 km²` of 50 m GMRT dual-look blind pockets), **NOT** un-imaged mosaic blanks.

---

## 4. Checking coverage against NCI `iy57` and Fugro Equator records

The two Equator contact files belong to different missions. The historical target IDs remain unchanged for compatibility.

| Contact | Mission | Catalogued file |
|---|---|---|
| FE0196 (U-02) | M167 | `8377_M167_004_SSL_20170112_042826_Eq_HuginES7_GA4426_P_compressed.xtf` |
| FE0194 (U-09) | tM165 | `8282_tM165_001_SSL_20170109_111438_Eq_HuginES7_GA4426_P_compressed.xtf` |

FE0194 is a separate control about 3.61 km outside L1. Its catalogued return coincides with a blank mosaic, unlike FE0196. Inspect raw XTF imagery and quality records separately. The command below compares all 45 features with GIS coverage, tracklines and gap polygons.

```bash
python src/verify_nci_iy57_package.py \
  --targets unified_3harness_targets.geojson \
  --nci-holidays /path/to/iy57_data_holidays.geojson [--nci-holidays more.geojson] \
  --nci-coverage /path/to/iy57_coverage_or_tracklines.geojson [--nci-coverage more.gpkg --coverage-layer NAME] \
  --swath-width-m <full swath width of the survey vehicle, if the file has tracklines> \
  [--nci-crs EPSG:xxxx / --holidays-crs EPSG:xxxx only if the files declare no CRS] [--allow-empty] \
  --out nci_iy57_verification_report.json
```

**Verifier corrected 2026-12-15 (three reviews).** The first release classed a trackline running straight through `B568` as `UNCOVERED_IN_NCI_IY57` (a line has no area), classed 100% coverage with a 0.09% holiday sliver as `CONFIRMED_NCI_HOLIDAY`, and read every input as lon/lat. An independent second review then found six more ways to get a wrong verdict: GeoJSON that is not a FeatureCollection read as empty, repaired polygons buffered as if they were lines, holidays judged only as a fraction of targets that span 0.05 to 6,421 km², no check that the data lie near the targets, long segments reprojected without densifying, and float noise at the boundaries. All are fixed.

**Amendment 1 (2026-12-15, after the second review)** froze this rule, checked in order: a holiday of at least 0.1 km² or at least 10% of the target gave `CONFIRMED_NCI_HOLIDAY`; effective coverage of at least 90% gave `COVERED_IN_NCI_IY57_DISPLAY_OMISSION`; under 1% gave `UNCOVERED_IN_NCI_IY57`; anything else was `PENDING_OR_PARTIAL`.

**Amendment 2 (2026-12-15, after the third review, still before any NCI, GA or ATSB data arrived).** The third review found that the 500 km check missed data on the far side of the Earth (UTM 46S wraps there, so a box at 90°W, 0° read 42 targets as covered), that only the first GPKG layer and the last `--nci-coverage` file were read, that holiday outlines delivered as lines were buffered as if they were swaths, that a wrong UTM zone across the whole set went unnoticed, that zero-area coverage passed the empty-file check, and that a holiday outranked having no coverage at all. The rule now reads, in order:

1. Coverage given, no coverage within **25 km** of the target and no holiday in it: `NO_DATA_NEARBY`. A partial package no longer marks distant targets uncovered.
2. Coverage given and **raw** coverage (before removing holidays) under **1%**: `UNCOVERED_IN_NCI_IY57`, whatever the holidays say. Raw rather than effective coverage, so that a target lying wholly inside a logged holiday within surveyed ground is not called uncovered.
3. A holiday of at least **10%** of the target: `CONFIRMED_NCI_HOLIDAY`.
4. Effective coverage (coverage minus holidays) of at least **90%**: `COVERED_WITH_HOLIDAY` if a holiday of at least **0.1 km²** lies inside the target, otherwise `COVERED_IN_NCI_IY57_DISPLAY_OMISSION`.
5. Anything else: `PENDING_OR_PARTIAL`, with the holiday area in the notes.

Every row reports holiday overlap in km² and as a fraction of the target. Boundaries count as reached within 0.001 percentage points.

Inputs: FeatureCollection, Feature or bare geometry, or a Shapefile/GPKG with a `.prj`. `--nci-coverage` and `--nci-holidays` can be repeated; the files are unioned. A GPKG with more than one layer needs `--coverage-layer` or `--holidays-layer`. A file with no features or no area stops the run unless `--allow-empty`. Each feature goes from its own CRS to lon/lat, split to about 1 km, is clipped to the work region (60-130°E, 10-60°S; parts outside are dropped with a warning) and then projected to UTM 46S. `--nci-crs` only fills in a missing CRS and must agree with a declared one; `--holidays-crs` does the same for the holiday files. Data more than 500 km from every target, or coverage within 25 km of no target, stop the run; when more than half the targets read `NO_DATA_NEARBY` the report carries a loud warning (wrong UTM zone or a partial package). Only coverage lines are buffered, by half the swath width each side, with no default swath. Holidays are never buffered: closed outlines become polygons and open lines are refused. Points and zero-length lines are refused, and malformed geometry gives a plain error rather than a crash. `tests/test_verify_nci_iy57.py`, `tests/test_verify_nci_iy57_adversarial.py` and `tests/test_verify_nci_iy57_review3.py` keep every finding as a test.

**Priority Triage Order Upon NCI/GA Delivery:**
1. **`U-01` (`MH370-H01` + `CODEX-B568`):** Check whether `iy57/data_holidays` logs `B568` (`-34.5163°S, 93.8919°E`) and GMRT Pocket #1 (`-34.5132°S, 93.8852°E`) as un-infilled terrain-shadow holidays.
2. **U-02 and U-09.** Match the M167 and tM165 lines to their navigation and quality records separately. Check the usable swaths and any later infill at Site A and 12062 before assigning coverage. Neither an individual ping nor a buffered track establishes acceptance.
3. **`U-04` (`CODEX-B673` `34.5613°S` + `B692` + `CLAUDE-B5`/`B6`) & `U-03` (`C5`/`C6`):** Check whether these `100%`-blank enclosed Go Phoenix gaps were catalogued as un-infilled equipment/terrain holidays in `iy57`.
4. **`U-05` (`MH370-H04`) & `U-06` (`MH370-H02`):** Confirm `H04` lies outside ATSB Phase 2 (requires OI 2018 line files per `U2b` control) and check whether `H02`'s `57.0°` ridge walls carry logged ATSB terrain-shadow holidays.
