# How the assumed wave direction reverses an apparent drift advantage

**The same six release disks give different rankings when waves are modeled separately.** In a 20° left-of-wind trial the southernmost disk had 78 approaches to Réunion against 11 at A with the [simple wind approximation](../flapreach/README.md). Using the reanalyzed wave field and turning only the extra component gave 88 against 220. To isolate the change, keeping the same 20° rotation of the whole leeway vector gave 88 against 20. Choices of both the wave model and which term rotates matter. None of these numbers establishes where the aircraft entered the water.

## What changed

[Google ARCO ERA5](https://github.com/google-research/arco-era5) supplies the Stokes drift velocity components from the Copernicus Climate Change Service ERA5 reanalysis. We extracted 510 consecutive midnight UTC samples from March 8 2014 through July 30 2015 inclusive. The 0.5° grid spans 30–122°E and 48°S–4°N. This is a processed subsample of reanalysis, not a direct observation of every wave. No endorsement by the European Commission or ECMWF is implied. [Dataset root](https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/.zmetadata) · [Prior ocean, wind and NOAA buoy sources](../indian_holdout/SOURCES.md) · [CSIRO II experiments](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf#page=17).

Add an extra 0.10 m/s directed 20° left of downwind to BRAN2023 currents and unrotated ERA5 surface Stokes drift. This tests an interpretation of the experiments, with the assumption that the rotated extra term persists offshore. Earlier flaperon and surface drifter modeling motivated the choices. Neither field validation of this combination for damaged flaperons nor unique identification of the extra term has been achieved. Real wave response depends on immersion and the wind, waves and currents are not independent. The grid can miss fronts, wind gusts, small islands and shore processes.

Approaches within 100 km by day 508 out of 4,096 per site. The same seed is used across scenarios except the second row. All six disk centers and primary numerical settings are the same as in flapreach. Northern and southern extremes refer only to the 313 hypothetical water contacts of the southern flight model.

| Model | A | SE | 12062 | 35.6°S | Southern extreme | Northern extreme |
|---|---:|---:|---:|---:|---:|---:|
| 20° extra only | 220 | 266 | 273 | 238 | 88 | 286 |
| New seed | 252 | 262 | 234 | 263 | 123 | 302 |
| 10° extra only | 268 | 221 | 256 | 249 | 4 | 74 |
| Rotate wave term too | 20 | 27 | 16 | 25 | 88 | 37 |
| No extra | 6 | 5 | 6 | 2 | 0 | 0 |

We used the BRAN nearest dry cell to stop simulated trajectories, with nearest valid wave values in wave-mask gaps. Zeroing those gaps leaves primary counts unchanged at 100 km. More seriously, 3,062 primary paths from the southernmost disk encountered a dry cell and 21 left the grid. Dry stops can precede or follow an approach. Fate after loss is unknown. See hits.csv for all 270,336 simulations including speed, weak-wind taper and time-step sensitivities. Approaches do not estimate beach recoveries or a location posterior.

## Does the wave model predict known drifters?

On 26 distinct undrogued NOAA buoys released hypothetically January 1 2015, the 30-day median current-plus-wave error was 194 km versus 218 km with current plus 1.2% wind. Only 12 of 26 improved. At 90 days the common valid subset had 24 tracks. Median errors were 466 and 685 km and 16 improved. Only one of 24 current-plus-wave tracks landed within 120 km of its measured endpoint. This is insufficient calibration for location ranking. Neither buoy test included the extra flaperon velocity. Buoys are an imperfect analogy and some measurements can influence reanalysis.

## Replay

Run `sh replay.sh` alongside indian_holdout and terminalfootprint or supply the absolute path of their parent. Requires a C compiler and the same Python environment as flapreach. A second integrator using SciPy, independent direction checks and reversed wave controls precede the analysis. All raw chunks are private local cache files in work/flapwave/raw. In the original checkout `PYTHONPATH=../../flight13102/lib python verify_raw.py ../raw` independently checks 1,023 file hashes and all cropped coordinates and values with numcodecs. For optional reacquisition run download.py in a fresh folder with zmeta.json. The source names in raw.sha256 append to the dataset root in download.py. Archive versions can change. No external distribution.
