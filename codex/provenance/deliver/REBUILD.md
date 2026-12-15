# Rebuild from public data

The per-site analysis needs only the compact inputs in this folder. To refresh them, work on a copy. The historical files are large. The scripts constrain downloads by byte range. The filenames correspond to G for GEBCO elevation, T for GEBCO type, S for SRTM15+ source ID, B for SRTM15+ base depth. The 19–26 suffixes indicate grid year for GEBCO and the 24, 27 suffixes indicate versions 2.4 and 2.7 for SRTM15+. The T20, T22, T25 extracts are deliberately restricted to the southern 72 rows covering the three largest patches. [SRTM15+ repository](https://topex.ucsd.edu/pub/srtm15_plus/) · [GEBCO data archive](https://data.ceda.ac.uk/bodc/gebco/global/)

Install h5py, Pillow and Shapely alongside the analysis packages. The original Phase 1 source in the sibling records folder must have been downloaded via its fetch.py. The sibling north folder must contain its replayed areas.geojson. Live files and reference maps can change. On this run the Site 1 feature was number 6 (zero-based). Verify its name on any refresh.

```sh
python3 subsets.py G25 G26 T19 T26 S24 S27 B27
python3 south.py
python3 preview.py
python3 reference.py
python3 register.py
python3 checks.py
python3 bag.py
python3 raw.py
python3 audit.py
python3 verify.py
```

The public register query uses a regional bounding box. The saved table retains CC BY 4.0 features only, including zero-hit features because a bounding-box query returns overlapping envelopes. The table is not a complete inventory. The CSIRO product is the 200 m Broken Ridge BAG (SHA-256 e83ad30f57c07e39e65f6b9d5f279c0a65e6c89cfc8f79ebdeafd080cef0edba), EPSG:3395 from embedded XML. At its reported origin 10127200, −4292200, the lower-left 1,400 by 1,500 nodes encompass the intersection. None has a negative elevation. Positive no-data codes were discarded. This is a failed depth cross-check, not proof that the vessel did not transit.

The [GEBCO grid](https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid) is a compilation, with measured, modelled and interpolated data. Rights in the underlying third-party contributions remain with the providers. The SRTM15+ source key at [UCSD](https://topex.ucsd.edu/pub/srtm15_plus/sid_filelist_metadata.txt.V2.4) is version 2.4. Its grid is checked directly instead of assuming that source codes are stable across versions.
