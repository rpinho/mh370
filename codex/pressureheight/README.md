# Does FL380 change the straight-route timing test?

**The looser timing fit at 37.75°S survives. The stricter one still fails everywhere on this grid.** The pressure at FL380 in the standard atmosphere is about 206.46 hPa. In the two weather fields that pressure occurs at roughly 12,272–12,277 m over the reported light. The earlier geometric calculation used 11,582 m. Following an approximate line of sight changes the proposed origin by 556–560 m. At 37.75°S the last range intersection moves about 560 m east to 88.8085°E at a height of 11,992 m.

| Treatment | R1 airspeed | R1 Mach | R2 airspeed | R2 Mach |
|---|---:|---:|---:|---:|
| Geometric baseline | 5 | 3 | 6 | 5 |
| Pressure altitude with original coordinates | 5 | 4 | 6 | 6 |
| Pressure altitude with shifted origin | 6 | 5 | 7 | 7 |

Counts give how many of 91 trial latitudes put all five intermediate residuals within 58 μs. At 37.75°S shifted-origin residual maxima are 53.0–53.3 μs. No tested path puts all five within 29 μs. The wider criterion has no joint significance interpretation.

## Limits and replay

The [reported fitted source](../ulich36/README.md) and FL380 position define a straight ECEF ray if the latter was interpreted as 38,000 geometric feet. We cannot tell whether the original authors had already corrected for weather. Hence both the fixed and shifted origins. NCEP R1 and R2 share observations. We use log-pressure interpolation of temperature, winds and geopotential height, spherical conversion to geometric height with radius 6,356,766 m, and ignore geoid undulation and local gravity changes. Vertical speed is omitted from the horizontal wind triangle. The crossing assumes continued cruise, with no descent, fuel, Doppler or pre-light constraints. This is a conditional sensitivity check. Nothing here establishes that the light came from the aircraft.

Run `sh replay.sh` within the private MH370 bundle. This reuses [lightwind](../lightwind/README.md) geometry, satellite data and stored weather fields. Four thousand ninety-six injections per weather product matched inverse pressure with maximum error below 2×10⁻¹³ hPa. Zero scrambled pairings matched within 10⁻⁷ hPa. Both quadratures agree on every 58 μs decision. The geometric baseline reproduces the earlier maxima within 10⁻⁵ μs. See [results](results.csv) for the full grid. Speeds are true knots or Mach and heights are in meters.
