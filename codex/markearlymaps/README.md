# Private early survey chart audit

All five blocks have **0/25 master-grid cell centers** on pale-green Diagram 2 shading in each of Malaysia's weekly reports [2](https://web.archive.org/web/20180216025307id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-2.pdf), [5](https://web.archive.org/web/20180302044511id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-5.pdf), [7](https://web.archive.org/web/20180317232243id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-7.pdf) and [8](https://web.archive.org/web/20180328102422id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-8.pdf). The dates through which coverage was reported are February 4, February 25, March 11 and March 18, 2018. The original centers are (39,8) and (43,8). The additional block is (45,9), flanked by (44,9) and (46,9).

|Block|Approximate distance from central point to nearest detected shading, report 8|
|---|---:|
|39,8|21 km|
|43,8|21 km|
|45,9|37 km|
|44,9|39 km|
|46,9|37 km|

These are distances to a cartographic symbol. The results cannot identify sonar swaths or establish that seabed was unsearched. The maps are cumulative, may omit narrow features and exclude other surveys. [Report 9](https://web.archive.org/web/20180328102419id_/https://oceaninfinity.com/wp-content/uploads/MH370-Search-Weekly-Report-9.pdf) p2 confirms a later increase from data verified during transit.

- Native page 2 JPEGs are from ../../markshipdays/reports, with PDF hashes in ../../markshipdays/src/reports.tsv. The master grid is copied from ../../markgrid/src/raw. All five direct inputs have SHA-256 in SHA256SUMS. The independent test plan is in FREEZE.md.
- Pixels refer to native raster positions starting at zero at top left. For reports 2 and 5 use eight graticule marks excluding the obscured middle cross. For reports 7 and 8 use only six outer-row marks, borrowing the grid labels from matching charts where clipped. WGS84 / UTM 46S with separate horizontal and vertical scales and translations fits these charts. Its leave-one-out RMS is 0.39–0.89 px, maximum individual error 1.73 px. A full affine fit performs slightly better on report 7 alone. A lon/lat fit including longitude squared and the interaction is less stable. All alternatives shift sampled positions by at most 0.4 px. These tests are conditional on the grid labels and do not rule out systematic cartographic error.
- Native RGB distance ≤30 from (170,208,195) plus at least 5/9 nearby pixels including self. Reference estimated from the main southern strip. The result stays zero at thresholds 15 and 50, across all three fits and every integer registration shift up to ±3 and ±6 px per axis. The closest sampled cell to primary shading is 13.45 px away. These are cell-center samples, not polygon intersections.
- Per chart, 4,000 injected translations/scales with subpixel perturbations pass the 2 px RMS and orientation check, and 4,000 nonidentity correspondence permutations fail. Additional synthetic controls recover 4,000 colored patches and reject 4,000 isolated matching specks. Retrospective real-map tests recover three common shaded points and three northern points that turn green only on the later pair. Repeated permutations of a small set do not imply statistical significance.
- Run `./verify.sh` from a clean sibling clone using ../../env/bin/python (numpy 2.5.5, scipy 1.18.1, Pillow 13.0.0, pyproj 3.8.0). The full counts and sensitivity ranges are in results.csv. Fit diagnostics in fit.txt use models 0, 1 and 2 in the order described above.
