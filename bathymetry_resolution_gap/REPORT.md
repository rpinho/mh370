# Why Coastal Multibeam Sonar Spots Shipwrecks While Deep Indian Ocean Bathymetry Hides a 64 m Airliner

**A Grounded Ocean-Acoustics & Primary-Data Comparison: NOAA Key West / Great Lakes Surveys vs. MH370 7th Arc**

**Author:** Ricardo Pinho (ORCID: `0009-0006-2744-2599`, `@rpinho_sci`)
**Cross-Lab Physics Audit:** Independently red-teamed by `Claude Opus 5.6` and `GPT-6.3 Astra` (all technical corrections integrated; full log in [`REFEREE_AUDIT.md`](REFEREE_AUDIT.md)).
**Primary Datasets:** `rpinho/noaa-seabed-wreck-audit-2026` (DOI: `10.5281/zenodo.25260357`), `rpinho/mh370/studies/20_fork_a_sonar_raytrace`, `rpinho/mh370-s34-35-sonar-gap-2026` (DOI: `10.5281/zenodo.25250624`), and `rpinho/mh370-sonar-repass-2026` (DOI: `10.5281/zenodo.25210436`).
**Coordinate Protection:** Exact WGS84 coordinates for unidentified coastal shipwrecks remain strictly redacted, matching `rpinho/noaa-seabed-wreck-audit-2026`.

---

## 1. The Core Paradox

