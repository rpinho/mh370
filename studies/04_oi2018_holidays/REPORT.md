# MH370 2018 Ocean Infinity (*Seabed Constructor*) AUV Coverage Gaps & Terrain-Holiday Audit (`25.0°S–39.5°S`, `±40 NM`)

---

## Executive Summary

This audit directly resolves the core forensic gap flagged in prior reviews: **separating surface vessel AIS track position from accepted underwater AUV sonar coverage**, and quantifying **steep-terrain / Broken Ridge / Diamantina escarpment acoustic-shadow holidays** along the entire 7th Arc (`25.0°S–39.5°S`, `±40 NM` width = **`331,934.8 km²`**) using real ~200 m GMRT bathymetry (incorporating Geoscience Australia Phase 1/2 multibeam + GEBCO/SRTM15+).

### Key Findings

1. **Surface Vessel AIS Track ≠ Accepted Underwater AUV Coverage (`30.2%` False-Positive Rate):**
   - Across **248** Global Fishing Watch AIS slow-movement / loitering events of *Seabed Constructor* (**639.7 hours**, Jan 21 – May 30, 2018), **75 events (`30.24%`) / 147.7 hours (`23.09%`)** fall **OUTSIDE** the published traced Ocean Infinity AUV coverage polygons (Malaysian MOT Updates #10 & #18, Diagrams 2–3):
     - **53 events (`94.3 h`)** lie outside *all* OI 2018 site boxes and ATSB footprints (transit/weather loitering, AUV launch/recovery offsets, and **23 events / 36.1 h after the official May 27 mapped cutoff**).
     - **7 events (`19.6 h`)** lie inside **`site-4-north` (`3,181.4 km²`, `26.33°S–27.03°S`)**, which OI verbally folded into its May 29 *"over 112,000 km²"* claim (`+5,800 km²` above the `106,200 km²` mapped on May 27) without ever publishing a coverage map.
     - **7 events (`13.3 h`)** lie inside OI 2018 indicative site boxes (`oi-2018-sites.geojson`) where **no traced AUV coverage was shaded** (internal site-box gaps).
     - **8 events (`20.5 h`)** lie over ATSB-only ground outside OI 2018 coverage.
   - Independently, OI 2018 indicative site boxes (`107,737.4 km²` inside the `±40 NM` corridor) contain **`3,794.3 km²` of internal unshaded gaps** (outside `site-4-north`), concentrated in **Site 3 (`30°S–31°S`: `1,256.2 km²`; `29°S–30°S`: `680.7 km²`)**, **Site 2/3 border (`31°S–32°S`: `554.6 km²`)**, and **Site 1 / Fork A (`34°S–36°S`: `557.9 km²`)**.
   - As Codex's independent documentary audit (`mark18ind` / `mark18sources` / `marksiteone`) also established, **no public record links any individual 2018 AUV line to a quality/acceptance disposition**, so neither AIS vessel position nor indicative site boxes can certify seabed clearance.

2. **Full 7th-Arc Three-Way Seafloor Partition (`25.0°S–39.5°S`, `±40 NM` = `331,934.8 km²`):**
   - **(a) Confirmed Unsearched:** **`122,465.1 km²` (`36.89%`)** — dominated by the northern arc (`25°S–27°S`: `36,319.2 km²`, `94.7%` unsearched), outer `±40 NM` flanks of OI Sites 2–4 (`27°S–32°S`), OI internal site-box gaps (`3,794.3 km²`), and unmapped `site-4-north` (`3,181.4 km²`).
   - **(b) Searched-with-Documented-Holiday / Steep-Slope Low-POD (`slope > 15°`, `σ_z > 150 m`, or `POD < 0.50`):** **`11,598.2 km²` (`3.49%`)** — of which **`6,485.5 km²`** exceeds **`15°`** (ATSB towfish shadow/layback limit), **`1,099.8 km²`** exceeds **`25°`** (HUGIN 6000 AUV pitch/altitude-tracking limit), and **`134.6 km²`** exceeds **`35°`** (near-vertical escarpment total acoustic shadow, max **`54.2°`**).
   - **(c) Cleanly Searched Flat Abyssal Plain:** **`197,871.4 km²` (`59.61%`)**.
   - **Terrain-Degraded Effective Cleared Area:** **`174,149.2 km²`** (`52.46%`), leaving **`157,785.6 km²`** effectively uncleared across the `±40 NM` corridor.

3. **Terrain-Holiday Density Peaks Squarely on Broken Ridge (`32°S–33°S`) and Fork A (`34.5°S–35.6°S`):**
   - **`32°S–33°S` (Broken Ridge Southern Escarpment, OI 2018 Site 2)** is the **#1 steepest 1° bin on the entire 7th Arc**: **`7.50%` (`1,658.4 km²`) > 15°**, **`1.50%` (`331.7 km²`) > 25°**, **`0.12%` > 35°**, max **`54.0°`**. It hosts the **#2 largest searched terrain-holiday cluster overall** (`32.437°S, 95.535°E`, **`228.1 km²`**, `151.7 km²` eff. uncleared, `60.5 km² > 25°`, searched **only by OI 2018**).
   - **`34.5°S–35.6°S` (Fork A Corridor, `26,664.2 km²`)** has the **highest searched-holiday fraction of any target corridor**: **`8.39%` (`2,235.8 km²`)** Class B steep-slope low-POD (`1,393.2 km² > 15°`, `284.2 km² > 25°`, `25.5 km² > 35°`, max **`51.5°`**), **plus `25.64%` (`6,837.7 km²`) confirmed unsearched** (including **`398.3 km²`** of OI 2018 Site 1 internal box gaps). Only **`65.97%`** is cleanly searched flat seabed. Four of the Top 10 searched terrain-holiday clusters (`#4`, `#5`, `#6`, `#9`) lie inside Fork A!
   - **`31.8°S–32.2°S` (SOFAR Shadow Corridor, `8,696.5 km²`)** has **`0.0 km²` ATSB coverage**, **`74.41%` (`6,470.8 km²`)** OI 2018 Site 2 / Area 2 coverage, **`25.59%` (`2,225.7 km²`) confirmed unsearched** on the outer `±40 NM` flanks, and **`1.61%` (`140.3 km²`)** searched steep-slope low-POD holiday (`44.1 km² > 25°`, `12.6 km² > 35°`, max **`54.0°`** right on the Broken Ridge scarp).

---

## 1. Separation of Vessel Track Position vs Accepted Underwater AUV Coverage

| *Seabed Constructor* AIS Loitering Category (2018, GFW v3) | Events | Event Share | Hours | Hour Share | Forensic Interpretation |
|---|---:|---:|---:|---:|---|
| Inside OI 2018 traced `covered` AUV polygons | **173** | `69.76%` | **492.0** | `76.91%` | Consistent with mapped survey blocks (line-level QC still unpublished) |
| Inside `site-4-north` (`reported-unmapped`, May 27–30) | **7** | `2.82%` | **19.6** | `3.06%` | Verbally claimed in May 29 total, never mapped in any MOT update |
| Inside OI 2018 site box, **missing** from traced coverage | **7** | `2.82%` | **13.3** | `2.08%` | Surface ship present over an unmapped / unaccepted site-box gap |
| Inside ATSB-only footprint (outside OI 2018 coverage) | **8** | `3.23%` | **20.5** | `3.20%` | Transit / re-launch / overlap outside OI mapped polygons |
| Outside **all** OI 2018 boxes & ATSB footprints | **53** | `21.37%` | **94.3** | `14.74%` | Transit, weather loiter, AUV deployment offset, or post-May-27 unmapped work |
| **Total Non-Covered AIS Loitering** | **75** | **`30.24%`** | **147.7** | **`23.09%`** | **Direct proof AIS track cannot proxy accepted AUV sonar coverage** |
| *(Subset: after official May 27 mapped cutoff)* | *23* | *9.27%* | *36.1* | *5.64%* | *Post-Update-18 operations north-east of Site 4* |

---

## 2. Per-1° Latitude Bin Audit (`25.0°S–39.5°S`, `±40 NM` Corridor)

| Lat Bin | Corridor (`km²`) | ATSB (`km²`) | OI 2018 (`km²`) | Class A: Unsearched (`km²` / `%`) | OI Box Gap (`km²`) | Class B: Searched Holiday (`km²` / `%`) | Class C: Clean Flat (`%`) | Slope `>15°` (`%`) | Slope `>25°` (`%`) | Slope `>35°` (`%`) | Max Slope (`°`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `25S-26S` | 19,031.6 | 0.0 | 0.0 | **19,031.6** (`100.0%`) | 0.0 | 0.0 (`0.0%`) | `0.0%` | `0.01%` | `0.00%` | `0.00%` | 30.5° |
| `26S-27S` | 19,316.2 | 0.0 | 2,028.6 | **17,287.6** (`89.5%`) | 4.5* | 0.0 (`0.0%`) | `10.5%` | `0.12%` | `0.01%` | `0.00%` | 31.4° |
| `27S-28S` | 19,664.5 | 0.0 | 10,870.2 | **8,794.3** (`44.7%`) | 54.7 | 3.6 (`0.0%`) | `55.3%` | `0.03%` | `0.00%` | `0.00%` | 39.9° |
| `28S-29S` | 20,043.9 | 0.0 | 11,165.2 | **8,878.7** (`44.3%`) | 244.3 | 21.3 (`0.1%`) | `55.6%` | `0.12%` | `0.00%` | `0.00%` | 29.5° |
| `29S-30S` | 20,460.6 | 0.0 | 11,361.1 | **9,099.5** (`44.5%`) | 680.7 | 12.1 (`0.1%`) | `55.5%` | `0.19%` | `0.08%` | `0.02%` | 46.0° |
| `30S-31S` | 20,921.4 | 0.0 | 11,628.1 | **9,293.3** (`44.4%`) | **1,256.2** | 1.0 (`0.0%`) | `55.6%` | `0.01%` | `0.00%` | `0.00%` | 24.6° |
| `31S-32S` | 21,481.1 | 0.0 | 13,433.5 | **8,047.6** (`37.5%`) | **554.6** | 42.3 (`0.2%`) | `62.3%` | `0.64%` | `0.07%` | `0.01%` | 47.2° |
| **`32S-33S`** | **22,112.0** | 909.2 | **15,396.7** | **5,971.7** (`27.0%`) | 222.1 | **1,408.6** (`6.4%`) | `66.6%` | **`7.50%`** | **`1.50%`** | **`0.12%`** | **54.0°** |
| `33S-34S` | 22,835.4 | 6,208.2 | 10,461.9 | **6,481.5** (`28.4%`) | 217.3 | **746.8** (`3.3%`) | `68.4%` | `2.99%` | `0.60%` | `0.06%` | 47.5° |
| **`34S-35S`** | **23,663.5** | 8,078.9 | **10,009.5** | **6,403.3** (`27.1%`) | **294.1** | **1,661.0** (`7.0%`) | `65.9%` | **`5.74%`** | **`1.02%`** | **`0.09%`** | **51.5°** |
| **`35S-36S`** | **24,672.7** | 13,412.3 | **6,134.9** | **5,591.3** (`22.7%`) | **263.8** | **1,806.6** (`7.3%`) | `70.0%` | **`4.50%`** | **`0.80%`** | **`0.05%`** | **48.0°** |
| `36S-37S` | 25,853.9 | 20,694.1 | 1,607.4 | **3,924.3** (`15.2%`) | 2.0 | **1,372.1** (`5.3%`) | `79.5%` | `2.92%` | `0.40%` | `0.04%` | 50.1° |
| **`37S-38S`** | **27,306.2** | 23,422.6 | 0.0 | **3,883.6** (`14.2%`) | 0.0 | **1,960.7** (`7.2%`) | `78.6%` | **`3.31%`** | **`0.46%`** | **`0.12%`** | **54.2°** |
| **`38S-39S`** | **29,052.4** | 24,770.7 | 0.0 | **4,281.6** (`14.7%`) | 0.0 | **2,026.5** (`7.0%`) | `78.3%` | **`3.33%`** | **`0.46%`** | **`0.10%`** | **51.4°** |
| `39S-39.5S` | 15,519.4 | 10,024.2 | 0.0 | **5,495.2** (`35.4%`) | 0.0 | **535.6** (`3.5%`) | `61.1%` | `0.59%` | `0.01%` | `0.00%` | 31.2° |
| **TOTAL** | **331,934.8** | **107,520.2** | **104,097.1** | **122,465.1** (`36.9%`) | **3,794.3** | **11,598.2** (`3.5%`) | **`59.6%`** | **`2.34%`** | **`0.39%`** | **`0.04%`** | **54.2°** |

*\*Note: `26S-27S` additionally contains `3,176.9 km²` of `site-4-north` (`reported-unmapped`, May 27–30) included in Class A.*

---

## 3. Cross-Reference Against Key Target Corridors

| Target Corridor (`±40 NM` around 7th Arc) | Total Area (`km²`) | ATSB (`km²`) | OI 2018 (`km²`) | Class A: Unsearched (`km²` / `%`) | OI Box Gap (`km²`) | Class B: Searched Holiday (`km²` / `%`) | Class C: Clean Flat (`%`) | Searched `>15°` / `>25°` / `>35°` (`km²`) | Max Slope (`°`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **SOFAR Shadow (`31.8°S–32.2°S`)** | 8,696.5 | 0.0 | 6,470.8 | **2,225.7** (`25.6%`) | 19.2 | **140.3** (`1.6%`) | `72.8%` | `140.1 / 44.1 / 12.6` | **54.0°** |
| **Fork A (`34.5°S–35.6°S`)** | 26,664.2 | 11,893.8 | 8,701.6 | **6,837.7** (`25.6%`) | **398.3** | **2,235.8** (`8.4%`) | `66.0%` | **`1,393.2 / 284.2 / 25.5`** | **51.5°** |
| **Broken Ridge Core (`30.5°S–33.0°S`)** | 54,097.5 | 909.2 | 34,695.3 | **18,658.6** (`34.5%`) | **1,342.5** | **1,451.9** (`2.7%`) | `62.8%` | **`1,405.5 / 290.1 / 26.0`** | **54.0°** |
| **Northern Unsearched (`25.0°S–27.0°S`)** | 38,347.8 | 0.0 | 2,028.6 | **36,319.2** (`94.7%`) | 4.5* | 0.0 (`0.0%`) | `5.3%` | `0.0 / 0.0 / 0.0` | 31.4° |

---

## 4. Top-10 Searched Steep-Terrain Holiday Clusters (Class B)

Ranked by effective uncleared area (`eff_uncleared_km2` inside nominally searched ATSB / OI 2018 footprints):

| Rank | Survey Coverage | Centroid (`Lat, Lon`) | Area (`km²`) | Eff. Uncleared (`km²`) | Mean / Max Slope (`°`) | Area `>25°` (`km²`) | Area `>35°` (`km²`) | Mean Depth (`m`) | Geological / Corridor Context |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| 1 | `ATSB` | `-37.650, 88.529` | 268.3 | **213.0** | `19.7° / 54.2°` | 58.4 | 24.5 | -3,848 | Southern Diamantina scarp |
| **2** | **`OI2018`** | **`-32.437, 95.535`** | **228.1** | **151.7** | **`22.2° / 44.0°`** | **60.5** | **2.8** | **-4,057** | **Broken Ridge South Wall (Site 2, just S of SOFAR corridor)** |
| 3 | `ATSB` | `-38.230, 88.013` | 122.0 | **102.9** | `22.4° / 51.4°` | 43.4 | 18.2 | -3,676 | Southern Diamantina fracture wall |
| **4** | **`ATSB`** | **`-34.798, 93.548`** | **126.8** | **91.2** | **`18.9° / 39.6°`** | **21.6** | **0.9** | **-4,211** | **Fork A Corridor (Diamantina trench)** |
| **5** | **`ATSB+OI2018`** | **`-34.517, 93.025`** | **125.6** | **85.0** | **`23.8° / 47.9°`** | **47.2** | **7.0** | **-4,124** | **Fork A Corridor (overlap scarp)** |
| **6** | **`ATSB`** | **`-34.498, 93.910`** | **100.7** | **78.5** | **`21.2° / 51.5°`** | **28.7** | **6.5** | **-4,192** | **Fork A Corridor (northern edge)** |
| 7 | `ATSB` | `-37.375, 89.119` | 88.0 | **68.9** | `18.2° / 47.8°` | 13.8 | 2.8 | -3,585 | Diamantina ridge |
| 8 | `ATSB` | `-38.413, 88.257` | 83.1 | **65.6** | `19.3° / 49.6°` | 16.6 | 6.0 | -3,173 | Diamantina escarpment |
| **9** | **`ATSB`** | **`-35.447, 91.899`** | **75.9** | **61.9** | **`20.2° / 48.0°`** | **21.1** | **4.8** | **-3,975** | **Fork A Corridor (adjacent to `#6` OI box gap)** |
| 10 | `ATSB` | `-37.124, 88.898` | 75.9 | **61.0** | `19.2° / 50.1°` | 15.6 | 2.9 | -3,822 | Diamantina fracture zone |

---

## 5. Top-10 OI 2018 Internal Site-Box Gaps (Class A inside Indicative Boxes)

| Rank | Centroid (`Lat, Lon`) | Gap Area (`km²`) | Mean / Max Slope (`°`) | Mean Depth (`m`) | OI 2018 Site Context |
|---:|---|---:|---:|---:|---|
| 1 | `-30.434, 97.173` | **661.9** | `0.8° / 3.4°` | -3,176 | Site 3 western/interior unshaded pocket |
| 2 | `-29.478, 99.172` | **565.1** | `1.2° / 49.0°` | -2,977 | Site 3 eastern edge / seamount flank |
| 3 | `-31.332, 97.536` | **492.0** | `1.1° / 10.5°` | -2,422 | Site 2/3 boundary (Broken Ridge crest) |
| 4 | `-30.328, 98.447` | **317.0** | `0.9° / 6.2°` | -2,470 | Site 3 eastern flank |
| 5 | `-30.845, 98.005` | **275.9** | `1.8° / 15.7°` | -1,992 | Site 3 southern Broken Ridge rise |
| **6** | **`-35.436, 91.704`** | **246.9** | **`4.3° / 33.0°`** | **-3,987** | **Site 1 / Fork A corridor (rough terrain)** |
| 7 | `-28.860, 99.677` | **160.0** | `1.1° / 7.8°` | -3,633 | Site 3/4 transition |
| 8 | `-33.607, 95.444` | **158.7** | `4.3° / 27.5°` | -4,345 | Site 1 northern rough flank |
| 9 | `-32.483, 96.665` | **111.5** | `5.6° / 32.4°` | -3,961 | Site 2 Broken Ridge southern flank |
| **10** | **`-34.836, 92.530`** | **95.8** | **`5.0° / 33.9°`** | **-4,289** | **Site 1 / Fork A corridor (rough terrain)** |

---

## 6. Reproducibility & Verification

- **Code:** `src/fetch_bathy.py`, `src/audit_oi2018_holidays.py`
- **Data:** 15 GMRT `resolution=med` GeoTIFFs (`data/bathy/bathy_S25_26.tif`–`bathy_S39_40.tif`, SHA-256 logged in `data/bathy/bathy_provenance.json`); read-only OI 2018 traced/site/ship GeoJSONs (CC BY 4.0 / Global Fishing Watch v3) and Geoscience Australia Phase 1/2 WFS + 4-layer 5 m mosaic masks.
- **Tests:** `pytest -q tests/test_audit_oi2018.py` — **8/8 PASSED (`0.33s`)**, including:
  - Negative control: flat abyssal plain with top/bottom border `NaN` rows produces `0.000°` spurious slope (preventing GMRT edge-NaN cliff artifacts).
  - Positive controls: synthetic planar ramps (`10°`, `20°`, `30°`, `40°`) recover exact slope within `0.05°`.
  - Sensor ordering & collapse: HUGIN 6000 AUV outperforms ATSB towfish on `15°–25°` slopes while both collapse (`< 0.02`) on `40°` cliffs.
  - Exact area conservation (`Class A + Class B + Class C == Corridor Area`) and slope monotonicity (`>15° >= >25° >= >35°`) across all 15 bins and 4 target corridors, plus exact 248-event vessel partition conservation.
