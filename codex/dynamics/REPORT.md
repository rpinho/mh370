# MH370 · Could an aircraft have reached the northern gap?

**Yes, in a model with recovery and a sustained glide. The same test also reaches every comparison site.** That makes the exercise useful for checking whether a trajectory is possible under selected assumptions. It gives no special reason to locate the aircraft at the gap. No aircraft contact was observed.

The strongest counterexample starts southbound at 10 km altitude at the first of the two final transmissions. The modeled descent steepens to 16,020 ft/min, then the aircraft pulls out over 25 seconds, banks 30° right and levels its wings on a west-southwesterly heading. It reaches point A 8 minutes 46 seconds after the first signal. The entire power-off segment uses zero thrust. It requires a substantial, well-timed change of lift and a prolonged stable glide. There is no observation establishing either. The model does not distinguish pilot commands, automatic responses, or an uncontrolled aircraft.

A is about 13 nautical miles (NM) from the nearest point of the earlier fitted arc. This path covers **44.5 NM in net displacement** from a different point along that arc. A limit on cross-arc distance differs from a limit on how far the aircraft could fly. A separate earlier test of continued rapid descent after the second signal allowed only about 127 seconds. This example has about 517 seconds because the vertical speed decreases sharply.

## Five conditional examples

I fixed the same mass, drag, initial velocity, altitude, descent and roll profile. For each destination I integrated its path back to determine the geographic starting point, choosing the duration at 30° bank to center the combined residual of the last two timing measurements. Each roll takes an additional 12 s. The departure position therefore changes too. This is a construction that uses the destination in advance.

| Destination, south and east | Position at 00:19:29 UTC | Bank hold | Heading after turn | Net NM | Time to sea |
|---|---|---:|---:|---:|---:|
| A 34.81045°, 92.69278° | 34.485°S 93.501°E | 38.71 s | 254.2° | 44.52 | 525.5 s |
| B 34.81773°, 92.70389° | 34.480°S 93.508°E | 37.95 s | 253.0° | 44.65 | 525.5 s |
| C 34.78569°, 92.62271° | 34.526°S 93.450°E | 42.69 s | 260.3° | 43.77 | 525.6 s |
| West 35.69682°, 91.24056° | 35.562°S 92.088°E | 50.05 s | 271.8° | 42.24 | 525.9 s |
| Southeast 35.87045°, 92.43500° | 35.095°S 92.718°E | 1.47 s | 198.6° | 48.48 | 524.3 s |

**Two very different turns reach A.** Extending the turn onto another branch yields a hold of 118.85 s with rollout near 025.6° and a different starting position. Both examples pass the same three signal checks. The 0.77 s difference in the first solutions for A and B conveys the numerical sensitivity to one parameter. The data cannot measure that difference.

## What the observations say

