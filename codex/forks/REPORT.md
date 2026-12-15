# MH370 | What one extra second does to a simulated endpoint

**This test cannot locate the aircraft.** A simulated recovery and turn can reach the preselected sonar gap at A. The same simulated history through the last transmission also permits endpoints 124 km apart. Holding the bank for one second longer or shorter moves the endpoint about 1.9 km. That matters because some apparent gaps are only a kilometre or two wide.

![Five simulated trajectories with the same final observations](branches.png)

## What changed

We used the [conditional flight model](../dynamics/REPORT.md) and its fixed initial state for A, at roughly 34.485°S, 93.501°E, 10 km altitude, southbound at 360 knots. The starting position and recovery were chosen to produce an example that reaches A. This is deliberately favorable to that hypothesis. We kept the path through both final bursts, the subsequent recovery, wind assumption, aerodynamic model, roll transitions and 30° peak bank the same. Only the duration of the bank plateau changed. The zero-second case still rolls into the bank and immediately rolls back out. All paths assume a recovery into a prolonged glide. We have no evidence that such a recovery occurred.

The positions are a demonstration of model sensitivity. The observations cannot distinguish between maneuvers after the last signal. This example quantifies how much geography that leaves open even under restrictive assumptions.

| Extra seconds relative to the fitted 38.714 s | Distance from A | Map 1 | Map 2 |
|---:|---:|---|---|
| −5 | 9.50 km | Inside | Inside |
| −1 | 1.90 km | Inside | Outside |
| 0 | 0.00 km | Outside | Outside |
| +1 | 1.89 km | Inside | Outside |
| +5 | 9.44 km | Outside | Inside |

Inside and outside refer to two public estimates of search coverage. See [the exact signed distances](mask.csv). The first uses [arniXIII](https://github.com/arniXIII/mh370/tree/56af9a46c34eb6349385c6e5fbec6ea43a856124), the second [Frederik Lilani's map](https://mh370map.com/data/search_areas.geojson). Negative is inside. Both include approximate survey boundaries. The experiment illustrates why an apparent gap cannot validate a fitted path when that gap was used to choose the path. One should also avoid ruling out sites solely because they are outside a conventional corridor. The 80-second example is 32.85 NM from our earlier reference arc, well beyond the typical 25 NM screen. It was selected as an extreme illustration, with no evidence for that duration.

## Verification and limitations

[fork.py](fork.py) propagates position forward in geodetic coordinates with a different numerical integration method from the inverse calculation. It reuses the flight dynamics and assumptions, so this checks numerics only. It compares the last observed positions and modeled frequency offsets, verifies the same illustrative load, speed and lift limits on 88 paths and tests smaller step sizes at three durations. The fitted endpoint reproduces A within one metre. The 124 km figure is geodesic distance between the zero- and 80-second cases. Neither the tested durations nor their frequencies estimate odds.

Run `python3 fork.py`, `python3 classify.py` and `python3 plot.py` in this directory. The files [endpoints.csv](endpoints.csv) and [branches.csv](branches.csv) contain the numerical results. The arc column in mask.csv uses the earlier southbound 473-knot paired-burst reference for comparison, independently of the simulated starting speed. The accepted survey mask excludes proposed zones and ship polylines. No high-confidence mission swaths are inferred.
