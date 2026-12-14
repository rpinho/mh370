# What did the flaperon trial actually measure?

Private checkpoint, 2026-12-13. No wreckage location inference. Initial plan in commit 829e01c. The model symbol test, matched replica and slope sensitivity were added after reading the field data and are exploratory.

**The strongest-wind field trial supports a roughly 10 cm/s speed excess over nearby undrogued floats. The bearing depends critically on the reference.** I recovered 37.5 minutes of common motion from the original [CSIRO deployment 12.2 map animation](https://web.archive.org/web/20221129122624id_/http://www.marine.csiro.au/~griffin/MH370/fieldwork/February08/d12p2map1.mp4), linked in [Part II, PDF page 15](https://www.atsb.gov.au/sites/default/files/media/5772655/mh370_ocean_driftii_final.pdf#page=15). This is a digitized visualization of the same experiment used to select the 2017 model parameters. There is no independent held-out validation here.

## Measurements in the film

Blue is the centroid of the three nominally 1 m drogued floats. Subtract its velocity from the magenta cut-down B777 part and from the centroid of the three red undrogued floats to obtain leeway vectors F and B respectively. Left means positive counterclockwise in east-north coordinates, using the direction of travel for the wind.

| Window | F speed, cm/s | B speed, cm/s | Speed gap, cm/s | F left of B | F left of plotted wind |
|---|---:|---:|---:|---:|---:|
| Frames 2–17 | 22.74 | 12.46 | 10.29 | 19.49° | −2.41° |
| 2–9 | 21.17 | 11.92 | 9.25 | 26.35° | 9.51° |
| 10–17 | 23.51 | 12.38 | 11.13 | 15.97° | −10.01° |
| 2–12 before red marker overlap | 22.06 | 12.41 | 9.66 | 22.43° | −0.49° |

The vector F−B has magnitude **11.76 cm/s**, pointing 18.28° left of the wind proxy over the full window. That angle spans 36.27° and 6.34° in the two halves. B itself points 21.90° right of the wind proxy. CSIRO explicitly used B direction as a proxy for waves. No in situ wave observations were made. Direct aerodynamic forcing, Stokes drift, breaking waves and current gradients cannot be uniquely separated.

The AT​SB-made replica (black) and cut-down part give 5.31 and 10.27 cm/s excess and 6.70° and 19.89° left of B on the same 12 epochs when the strict black marker mask resolved the replica. This supports a difference in this one deployment.

## Model overlays contain an additional check

CSIRO's film legend gives two simulated cyan tracks, a circle for the nominal 1 m current plus 1.2% wind, and square adding a 10 cm/s term with a 20° label. These were masked from all measurements above. Relative to measured blue drift, let the cyan circle velocity be C and square velocity S. In a **separate** extraction, C is 9.85 cm/s and S is 19.12 cm/s. S−C has magnitude 9.54 cm/s at **18.92° left of C**. S itself is only **9.31° left of C**. The half-window angles for S−C were 18.62° and 21.01°, versus 10.25° and 9.78° for S.

For R a 20° left rotation and u a unit vector parallel to C, predicted S errors are 0.50 cm/s for C + 10 R(u) versus 3.70 cm/s for (|C| + 10) R(u), in cm/s. The ordering holds for each of three individual drogued references, four mask thresholds and both halves. The full-window simulated S differs from measured F by 7.14 cm/s. Time-varying winds and plotting can alter average velocities. The overlay evidence favors rotating **the increment** in this particular animation. It does not establish the implementation of CSIRO's basin-scale simulations. [Part II, PDF p23](https://www.atsb.gov.au/sites/default/files/media/5772655/mh370_ocean_driftii_final.pdf#page=23) describes a 20° total drift angle relative to wind, with speed 10 cm/s above Stokes.

A separate sensitivity using the measured B and plotted wind direction w gives F prediction errors 0.35, 1.79 and 8.79 cm/s for (|B|+10) R(B/|B|), B+10 R(w), and (|B|+10) R(w). These are in-sample contrasts, not a basis to select an ocean model. For trajectory tests keep measured-wave, wind proxy and increment conventions separate. Adding a second Stokes term to total leeway would count wave drift twice.

## Limits of the experiment

[CSIRO Part II, PDF pp 13–17](https://www.atsb.gov.au/sites/default/files/media/5772655/mh370_ocean_driftii_final.pdf#page=13) used **one different genuine** B777 right flaperon cut down to resemble the recovered part, deliberately reused over seven roughly hourly deployments on three days in Tasmania. GPS on both faces and a vessel anemometer were logged. In weak winds the trailing edge faced into the wind, with a tendency for the long axis to be transverse. In the sole strongest-wind deployment (about 7 to 9 m/s) the part pitched over frequently. This precludes a single stable assumed orientation from the entire test. The 18° and 3.3% predictions are computational. Authors give a mean 16° for their genuine part in the buoy-relative angle discussion and 4° for the replica excluding day 7.

Digitization of their Figure 2.3.1 independently gives half-window 12.2 speeds 21.33 and 23.44 cm/s, angles +27.14° and +15.71° relative to B, +6.43° and −14.29° relative to wind. Another deployment (11.2) has both angles relative to B near −8°. First eight readable segments average +16.2° relative to B. Day 13 has overlapping small triangles. Five approximate centers are included without assigning segment IDs. Placing the sixth within the visible weak-wind angle range gives 16.43–18.04° across 14 segments. Occlusion prevents exact reproduction. Two pixels correspond to roughly ±0.71° relative, ±1.43° wind, ±0.22 cm/s or ±0.058 m/s wind.

For the eight resolved genuine speeds, the apparent excess above 0.012 times plotted wind ranges 8.15–14.12 cm/s. An exploratory linear fit of total speed on wind has slope 1.24%, falling to 0.038% if 12.2 is removed. The one-deployment deletion range is 0.038–1.82%. This cannot identify a universal wind law, especially given the omission of weak winds and dependence among halves. The plotted wind is at 3 m. No conversion to a 10 m wind, no chronic fouling experiment and no storm-wind extrapolation is validated.

## Recovered 9M-MRO part

French DGA saltwater tests in August 2015 measured the **actual recovered part**. [MOT appendix, PDF pp15–16 and 58](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%202%20-%202%20Appendices%201.12A-1%20to%201.12A-2%20Main/Appendix-1.12A-2-Item1Flaperon%28Main%29.pdf#page=16) gives effective distributed ballast of 37 kg for full immersion. Local trailing-edge weights to match the suggested waterline were 13.5 kg lower face upward or 5 kg upper face upward. Their X-ray based water estimate of 0.153 m² × 0.02 m × 1025 kg/m³ ≈ 3.1 kg fell short. Fractures were varnished and hinge holes checked open and blocked. Upper face immersed appeared more stable. The barnacle line and observed waterline differed. The tests cannot recover the history of wetting, loading, fouling or flips.

[Original DGA annex 8 Table 3, PDF p74](https://www.mot.gov.my/my/Laporan%20Siasatan%20Mh370/02-Appendices/Appendices%20Set%203%20-%20Appendix%20to%201.12A-2/Appendix1.12A-2-Item1Flaperon-2-Appendices.pdf#page=74), manually transcribed from the scan, gives 39.7 kg dry. For the lower face up/down respectively, maximum air drafts were 0.209/0.150 m, water drafts 0.299/0.340 m and projected lateral area above water 0.368/0.273 m².

## Data availability and replay

No original raw time series found. The CSIRO data portal returned only [collection 22476](https://data.csiro.au/dap/ws/v2/collections/22476) for MH370, modeled trajectories ending June 2016 with empty data and support listings. Other exact queries and DataCite are frozen in manifest.csv. No embedded files in the 2017 PDF. The direct legacy server failed. The [archived fieldwork index](https://web.archive.org/web/20211129020943id_/http://www.marine.csiro.au/%7Egriffin/MH370/fieldwork/) listed seven dates. Wayback availability checks did not locate the date directories or six hypothesized sibling film paths. These are limited probes. An absent snapshot does not prove nonexistence. The recovered 68,377-byte movie contains positions at chart resolution only. A decisive next test needs actual independent deployments with wave spectra, synchronized GPS, winds and orientation logging.

Run `git clone -q . ../recheck && cd ../recheck && ./replay.sh` from src, with frozen inputs in sibling raw and sibling env or set PYTHON. Python 3.15.2, NumPy 2.5.5, SciPy 1.18.1, Pillow 13.0.0, PyMuPDF 1.28.2, requests 2.34.2, beautifulsoup4 4.15.0 and ffmpeg 7.1. keys.py checks all 29 SHA-256 fingerprints. Optional --fetch for missing inputs can fail for changed API records. Original rep2.pdf came from a local primary-document copy after a server timeout. Original files stay outside git.

Manual label checks identify frame 0 as 12:10 UTC+10 on 8 February 2017. Intervals are 150 s. The common complete positions span 12:15–12:52:30. Skip incomplete endpoints and repeated frames. WGS84 local axis scales are about 2 m/pixel. Extra digits allow calculations, not precision. Fit ordinary least squares on position against elapsed seconds with intercept. Merged western red pair from frame 13 counts twice at its centroid. Cyan wind arrow tip from origin (228,210) yields a proxy only. Independent visual endpoints give 10.22 cm/s and 20.25° versus B. Pooling colors without correcting for marker overlap gives 10.45 cm/s and 16.99°. Single drogued references span 10.03–10.54 cm/s and 18.58–20.06° in the primary fit.

A seeded ±1 pixel perturbation across 4,096 trials gives central 95% 10.16–10.41 cm/s and 19.02–19.97°. This measures image sensitivity only. There are 8,192 signed injected tracks with maximum error 0.15 cm/s and 1.38°, no time scrambles passing the vector criterion, and 2,048 centroid and cyan exclusion tests. These controls do not capture shared biases, weather representativeness or reference-float slip. See digitized.csv for map reconstruction, metrics.csv for time and reference choices, plot.csv for manually registered figure anchors, contrast.csv for alternative vector definitions and overlays.csv for simulated-symbol checks.
