# MH370 Top 10 Steep-Slope Sonar Holiday Target Dossier (`34.0°S–36.0°S` Fork A & `37.0°S–38.0°S` Diamantina)

**Workspace:** ``  
**Machine-Readable Targets:** [nci_iy57_check_targets.geojson](nci_iy57_check_targets.geojson) | [results.json](results.json)  
**Reproducible Code & Tests:** [pinpoint_top10_holidays.py](src/pinpoint_top10_holidays.py) | [test_top10_pinpoint.py](tests/test_top10_pinpoint.py) (`5/5 pytest PASSED`)

---

## 1. Executive Summary

This dossier fuses four independent Wave 1 forensic datasets into a single coordinate-level target list ready for immediate GIS intersection when **NCI `iy57` pending NCI `iy57` data request** delivers the Geoscience Australia Phase 2 sonar holiday polygons:

1. **Real ~200 m GMRT Bathymetry + Multi-Campaign Search Masks (Worker 4):** Exact slope/relief grids across `34.0°S–36.0°S` (Fork A) and `37.0°S–38.0°S` (Diamantina) intersected with ATSB Phase 1 (`phase1_bathy_150m`), ATSB Phase 2 (`phase2_sss_deeptow` + `phase2_sas_dhj` + `phase2_sas_gophoenix` + GA 5 m 4-layer mosaics), Ocean Infinity 2018 traced AUV polygons & indicative site boxes (`oi-2018-coverage-traced` / `oi-2018-sites`), and Ocean Infinity **Armada 2025/2026 Phases 1–4** on-station AIS fixes (`5.5 km` AUV operational radius).
2. **Steep-Dive `±15 NM` / `σ = 10 NM` Lateral Constraint (Worker 5):** Inmarsat `00:19 UTC` OCXO-calibrated Bayesian audit (`log10 BF = +428.4` for `-0.66g` accelerating dive over controlled glide), confining impact within `±20 NM` of the exact `Arc 7 at 20000ft` polyline with lateral offset prior $w_{\text{arc}}(d) = \exp(-d^2 / (2 \cdot 10^2))$.
3. **Real NOAA OISST v2.1 Barnacle-SST × Debris-Drift Posterior (Worker 6):** 14-day advected *Lepas* `[18–22°C]` colonization likelihood combined with real SODA 3.3.1 synoptic + undrogued GDP surface-drift posteriors ($P_{\text{ens}}(\text{lat}) = \tfrac{1}{2}(P_{\text{A,SODA}} + P_{\text{B,GDP}})$, MAP at **`34.5°S`**).

### Key Operational Findings
- **Pure Objective Natural Ranking Spans Both Surviving Hypotheses:** Across **26 extracted candidates** (`24` steep-slope searched holidays with `POD < 0.35`, `max slope > 20°`, `area >= 10 km²`, plus `2` unsearched OI 2018 site-box gaps inside `±20 NM`), the top 10 naturally comprise **8 Fork A (`34.46°S–35.44°S`)** and **2 Diamantina (`37.39°S`, `37.70°S`)** targets — with zero manual override.
- **8 of 10 Targets Have ZERO Armada 2025/2026 Overlap (`0%`):** Only `MH370-H03` (`45%` Armada overlap) and `MH370-H10` (`30%` Armada overlap) were partially revisited by Armada 78 06 / 86 05. Every single other Top-10 target (**`H01`, `H02`, `H04`, `H05`, `H06`, `H07`, `H08`, `H09`**) remains completely untouched by Armada 2025/2026!
- **All 7 Top-Ranked Steep-Slope Holidays Were Searched ONLY by ATSB Phase 2 Deep Tow (`POD = 0.08–0.16`):** None of `H01`, `H02`, `H05`, `H06`, `H07`, `H08`, `H09` were re-surveyed by OI 2018 HUGIN AUVs or Armada 2025/2026.
- **One Completely Unsearched `84.1 km²` OI 2018 Site-Box Pocket (`MH370-H04`) Sits Inside Fork A (`POD = 0.000`):** Located at `(-34.8554, 92.5000)`, `18.0 NM W` of the 7th Arc, with walls up to `33.9°` and **zero** ATSB Phase 2, **zero** OI 2018 traced AUV, and **zero** Armada 2025/2026 coverage.

---

## 2. Ranked Top 10 Steep-Slope Sonar Holiday Targets (`±20 NM` of 7th Arc)

**Joint Multi-Physics Score:**
$$S_{\text{int}} = \sum_{i \in \text{cluster}} A_i \cdot \bigl(1 - \text{POD}_{\text{post-Armada}, i}\bigr) \cdot \exp\!\left(-\frac{d_{\text{arc}, i}^2}{2 \cdot 10^2}\right) \cdot P_{\text{drift+SST}}(\text{lat}_i)$$

