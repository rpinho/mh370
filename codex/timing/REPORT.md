# MH370 · What the last two transmissions change

**The second signal removes most of the apparent advantage of the southeastern strip in one reconstruction.** At a 25 nautical mile (NM) half-width and with a 2 km margin around public footprints, its outward side previously had 260 km² left against 69 km² inward. Both signals together give **93 outward and 90 inward**. Change the margin, the timing correction, or the assumed track and the ordering changes again. These model areas do not establish an aircraft contact or absence of sonar.

**The northern site is the closest of the three to the timing arc.** Its weakness is direction. A fast descent on a southerly track would require a substantial heading change to get there. It merits a check of archived sonar and navigation records alongside the other two. The evidence does not support sending a vessel to a single coordinate.

The reference scenario starts at 10 km altitude, due south at 473 knots, with a mean descent of 14,400 ft/min over 8.027 s. No such trajectory was measured. Distances are geodesic minima in NM. Minus indicates the side toward the satellite ground point. Intervals vary timing by one model standard deviation in each direction with the trajectory fixed.

| Probe (°S, °E) | R600 alone | Pair, first epoch | Pair, one-sigma range | Pair, second epoch |
|---|---:|---:|---:|---:|
| West 35.69682, 91.24056 | −22.97 | −20.90 | −24.59 to −17.21 | −21.70 |
| Southeast 35.87045, 92.43500 | +23.22 | +25.29 | +21.60 to +28.98 | +24.50 |
| North 34.81045, 92.69278 | −15.21 | −13.16 | −16.85 to −9.47 | −13.93 |
| North comparison 34.81773, 92.70389 | −14.52 | −12.47 | −16.16 to −8.78 | −13.24 |

