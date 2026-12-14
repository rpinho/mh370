# Five remote buoy controls

Private. See TEST5.md, frozen at fa476d7. On 8 March 2014 at 00 UTC, the five buoy starts were 517–699 km away from FD0078 (WGS84). They test regional drift skill. They cannot resolve which current product better represents an unmeasured local flow at FD0078.

At ten days the native daily BRAN2023 surface layer beat the earlier surface HYCOM trajectory for three of five buoys. BRAN beat staying still in three cases, HYCOM in one. On day 15 BRAN beat staying still twice. No prior day-15 HYCOM comparison is available in the paired table. Neither product warrants blanket preference. The instruments have different or uncertain drogue depths, the two products differ in their sampling and assimilation, and we have five starts. Wind and wave response are omitted.

Inputs in this directory come from the earlier work/amsa_search and buoy checks. fixes.csv and pred.csv cover the ICOADS trio, earlier.csv and gdp15.csv cover the GDP pair. first.csv pins the March BRAN fields beside this clone in ../validated. matched.csv distances are km except check_m, the separation in meters of the two integrations, at most 1.43 m. From the clone run ../../flaphold/env/bin/python -B five.py and shasum -a 256 -c FIVE.sha256. See IMAGERY.md for the separate test with wind.
