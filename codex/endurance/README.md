# Does 510 knots require a lower flight level?

**At the published true airspeed, the standard-day argument for dropping from FL350 to FL300 changes in warmer air.** At FL350, 510 knots corresponds to Mach 0.885 in standard conditions. At 18 UTC on March 7 the local reanalyses instead give Mach 0.865–0.867 at six peninsula grid points, below the cited 0.87 limit. This diagnostic followed the original temperature test.

Holding ground speed fixed gives a more complicated answer. Subtracting local wind vectors from a hypothetical 523-knot ground track at four bearings yields 15 of 48 FL350 cases above Mach 0.87. At FL300 none exceeds the limit, though some cases still exceed the endurance table's Mach range. The bearings are stress cases for the westbound turn. These comparisons cannot establish altitude.

## The two points outside the table

[Boeing Appendix 1.6E, pp. 3–6](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%201%20-%207%20Appendices%201.1A%20to1.9A/Appendix-1.6E-Aircraft-Performance-Analysis-MH370-%289M-MRO%29.pdf#page=5) specifies a standard day, radar-derived ground speeds and winds applied before calculating TAS. The reported 510 and 502 knots are true airspeeds in that model. Its corresponding tailwinds of 13 and 14 knots imply about 523 and 516 knots along track. The speed and Mach pairs imply air temperatures within 0.22 K of standard. The Mach column is derived. The final ACARS temperature near FL350 was −43.8 °C versus a standard −54.34 °C. Both reanalyses at a rough comparison location give −44.86 °C.

At FL300, 300.90 hPa, the warm air implies lower Mach at fixed TAS. Converting back to standard-day knots at that Mach gives these values.

| Segment | Published TAS | Local temperature K | Local Mach | Standard-day speed at same Mach |
|---|---:|---:|---:|---:|
| 3 | 510 | 241.97–242.96 | 0.840–0.841 | 494.82–495.84 |
| 4 | 502 | 242.17–243.07 | 0.826–0.828 | 486.95–487.85 |

Both fall below the 500-knot edge at all 168 surrounding grid times, conditional on preserving TAS. The original Boeing standard-day calibration still extrapolates. Preserving the printed Mach instead increases TAS and conflicts with the assumed ground speed and winds. A second check finds 173.5 nautical miles divided by 20 minutes 53 seconds in segment 4 gives 498.48 knots. This differs from both the 516 knots implied by TAS and wind and the 510.29 knots obtained from 0.34 printed hours. Distance, clock and track interpretation need independent reconciliation.

## Consequences for fuel

In the [central temperature cases](output.csv), starting at 43,800 kg, holding TAS fixed and applying the original Boeing-calibrated multiplier forward, the two weather products leave **308–314 kg more fuel at the first arc** for the cubic law and **751–764 kg more** for the smooth law. These differences compare against a model output of 73,908 lb. Actual fuel remains unknown.

Refitting the multiplier to force the warmer-air prediction back to the old standard-day ending stock gives zero of eight subsequent passes for either method, versus eight of eight using standard-day calibration. This mixes assumptions. These results demonstrate sensitivity to whether the earlier modeled stock is held constant. They supply no grounds for excluding a route. A better test would fit a continuous radar track, wind, pressure altitude and fuel together.

## Inputs and checks

Run `sh replay.sh` with Python 3.10 or newer. [Plan](PLAN.md), [clock addition](CLOCK.md), [wind addition](WIND.md), [numeric results](result.txt). Frozen [NOAA R1](https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis/pressure/air.2014.nc.html) and [R2](https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis2/pressure/air.2014.nc.html) subsets use log-pressure interpolation at ISA pressure altitudes. The products share underlying observations. Optional get.sh and wind.sh record requests for temperature and wind. The peninsula sample uses 5 and 7.5°N by 100, 102.5 and 105°E. Segment 4 shifts five degrees west. Weather sensitivity covers 2.5–10°N, 92.5–107.5°E at 12, 18 and 00 UTC. These are approximate regions from Figure 2. Central fuel scenarios use illustrative grid selections in run.py at 18 UTC. The clock check assumes along-track wind. No individual track has been verified.

The calculation reuses the [exact mass propagator and frozen inputs](../anchor_ref/README.md). Rates receive the square-root temperature correction at fixed Mach. Both standard-day stocks reproduce to 0.1 kg. All 4,096 injected temperatures round-trip and no shuffled Mach matches the planted temperature. The local reference PDF SHA-256 was 451226f436f3e99bd72d1bc0d31b381167d39fb0888da49f9bc62a762945e69e.
