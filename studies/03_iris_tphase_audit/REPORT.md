# MH370 IRIS/FDSN Broadband Seismic & Ocean T-Phase Audit (2014-03-08 00:00–01:30 UTC)

## 1. Executive Summary
We queried public **IRIS/EarthScope FDSN Web Services** for real continuous broadband seismic waveforms (`BHZ`, `HHZ`) recorded across Western Australia and Indian Ocean island stations on **2014-03-07 23:30:00 UTC to 2014-03-08 01:30:00 UTC** (30-minute pre-impact noise baseline + 90-minute search window spanning the `00:19:37 UTC` final 7th Arc satellite handshake).

- **Data Retrieved:** **14 of 15** targeted broadband channels achieved **100.0% continuous coverage** (8 Western Australia channels + 6 Indian Ocean island stations: `II.COCO`, `II.DGAR`, `G.PAF`, `G.CRZF`, `G.RER`, `G.RODM`; only `AU.RKGY.--.HHZ` returned HTTP 204 No Data).
- **Forensic Sensor Artifact Identified & Resolved:** Surface channel `IU.MBWA.10.BHZ` (Marble Bar, WA) exhibited periodic `~18.5`-minute instrumental/mass-recentering spikes (`SNR 1,700–33,780` at `00:09:06`, `00:27:26`, `00:46:18`, `01:04:36`, `01:23:09 UTC`). Cross-checking the co-located 102 m borehole seismometer (`IU.MBWA.00.BHZ`) confirmed complete silence (`STA/LTA = 1.02–1.78`) at all five timestamps; `IU.MBWA.00.BHZ` was therefore used as the clean Marble Bar station in the final 14-station audit.
- **Detection Verdict — CLEAN MULTI-STATION NULL:**
  - **0 uncatalogued triggers** in the body-wave band (`0.5–2.0 Hz` and `1.0–2.5 Hz`) or primary ocean T-phase band (`1.0–5.0 Hz`) inside the 7th Arc (`25°S–40°S`) arrival windows across all 14 clean stations.
  - Only **2 unconfirmed single-station high-frequency (`2–10 Hz`) transients** fell inside a T-phase window (`AU.BLDU` at `00:37:33 UTC`, `STA/LTA = 7.03`, absent at nearby `AU.MUN`, `AU.MORW`, `IU.NWAO`; and borderline `II.COCO` at `00:52:42 UTC`, `STA/LTA = 3.64`, absent at all 13 other stations).
  - **14-station coherent 7th-Arc grid-search stacks** (`25°S–40°S`, origin `00:19:00–00:25:00 UTC`) yielded peak mean STA/LTA stacks **below** the pre-impact baseline noise maxima for both **P-waves** (`1.289` vs. null max `1.400`, `0` stations `>= 3.0`) and **T-phases** (`1.225` vs. null max `1.306`, `1` station `>= 3.0`).
- **Quantitative 5σ Impact-Energy Upper Bounds (vs. Boeing 777-200ER KE ≈ 1.05–2.37 metric tons TNT at 200–300 m/s):**
  - **Body-wave P-wave (`1.0–2.5 Hz`):** Tightest station `AU.MORW` (`mb_min = 3.77`, `AU.BLDU = 3.79`, `IU.NWAO = 4.02`) rules out any well-coupled underwater explosion **≥ 492 metric tons TNT** (or air-water surface impact **≥ 9,836 metric tons TNT** at 5% relative seismic coupling) — confirming that broadband body-wave seismology at `2,200+ km` cannot detect a conventional B777 ocean impact, while ruling out any anomalous multi-kiloton explosive event.
  - **Ocean T-phase (`1.0–5.0 Hz`) at direct volcanic-island receivers:** Tightest island stations `G.RER` (La Réunion) and `G.PAF` (Kerguelen, `2,388 km`, `SL_min = 241.5 dB re 1 µPa @ 1 m`) rule out any well-coupled underwater SOFAR source **≥ 245–278 kg TNT** (`0.24–0.28 metric tons TNT`), or a surface water impact with `0.1%` SOFAR acoustic coupling efficiency **≥ 12.2–13.9 metric tons TNT** (~5–13× a B777 kinetic impact).
  - **Inland WA craton stations (`AU.MEEK`, `AU.BLDU`, `AU.MORW`, `IU.NWAO`):** While quieter (`v_rms = 6.9–12.5 nm/s`, nominal direct-slope limit `2.7–10.3 kg TNT` underwater), they sit `150–400 km` inland behind the broad Western Australian continental shelf, which attenuates oceanic T-phases by `20–40 dB` (`100–10,000×` in energy), leaving island stations (`G.PAF`, `G.RER`, `II.DGAR`, `II.COCO`) as the physically decisive T-phase constraints.

---

## 2. Dataset & 7th Arc Travel-Time Geometry
All waveforms and StationXML instrument responses were downloaded from EarthScope/IRIS (`fetch_data.py`), detrended, tapered, and deconvolved to true physical ground velocity (`m/s`). Twenty-three global earthquakes (`M >= 2.0`, `2014-03-07 22:30` to `2014-03-08 02:00 UTC`) were retrieved from USGS ComCat (`data/usgs_comcat.csv`), including regional `M4.1` Kroya, Indonesia (`23:52:18.6 UTC`, `usc000nbj9`), `M4.5` Argentina (`00:07:36.3 UTC`, `usc000n58z`), `M4.4` West Chile Rise (`00:44:08.4 UTC`, `usc000nnpt`), and `M4.1` Tobelo, Indonesia (`01:13:09.8 UTC`, `usc000nnpm`).