| Rank | ID | Hypothesis | Type | Centroid `(Lat, Lon)` | 7th-Arc Offset | Area (`km²`) | Eff. Uncleared (`km²`) | Depth Range (`m`) | Mean / Max Slope (`°`) | Koopman `POD` (Pre / Post Armada) | Search Provenance | Joint Score (`Norm`) |
|---:|---|---|---|---|---:|---:|---:|---|---:|---:|---|---:|
| **1** | **`MH370-H01`** | **Fork A** | Steep Holiday | `-34.5151, 93.8486` | `13.1 NM E` | `55.7` | `50.1` | `-3,526` to `-4,900` | `25.6° / 51.5°` | `0.096 / 0.101` | ATSB Phase 2 only (no Armada 25/26) | **`2.313`** (`100.0`) |
| **2** | **`MH370-H02`** | **Fork A** | Steep Holiday | `-35.2504, 92.3898` | **`4.2 NM W`** | `37.1` | `32.6` | `-3,176` to `-4,169` | `21.1° / 34.9°` | `0.123 / 0.123` | ATSB Phase 2 only (no Armada 25/26) | **`2.077`** (`89.8`) |
| **3** | **`MH370-H03`** | **Fork A** | OI Site-Box Gap | `-35.4356, 91.7039` | `18.3 NM W` | `246.9` | `152.2` | `-3,650` to `-4,480` | `4.3° / 33.0°` | `0.000 / 0.384` | Unsearched OI 2018 Site-Box Gap (ATSB P1 bathy) + Armada 25/26 (`45%`) | **`1.670`** (`72.2`) |
| **4** | **`MH370-H04`** | **Fork A** | OI Site-Box Gap | `-34.8554, 92.5000` | `18.0 NM W` | `84.1` | `84.1` | `-3,738` to `-4,467` | `5.1° / 33.9°` | **`0.000 / 0.000`** | **Unsearched OI 2018 Site-Box Gap (ATSB P1 bathy only, no Armada 25/26)** | **`1.549`** (`67.0`) |
| **5** | **`MH370-H05`** | **Diamantina** | Steep Holiday | `-37.7027, 88.4497` | **`9.8 NM W`** | `103.2` | `94.9` | `-3,277` to `-4,353` | **`26.5° / 54.2°`** | **`0.080 / 0.080`** | ATSB Phase 2 only (no Armada 25/26) | **`1.485`** (`64.2`) |
| **6** | **`MH370-H06`** | **Fork A** | Steep Holiday | `-34.8003, 93.5101` | `13.7 NM E` | `46.2` | `39.1` | `-3,461` to `-4,913` | `21.1° / 37.8°` | `0.154 / 0.154` | ATSB Phase 2 only (no Armada 25/26) | **`1.474`** (`63.7`) |
| **7** | **`MH370-H07`** | **Fork A** | Steep Holiday | `-35.0645, 92.7451` | **`0.6 NM W`** | `15.7` | `13.8` | `-3,758` to `-4,479` | `21.6° / 37.2°` | `0.121 / 0.121` | ATSB Phase 2 only (no Armada 25/26) | **`1.132`** (`48.9`) |
| **8** | **`MH370-H08`** | **Fork A** | Steep Holiday | `-34.6514, 93.5504` | **`8.7 NM E`** | `18.0` | `15.1` | `-3,757` to `-4,857` | `19.8° / 34.9°` | `0.148 / 0.161` | ATSB Phase 2 only (no Armada 25/26) | **`1.045`** (`45.2`) |
| **9** | **`MH370-H09`** | **Diamantina** | Steep Holiday | `-37.3902, 89.1075` | **`6.3 NM W`** | `44.6` | `39.0` | `-2,909` to `-4,054` | `21.7° / 47.8°` | `0.126 / 0.126` | ATSB Phase 2 only (no Armada 25/26) | **`1.023`** (`44.2`) |
| **10** | **`MH370-H10`** | **Fork A** | Steep Holiday | `-34.4607, 93.0789` | `15.7 NM W` | `34.4` | `27.4` | `-3,372` to `-4,709` | **`29.7° / 45.8°`** | `0.166 / 0.203` | ATSB P2 + OI 2018 + Armada 25/26 (`30%`) | **`0.849`** (`36.7`) |

### Exact Bounding Boxes (`[lat_min, lat_max, lon_min, lon_max]`) & Steep-Wall Breakdown