Southeast moves just beyond 25 NM at the first epoch, **0.08σ** from touching the boundary. It falls inside at the second epoch. North moves inside the 15 NM strip but reaches its boundary at +0.50σ. West reaches 15 NM at −1.60σ. The [ATSB First Principles Review](https://www.atsb.gov.au/sites/default/files/media/5772107/ae2014054_final-first-principles-report.pdf) motivates 15 and 25 NM comparison widths. They do not impose exact flight limits.

## Evidence and calibration

* The [ATSB communications log, PDF page 41](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=41) records **00:19:29.416 UTC, R600, 23,000 μs** and **00:19:37.443, R1200, 49,660 μs** on 8 March 2014. Ground-station times serve as epoch proxies. Whole seconds change the fitted adjustment by about 0.02 μs.
* [ATSB 2014, Appendix, Table 2](https://www.atsb.gov.au/sites/default/files/investigation-reports/ae-2014-054_mh370_-_definition_of_underwater_search_areas_18aug2014.pdf#page=60) gives the Kuala Lumpur gate calibration of −495,679 μs and 4,600 μs extra delay for log-on requests. Thus the first corrected measurement is 18,400 μs. [Ashton et al.](https://doi.org/10.1017/S037346331400068X) supply Perth and satellite vectors. I extrapolate the 00:20:00 ECEF state with its tabulated velocity, and calculate twice the sum of satellite–Perth and satellite–aircraft distances divided by light speed plus the gate bias. Aircraft coordinates use WGS84.
* [ATSB 2015, Figure 10 and accompanying text](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=24) and [DST Group, Bayesian Methods in the Search for MH370, §5.2, Table 10.1 and §10.3](https://www.prl.res.in/~library/gpdf/e-books/Springer_e-books/Bayesian%20Methods%20in%20the%20Search%20for%20MH370%202016.pdf) describe a separate empirical anomaly of N × 7,820 μs. Only N = 4 gets within 7,000 μs of the first measurement. Subtraction gives **18,380 μs**. The physical cause was unresolved. Using the 128 Hz interrupt period of 7,812.5 μs with zero intercept gives 18,410 μs. This is a sensitivity test only. The original Inmarsat calculation omitted this anomalous second burst. DST Group later used both timings and excluded both terminal frequency offsets from its track fit.
* **Replication warning.** DST Group equation 5.3 prints a positive channel term. Substituting its stated −4,283 μs and nominal delay 499,962 μs literally gives bias −504,245 μs. The ATSB gate check at 16:27:59 gives 510,581 μs round trip and 14,920 μs observed. Literal substitution predicts 6,336 μs, off by 8,584 μs. The direct gate calibration predicts 14,902 μs, off by 18 μs. I use the empirical gate convention throughout. This check exposes a sign ambiguity when reading the public formulas. It makes no claim about DST Group's internal code. This reconstruction combines public calibrations with DST Group noise estimates, without reproducing its full particle filter.

## Fitting the pair

At each latitude I solve for the first longitude, moving the aircraft by geodesic displacement and altitude loss before evaluating the second time. The reference motion covers 1.95 km horizontally and loses 587 m. Near 35°S the modeled timing increment Δ is +8.94 μs, including satellite motion. The implied second measurement at the first epoch is therefore 18,371.06 μs. Its difference from the first is −28.94 μs, or −0.38 standard deviations of the difference under independent errors. The pair alone cannot tell us the flight direction.

DST Group Table 10.1 specifies 63 μs for the final R600 and 43 μs for anomalous R1200. Its §5.2 says 62 μs for R600 generally. I use 63 for this event and check both. For noise scales s₁ and s₂ and covariance C = ρ s₁ s₂, define D = s₁² + s₂² − 2C. The second weight is (s₁² − C) / D. The combined noise scale is √[(s₁² s₂² − C²) / D]. The weighted timing equation is solved with Δ depending on position. Its noise scale treats Δ as locally fixed. No distribution over track or altitude is inferred.

| Assumption near 35°S | Adjustment to 18,400 μs | Conditional σ, μs |
|---|---:|---:|
| Empirical correction, independent | −19.74 | 35.52 |
| R600 scale of 62 μs | −19.54 | 35.33 |
| Error correlation −0.5 | −18.07 | 25.41 |
| Error correlation +0.5 | −24.34 | 42.08 |
| Equal noise scales of 63 μs | −14.47 | 44.55 |
| Clock period with zero intercept | +0.73 | 35.52 |
| Stationary aircraft, satellite still moving | −12.99 | 35.52 |

The 567-case grid in motion.csv spans heights 5, 10 and 11.5 km, tracks 135°–225° in 15° steps, 400, 473 and 500 knots, mean descent 9,200, 14,400 and 19,600 ft/min and latitudes 34°, 35° and 36°S. The fitted adjustment ranges from −22.60 to −14.06 μs. Reversing to due north gives −9.59 μs. Shared calibration errors, winds, flight dynamics and the prior path can move or widen the result beyond the displayed intervals.

## Can the aircraft get there?

The [ATSB debris and flight analysis, Table 2](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%207%20-%203%20Appendices%202.6A%20to%202.6C/Appendix2.6C-Search%26DebrisExaminationUpdateIncRightOutbdFlapAnalysis.pdf) gives conditional instantaneous descent ranges of 3,800–14,200 and 14,600–25,000 ft/min. The chosen eight-second mean lies midway between averages of the lower and upper endpoints. **No observation establishes that the descent continued at the second rate.**

If mean descent thereafter was at least 14,600 ft/min, the remaining 9,413 m allows at most 126.9 s. At up to 500 knots the maximum subsequent travel is 17.63 NM. West and southeast fail that particular test even with an instantaneous turn. Reaching them by the shortest path at 500 knots requires subsequent average descent no higher than about 11,860 and 10,510 ft/min respectively. North allows up to 18,470 ft/min on that optimistic calculation. At 5 km initial height all three fail the sustained 14,600 test at central timing.

A separate 25 NM net displacement cap from the first transmission requires at least 106° of change between an incoming due-south course and the net displacement to west, and 78° to north. Southeast barely misses the cap. A course aligned with the arrival direction therefore gives a different ranking from cross-arc distance alone.

For north I also tested a deliberately generous turning envelope from the second burst. For each start and each horizontal axis, the greatest possible component of velocity is at most 500 knots times max(0, cos(max(θ − ωt, 0))), where θ is the initial angle to the axis and ω bounds track change. I integrate this component, permit instantaneous changes of speed from zero to 500 knots and optimize each axis independently. This overestimates what a single path can do. I test axes every degree in a local tangent approximation, WGS84 start-to-target displacements, and starting latitudes at 0.001° intervals. Quarter spacing changes base shortfalls by under 0.1 NM. A positive minimum shortfall challenges reachability under the chosen conditions. A pass cannot establish a viable path.

With a due-south track, central timing and the sustained descent above, the northern site falls short by 7.36 NM under a 1°/s limit, 1.84 NM under 2°/s, and is marginal at 3°/s. A 225° starting track, 11.5 km initial altitude or −1σ timing shift each removes the 2°/s failure individually. These rates are stress tests, with no assertion about the actual aircraft's bank or capability.

## Survey implications and replay

The exact overlay uses the earlier [pinned footprint reconstruction](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124), 33–36°S, the original nominal arc as a fixed divider and a latitude-dependent two-burst strip. At 25 NM with a 2 km footprint margin, −1σ gives 96 inward / 0 outward km², +1σ gives 47 / 260. At the central fit a 1 km margin gives 252 / 181, a 3 km margin gives 41 / 20. At 15 NM with a 2 km margin no area survives. This envelope differs from the separate sample-based WFS and raster study. Neither shows the usable sonar swaths or subsequent coverage. Obtain operational swath limits, navigation error, terrain shadows and image quality for the northern edge first, then compare the two flanks. For inference, obtain channel-specific calibration residuals and covariance across paired log-ons and rerun a full trajectory ensemble.

The separate cross-check of short-term satellite velocity interpolation also challenges the narrow Doppler cutoff bands in the initial navigation report. Treat those bands as model-specific. No Doppler cutoff enters the pair fit here.

Run from this directory with Python, NumPy, SciPy and pyproj. The optional overlay adds Shapely and the sibling navigation and mh370 directories described in the navigation report.

    python -B timing.py
    python -B envelope.py
    python -B overlay.py

The first script produces cases.csv, probes.csv and motion.csv. If the earlier sweep.csv is present it also writes an approximate interpolation in area.csv. Use overlay.csv for the full geometry. The envelope.csv shortfall column is positive when the necessary condition fails. Extra decimals support replication only.
