# MH370 Swarm Worker 7: Public Satellite Optical & SAR Catalog Audit (March 8–26, 2014) Along the 7th Arc

**Audit Date:** 2026-12-14 (live unauthenticated API queries)  
**Study Region:** `25°S–40°S`, `84°E–106°E` (filtered to **7th Arc ±150 km corridor**)  
**Study Window:** `2014-03-08T00:00:00Z` to `2014-03-26T23:59:59Z`  
**Reproducible Code & Outputs:** `audit_satellite_catalog.py`, `test_audit_satellite_catalog.py` (`7 passed`), `results.json`, `catalog_modis_viirs_7th_arc.csv`

---

## 1. Executive Verdict

A live, unauthenticated audit across **five independent public Earth-observation APIs** (USGS LandsatLook STAC, Microsoft Planetary Computer STAC, Element84 Earth Search STAC, NASA CMR, and ASF DAAC SAR) yields a decisive real-world finding:

1. **ZERO (0) high-resolution (<50 m) public optical scenes exist over the open-ocean 7th Arc (`25°S–40°S`, `84°E–106°E`) in March 8–26, 2014 — or even through April 30, 2014:**
   - **Landsat 8 OLI/TIRS & Landsat 7 ETM+ (30 m / 15 m pan):** `0` scenes across USGS LandsatLook (`landsat-c2l1`, `landsat-c2l2-sr`), Planetary Computer (`landsat-c2-l1`, `landsat-c2-l2`), Element84 (`landsat-c2-l2`), and NASA CMR (`LANDSAT_8_C1`). A positive-control query over nearby Western Australia (`112°E–116°E`, `35°S–30°S`) returns **`18` Landsat 7/8 scenes**, proving the query pipeline works and confirming **USGS did NOT task Landsat 8 for open-ocean MH370 acquisitions** (Landsat's Long-Term Acquisition Plan only acquires over land/islands/reefs).
   - **ASTER (15 m optical):** `0` scenes across NASA CMR (`AST_L1T`, `AST_L1B`, `AST_L1A`) and Planetary Computer (`aster-l1t`).
   - **EO-1 ALI / Hyperion (10 m / 30 m):** `0` scenes in NASA CMR (`EO1_ALI`, `EO1_HYP`).
2. **ZERO (0) public SAR scenes exist over the 7th Arc in March 8–26, 2014:**
   - **ASF DAAC Public SAR API:** `0` granules.
   - **Orbital timeline gap:** **Sentinel-1A** launched **2014-04-03** (26 days *after* MH370); **ALOS-2 PALSAR-2** launched **2014-05-24**; **Sentinel-2A** launched **2015-06-23**; **ALOS-1** (Apr 2011), **ERS-2** (Jul 2011), and **ENVISAT ASAR** (Apr 2012) had already ended. Commercial SAR sensors active in March 2014 (RADARSAT-2, TerraSAR-X, COSMO-SkyMed) remain restricted/commercial and absent from open public archives.
3. **Continuous daily public optical & multi-angle coverage DOES exist at 250 m – 750 m resolution (NASA LAADS DAAC via CMR):**
   - **MODIS Terra 250 m (`MOD02QKM` C6.1):** `75` granules in bbox → **`56` unique daytime passes** intersecting the 7th Arc ±150 km corridor (exact native `MOD35_L2` 250 m cloud cover joined).
   - **MODIS Aqua 250 m (`MYD02QKM` C6.1):** `74` granules in bbox → **`57` unique daytime passes** intersecting the 7th Arc ±150 km corridor (exact native `MYD35_L2` 250 m cloud cover joined).
   - **VIIRS SNPP 375 m I-bands (`VNP02IMG` V2) & 750 m DNB (`VNP02DNB` V2):** `157` granules each → **`121` passes** (`59` daytime, `62` nighttime) intersecting the 7th Arc ±150 km corridor.
   - **MISR Terra 275 m Multi-Angle (`MI1B2T`):** `450` granules in bbox (9-camera sun-glint geometry on Terra, uniquely suited to large-scale oil-slick capillary-wave damping).
4. **Severe Southern Indian Ocean Cloud Cover:**
   - Across all `113` unique daytime MODIS 250 m corridor passes, **only `2` passes** have swath-wide `CloudCoverPct250m < 40%` (both north of `27°S`, on March 11 and March 12).
   - **South of `30°S`** (`30°S–40°S`), **0** MODIS 250 m passes have `<40%` swath-wide cloud cover; the clearest passes are **`53.09%–59.27%`** cloud-covered (still leaving ~1.8–2.1 million km² of cloud-free ocean breaks per 2,330 km swath).

---

## 2. Complete Public Catalog Audit Summary

| Catalog / API | Sensor / Collection | Resolution | Bbox Hits (`25°S–40°S`, `84°E–106°E`) | 7th Arc ±150 km Corridor Hits | Notes / Verification |
|---|---|---:|---:|---:|---|
| USGS LandsatLook STAC | `landsat-c2l1` (L8/L7) | 15–30 m | **0** | **0** | Also `0` through 2014-04-30 |
| USGS LandsatLook STAC | `landsat-c2l2-sr` (L8/L7) | 30 m | **0** | **0** | Positive control WA (`112°E–116°E`): **18** |
| Planetary Computer STAC | `landsat-c2-l1` / `landsat-c2-l2` | 15–30 m | **0** / **0** | **0** / **0** | Independently confirms 0 open-ocean tasking |
| Element84 Earth Search STAC | `landsat-c2-l2` | 30 m | **0** | **0** | Independently confirms 0 open-ocean tasking |
| Planetary Computer + CMR | `aster-l1t` / `AST_L1T/B/A` | 15 m | **0** | **0** | No open-ocean ASTER tasking |
| NASA CMR | `LANDSAT_8_C1`, `EO1_ALI`, `EO1_HYP` | 10–30 m | **0** | **0** | Zero high-res public optical in CMR |
| ASF DAAC Public SAR API | All public SAR archives | 5–100 m | **0** | **0** | Pre-Sentinel-1A (Apr 3, 2014) & pre-ALOS-2 |
| NASA CMR (LAADS C6.1) | `MOD02QKM` (MODIS Terra) | 250 m | **75** | **56** (all Day) | **1** pass `<40%` cloud (`MOD35_L2` native) |
| NASA CMR (LAADS C6.1) | `MYD02QKM` (MODIS Aqua) | 250 m | **74** | **57** (all Day) | **1** pass `<40%` cloud (`MYD35_L2` native) |
| NASA CMR (LAADS V2) | `VNP02IMG` (VIIRS SNPP I-bands) | 375 m | **157** | **121** (59 Day / 62 Night) | Daily afternoon coverage (~06:30–09:00 UTC) |
| NASA CMR (LAADS V2) | `VNP02DNB` (VIIRS SNPP DNB) | 750 m | **157** | **121** (59 Day / 62 Night) | Nighttime low-light + daytime visible |
| NASA CMR (ASDC) | `MI1B2T` (MISR Terra) | 275 m | **450** | Shares Terra tracks | 9 viewing angles (sun-glint slick sensitivity) |

---

## 3. Highest-Value Public 250 m / 375 m Granules (Direct NASA LAADS URLs)

> Note: Direct HTTPS downloads from `data.laadsdaac.earthdatacloud.nasa.gov` require a free NASA Earthdata Login token; metadata discovery via CMR requires zero credentials.

### 3.1 Only Two MODIS 250 m Passes with Swath-Wide Cloud Cover `< 40%` (March 8–26, 2014)

| Granule Filename | UTC Timestamp | Cloud Cover (`MOD/MYD35_L2`) | 7th Arc Lat Coverage | Footprint Bbox `[W, S, E, N]` | Direct Download URL |
|---|---|---:|---|---|---|
| `MOD02QKM.A2014071.0235.061.2017309053208.hdf` | `2014-03-12T02:35:00Z` | **33.88%** | `25.75°S – 25.00°S` | `[101.83, -28.12, 128.16, -6.90]` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014071.0235.061.2017309053208.hdf) |
| `MYD02QKM.A2014070.0615.061.2018052141559.hdf` | `2014-03-11T06:15:00Z` | **38.51%** | `26.75°S – 25.00°S` | `[100.75, -38.07, 129.20, -16.85]` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MYD02QKM/MYD02QKM.A2014070.0615.061.2018052141559.hdf) |

