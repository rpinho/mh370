# Independent calcite audit

Private. **2014 Z = +0.5554392122, rank 9/21.** For Aqua MODIS L3SMI PIC, DOY 81 of 2003–2023, 89–94°E, 37–39°S. Target 2014 March 22–29 mean 0.000199427925 mol m⁻³, 5,743/5,760 valid cells, 99.7016% of area. Mean of the other 20 annual estimates 0.000160499415, sample standard deviation 0.000070085995 (19 degrees of freedom). Eight annual means higher. This Z is a descriptive standardized difference. The population divisor would give +0.569869.

[Annual values and NASA URLs](annual.csv) · [Reductions](sensitivity.csv) · [Missing-mask controls](control.txt).

| Reduction | Z | Descending rank |
|---|---:|---:|
| Spherical cell area | 0.555439 | 9 |
| Equal pixel weight | 0.555894 | 9 |
| Ellipsoid area density | 0.555447 | 9 |
| Float32 decoding | 0.555439 | 9 |
| Positive only or fill-only mask | 0.555439 | 9 |
| Median pixel instead of mean | 0.865827 | 5.5 |
| Same pixels each 2014/reference pair | 0.456595 | 9 |
| Same pixels all years | 0.115416 | 11 |
| Exclude <50% area, drops 2020 | 0.508877 | 9/20 |
| R2022.0 only, 2003–20 | 0.394572 | 9/18 |
| Invalid control, replacing missing with zero | 1.541594 | 2 |

Source [NASA Ocean Biology Processing Group](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0322/). Used only the 21 PIC *.das and corresponding *.dods for DOY 081 in flapjoint/raw, copied to ../raw. Products R2022.0 with .1 for 2021 and .3 for 2022–23. Fresh NASA ASCII downloads in ../raw include a one-cell halo and confirm every interior packed integer across all 120,960 cells. Same-DOY nominal start on March 21 in leap years, March 22 otherwise. Source global time ranges can extend beyond nominal bounds. Packed valid range −32500 through 30000, fill −32767 excluded before multiplication by 1.99999999×10⁻⁶ and addition of 0.0649999976 in double precision. Exactly 94,439 valid values, no encoded zero, no other invalid code. Correcting the decimal scale to (raw + 32500) × 2×10⁻⁶ shifts the absolute 2014 estimate to 0.000199430001 and leaves Z unchanged. All 21 annual means equally weighted in the reference, independent of cell counts. Source display thresholds are not validity cutoffs.

The common mask across years leaves only 46 cells or 0.803% of area. Pairwise result standardizes the mean of 20 differences on their matched areas by their sample standard deviation. This is a separate diagnostic. Cross-band joint masks cannot be reconstructed with PIC alone. As an explicit loss test, independently dropping 5% of each year's valid cells at random preserved rank 9 across all 4,096 runs (central Z range 0.5450 to 0.5654). Adversarially removing the highest or lowest contributions from each annual field permits ranks 8–9 with 1% mask loss and 5–9 with 5% mask loss. These are bounds on specified extra exclusions, not estimates of the actual masks. Each adversarial subset of fixed size is optimized by retaining the largest weighted residuals from the current candidate mean until the optimized mean converges, verified against 8,192 small exhaustive extrema. Deliberate zero filling biases incomplete reference years downward.

Run sh replay.sh in a sibling checkout beside ../raw with ../../env. Original URLs derivable in acquire.py. No publication, communication or other research files used.