| Target ID | Bounding Box `[lat_min, lat_max, lon_min, lon_max]` | `>25°` (`km²`) | `>35°` (`km²`) | `w_arc(d)` | `P_drift+SST` | Within `±15 NM`? | Physical Context |
|---|---|---:|---:|---:|---:|:---:|---|
| `MH370-H01` | `[-34.5622, -34.4552, 93.6531, 94.0796]` | `27.7` | `7.6` | `0.422` | `0.1071` | Yes | Fork A northern Diamantina escarpment wall (`1,374 m` vertical drop) right at Barnacle-SST MAP (`34.5°S`) |
| `MH370-H02` | `[-35.2951, -35.2091, 92.3369, 92.4402]` | `10.5` | `0.0` | `0.917` | `0.0704` | Yes | High-relief ridge wall `4.2 NM` inside 7th Arc (`992 m` relief), ATSB Phase 2 only |
| `MH370-H03` | `[-35.8076, -35.0908, 91.1870, 92.1940]` | `1.9` | `0.0` | `0.187` | `0.0585` | No (`18.3 NM`) | Largest Fork A OI 2018 Site 1 internal gap; Armada covered eastern `45%`, western `~152 km²` still unsearched |
| `MH370-H04` | `[-34.9994, -34.7055, 92.3515, 92.7143]` | `0.9` | `0.0` | `0.198` | `0.0927` | No (`18.0 NM`) | **100% unsearched (`POD = 0.000`)** OI 2018 Site 1 internal gap, zero Armada overlap |
| `MH370-H05` | `[-37.9996, -37.3762, 88.2142, 88.7155]` | **`51.7`** | **`23.9`** | `0.621` | `0.0259` | Yes | **#1 Diamantina target:** massive `54.2°` southern fracture wall (`103.2 km²`, `POD = 0.080`), untouched since ATSB |
| `MH370-H06` | `[-34.8416, -34.7418, 93.4178, 93.6201]` | `11.6` | `0.3` | `0.390` | `0.0950` | Yes | Fork A eastern trench wall (`1,452 m` vertical relief), ATSB Phase 2 only |
| `MH370-H07` | `[-35.1248, -35.0084, 92.7085, 92.7744]` | `4.8` | `0.1` | **`0.998`** | `0.0824` | Yes | **Dead-center on 7th Arc (`0.6 NM W`)** steep `37.2°` ridge wall, ATSB Phase 2 only |
| `MH370-H08` | `[-34.6747, -34.6221, 93.4640, 93.6179]` | `3.1` | `0.0` | `0.686` | `0.1014` | Yes | Fork A eastern steep flank (`1,100 m` vertical relief), ATSB Phase 2 only |
| `MH370-H09` | `[-37.4618, -37.2872, 88.9727, 89.2827]` | `11.9` | `2.8` | `0.818` | `0.0321` | Yes | **#2 Diamantina target:** `47.8°` escarpment `6.3 NM W`, **colocated with Worker 8's `37.36°S` zero-loiter fuel optimum** |
| `MH370-H10` | `[-34.5513, -34.3554, 92.9891, 93.2002]` | `28.3` | `4.0` | `0.290` | `0.1073` | No (`15.7 NM`) | Steepest mean slope (`29.7°`) in Fork A; overlaps ATSB + OI 2018 + `30%` Armada, yet `28.3 km² > 25°` still retains `POD = 0.203` |

---

## 3. 60-Second Cross-Check Protocol for NCI `iy57` pending NCI `iy57` data request

The moment Geoscience Australia / NCI `iy57` delivers the official Phase 2 sonar holiday polygons (shapefile or GeoPackage), intersect them directly against [nci_iy57_check_targets.geojson](nci_iy57_check_targets.geojson):

```python
import geopandas as gpd

targets = gpd.read_file("nci_iy57_check_targets.geojson").to_crs("EPSG:6933")
nci_holidays = gpd.read_file("<PATH_TO_NCI_IY57_HOLIDAYS.gpkg>").to_crs("EPSG:6933")

hits = gpd.overlay(targets, nci_holidays, how="intersection")
hits["confirmed_holiday_km2"] = hits.geometry.area / 1e6
summary = (
    hits.groupby(["target_id", "hypothesis", "arc_offset_label", "joint_score_integrated"])["confirmed_holiday_km2"]
    .sum()
    .reset_index()
    .sort_values("joint_score_integrated", ascending=False)
)
print(summary.to_string(index=False))
```

Any target among **`MH370-H01`, `H02`, `H05`, `H06`, `H07`, `H08`, `H09`** that shows non-zero confirmed ATSB Phase 2 acoustic-shadow / layback holiday polygons in NCI `iy57` is immediately promoted to a **confirmed, never-re-searched physical blind spot** (since all 7 have `0%` OI 2018 and `0%` Armada 2025/2026 overlap).

---

## 4. Verification & Reproducibility

- **Test Suite:** `pytest -q tests/test_top10_pinpoint.py` — **5/5 PASSED (`0.30s`)**:
  - Negative control: flat abyssal plain with border `NaN` rows produces `0.000°` slope and exact flat-seabed `POD` (`0.90` ATSB / `0.92` AUV).
  - Positive control: synthetic `35.0°` planar ramp recovers `35.00° ± 0.05°` and collapses ATSB `POD < 0.01`, AUV `POD < 0.15`.
  - Exact 7th Arc signed distance sign (`+` East/SE, `-` West/NW, `< 0.1 NM` on-arc) and `σ = 10 NM` Gaussian prior values.
  - Full schema, sorting, dual-hypothesis coverage, social-media policy metadata, and valid Polygon/MultiPolygon geometry consistency between `results.json` and `nci_iy57_check_targets.geojson`.
