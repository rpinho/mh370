# Does interpolation explain the fuel disagreement?

**A curved interpolation cuts the estimated deficit to 1,472–2,154 kg** across the eight [FL380 routes](../pressurefuel/README.md) at 00:17:29 UTC. All eight still run short with a 3% reduction in flow. All eight reach cutoff with a 6% reduction. The latter stress was added after the planned tests to compare with the previous calculations. Neither percentage has a measured probability.

To check which approximation best reproduces the [shared endurance table](../fuelrange/REPORT.md), we withheld each interior speed at FL350 and FL400 in turn. We refitted the global model without the selected row. For the other methods we interpolated within the remaining speeds at that level. Removing the endpoints would require extrapolation, so this check has only five cases.

| Method | Mean absolute flow error | Worst absolute flow error | Baseline fuel deficit |
|---|---:|---:|---:|
| Linear inverse endurance | 1.88% | 3.05% | 1,896–2,745 kg |
| Shape-preserving cubic inverse endurance | 1.03% | 1.58% | 1,472–2,154 kg |
| Shape-preserving cubic speed divided by range | 1.17% | 2.11% | 1,440–2,087 kg |
| Smooth global fit | 1.55% | 2.37% | 987–1,585 kg |

The cubic inverse-endurance method wins on both error metrics in this small comparison. The linear method overestimates flow on all five held-out rows. The smooth fit underestimates flow on both withheld FL400 rows. The cubic variants interpolate across altitude linearly. This test cannot establish the true flow between flight levels or at the fastest speeds. It uses one shared table with rounded values, uncertain initial fuel, a modeled aircraft path and no final descent. Evidence for or against any position remains conditional.

[Held-out errors](holdouts.csv) are signed percentages relative to inverse hours. [Initial fuel margins](stress.csv) use negative kg for a deficit. Run `sh replay.sh` here with sibling packages and Python 3.12, NumPy, SciPy and pyproj. The script tests shape preservation and swapped data on 4,096 random monotone curves, verifies the linear margins to 0.05 kg through independent reverse integration and accepts a relative package path. A first run with a relative path lost the package location during nested imports. The replay now resolves the path before importing any local component.
