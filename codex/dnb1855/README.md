# The original low-light scan resolves the neighboring pixel

**A bright sample and a weaker neighbor occur in the same satellite scan.** The two samples are more conspicuous locally than any comparison pair in this analysis. The weaker one misses the threshold set before opening the radiance array. This supports an unusual image feature. It cannot establish motion, size, altitude, source class or an association with MH370.

![Measured light and the comparison nights](native.png)

NASA's [Suomi NPP data](https://doi.org/10.5067/VIIRS/VNP02DNB.002) place the nearest sample center 7.74 m from the [reported coordinates](https://mh370map.com/news/mh370-satellite-light-1855-sumatra), which were already known. That agreement is expected if the coordinates came from the same dataset. Sampling intervals are hundreds of metres. The [geolocation](https://doi.org/10.5067/VIIRS/VNP03DNB.002) gives a 37.40° viewing zenith and azimuth 98.23°. Scan 54 has Earth-view midpoint 2014-03-07 18:55:37.341 UTC. This is a scan timestamp, with no claim of exact sample timing.

| Zero-based row and column | Radiance, nW/cm²/sr | Excess divided by local scatter |
|---|---:|---:|
| 873, 1310 | 0.98939 | 11.67 |
| 874, 1310 | 0.54776 | 4.55 |

Both are in the same column on adjacent detector rows within the same 16-row scan. Their centers are 754.4 m apart. Both radiance and geolocation quality fields are zero. The state field 6 denotes electronics side and night mode. These are simultaneous spatial samples for the purposes of this test. Treating them as two temporal observations to infer speed would be unjustified. A single unresolved light spreading across detector rows is one possibility.

The 159 valid samples at 3–6 km gave median 0.26582 and 1.4826 times median absolute deviation 0.06198. The [preselected cutoff](CRITERIA.md) was five such units for **both** pixels. The edge pair passed three and failed five and eight. Four choices of annulus give the weaker value 4.35–4.92 units. A detector-only subset at 5–10 km raises that to 7.59 on just 14 reference samples, whereas 114 at 10–20 km give 4.57. These scores have no Gaussian interpretation.

## Comparison and selection

The maximum pair statistic at 16,700 valid centers 10–55 km away was 3.081. None matched the central pair. This held on the 664-center sparse grid, at 1,050 same-detector positions and in a 7-column strip. Overlapping apertures and correlated detector noise invalidate independent-trial calculations. The [17 other nights](dates.csv) gave maximum local peak 1.918 and edge pair 1.576 in the 1 km test. Absolute backgrounds differ substantially. Dates use the available thermal comparison nights, with no claim of complete temporal sampling. The calculation does not account for the area originally searched to identify this feature.

[The display check](../vbd_ref/README.md) had lost the second sample in remapping. [The native test](result.txt) uses original NASA Collection 2 NetCDF values. Run `sh replay.sh` with NumPy, SciPy and pyproj beside the other private studies. Optionally pass the original cache path to check 6,378,750 array values using h5py. [File hashes](files.json) cover 36 NASA input files. The UTC conversion subtracts eight leap seconds since the start of 1993 and was cross-checked with Astropy. The independent pair enumeration and spherical distance test agree. All 4,096 planted edge pairs passed, and diagonal-only pairs failed the edge criterion. [NASA VIIRS data guide](https://oceancolor.gsfc.nasa.gov/resources/docs/technical/VIIRS_Level-1_DataProductUsersGuide.pdf). Matplotlib regenerates the figure with draw.py. Private analysis.