### 3.2 Clearest MODIS 250 m Passes Covering Core Search Latitudes South of `30°S`

| Granule Filename | UTC Timestamp | Cloud Cover | 7th Arc Lat Coverage | Direct Download URL |
|---|---|---:|---|---|
| `MOD02QKM.A2014084.0345.061.2017309135308.hdf` | `2014-03-25T03:45:00Z` | **53.09%** | `33.75°S – 25.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014084.0345.061.2017309135308.hdf) |
| `MOD02QKM.A2014069.0250.061.2017309021204.hdf` | `2014-03-10T02:50:00Z` | **53.59%** | `34.25°S – 25.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014069.0250.061.2017309021204.hdf) |
| `MYD02QKM.A2014070.0755.061.2018052141633.hdf` | `2014-03-11T07:55:00Z` | **53.70%** | `31.25°S – 25.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MYD02QKM/MYD02QKM.A2014070.0755.061.2018052141633.hdf) |
| `MOD02QKM.A2014076.0435.061.2017309124600.hdf` | `2014-03-17T04:35:00Z` | **53.83%** | `37.75°S – 31.25°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014076.0435.061.2017309124600.hdf) |
| `MYD02QKM.A2014073.0825.061.2018052085506.hdf` | `2014-03-14T08:25:00Z` | **58.66%** | `35.75°S – 31.25°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MYD02QKM/MYD02QKM.A2014073.0825.061.2018052085506.hdf) |
| `MOD02QKM.A2014067.0440.061.2017309025731.hdf` | `2014-03-08T04:40:00Z` | **59.15%** | `34.00°S – 33.50°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014067.0440.061.2017309025731.hdf) |

### 3.3 Immediate Post-Impact Daylight Passes (March 8, 2014 — Hours After 00:19 UTC)

