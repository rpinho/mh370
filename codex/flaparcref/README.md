# Independent final logon geometry

Private check of the aircraft timing locus only. This is neither an impact location nor a reconstruction of any agency's search polygon. No prior track, arc, model implementation or other researcher's coordinates are used as inputs.

## Reproduction

[Malaysia MOT log](https://www.mot.gov.my/en/Laporan%20MH%20370/MH370%20Data%20Communication%20Logs.pdf#page=41) p41 records the R600 request at 2014-03-08 00:19:29.416 UTC with 23,000 µs BTO. [Ashton et al.](https://doi.org/10.1017/S037346331400068X) Eq 1 and Tables 2–4 supply the Perth ground station, flight calibration, ECEF ephemeris and velocity. Their §3.3 subtracts 4,600 µs, yielding 18,400 µs. Mean bias is −495,679 µs. Their example altitude is 10 km. Hermite interpolation of the bracketing 00:10 and 00:20 states gives ECEF km (18178.354272, 38050.848065, 393.043655) at the request. Perth distance is 39196.534113 km and the aircraft range is 37861.969395 km.

For ellipsoid geodetic latitude φ, height h, WGS84 semimajor axis 6378.137 km, flattening 1/298.257223563 and eccentricity squared e² = f(2−f), set N = a / sqrt(1−e² sin²φ). The cylindrical position is r = (N+h)cosφ, z = (N(1−e²)+h)sinφ. Let the satellite have cylindrical position ρ, λs, zs. Then

    D = 0.299792458 (BTO_corrected − bias)/2 − |S − G|   in km
    λ = λs ± acos((r² + ρ² + (z−zs)² − D²)/(2rρ))

Use the eastern branch only. This uses simultaneous Earth-fixed positions at logged receipt time, ellipsoidal heights and the calibrated two-way distance approximation. It omits light-time state iteration, pressure/geoid differences, atmospheric corrections and unknown receiver biases. Timing alone does not choose a latitude or identify a crash site.

**arc.csv** has 124 rows, signed geodetic latitude, km height and east longitudes for the request, acknowledgement and timing perturbations. **sensitivity.csv** provides fixed-latitude geodesic distance and nearest horizontal distance between the footprint and each perturbed curve on WGS84. The latter minimizes the ellipsoid geodesic over ±1° of latitude, extending the formula slightly past the grid edges. Signs indicate east/west at fixed latitude. The altitude and timing offsets are scenarios, not confidence or posterior limits.

| South latitude | 0 km | 4 km | 10 km | 12 km |
|---|---:|---:|---:|---:|
| 25° | 101.835747 | 101.872599 | 101.927721 | 101.946054 |
| 30° | 98.131599 | 98.173797 | 98.236894 | 98.257873 |
| 34.5° | 93.409804 | 93.460556 | 93.536398 | 93.561603 |
| 35° | 92.768059 | 92.820172 | 92.898040 | 92.923916 |
| 36° | 91.391897 | 91.447130 | 91.529638 | 91.557050 |
| 40° | 84.073716 | 84.152311 | 84.269433 | 84.308271 |

Across this grid 12 km to sea level moves the footprint west by 9.677–9.693 km across the curve, up to 20.03 km at fixed latitude. A 63 µs timing perturbation moves it about 12.1 km across the curve. A 10 µs timing shift is about 1.92 km. Linear ephemeris interpolation instead of cubic changes the cross-curve result by at most 11 m. Using the nearest 00:20 state costs up to 746 m. A −0.5 s epoch change costs at most 13 m if the aircraft position is held fixed. No printed digits should be interpreted as survey accuracy.

## Competing final timing conventions

The second burst was the R1200 acknowledgement at 00:19:37.443, 49,660 µs. Ashton omitted that anomalous value. The [ATSB December 2015 update p24](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=24) describes the empirical interrupt correction. [Davey et al.](https://doi.org/10.1007/978-981-10-0379-0) §5.2 and Table 10.1 use both messages. The chapter gives 62 µs R600 scatter and the table assigns 63 µs to this request, 43 µs to the anomalous acknowledgement. Here 63 and 43 are sensitivity scales only.

Four 7820 µs intervals put the acknowledgement at 18,380 µs, the integer multiple closest to the request. Under the same Ashton bias this gives 37859.039415 km. The resulting curve is 3.65–3.70 km west across the request curve. Using the suggested 128 Hz clock period 7812.5 µs instead makes 18,410 µs, 2.08–2.12 km east. The empirical fit and clock period cannot be substituted without changing the result. DST §5.2 gives a 499,962 µs nominal delay and a negative channel term of 4,283 µs for R1200 that, inserted literally into their printed Eq 5.3, conflicts with the tarmac calibration. Using the magnitude with the opposite sign reproduces Ashton. This study anchors the convention to measurements, not the printed sign. The chapter does not give a separate flight-specific R600 calibration here. It also reports opposing residuals in §10.3. Our two curves are conditional reconstructions, not a claim to reproduce the exact DST filter or its bias model. Do not average them without a motion and correlated error model.

### Falsification of the exact-pulse assumption

Suppose both nominal corrected times were exact, implying aircraft points P₁, P₂ and satellite positions S₁, S₂. The shortest chord from P₁ to the second sphere is the absolute difference between |P₁−S₂| and D₂. This lower bound divided by 8.027 s is 1276–1288 km/h on the grid even allowing arbitrary 3D motion. It is a bound on ECEF displacement rate, not airspeed.

For a continuous check, convexity of the norm gives |S₂−P₁| ≥ D₁ + u·(S₂−S₁), u = (S₁−P₁)/D₁. Bound the dot product below by −|ΔSxy| − |ΔSz| (|S₁z| + (a/sqrt(1−e²)+12)sin40°)/D₁. Subtract D₂ to obtain ≥2.833 km or ≥1270.58 km/h throughout the latitude and altitude band. This tests the danger of fitting exact centres. The stationary residual is only about −19 µs, smaller than the assigned measurement scatter. At 35°S and 10 km the clock alternative lowers the exact-centre speed bound to 737 km/h. No aircraft speed, direction or location follows from the exact-centre calculation.

## Validation and private replay

Three original PDFs are pinned by SHA256 in validate.py. The Inmarsat ground geometry reproduces 14 published distances within 98 m, consistent with printed coordinate precision. The 17 published biases average −495679.294 µs. Independently interpolating Table 2 ECEF positions to Table 3 times gives −495679.070 µs with sample SD 31.094 µs. This is a tarmac check, not substitution for R600 noise. Conditional on rounding each listed satellite/ground coordinate to 0.1 km and each velocity to 0.00001 km/s, the maximum per-component satellite interpolation rounding is 50 + 600u(1−u)0.005 metres. The triangle inequality over both distances bounds timing error by 1.737 µs. This excludes physical ephemeris error.

Run `sh replay.sh` from a sibling clean clone with ../raw and ../env shared. `../env/bin/python -B fetch.py` obtains any missing PDFs from their original or institutional hosts. Versions used were PyMuPDF 1.28.2, pyproj 3.8.0, NumPy 2.5.5, SciPy 1.18.1 and requests 2.34.2. An independent SI-based PROJ transform with SciPy cubic Hermite spline and Brent roots checked all 744 exported coordinates to within 5.0×10⁻¹⁰°. 8,192 random known positions and both mathematical branches passed, 8,192 scrambled pairs failed exact matching and 16,384 bounded rounding perturbations remained inside the analytical limit. Impossible radii and wrong corrections are permanent controls. These numerical checks do not validate the physical calibration at the final epoch.
