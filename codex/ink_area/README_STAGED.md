# Staging notes for ink_area (read with README.md)

`README.md` is Codex's text, unchanged. This note marks which claims can be checked from the files in this folder.

## Checkable from the staged files

- The nearest visible positive-cell distances for FE0194 (7.91 km) and A, B, C and 12062 (6.02, 4.89, 10.88 and 5.06 km). `regress.py` computes them from `auv.npz` and `sites.csv`.
- The positive overview area of 16,624 km², from `auv.npz`.
- The geodesic-area and translation-recovery controls.

## Depend on an external input (`fig65.jpg`, see FETCH_FIG65.md)

These three claims were measured from ATSB Figure 65, which is not included here. This folder holds their stored outputs (`area.csv` and `offsets.csv`), and those can be checked for internal consistency. Reproducing the measurement requires fetching the figure, the same way other studies treat raw archive inputs that are not shipped.

1. **Ink area:** about 33,516 km² for the union of the three campaign markings, 24,690–49,451 km² by threshold (`area.csv`, from `area.py`).
2. **Registration:** all 12 estimates favour moving the diagram one pixel south (`offsets.csv`, from `register.py`).
3. **"All four inside Equator":** A, B, C and 12062 lie inside the magenta Fugro Equator region, including after a one-pixel erosion (`core_*` columns of `offsets.csv`).

`survey.png`, the chart linked at the top of README.md, overlays Figure 65 and is not included for the same reason. `plot.py` regenerates it once `fig65.jpg` is present.

## Comes from another study

- FE0194's identification (sonar file, ping and date) comes from the sibling `contacts` study (`../contacts/REPORT.md`), which is not in this folder. Here FE0194 is only a coordinate in `sites.csv`.

## Not included

- `RECORDS.md`, a records lookup with a draft inquiry, is excluded from publication. README.md still links to it. The 22 lookup polygons it describes are in `record-zones.geojson`.