Exact WGS84 geodesic distances were computed from 31 waypoints along the eastern Indian Ocean 7th Arc (`25.0°S–40.0°S`, `42.91°` geocentric radius from Inmarsat 3F1 sub-satellite point `-1.64°S, 64.53°E`, anchored to `-35.6°S, 92.8°E`). Travel-time windows from `00:19:37 UTC` (including `+0 to +180 s` descent uncertainty and velocity margin) are tabulated below:

| Station | Region | Dist to 35.6°S (km) | P-wave Window (8.0 km/s) | T-phase Window (1.48 km/s) | Max STA/LTA P (0.5–2 Hz) | Max STA/LTA T (1–5 Hz) | Max STA/LTA T (2–10 Hz) | 5σ `mb_min` (1–2.5 Hz) | 5σ T-phase UW TNT (kg) |
|---|---|---:|---|---|---:|---:|---:|---:|---:|
| `AU.MUN.--.BHZ` | WA-SW (Mundaring) | 2,200 | 00:22:38–00:29:03 | 00:38:08–00:57:40 | 2.29 | 1.82 | 1.66 | 3.99 | 10.1* |
| `IU.NWAO.00.BHZ` | WA-SW (Narrogin BH) | 2,264 | 00:22:57–00:28:53 | 00:39:49–00:56:47 | 2.69 | 2.02 | 3.01 | 4.02 | 10.3* |
| `IU.NWAO.10.BHZ` | WA-SW (Narrogin Surf) | 2,264 | 00:22:57–00:28:53 | 00:39:49–00:56:47 | 2.71 | 1.91 | 2.00 | 4.03 | 10.7* |
| `AU.BLDU.--.BHZ` | WA-SW (Ballidu) | 2,293 | 00:22:32–00:29:28 | 00:37:37–00:59:55 | 2.36 | 2.50 | **7.03** (local) | 3.79 | 3.2* |
| `AU.MORW.--.BHZ` | WA-W (Morawa) | 2,298 | 00:22:14–00:29:47 | 00:36:00–01:01:36 | 2.67 | 1.80 | 3.49 | **3.77** | 4.9* |
| `G.PAF.00.BHZ` | IO-SW (Kerguelen Is.) | 2,388 | 00:22:47–00:30:27 | 00:38:57–01:05:13 | 2.71 | 1.75 | 1.61 | 4.82 | **278.2** |
| `AU.GIRL.--.BHZ` | WA-NW (Giralia) | 2,523 | 00:21:54–00:31:07 | 00:34:14–01:08:50 | 2.35 | 2.08 | 1.37 | 4.93 | 303.4* |
| `II.COCO.10.BHZ` | IO-North (Cocos Is.) | 2,625 | 00:22:11–00:30:11 | 00:35:46–01:03:49 | 2.80 | 3.24 | **3.64** (local) | 5.19 | 1,625.4 |
| `AU.MEEK.--.BHZ` | WA-W (Meekatharra) | 2,645 | 00:22:43–00:30:40 | 00:38:38–01:06:22 | 2.35 | 1.99 | 1.59 | 3.97 | 2.7* |
| `IU.MBWA.00.BHZ` | WA-NW (Marble Bar BH) | 3,071 | 00:23:03–00:31:53 | 00:40:23–01:12:59 | 2.57 | 1.63 | 1.78 | 4.16 | 3.8* |
| `G.RODM.00.BHZ` | IO-WNW (Rodrigues Is.) | 3,370 | 00:26:07–00:30:56 | 00:57:04–01:07:50 | 2.71 | 1.76 | 1.65 | 5.66 | 2,094.3 |
| `G.CRZF.10.BHZ` | IO-WSW (Crozet Is.) | 3,601 | 00:25:02–00:32:30 | 00:51:10–01:16:17 | 2.23 | 2.51 | 3.23 | 5.44 | 2,740.3 |
| `II.DGAR.10.BHZ` | IO-NW (Diego Garcia) | 3,748 | 00:26:12–00:32:10 | 00:57:32–01:14:27 | 2.79 | 1.45 | 2.45 | 5.22 | 485.6 |
| `G.RER.00.BHZ` | IO-WNW (La Réunion) | 3,938 | 00:27:06–00:32:20 | 01:02:23–01:15:23 | 2.30 | 1.66 | 1.46 | 5.12 | **244.5** |

*\*Nominal direct-slope T-phase value; inland Western Australia craton stations suffer 20–40 dB continental-shelf T-phase attenuation, so island stations (`G.PAF`, `G.RER`, `II.DGAR`, `II.COCO`) provide the physically valid T-phase bounds.*

---

## 3. Diagnostic Figures
- **Multi-station 1–5 Hz Record Section:** [fig1_iris_tphase_record_section.png](figures/fig1_iris_tphase_record_section.png)
- **5σ Impact-Energy Upper Bounds:** [fig2_impact_energy_upper_limits.png](figures/fig2_impact_energy_upper_limits.png)

---

## 4. Reproducibility & Verification
All scripts, local data, and automated tests are contained in ``:
- [fetch_data.py](fetch_data.py) — downloads real IRIS/EarthScope MiniSEED + StationXML + USGS ComCat catalog.
- [analyze_tphase.py](analyze_tphase.py) — response removal, multi-band STA/LTA, spectrogram scan, IASP91/SOFAR USGS cross-matching, 14-station 7th-Arc stacking, upper-limit calculations, and plotting.
- [test_audit.py](test_audit.py) — pytest verification suite (including synthetic 3-Hz T-phase injection recovery on real `IU.NWAO.00.BHZ` data).
- [results.json](results.json) — complete machine-readable audit output.
