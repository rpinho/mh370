# One second of unobserved turning can change the survey result

**Four modeled water contacts move 1.71–1.74 km when a left bank lasts 59 seconds instead of 60.** At 60 seconds all four lie on visible Deep Tow imagery. At 59 seconds all four lie outside it, while remaining within a coarser reconstruction of past search coverage. At 54 seconds all four lie outside both. Each comparison keeps the flight through the last satellite transmission identical.

These four trajectories were deliberately selected for proximity to the imagery edge after seeing the initial results. No observation establishes that such a turn occurred. This is a counterexample to inferring search coverage from a transmission point. We identified no wreckage or verified omission in sonar inspection.

## Which motions survive?

Starting from the [143 tighter terminal fits](../terminalpressure/README.md), we tested five continuations with zero thrust. A one-second transition reduces the terminal angular rate to zero. Where applicable, recovery means a cubic change in descent angle followed by constant angle. Turns add a 25° bank with 12-second roll in and out in addition to the specified hold. All trajectories share the drag model from [the earlier power-off tests](../finalheight/REPORT.md).

| Continuation in varying weather | Passed out of 143 | Seconds after second burst | Visible imagery |
|---|---:|---:|---:|
| Continue steep descent | 0 | — | — |
| Recover in 30 s to 5.6° | 102 | 429–615 | 102 |
| Same recovery and left bank for 60 s | 102 | 421–603 | 102 |
| Same recovery and right bank for 60 s | 102 | 433–617 | 102 |
| Recover in 45 s to 7° | 7 | 399–402 | 7 |

All 402 rejected branches exceeded our assumed 330 knot calibrated airspeed limit. This constraint screens controlled flight. It cannot exclude a faster uncontrolled descent. The [failed rows](spatial.csv) record where the simulation stopped. Those coordinates are not water contacts. All passing routes require more than 88.557 seconds after the final message. They fail if the missing connection implies an earlier impact, an [unresolved assumption](../dynamics/REPORT.md).

A [later stress test](POST.md) recovered eight of twenty earlier-cutoff states using a 12-second pullout. None passed using 15, 18, 21 or 24 seconds. Those eight reached the sea in 253–256 seconds within the same speed and load screens. All [eight](quickmap.csv) fall on visible Deep Tow imagery. A prescribed pullout of this kind requires a coordinated change of lift. Its physical possibility under these equations does not establish that the aircraft or crew could execute it.

## How reliable is the overlay?

All [313 passing cases](mapped.csv) above are within the public Deep Tow visualization, its vector footprint and a historical ATSB reconstruction. None intersects the separately reconstructed Ocean Infinity envelopes for 2018 or the later search. The representations have common sources. Presence of a display pixel does not establish usable resolution, accepted line quality or analyst review.

At 72 points on a 1 km ring and 64 inside per trajectory, 18 of 42,568 samples had no visible display return. All were associated with four left turns. A [25 m lattice](adjacent_points.csv) near those cases finds the nearest apparently blank nodes 950–1,006 m away. Different sampling can move a case across a 1 km threshold. The empty region reaches the analysis boundary. It resembles a survey edge. It cannot be classified as an internal gap from this evidence.

We then [varied only the hold duration](BANK.md) on those four flights. The [36 outcomes](bankmap.csv) meet the same speed and load constraints. No sampled neighbor within 1 km of the 54-second cases appears on the visualization or historical ATSB polygon. Location sensitivity makes the original line files and accepted inspection records the decisive coverage checks. None of this selects a location for a vessel.

## Reproduce privately

Run `sh replay.sh` and then `sh stress.sh` in this folder alongside the other packages. Reference data and attribution are in [southmask](../southmask/README.md) and [seabed](../seabed/REPORT.md). The main calculation recovers all 143 starting states and tests the injected and scrambled cases for radio and display geometry. A frozen weather column with 0.5 and 0.25 second steps gave identical pass counts and at most 3.47 m displacement change. An independent adaptive integration with weather varying along each path changed four of 715 decisions, moving the surviving endpoints up to 469 m. The [comparison](comparison.csv) retains both outcomes. We prefer varying weather because wind shear and temperature can change over the modeled glides. Both approaches use the same NCEP fields and assumed aerodynamic coefficients. The varying-weather accounting of specific energy closed within 0.021 m of equivalent height on the primary runs. No probabilistic weights attach to this grid.
