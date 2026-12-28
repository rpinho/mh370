# MH370 vs. Coastal NOAA Multibeam: The 1 m vs. 100 m Bathymetry Resolution Gap

![MH370 vs Coastal NOAA Multibeam Bathymetry Resolution Gap](mh370_bathymetry_gap_pal256.png)

Why can an automated detector isolate previously uncharted shipwrecks off Key West (`54.4 m` deep) and in the West Straits of Mackinac (`31.0 m` deep) in hours of compute from public NOAA multibeam grids, while over `230,000 km^2` of deep-ocean searching along the Southern Indian Ocean 7th Arc (`~4,000 m` deep) has not located Malaysia Airlines Flight 370 (`63.73 m` long Boeing 777-200ER)?

This explainer grounds every acoustic formula, absorption integral, and empirical dataset number in our verified public repositories and has been independently red-teamed by both **`Claude Opus 5.6`** and **`GPT-6.3 Astra`**.

## Key Files

- [`REPORT.md`](REPORT.md): Full physics and primary-data comparison (four ocean-mapping regimes, beam-footprint geometry, depth-integrated Francois-Garrison absorption in seawater vs. freshwater, optical lidar / SWOT altimetry limits, and grounded receipts from our NOAA and MH370 audits).
- [`REFEREE_AUDIT.md`](REFEREE_AUDIT.md): Transparent log of independent cross-lab red-team findings from `Claude Opus 5.6` and `GPT-6.3 Astra`, and every numerical/terminological correction applied.
- [`mh370_bathymetry_gap_pal256.png`](mh370_bathymetry_gap_pal256.png): Lossless 256-color indexed Nature-style comparison infographic.

## Primary Repositories Cited

- Coastal NOAA multibeam & backscatter audit: [`rpinho/noaa-seabed-wreck-audit-2026`](https://github.com/rpinho/noaa-seabed-wreck-audit-2026) (DOI: [`10.5281/zenodo.25260357`](https://doi.org/10.5281/zenodo.25260357), coordinates strictly redacted).
- MH370 `359 km^2` S34-35 sonar coverage audit: [`rpinho/mh370-s34-35-sonar-gap-2026`](https://github.com/rpinho/mh370-s34-35-sonar-gap-2026) (DOI: [`10.5281/zenodo.25250624`](https://doi.org/10.5281/zenodo.25250624)).
- MH370 sonar re-pass & `5 m` mosaic detectability audit: [`rpinho/mh370-sonar-repass-2026`](https://github.com/rpinho/mh370-sonar-repass-2026) (DOI: [`10.5281/zenodo.25210436`](https://doi.org/10.5281/zenodo.25210436)).
- MH370 3D geometric side-scan visibility simulation: [`studies/20_fork_a_sonar_raytrace`](../studies/20_fork_a_sonar_raytrace/REPORT.md).

**Author:** Ricardo Pinho (ORCID: `0009-0006-2744-2599`, `@rpinho_sci`) · **License:** CC-BY-4.0.
