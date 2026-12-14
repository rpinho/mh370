# Timing a historical buoy passage near Réunion

**Two buoy tracks account for every encounter across the 313 hypothetical water contacts. Neither came within 100 km in the test window.** This historical comparison cannot rank aircraft locations.

The reference interval was 508 days from 8 March 2014 to [flaperon recovery on 29 July 2015](https://www.atsb.gov.au/sites/default/files/media/5747317/ae2014054_mh370-definition_of_underwater_search_areas_3dec2015_update.pdf#page=22). Actual arrival could have occurred earlier. At each radius we started each buoy's clock on its first recorded visit within that radius of any modeled contact. An encounter means one six-hourly position within 300 km of 21.1°S, 55.5°E by day 508.

| Start radius | Unique IDs | All 508 days present | Observed encounter | Incomplete with no observed encounter |
|---|---:|---:|---:|---:|
| 50 km | 115 | 49 | 1 | 65 |
| 25 km | 85 | 33 | 2 | 51 |

- ID 132634 entered the 50 km region in November 2016 and reached the 300 km circle on day 390.25. Its track ends on day 392.25 at 260.46 km. Requiring complete follow-up would remove the only observed encounter in this sample.
- ID 300234066023030 entered the 50 km region on 5 September 2022 at 12 UTC and the 25 km region on 11 September at 00 UTC. The same encounter was 510.25 days after the first start and 504.75 after the second. Changing the clock alone changes the result.
- In both pooled samples, 15 began in February–April with a documented prior drogue loss. Only four had full follow-up and none showed an encounter. Each subset is selected after picking first entry.

The [cohort](cohort.csv) counts each ID once per radius. [Groups](groups.csv) restarts the clock separately per contact or pooled mode. For instance, 93 of 102 left-turn contacts have a 50 km encounter and none have a 25 km one. The 93 reuse the same buoy. Counts cannot be interpreted as independent route votes. A recorded position 300 km away does not imply beaching. Historical currents differ from March 2014. A drifter and [the actual flaperon](https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftii_final.pdf) respond differently to wind and waves.

## Reproduction

From this folder run `sh replay.sh` alongside drift, driftwide and terminalfootprint with NumPy and pyproj available. [Preregistered choices](PLAN.md). [NOAA six-hourly data](https://doi.org/10.25921/7ntx-z961) from the drift archive cover 112 IDs. [Query code](data.py) obtained the remaining three, archived in new0.csv.xz. All selected source rows match the full tracks. Checks include 477,881 fixes and the 313 origin counts for both radii. Fourteen IDs have gaps somewhere in their series. An initial check caught the failure of row offsets to measure time. Reindexing to UTC six-hour slots with a permanent gap test reduces the pooled 50 km complete count from 51 to 49. No gaps are interpolated. Spherical and ellipsoidal destination flags agree. The replay also tests 4,096 synthetic encounters, shifted controls and cutoffs.