First daylight optical passes over the 7th Arc began **2 hours 41 minutes** after the 00:19:29 UTC final handshake:

| Granule Filename | Sensor | UTC Timestamp (Δt from 00:19Z) | Cloud Cover | 7th Arc Lat Coverage | Direct Download URL |
|---|---|---|---:|---|---|
| `MOD02QKM.A2014067.0300.061.2017309030445.hdf` | MODIS Terra 250 m | `03:00Z` (+2h 41m) | 47.61% | `26.00°S – 25.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014067.0300.061.2017309030445.hdf) |
| `MOD02QKM.A2014067.0305.061.2017309030449.hdf` | MODIS Terra 250 m | `03:05Z` (+2h 46m) | 85.95% | `39.00°S – 26.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014067.0305.061.2017309030449.hdf) |
| `MOD02QKM.A2014067.0440.061.2017309025731.hdf` | MODIS Terra 250 m | `04:40Z` (+4h 21m) | 59.15% | `34.00°S – 33.50°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014067.0440.061.2017309025731.hdf) |
| `MOD02QKM.A2014067.0445.061.2017309025939.hdf` | MODIS Terra 250 m | `04:45Z` (+4h 26m) | 90.86% | `40.00°S – 33.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MOD02QKM/MOD02QKM.A2014067.0445.061.2017309025939.hdf) |
| `MYD02QKM.A2014067.0720.061.2018052111646.hdf` | MODIS Aqua 250 m | `07:20Z` (+7h 01m) | 84.32% | `40.00°S – 28.50°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MYD02QKM/MYD02QKM.A2014067.0720.061.2018052111646.hdf) |
| `VNP02IMG.A2014067.0724.002.2021021045408.nc` | VIIRS SNPP 375 m | `07:24Z` (+7h 05m) | ~56.7% (Aqua proxy) | `40.00°S – 26.50°S` | [NetCDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/VNP02IMG/VNP02IMG.A2014067.0724.002.2021021045408.nc) |
| `MYD02QKM.A2014067.0725.061.2018052111650.hdf` | MODIS Aqua 250 m | `07:25Z` (+7h 06m) | 56.72% | `29.75°S – 25.00°S` | [HDF](https://data.laadsdaac.earthdatacloud.nasa.gov/prod-lads/MYD02QKM/MYD02QKM.A2014067.0725.061.2018052111650.hdf) |

### 3.4 March 16 (`31.8°S–32.2°S`) & March 23 (`34.5°S–35.6°S`) Target Windows

- **March 16 (`31.8°S–32.2°S` ±150 km):**
  - `MOD02QKM.A2014075.0355.061.2017309113346.hdf` (`03:55Z`, 88.83% cloud, `40.0°S–28.75°S`)
  - `VNP02IMG.A2014075.0636.002.2021021072719.nc` (`06:36Z`, ~59.3% Aqua proxy, `36.5°S–25.0°S`)
  - `MYD02QKM.A2014075.0810.061.2018052122339.hdf` (`08:10Z`, 68.60% cloud, `40.0°S–28.25°S`)
  - `VNP02IMG.A2014075.0818.002.2021021073830.nc` (`08:18Z`, ~76.6% Aqua proxy, `37.75°S–27.75°S`)
- **March 23 (`34.5°S–35.6°S` ±150 km):**
  - `MOD02QKM.A2014082.0400.061.2017309101608.hdf` (`04:00Z`, **60.09%** cloud, `40.0°S–25.0°S`)
  - `VNP02IMG.A2014082.0742.002.2021021095011.nc` (`07:42Z`, ~75.0% Aqua proxy, `40.0°S–31.25°S`)
  - `MYD02QKM.A2014082.0815.061.2018052095557.hdf` (`08:15Z`, 75.01% cloud, `40.0°S–29.75°S`)

---

## 4. Physical Detectability & Operational Takeaways

1. **No public sub-50 m debris-resolving optical/SAR imagery exists for March 8–26, 2014:** All sub-meter/meter-scale optical imagery from March 2014 (Airbus Pléiades-1A/1B, DigitalGlobe WorldView-2/GeoEye-1, Thaichote, Gaofen-1) and SAR (RADARSAT-2, TerraSAR-X) remains commercial/government-restricted — never released to open STAC/CMR/ASF catalogs.
2. **What IS testable in public 2014 data:** At `250 m` (MODIS), `275 m` (MISR 9-angle), and `375 m` (VIIRS I-bands), individual 1–5 m floating aircraft fragments are far below pixel resolution (`<0.01%` pixel fill). However, **kilometer-scale fuel/oil slicks** (on March 8–10, especially under sun-glint geometry in **MODIS `MOD02QKM`/`MYD02QKM` + MISR `MI1B2T`**) or **anomalous multi-hundred-meter surface foam/slicks** in cloud-free breaks are the only physically viable public-archive targets.
3. **Full machine-readable catalog:** All `355` 7th-Arc-intersecting MODIS/VIIRS granules (with timestamps, cloud cover, footprints, and direct URLs) are exported in `catalog_modis_viirs_7th_arc.csv` and `results.json`.
