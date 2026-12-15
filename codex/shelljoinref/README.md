# Can relabeling recover the February 25 scores?

**No consistent join was recovered.** Under the explicit assumptions below, even an arbitrary permutation of the 50,000 trajectories fails. This conditional result does not establish why the scores differ. It cannot distinguish different inputs, undocumented transformations, a different model run or an implementation detail.

## Evidence

I used the [v4 release](https://doi.org/10.17632/nr4vt4h8gt.4), its trajectory and DTW readmes, its supplementary Figure S4 and the [primary article](https://doi.org/10.1029/2023AV000915). The reported method uses tslearn and a three-day Sakoe–Chiba radius. The trajectory readme specifies 12-hour observations. I tested ordinary unscaled DTW on daily temperatures, with pointwise squared differences, a square root after summation, monotone steps and both endpoints required. The readmes do not specify every preprocessing choice.

* The parser verifies 309 observations per particle at the expected Unix times in sequential ID order. The score CSV uses each ID from 1 to 50,000 once, in ascending score order. File order and numeric ID coincide **only for the trajectories**. I checked scientific-notation timestamps as numbers. Exactly 6,233 locations occur at release. The initial position and temperature pattern repeats for eight full blocks. A further 135 lag comparisons differ, so assuming exact periodicity to the end would be wrong.
* The 155 midnight temperatures give 49,248 complete tracks. The best score among them is 6.85995 for ID 384. Midnight DTW for the five published IDs is 17.39 to 28.61. Four other conventions use noon with the last midnight appended, within-day means with final midnight retained, or midnight with either endpoint omitted from both series. ID 384 ranks first under all five conventions. This does not identify the historical winner.
* Each convention tested 312 arrangements including duplicates. They cover direct ID, score CSV row and its inverse, zero- and one-based lexical order and inverses, every nontrivial rectangular transpose of 50,000 entries, a transpose of the eight full blocks, position and SST sorts, reversal and cyclic off-by-one shifts. These are permutations of intact trajectories. At most **one** finite pair agrees within 0.000001 for any arrangement. Midnight ID correlation is 0.00862. Correlations alone use mean replacement for missing or infinite scores. Even unrestricted nearest-neighbor matching with reuse finds just 95 of 49,925 finite scores within that tolerance for complete midnight histories. Sorting both score lists by fit would manufacture rank agreement while leaving their values discrepant.

## A permutation-independent lower bound

For each day form the minimum and maximum isotope temperature within three days. Every admissible DTW path visits every simulated day and must incur at least the squared distance of that day's temperature from this interval. Sum the squared lower bounds and take the square root. To allow arbitrary local resampling, replace each simulated temperature by the entire range observed within a chosen time window. The distance becomes the gap between intervals, zero for overlap. Any missing simulated reading in a window makes that day's contribution zero. This relaxation also covers nonnegative weighted means with weights summing to one inside the window.

| Allowed simulation window | Smallest bound among 50,000 | Published scores below it |
|---|---:|---:|
| Midnight only | 6.58753536 | 224 |
| ±1 day | 4.92545508 | 41 |
| ±3 days | 3.35154156 | 8 |

The last row allows a separate ±3 days of variability **in addition to** the DTW band. All five published winners score between 2.76859 and 3.07119. No ID convention can bridge that gap under this model. The proof assumes the 155 daily isotope values as released. Dropping days, compressing missing histories, scaling temperatures, normalizing path costs or using a different isotope profile can break this inference. For example, dividing every score by the square root of its path length invalidates this numerical threshold. None of those alternatives is ruled out as a historical choice.

## Independent comparison to the plotted tracks

I read the exact legend colors and calibrated the axes in word/media/image5.png of the supplemental DOCX. Day zero is at the right. The tick spacing is approximately 22.806 pixels per day and 170 pixels per °C. Each of days 1 through 153 contributes the full vertical range of that line's exact color within two pixels either side of the calibrated column. I mask the legend, ignore absent colors and omit both endpoints. The black isotope line lies within 0.30 °C of the CSV on 129 of 133 visible days. This is a calibration diagnostic, not an exact reconstruction.

I counted a conflict only when the entire ink range was over 0.50 °C outside the simulated range from all half-day readings within ±3 days. Missing windows were free. Each row minimizes conflicts over all 50,000 possible assignments separately.

| S4 ID | Visible days | Fewest conflicts | Same-ID conflicts |
|---|---:|---:|---:|
| 2632 | 135 | 12 | 66 |
| 2410 | 145 | 9 | 84 |
| 3003 | 142 | 13 | 123 |
| 7228 | 153 | 16 | 121 |
| 3306 | 152 | 10 | 111 |

This test needs no score definition. It assumes the plotted lines represent local daily SSTs and the color legend and timing are usable. Different smoothing, plotting data or a different chronology could break that assumption. The score bound above is independent of image extraction.

## Checks and replay

The full masked dynamic program and C++ banded implementation agree on 4,096 random pairs at each of three radii. The lower bound holds on those cases and on every complete real series in each convention. A total of 4,096 synthetic noisy, partially hidden histories from known tracks all passed the interval check. No wrong pair or temporal scramble passed in 4,096 trials each. These controls test matching after extraction, not the image renderer. For the 300 distinguishable sampled ordering patterns, 2,048 injected permutations were recovered and 2,048 scrambles rejected. These are software checks, not statistical significance estimates.

Use Python 3.12 and a C++17 compiler. Place the original February trajectory CSV under the alias feb_all.csv alongside the other release files listed in hashes.txt. No data are committed. The script verifies the SHA-256 values from the release metadata. Run in an isolated checkout, as it creates a local temporary binary file.

```sh
uv venv --python 3.12
uv pip install -r requirements.txt
. .venv/bin/activate
sh run.sh /path/to/usf > replay.txt
diff -u results.txt replay.txt
```

The text output contains the precision used in this comparison. Numeric formatting may differ across platforms.
