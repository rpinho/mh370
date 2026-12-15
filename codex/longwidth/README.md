# The earlier radio timings expose a fragile route fit

**29 of 51 trials fit the four hourly timings and the other main checks. None predicted an omitted timing within 29 microseconds.** Varying the route to match observations made a large difference. A model that passes once we include every measurement gives us little basis to pick a new location.

We took 17 positions 5 km apart on the [80 km line](../locationwidth/README.md). For each we ran the last part of the flight backwards in three wind reconstructions and computed its starting position and ground velocity at 00:10:59.928. These 51 states passed both final radio conventions. We then fitted the earlier ground track between a proposed position at 18:28:06 and that required state. Our assumptions and data follow the [earlier comparison](../earlierarc/REPORT.md), including a 20 minute final transition. The winds affect only the required arrival state here. The direction of travel, speeds and height are continuous at that join.

| Cruise assumptions | Largest hourly timing miss across each route, μs | Passes |
|---|---:|---:|
| Fixed speed and course | 202.6 to 287.3 | 0 / 51 |
| Course adjustment around 21:00 | 43.6 to 75.2 | 0 / 51 |
| Course and speed adjustment | 24.5 to 31.8 | 29 / 51 |

The last row passes for all 17 ERA5 cases and for offsets +15 through +40 km in both NCEP fields. The fit used timings and positions. The main screen checks the 23:14 call at its mean frequency. Requiring every individual reading to pass instead removes all 29 successes. They miss the worst reading by more than 7 Hz. The 29 readings in that call may share errors.

## Predicting a missing observation

In the last model we dropped each of four timing measurements in turn, refit and compared with the omitted reading. The absolute misses across all 51 trials were 110–131 μs at 19:41, 103–135 at 20:41, 54–69 at 21:41 and 57–76 at 22:41. All exceed 29 μs. The independent integration also missed the 0.1 m endpoint limit in one of 204 omission tests (−10 km ERA5 at 21:41, 0.135 m). Removing it leaves 203 timing failures. The complete 153 fits agreed to within 1 cm on endpoint closure.

With five route parameters and two endpoint constraints, only three adjustable directions remain for the four measurements. The omission exercise measures sensitivity to a missing constraint. The observations were already used in model development. There is no independent confirmation of the course adjustment, fuel state, flight controls or wind response. These are related simulations of one event. They do not exclude geographic locations.

[Fixed plan](PLAN.md) · [Terminal states](states.csv) · [Main fits](fit.csv) · [Omissions](hold.csv) · [Ranges](summary.txt)

Use Python 3.12 with NumPy, SciPy and PyProj plus a C++17 compiler. Run `sh replay.sh` with the sibling earlierarc, locationwidth and their dependencies available. The site field is signed distance in km and cal is the terminal weather field. A set of 4,096 synthetic joins checks timing geometry, air-to-ground conversion, closures and bad measurements before route fitting. An independent integrator and finite-difference frequency calculation check the fitted routes. The replay asserts the correct weather files are loaded from locationwidth. All positions and times are conditional.
