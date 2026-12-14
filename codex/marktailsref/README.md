# Signed displacement in the RAT glide simulation

**The normal projection alone misses substantial horizontal motion.** The original positive-bank sample has a median outward projection of 11.91 nautical miles and a median endpoint distance of 30.50 NM. The opposite bank has a similar median projection but a 44.81 NM median endpoint distance. The model's projection answers a local strip-width question. A two-dimensional endpoint requires the signed tangent as well.

## Recovered outputs

[paired.csv](paired.csv) contains every original draw and its opposite-bank partner, indexed by zero-based draw number and signed bank. Positions, headings and distances belong to the same trajectory in each row. Azimuth increases clockwise from north. With east and north displacement E and N, the normal at azimuth A is E sin A + N cos A. The positive tangent at A + 90° is E cos A − N sin A, toward the southwest at these sites. The opposite convention is included as along_ne_nm. A magnitude recovered by square root would lose this sign.

| Bank | Rows | Outward NM | SW tangent NM | Endpoint distance NM |
|---|---:|---:|---:|---:|
| Original positive | 150 | 0.33 / 11.91 / 95.73 | 4.51 / 21.79 / 56.54 | 7.80 / 30.50 / 99.87 |
| Mirrored negative | 150 | −0.88 / 11.60 / 94.51 | −73.60 / −35.82 / −17.69 | 19.78 / 44.81 / 102.75 |
| Equal signs | 300 | −0.22 / 11.68 / 95.59 | −68.21 / −7.78 / 53.69 | 8.80 / 37.89 / 101.51 |

Entries are 5th, 50th and 95th percentiles. Equal signs are a sensitivity scenario involving 150 independent input draws. No probability for either bank sign is inferred. The paired median separation between opposite-bank endpoints is 54.92 NM. The 25 NM strip around the local tangent contains 195 endpoints, while the 25 NM disk around each start contains 84. Of the 129 endpoints with absolute normal projection ≤10 NM, just 16 are within 10 NM of the start. Median absolute tangent among those 129 is 26.01 NM, maximum 63.87 NM.

For example, original draw 28 projects 8.97 NM outward and 54.40 NM southwest, for 55.13 NM endpoint distance. Its initial azimuth is 122°, terminal air heading 349.78° and terminal ground track 348.06°. heading_deg records the final model air-velocity azimuth modulo 360°. turn_deg is the unwrapped change and ground_track_deg includes terminal wind. In 99 of 300 runs the absolute net heading change reaches at least 360°. Endpoint distance omits intervening path length.

## Paired and geographic controls

Across and tangent have a pooled Pearson correlation of only 0.030. Shuffling tangent **pairs** across draws within site, keeping both signs together, increases median endpoint distance from 37.89 to 45.83 NM. The central 95% interval across 8,192 shuffles is 43.14–48.74 NM. None yielded a median as low as observed. This is evidence of dependence within the simulator, so independent draws from the two marginals change the distribution.

[crossed.csv](crossed.csv) uses 100 fresh inputs drawn with seed 129781. Each input runs at all six source locations and both signs. Altitude, Mach, aircraft parameters, target CAS and absolute bank are matched. The local atmospheric profile, initial true airspeed at that Mach and source azimuth vary together.

| Site | 20°S | 25°S | 30°S | 34°S | 38°S | 40°S |
|---|---:|---:|---:|---:|---:|---:|
| Mean outward NM | 24.44 | 25.03 | 28.91 | 25.50 | 26.43 | 26.12 |
| Mean SW NM | 1.46 | −1.76 | −6.82 | −8.75 | −12.12 | −14.02 |

The mean signed tangent shift from 20°S to 40°S is −15.48 NM. Resampling complete input blocks gives a 95% Monte Carlo interval of −15.87 to −15.11 NM. The mean slope is +0.771 NM per degree north. Permuting the six site labels independently inside each draw gave a central 95% interval of −0.067 to +0.069 across 8,192 trials. In [calm.csv](calm.csv), setting winds and shear to zero at both end sites while retaining local pressure and temperature makes the sign-balanced mean tangent vanish within 4 × 10⁻¹³ NM. This isolates wind-dependent asymmetry under this design. There are only six fixed profiles at one time. The slope describes those profiles and headings jointly. It provides no independent geographic likelihood for the aircraft.

## Reproduction and limits

The source is the private mh370_end_of_flight_energy checkout at 0278efc2bc61aab45d83cc68399ea5a3b9d45aa4. source.sha256 pins the copied modules and cached field data. instrument.py adds only terminal state reporting to Model A. paired.py calls the original random draw routine, retaining its unused random calls. The source uses seed 32000, 150 draws, a uniform 0°–10° bank held fixed per run, 30,000–40,000 ft, Mach 0.80–0.85, target 235–270 kt CAS and a 0.5 s RK4 step. Across, endpoint distance, time and envelope flags match the uninstrumented baseline for every original draw. Model C's separate seed 22000 produces 2,000 scalar RAT outputs with median 98.42 NM. Its RAT branch does not integrate heading. Its scalar cannot supply a signed tangent.

The headings and site normals are imposed inputs. Each run uses one static vertical column and flat east/north dynamics. The end_lat and end_lon columns map that horizontal vector onto WGS84 from the source anchor. They are illustrative coordinates, without curved-arc reprojection or wind updates along the route. A different initial heading, changing bank, altitude assumptions or different wind fields can change the result. No flight observations were conditioned on here.

[audit.py](audit.py) checks 8,192 known projections, 8,192 mismatches, 4,096 injected and scrambled geographic slopes, every paired WGS84 inverse, still-air rotation and reflection symmetry, and 60 step refinements. Halving the step changes the signed components by less than 0.00008 NM and heading by less than 0.0002° in the refinement sample. Full numerical output is in [results.txt](results.txt).

For full offline numerical replay after dependency installation in a fresh checkout, use Python 3.14.9 and the pinned requirements. The script checks source hashes and compares every regenerated data file against Git.

```sh
uv venv --python 3.14
uv pip install -r requirements.txt
. .venv/bin/activate
JOBS=6 sh replay.sh
```