The official [communications log, pp. 40–41 and 46–47](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40) supplies times and raw timing and frequency offsets. [Ashton et al., Tables 2, 4, 6 and 9](https://doi.org/10.1017/S037346331400068X) give the gate bias, satellite states and the frequency model. I use the published ground receive epochs as time proxies. The first corrected timing is 23,000 − 4,600 μs. The second uses 49,660 − 4 × 7,820 μs from the [ATSB anomaly analysis](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=24). Neither correction is estimated using the destinations.

| Epoch | Timing reference | A model | Frequency observed | A model |
|---|---:|---:|---:|---:|
| 00:10:59.928 | 18,040 μs | 18,034.9 μs | 252 Hz | 251.86 Hz |
| 00:19:29.416 | 18,400 μs | 18,382.1 μs | 182 Hz | 179.67 Hz |
| 00:19:37.443 | 18,380 μs | 18,388.3 μs | −2 Hz | −4.24 Hz |

[DST Group, §§5.2–5.4, Table 10.1](https://www.prl.res.in/~library/gpdf/e-books/Springer_e-books/Bayesian%20Methods%20in%20the%20Search%20for%20MH370%202016.pdf) motivates timing scales of 29, 63 and 43 μs respectively. The combined terminal adjustment z equals the sum of residuals divided by their respective variances, divided by the square root of the sum of inverse variances. This treats timing errors as independent. The examples target z = 0, leaving opposite residuals. A common calibration shift can change the fitted location.

The [ATSB descent analysis, Table 2](https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf#page=9) and [Holland, §§IV–VI](https://arxiv.org/pdf/1702.02432) motivate a 260 Hz level-flight reference for a southern track. I use 1.753 Hz per 100 ft/min, from the satellite elevation and carrier frequency, versus their rounded 1.7. The assumed negligible oscillator drift gives 4,450 and 14,946 ft/min descent at the two epochs. Their agreement with the terminal Doppler measurements is **partly by construction**.

The frequencies in the table are then recomputed from moving satellite and aircraft geometry, horizontal compensation toward a nominal equatorial satellite at 64.5°E and vertical velocity. I use the published nominal carriers, 150 Hz bias and extend the last tabulated −38 Hz satellite and automatic frequency correction at 00:11 to both end bursts. That extension and the use of the same bias on different channels are approximations. The terminal frequency checks use a 13 Hz tolerance, the earlier frequency check 7 Hz. DST Group omitted the terminal frequency pair from its track filter. We use them as conditional constraints only. An unknown effective oscillator offset, including a power-up transient, can change the required descent.

## Earlier track and a held-out call

I tested the timing and frequency offsets at 19:41, 20:41, 21:41 and 22:41 UTC. I locked the earlier model families in [the checkpoint](CHECKPOINT.md) after exploring the latest three transmissions and before evaluating these particular fits. Previous work had already seen the observations. This is an exploratory comparison. I fit only timing and measured the frequency residuals separately.

| History ending at the same 00:11 state | A timing RMS / max | A frequency RMS / max |
|---|---:|---:|
| Unchanged 423 kt due south | 313 / 439 μs | 4.12 / 6.22 Hz |
| Fit earlier speed and true course | 39.8 / 60.9 μs | 3.97 / 7.01 Hz |
| Add a linear early speed trend | 36.1 / 50.2 μs | 4.20 / 7.53 Hz |

Holding 423 kt back to 19:41 fails badly. The second fit gives 479.38 kt and 180.33° followed by a smooth 15-minute change to 423 kt due south before 00:11. It starts near 2.40°N, 93.72°E at 19:41. Its worst earlier timing residual is roughly 2.1 times the single-message scale. The third family reaches its early speed ceiling of 485 kt in every fit. The earlier model is kinematic, at fixed altitude in still air. It imposes no engine or fuel budget. The increase of speed earlier in the flight and the 15-minute transition are assumptions. No path is established back to the last radar observation.

**A comparison that does not use the survey shortlist** moves the starting latitude every 0.3° from 33°S to 36°S, sets longitude from the same terminal timing constraint, then replays A's unchanged glide. The 11 resulting trajectories have earlier timing RMS from 32.2 to 47.9 μs and frequency RMS from 3.3 to 5.0 Hz in the constant earlier speed family. Northern and southern shifts trade one residual against the other. In [earlier.csv](earlier.csv) the columns t0011 and f0011 also preserve the preceding burst errors, absent from the four-point RMS.

**23:14 UTC voice channel, held out of every fit.** [Ashton et al., Tables 6 and 9](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/D2D1C4C99E7BFDE35841CFD70081114A/S037346331400068Xa.pdf/div-class-title-the-search-for-mh370-div.pdf#page=20) used the ground-initiated phone call with oscillator and AFC correction of −33 Hz and 150 Hz bias. DST Group Table 10.1 also includes this C-channel event. There is no timing measurement. I extracted the [29 received offsets](c6.csv) on IOR-3737-21000, from 23:14:00.904 to 23:15:02.032, including the two entries outside the log appendix. They span 216–222 Hz, mean 217.276 Hz. They form one cluster with common possible errors.

Using those published nominal assumptions I recover 222.36 Hz for the paper's example at 23:14:00 versus 222 Hz reported. For the frozen tracks with earlier constant speed, the mean predicted minus recorded values are +3.10 Hz for A, +3.10 for B, +3.17 for C, +4.80 for west and +4.06 for southeast. The 11 relocation controls span +0.87 to +5.51 Hz. A and B differ by 0.008 Hz. The observed mean itself cannot distinguish them.

[Iannello, 2015, p. 3](https://rss-nmr.info/wp-content/uploads/2024/02/2015-05-16-Northern-Routes-and-BFO-for-MH370.pdf#page=3) noted a lack of separate C6 bias calibration. I did not fit an offset from the call and reuse it as evidence. [holdout.csv](holdout.csv) shows how a common ±5 Hz change moves the comparison. Even changing both assumed carrier frequencies by +5 MHz changes predictions by less than 0.2 Hz in this model. The calibration question is more important here. The call is a useful conditional check with little geographical specificity.

## Flight mechanics

The [Malaysian safety report](https://www.mot.gov.my/en/AAIB%20Statistic%20%20Accident%20Report%20Document/2014/8mac14.pdf#page=97) records a zero-fuel mass of 174,369 kg. I use it throughout this short segment. The [OpenAP B772 file](https://raw.githubusercontent.com/junzis/openap/master/openap/data/aircraft/b772.yml) gives 427.8 m² wing area. I apply the [Sun, Hoekstra and Ellerbroek clean drag polar, Table 4](https://pure.tudelft.nl/ws/portalfiles/portal/71038050/published_OpenAP_drag_polar.pdf#page=13), with CD = 0.034 + 0.051 CL². The current OpenAP file uses a different polar, explicitly tested below. This simplified model has no detailed transonic drag, windmilling engine, control authority, stall, trim, sideslip, electrical or hydraulic system model.

In a local horizontal frame let V be true airspeed, γ positive flight path angle down, φ bank right, ψ true heading and n lift divided by weight. For the zero-thrust phases I integrate

    dh/dt = −V sin γ
    n = (cos γ − V (dγ/dt) / g) / cos φ
    CL = n mg / (ρ V² S / 2)
    D/W = (ρ V² S / 2) CD / (mg)
    dV/dt = g (sin γ − D/W)
    dψ/dt = gn sin φ / (V cos γ)

Air density uses a standard-atmosphere approximation through and above 11 km. Horizontal velocity is V cos γ along ψ plus an optional uniform wind. Positions use WGS84 meridional and prime-vertical radii including height. The force equations ignore Earth rotation, curvature and frame transport. The model prescribes γ and φ and computes the required lift. It cannot establish whether the real aircraft would execute that profile. It uses no powered thrust after the modeled shutdown. Before shutdown, powered level flight supplies drag balance.

* The 00:11 segment begins at 11,470 m, 423 kt true, with assumed power loss 120 s before log-on. It transitions over 12 s to 3.7° descent and then steepens smoothly to meet the first observation. This plateau and other trajectory choices were explored using the latest observations. The 120 s origin follows the alignment assumption used in the ATSB simulation report.
* At 00:19:29.416, the model is at 10,000 m, 360 kt true and 7.01° down. It increases γ linearly for 8.027 s, reaching 22.34° at 9,611 m. Its rate of angle change relaxes to zero over 1 s, with a maximum angle of 23.30°. A cubic transition flattens the path to 5.6° over the next 25 s. The aircraft is then near 8,156 m.
* A raised cosine rolls in and out of 30° bank over 12 s each, with 3.93°/s maximum roll rate. At A the peak heading change rate is 1.52°/s. Peak load is 1.41 g, minimum 0.246 g. Low lift during the initial acceleration and a well-timed recovery are demanding features of this assumed motion. The model holds 5.6° descent to sea level. It treats the sea intercept as the target, ignoring any underwater displacement.

## What breaks these examples

The following are engineering screens for the constructed paths. I used 330 knots calibrated airspeed (KCAS), Mach 0.85, lift between 0.1 and 2 times weight, CL below 1.2, peak bank at most 45°, and roll rate below 6°/s. OpenAP lists 330 knots and Mach 0.89. The tighter Mach screen and other limits are analyst choices. Exceeding a screen rejects an example under our constraints. Passing is insufficient to establish a flyable Boeing 777 trajectory. [The ATSB simulations](https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf#page=10) warn of uncertainties even with much more detailed modeling.

**Negative controls.** Keeping wings level after the same pullout sends A's required departure timing 13.2 conditional scales inward. Holding the steep angle instead, with or without a bank, trips the speed limits around 26 s after the first burst. Any later positions on those curves are mathematical extrapolations only. See [negative.csv](negative.csv).

**Retune only the bank hold at A.** [sensitivity.csv](sensitivity.csv) records all trials and failed brackets. The reference example peaks at 305 KCAS and Mach 0.759. The following changes illustrate which assumptions matter.

| Single change | Peak KCAS | Effect |
|---|---:|---|
| Recovery over 15 s | 280 | Passes the screens |
| Recovery over 45 s | 352 | Exceeds speed screen |
| Initial 430 kt true | 334 | Exceeds speed screen |
| Current OpenAP polar 0.024 + 0.047 CL² | 341 | Exceeds speed screen |
| First and second oscillator shifts +35 and +25 Hz | 316 | Passes the screens |
| First and second oscillator shifts +90 and +70 Hz | 336 | Exceeds speed screen |
| Settled 7° descent | 321 | Passes, reaching sea level after 376 s |

An alternative using the ATSB rounded slope of 1.7 Hz per 100 ft/min passes but misses the second frequency by 10.4 Hz. Retuned 20° and 40° banks also pass. A uniform 15 m/s wind toward the east or south passes terminal screens but misses the earlier 00:11 timing criterion with the fixed approach. If a timing shift is imposed, a combined shift of one model standard deviation can exceed an individual message's one-standard-deviation screen. These tests are deliberately varied assumptions, with no frequencies of occurrence assigned. Failure to bracket a duration does not exclude a solution with other controls.

**Decision.** Check usable sonar swaths, terrain shadows and repeat passes at A and B. The trajectories make the gap worth testing against survey records only to the extent that it already survives the coverage audit. They do not raise its rank over other destinations. Information about the airspeed and altitude at engine shutdown, the oscillator warm-up and the aircraft's actual response after the second signal would narrow the trajectory families. A true probability comparison would also need the earlier radar path, wind fields, fuel burn, a prior over flight controls and the probability of missed detection in surveyed areas. No probability or aircraft identification is inferred here.

## Reproduction

Run in this directory with Python 3.12, NumPy, SciPy and pyproj. No network or parent-directory files are needed. The 29 C-channel data points are supplied in c6.csv. Do not omit this input when copying the code.

    python -B solve.py
    python -B verify.py
    python -B stress.py
    python -B steep.py
    python -B earlier.py
    python -B holdout.py

[glide.py](glide.py) implements the force and energy equations. [history.py](history.py) supplies the precursor and geographic integration. [witness.csv](witness.csv) summarizes the paths and [path_A.csv](path_A.csv) and its four counterparts contain time series from 00:10:59.928. Time zero is the first log-on burst. [earlier.csv](earlier.csv) extends the comparison to the regular 19:41–22:41 signals. The kinematic stage uses cubic Hermite interpolation of the six published satellite states, then smooths the final course and speed change with a cubic over 900 s. In the trend family the early-minus-late speed is limited to 30 kt with each endpoint also limited to 395–485 kt. Satellite timing in the terminal solve uses local linear propagation. The independent signal replay uses cubic Hermite propagation for all three latest epochs.

[verify.py](verify.py) reads only exported trajectories and checks their sampled load and drag, energy, integrated angles, height and WGS84 positions. It recomputes signal frequencies using finite differences of the ranging paths. The largest terminal replay discrepancy across the five paths was 0.14 m horizontally. The largest specific-energy residual was 0.16 J/kg. This is numerical consistency, with no implication of geographic accuracy. The replay table is in [verification.txt](verification.txt).