Using archived public NOAA multibeam sonar grids, an automated detector can isolate previously uncharted shipwrecks off Key West and in the Great Lakes in a few hours of compute. Yet more than a decade of deep-ocean campaigns along the Southern Indian Ocean 7th Arc (120,000 km^2 in ATSB Phase 2 plus ~112,000 km^2 in Ocean Infinity's 2018 search) has not located Malaysia Airlines Flight 370 (a Boeing 777-200ER: `63.73 m` long, `60.93 m` wingspan, `6.2 m` fuselage width).

Part of the gap is search scope: scanning already-collected coastal grids for *any* wreck on a wreck-rich shelf is fundamentally different from hunting *one* specific fragmented aircraft across an uncertain abyssal search corridor. Even on pure sensor physics, however, scaling water depth by ~74x to 129x (`31-54 m` vs. `~4,000 m`) completely changes what sonar can resolve.

---

## 2. Four Regimes of Ocean Floor Mapping

| Regime / Instrument | Platform & Frequency | Typical Water Depth | Horizontal Footprint / Effective Resolution | Can It Resolve a 15-64 m Hull or Airliner? |
|---|---|---|---|---|
| **Satellite Radar Altimetry** (CryoSat-2 / Jason-2 / SWOT) | Orbital radar measuring sea-surface height anomalies (decimetres to metres over large seamounts) for indirect gravity inversion | Global (all depths) | Conventional nadir altimetry suppresses wavelengths `<14-16 km`; 1-yr SWOT gravity approaches `~8 km` | **No.** Detects km-scale seamounts and fracture zones, never an airliner or coastal wreck. |
| **Deep-Ocean Shipboard Hull Multibeam** (ATSB Phase 1: GA eCat `122551` bathymetry, `83922` backscatter; GMRT v4.5.1) | Surface ship hull, `12 kHz` & `30 kHz` (e.g., *Fugro Equator* EM302) | `3,500-5,500 m` along 7th Arc sector (illustrative `4,000 m`) | `61.1-96.0 m` nadir footprint for a `1.0 deg` beam (`69.8 m` at `4,000 m`); `25-200 m` optimal grids (`150 m` Phase-1 mosaic, `30 m` backscatter) | **No.** At `4,000 m`, a single nadir beam footprint (`69.8 m`) exceeds the `63.73 m` length of an intact Boeing 777-200ER. |
| **Coastal NOAA Multibeam Echosounder** (NOS hydrographic BAG surveys) | Surface survey launch, `200-400 kHz` (e.g., Kongsberg EM2040C at `300 kHz`) | `31.0 m` (West Straits of Mackinac) to `54.4 m` (Key West); up to `193.9 m` (Gulf of Maine) | `0.54 m` (`1.0 deg` at `31 m`) to `1.23 m` (`1.3 deg` EM2040C at `54.4 m`); `3.4 m` at `193.9 m`; `0.5-8.0 m` BAG grids | **Yes.** Resolves `15-37 m` hulls with multi-cell 3D relief (`+2.27` to `+3.55 m`) and strong acoustic backscatter contrast. |
| **Near-Bottom Deep-Tow / AUV Search Sonar** (ATSB Phase 2) | Deep-tow sleds & AUVs (`~100 m` altitude) carrying EdgeTech `75/410 kHz` side-scan + multibeam nadir infill, plus towed `60 kHz` SLH ProSAS-60 | `3,500-5,500 m` depth, flown `~100 m` above seabed | High-resolution native side-scan / coherent SAS imagery; published as `5 m` Geoscience Australia mosaic | **Conditionally yes** on gentle seabed, but vulnerable to steep-terrain acoustic shadows and coverage gaps. |

---

## 3. Why Depth Breaks Hull-Mounted Sonar (The Physics)

### 3.1 Beam-Footprint Geometry: `W = 2 * D * tan(theta / 2)`
A multibeam echosounder forms narrow angular beams (`theta ~ 0.5 deg to 1.5 deg`, set by acoustic wavelength and array aperture `theta ~ lambda / L`). At nadir over a flat seabed, the footprint width scales linearly with transducer-to-seabed range `D`:

- **West Straits of Mackinac (`D = 31.0 m`, `1.0 deg` reference beam):**
  `W = 2 * 31.0 * tan(0.5 deg) = 0.54 m`. A `15.4 x 5.6 m` wreck spans ~`8 x 3` grid cells in a `2.0 m` BAG grid.
- **Off Key West (`D = 54.4 m`, actual Kongsberg EM2040C `1.3 deg` beam at `300 kHz`):**
  `W = 2 * 54.4 * tan(0.65 deg) = 1.23 m` (`0.95 m` for a `1.0 deg` reference beam). A `37 x 16 m` hull-like target spans roughly `30 x 13` nominal beamwidths and ~`9 x 4` cells in a `4.0 m` BAG grid.
- **MH370 7th Arc (`D = 3,500-5,500 m`, `1.0 deg` beam):**
  At `D = 3,500 m`, `W = 61.1 m`; at `D = 4,000 m`, `W = 69.8 m`; at `D = 5,500 m`, `W = 96.0 m`.
- **Off-nadir expansion (steering angle `phi` from vertical):**
  Slant range grows as `R = D * sec(phi)`, so along-track width scales as `W_along ~ D * theta * sec(phi)` while across-track projection scales as `W_across ~ D * theta * sec^2(phi)`. At `phi = 60 deg` off-nadir and `D = 4,000 m` (`1.0 deg` beam), the footprint expands to **`~139.6 m` along-track x `~279.3 m` across-track** (even before array beam broadening).

Note that a sub-footprint object is *spatially unresolved*, not automatically undetectable if it has extreme backscatter contrast. However, at `69.8-279.3 m` footprint scale, an aircraft debris field cannot be resolved into recognizable hull geometry and blends into rocky abyssal roughness.

### 3.2 Depth-Integrated Seawater Absorption & Freshwater Contrast
Why not run a `300 kHz` coastal multibeam from a surface ship at `4,000 m` depth? Because seawater acoustic absorption increases steeply with frequency (boric acid, magnesium sulfate, and viscous relaxation; Francois-Garrison model). Integrating pressure-dependent absorption vertically through a `4,000 m` ocean column (`A_2way = 2 * integral_0^D alpha(f, z) dz`, illustrative deep-ocean profile `T = 4 C`, `S = 35`, pH `8.0`, `c = 1500 m/s`):

| Frequency | Surface `alpha` (`dB/km`) | At `4 km` `alpha` (`dB/km`) | Column Mean (`dB/km`) | Two-Way Loss (`8 km` path) | Operational Consequence |
|---|---:|---:|---:|---:|---|
| **300 kHz** (coastal multibeam) | `65.23` | `47.02` | `55.61` | **`444.84 dB`** | Bottom echo is operationally undetectable from the surface. |
| **30 kHz** (EM302 hull multibeam) | `7.46` | `4.26` | `5.75` | **`45.97 dB`** | Reaches full ocean depth (used on *Fugro Equator* in Phase 1). |
| **12 kHz** (deep-ocean multibeam) | `1.55` | `0.91` | `1.21` | **`9.65 dB`** | Standard full-ocean-depth mapping, but requires a ~`7 m` hull array for `1 deg` beams. |

Two site-specific contrasts matter:
1. **Warm Key West seawater (`20-25 C`, `S = 36`):** At `300 kHz`, absorption is even higher (~`104-122 dB/km`), yet at `54.4 m` depth (`108.8 m` round trip) two-way absorption is only **`~11-13 dB`**.
2. **Freshwater Great Lakes (`31.0 m` West Straits of Mackinac):** Freshwater lacks magnesium sulfate and boric-acid ionic relaxation, dropping `300 kHz` absorption to **`~28-36 dB/km`** (only **`~2 dB`** round trip at `31 m`).

### 3.3 Sound vs. Light (Why Wide-Area Deep Searches Require Acoustic Sonar)
Airborne optical bathymetric lidar (`532 nm` green laser) typically penetrates `~20-50 m` (up to `~60 m` in exceptionally clear coastal water). Satellite radar altimetry does not penetrate water; it infers seafloor gravity from sea-surface height undulations (upward continuation damps short wavelengths by `exp(-2*pi*D/lambda)`, limiting conventional altimetry to `~14-16 km` and SWOT to `~8 km`). Below `~50-60 m`, acoustic sonar is the only practical **wide-area** mapping method; optical cameras and laser scanners on ROVs/AUVs operate at abyssal depths only at meter-scale range once a target is already localized (as with AF447).

---

## 4. Grounded Receipts From Our Verified Audits

### 4.1 Coastal `0.5-8.0 m` NOAA Multibeam (`rpinho/noaa-seabed-wreck-audit-2026`, DOI `10.5281/zenodo.25260357`)
Across **38 public NOAA NCEI BAG tiles** (`19` NOS surveys, `2,731.99 km^2`, `0.5-8.0 m` resolution):
- **Off Key West (`NOAA H13428`, Target `H13428_4m_S004`):** `37 x 16 m` hull-like target at `-54.4 m` (`+3.55 m` relief, twin ~`100 m` Florida Current scour trenches, `2,400 m` from nearest charted ENC wreck). Paired `300 kHz` multibeam backscatter shows a strong acoustic contrast (**peak `+10.39 dB / +7.4 sigma`, mean `+5.20 dB`** on `R/V Benthos`; **peak `+8.82 dB / +4.7 sigma`, mean `+2.13 dB`** on `R/V Substantial`). Confirmed unidentified by NOAA FKNMS Maritime Archaeologist Matthew Lawrence (Dec 15, 2026). Note: strong backscatter alone does not establish hull material or intactness without visual inspection.
- **West Straits of Mackinac, Lake Michigan side (`NOAA H13252`, Target `H13252_200cm_C004`):** `15.4 x 5.6 m` twin-walled relief structure at `-31.0 m` (`+2.27 m` relief, `27.5 deg` 90th-percentile gridded perimeter slope, `2.0 m` grid, `2,093 m` from nearest charted ENC wreck). Uncharted on live NOAA ENC; matched to unidentified late-19th-century wooden sailing-craft fragment Site `20EM203` by State Maritime Archaeologist Wayne Lusardi, Michigan DNR (Dec 15, 2026).
- **Gulf of Maine / Outer Cape Cod (`NOAA E01428`, Target `E01428_1of1_A005`):** `36.2 x 16.3 m` hull-like feature at `-193.9 m` depth (`3.4 m` nominal `1 deg` footprint) with a `200 m+` scour wake.

### 4.2 Deep Indian Ocean MH370 Search (`rpinho/mh370`)
To recover near-seabed resolution at `3,500-5,500 m` depth along the Broken Ridge - Diamantina Escarpment rift system, ATSB Phase 2 towed deep-tow vehicles (`EdgeTech 75/410 kHz` side-scan, nominal `2,000 m` swath, generally `1,700 m` line spacing with `~15%` overlap, plus towed `60 kHz` ProSAS-60 and multibeam nadir-infill sonars) `~100 m` above the seafloor. Our verified audits isolate four distinct coverage and visibility constraints:

1. **Hull Bathymetry Coverage != Published Search Sonar (`mh370-s34-35-sonar-gap-2026`, DOI `10.5281/zenodo.25250624`):**
   At `34.3-34.9 deg S, 92.6-93.4 deg E` (south of Broken Ridge proper toward the Diamantina Zone), a **`359 km^2` lane (`L1`, 4-5 km wide x 84 km long)** is **`99.8%` covered** by Geoscience Australia's `30 m` hull multibeam backscatter (eCat `83922`), yet whole-L1 overview coverage in GA's four public `5 m` Phase-2 search GeoTIFFs is only **`1.5%` Deep Tow (edge), `0%` DHJ, `0%` Go Phoenix, and `0.16%` AUV** (AUV sub-region fractions `0.01%-0.21%`). Note: missing *published* 2014-17 imagery does not prove post-2017 campaigns missed the lane (post-2017 status is UNKNOWN in public records).
2. **Modeled Steep-Terrain Acoustic Shadows & Why Laterally Offset + Orthogonal Passes Matter (`studies/20_fork_a_sonar_raytrace`):**
   Using a discrete 3D geometric side-scan-only visibility model (`25 m` ray steps over `50 m` GMRT v4.5.1 bathymetry; simplified geometry omitting towfish multibeam nadir infill, refraction, and actual towfish tracks) across steep escarpment targets (`35-69 deg` slopes):
   - **Single-pass modeled side-scan (`040/220 deg T`, `1,400 m` spacing):** Leaves **`14.88%` (`8.28 km^2`)** of `MH370-H01` (`6.29%` terrain occlusion + `8.60%` side-scan nadir strip) and **`11.74%` (`4.35 km^2`)** of `MH370-H02` geometrically shadowed (`33.59%` and `24.31%` under a strict `0 deg` downward transducer horizon).
   - **Laterally offset (`700 m` shifted) dual-look passes:** Eliminates nadir gaps and one-sided shadows (a reciprocal pass on the *exact same* track would not), yet still leaves **`2.09%` (`1.16 km^2`)** of `MH370-H01` and **`1.04%` (`0.39 km^2`)** of `MH370-H02` as double-sided terrain traps. The largest connected blind pixel clusters reach **`~85,000 m^2`**, which is **`~0.71x`** the BEA-documented `600 x 200 m` (`120,000 m^2`) AF447 main wreckage zone.
   - **Orthogonal cross-lines (`130/310 deg T`):** In matched track-offset configurations, orthogonal infill cuts surviving modeled dual-look shadow by **`89.7%`** in `MH370-H01` and **`92.1%`** in `MH370-H02`.
3. **Bathymetry Grid-Resolution Sensitivity:**
   Coarse grids smear out steep slopes: modeled dual-look shadow in `MH370-H01` drops **`2.5x`** within GMRT (`2.09%` at `50 m` -> `0.85%` at `100 m`) and **`~9.5x`** against the `150 m` AusSeabed mosaic (`0.22%`). Note that `50 m` GMRT is finer than a `69.8 m` hull nadir footprint, so its micro-relief is interpolated/oversampled and serves as an illustrative geometric model rather than exact seafloor truth.
4. **Public `5 m` Mosaic != Native Sonar Detectability (`mh370-sonar-repass-2026`, DOI `10.5281/zenodo.25210436`):**
   Our automated detector did not flag even the two known 19th-century historic shipwrecks found during the 2014-17 search inside GA's downsampled `5 m` public mosaic. Public `5 m` tiles are valuable for auditing coverage, whereas target detection requires native high-resolution sonar imagery.

---

## 5. Summary

Scanning archived `0.5-4.0 m` NOAA coastal multibeam grids spots uncharted `15-37 m` wrecks off Key West (`54.4 m` deep, `1.23 m` EM2040C footprint, `~11-13 dB` two-way absorption) and in freshwater Lake Michigan (`31.0 m` deep, `0.54 m` reference footprint, `~2 dB` two-way absorption) in hours because the seabed is ~`74-129x` closer, high-frequency sound survives the round trip, and gentle shelves rarely trap acoustic beams behind cliffs. At `~4,000 m` along the Southern Indian Ocean 7th Arc, `300 kHz` surface sonar loses `~445 dB` two-way, `12-30 kHz` hull multibeam footprints (`~70 m` nadir, `~279 m` across-track at `60 deg`) exceed a Boeing 777-200ER, and near-bottom deep-tow/AUV searches over steep tectonic escarpments require laterally offset overlapping swaths, multibeam nadir infill, orthogonal cross-lines, and native high-resolution sonar review.
