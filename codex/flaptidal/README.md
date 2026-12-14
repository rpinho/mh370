# HAMTIDE11a for WMO 1901793, private calculation

Use `tidal.csv` columns `east_ms` and `north_ms` for the barotropic tidal contribution over each supplied surface interval. Positive means east or north. To remove this term from a velocity that includes tides, subtract the signed component. Check whether the comparison model already represents tides first.

| Cycle | East (m/s) | North (m/s) |
|---|---:|---:|
| 25 | −0.00620 | −0.05091 |
| 26 | +0.00545 | +0.00307 |
| 27 | −0.04096 | +0.00237 |
| 28 | +0.02483 | −0.04039 |
| 29 | −0.00091 | +0.00234 |

## Data and interpretation

* [Hamburg ICDC](https://www.geo.uni-hamburg.de/en/service/icdc/data/ocean/hamtide.html) describes 7.5 arcminute harmonics with Greenwich phases and nine constituents. [Taguchi et al. 2014](https://doi.org/10.1002/2013JC009766) describes the barotropic model and horizontal velocities. The [catalogue](https://icdc.cen.uni-hamburg.de/thredds/catalog/ftpthredds/hamtide/catalog.html) lists HAMcurrent11a files for 2N2 (2n), K1, K2, M2, N2, O1, P1, Q1 and S2. Each file's DAS specifies amplitude in cm/s and phase in degrees. Read velocity amplitudes directly and divide by 100 for m/s. There is no transport-to-velocity division here.
* Input `raw/segments.csv` uses columns 1–8 and 13 of episodes.csv (SHA256 76eb1773989058d367772a6556a00606b8e39f45b69786a7dfa2c85d99139bc1). No observed velocity or other forecast enters synthesis. [Argo GDAC delayed trajectory](https://data-argo.ifremer.fr/dac/aoml/1901793/1901793_Dtraj.nc) confirms the ten fix positions, QC 1, UTC origins, and code 703. JULD and JULD_ADJUSTED agree. The CSV timestamps match within one second. Nominal fix time resolution is 60 s. Timing checks use fractional JULD and independent shifts of each endpoint by −60, 0 or +60 s.
* Use [NOAA's harmonic lag convention](https://tidesandcurrents.noaa.gov/about_harmonic_constituents.html) for each component, summing f A cos(G + u − phase). Greenwich phases imply no additional local time or longitude shift. Hamburg describes its complex storage explicitly for elevation, with positive imaginary sine. With positive-frequency forcing we conjugate that representation. The velocity files lack an explicit sign statement. We infer the same lag convention for currents and test this independently below.
* pyTMD supplies astronomical Greenwich arguments and nodal modulation only (OTIS correction formulas, UTC MJD with default delta time zero). No OTIS velocity fields enter. Interpolate complex lag coefficients bilinearly on the published grid. All needed corners are valid. Average 17 equally spaced samples using trapezoidal integration and linear positions between fixes. Only the nine available harmonics enter. The UTide columns use a second astronomical argument and nodal scheme. Remaining columns are sensitivities. Reversed phase is a rejected sign control.

## Verification and limits

* Over 1,275 wet interior nodes, compare complex horizontal acceleration including Coriolis to minus gravity times elevation gradient, centering each component to suppress regionally uniform forcing. M2 and S2 alignments are 0.954 and 0.994. Reversing the phase sign gives −0.736 and −0.801. Flipping either velocity axis raises residuals for each of four tested constituents. This diagnostic omits drag, loading, spatial forcing variation and discretization details. It supports sign choice and cannot confirm the absolute reference epoch or estimate forecast error.
* An independent DAP2 binary subset, hand-coded bilinear weights, UTide FUV, explicit real cosine and eight-point Gauss integration change no component by more than 0.000042 m/s. A 257-point trapezoidal average changes less than 0.00000013 m/s. S2 controls check UTC quadrature, synthetic means and scrambled matches. They exercise computation only.
* Nearest-grid substitution shifts a component by up to 0.00331 m/s. Omitting nodal corrections shifts up to 0.00120 m/s. One-minute timing perturbations shift up to 0.000280 m/s. These are sensitivity checks. No observational uncertainty bounds are inferred. A depth average excludes internal tides, vertical shear and unresolved coastal flow. Surface float motion also includes other currents and wind effects. Printed precision is for reproducibility.

## Reproduce locally

Use Python 3.12 and packages in requirements.txt. The snapshot can run offline with those packages installed.

```sh
shasum -a 256 -c hashes
python checks.py > replay.txt
python timing.py >> replay.txt
diff -u checks.txt replay.txt
git diff --exit-code -- tidal.csv
```

To refresh Hamburg subsets in a separate checkout, run fetch.py (ASCII and DAS) and binary.py (binary). The metadata snapshots are the ICDC page and catalogue linked above, with catalog.xml for machine use. The scripts use HTTPS OPeNDAP and no authentication. The Argo trajectory is the linked NetCDF file. Upstream data may change.
