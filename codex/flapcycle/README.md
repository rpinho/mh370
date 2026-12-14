# Five short GPS drift checks south of Réunion

One Argo instrument surfaced five times near Réunion. The daily ocean model and the higher-frequency model each did better at the true times than at all ten nearby time shifts. **Both missed the float by slightly more than simply leaving it in place.** The timing result weakened when we exchanged dates across the month. No forecast of beach contact or MH370 location follows.

## Observations

[Delayed trajectory](https://data-argo.ifremer.fr/dac/aoml/1901793/1901793_Dtraj.nc) and [real-time counterpart](https://data-argo.ifremer.fr/dac/aoml/1901793/1901793_Rtraj.nc). The [archive search](../../flapislandargo/src/README.md) identified ten GPS fixes, 60.75–83.96 km from the chosen island center. The two versions have identical coordinates. Five surface intervals in June–July 2015, each 596–959 seconds. Each measured vector is the WGS84 offset divided by elapsed seconds. Do not link across dives. The last surface interval on July 25 covers only 135 m. Read PLAN.md for the comparison frozen after inspection of positions but before model extraction.

## Forecasts and controls

| Current | Mean vector error, m/s | Mean distance error, m | Intervals better than stationary | Date assignments as good or better |
|---|---:|---:|---:|---:|
| Stationary | 0.212 | 160 | — | — |
| BRAN2023 at 2.5 m | 0.231 | 172 | 2/5 | 57/120 |
| HYCOM at 0 m | 0.225 | 170 | 3/5 | 30/120 |
| HYCOM at 2 m | 0.233 | 175 | 3/5 | 40/120 |
| HYCOM at 4 m | 0.236 | 177 | 3/5 | 45/120 |

One-step interpolation at the initial position and time midpoint, full corner support. The coarsened BRAN field loses cycle 26 and cannot be compared across all five. The date control exchanges timestamps, holding locations and measured velocities fixed. It includes the identity. Neither that exchange nor ±1–5 day shifts give calibrated probabilities. The five dates are from the same platform with similar observation times. Windage, assimilation and tides are potential confounders.

[BRAN](https://thredds.nci.org.au/thredds/catalog/gb6/BRAN/BRAN2023/daily/catalog.html) June and July original fields in sibling caches. [HYCOM](https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2015.html) uses actual timestamps including six-hour gaps. urls.csv records exact subset queries. The daily [Stokes drift](../../flapwave/src/README.md) sensitivity gives 0.214 and 0.216 m/s for BRAN and surface HYCOM respectively. Also tested 0.5% and 1.2% of [wind](../../flapwindqc/src/README.md), using the six-hour valid-time adjustment. Additional terms illustrate sensitivity only. These terms are not measured leeway of this float. The conclusion relative to stationary changes if we omit individual episodes. summary.csv adds hypothetical 0–60 m independent Gaussian error per endpoint coordinate over 8,192 draws. No GPS error distribution is assumed known.

Run sh replay.sh from a fresh sibling clone. compare.py checks inferred vector magnitudes and timing against both trajectory exports. stress.py checks the interpolation with explicit corner weights at 4,096 points per field, scrambled controls, time shifts and location sensitivity. control.py checks geodesic endpoints, vector order and permutations. The distance errors in the table use velocity error times duration and agree with geodesic distances within 1 mm.

## Additional tidal sensitivity

The [HAMTIDE reconstruction](../../flaptidal/src/README.md) was obtained independently of the current forecasts. Adding its depth-averaged tidal velocity gives 0.229 m/s error in BRAN and 0.237 m/s in surface HYCOM. Adding both the tidal and Stokes terms gives 0.216 and 0.227. The intentionally incorrect reversed-phase tide plus Stokes term scores slightly better than stationary for BRAN, 0.210. The small sample cannot reliably discriminate forcing conventions. These are diagnostic additions, with potential double counting and vertical differences. No coefficients fitted to the five events.
