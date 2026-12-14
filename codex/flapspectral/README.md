# A strong, recurring spectral contrast in late March

**All four blue bands were lower in 2014, and all six longer bands higher, than in each of the six surrounding years. This sign pattern also occurred in 2010 against the long-run median. The full reversal occurred in 2006.** Magnitude was unusual, but its rank missed the predeclared stability test. Reflectance alone gives neither an identity nor a source location. Private.

## Measurement

[Original NASA Aqua MODIS Level 3 remote-sensing reflectance](https://oceandata.sci.gsfc.nasa.gov/opendap/MODISA/L3SMI/2014/0322/AQUA_MODIS.20140322_20140329.L3m.8D.RRS.Rrs_412.4km.nc.das), 4 km, 8-day day-of-year 081 composite in each of 2003–24, 89–94°E and 37–39°S. Calendar dates March 22–29 in 2014 (global file coverage extends to March 30 02:25 UTC) and one day earlier in leap years. Processing R2022.0 through 2020, R2022.0.1 in 2021, R2022.0.3 in 2022–24. The 2014 spectrum covers 5743 of 5760 cells, 99.70%. Only 2020 failed the spatial gate, with 22.88% valid cells and 16 of 40 qualifying tiles. All 220 arrays and 220 attribute records are included.

Each year uses the same valid center pixels for all ten bands. Each band median within half-degree tiles is summarized by the median of those tile values. The table gives differences from the band-specific medians of 2011–2013 and 2015–2017. Percent changes in low-reflectance red bands can be large for modest shifts on the absolute scale.

| nm | 2014 Rrs, 10⁻³ sr⁻¹ | Six-peer median, 10⁻³ sr⁻¹ | Change |
|---:|---:|---:|---:|
| 412 | 6.4375 | 8.0953 | −20.5% |
| 443 | 5.3285 | 6.6788 | −20.2% |
| 469 | 5.0735 | 6.1788 | −17.9% |
| 488 | 4.7640 | 5.6020 | −15.0% |
| 531 | 3.2005 | 2.8915 | +10.7% |
| 547 | 2.6150 | 2.2563 | +15.9% |
| 555 | 2.2765 | 1.9395 | +17.4% |
| 645 | 0.2940 | 0.2123 | +38.5% |
| 667 | 0.3000 | 0.2475 | +21.2% |
| 678 | 0.3550 | 0.2798 | +26.9% |

## Frequency and nulls

Against the common 21-year reference, **2/20 other years** had all four blue and all six longer signs strictly opposite, one in each direction. Four of 20 pass the looser 3/4 and 5/6 rule. Leave-one-year-out baselines give 3/20 strict, adding 2013 in the reversed orientation. Detrending gives 5/20 strict. Using each eligible year's own three preceding and three following years gives 2/10 strict, the same two years as the common reference. Only 11 full seven-year windows are available after coverage and edge exclusions. Holding the 2011–17 six-peer baseline fixed for every year instead gives the 2014 orientation in 2010 and 2022 and the opposite in 2011. Baseline choice matters.

For the primary contrast H, subtract the band's common median and divide by 1.4826 times its median absolute deviation. H is the median of the four blue scores minus the median of the six longer scores. In 2014 H = −2.886, highest absolute value among 21 eligible years (runner-up 2018, +2.798, lacked coherent signs). Removing any of 469, 488, 531, 547 or 645 nm moves 2014 to second. Pixel medians also place it second. The primary extreme criterion therefore fails. The six-neighbor score of −8.839 is largest in its smaller sample but depends strongly on six estimates of spread. H is not a Gaussian significance.

In common-validity pairwise tests 2014 beats 13 of 20 other years in all ten specified directions, including each of the six nearby years. Only 2014 beats all six temporally adjacent neighbors in either orientation among 11 eligible centers. This last six-for-six check was added after seeing the individual comparisons. For the observed 2014 vector, 1716/38760 possible six-peer groups (4.43%) meet the same condition. The other-year spectra are real, correlated ten-vectors. These counts cannot account for the selection of location, dates, target or bands.

Pairwise blue-band correlations across eligible years range from 0.952 to 0.979. No product of independent band probabilities is applicable. In 4096 common spatial block draws per scheme, strict 2014 signs persist in 92% for tile resampling, 79% for columns and 100% for rows. Strict signs plus first place persist in only 56%, 48%, 51%. One tile resample had inadequate coverage. Drawing whole historical spectra with replacement 32,768 times, the joint sign and extreme-score test recovers 24%, 69% and 97% of imposed coherent offsets at 1, 2 and 4 robust scale units. At 4 units common to all bands it flags zero. These are sensitivity checks on 21 spectra, not a larger archive. Atmospheric correction, water composition, other seasonal changes and sensor effects remain alternatives. A useful next test would be a separate ocean-color instrument reprocessed over identical cells and dates with retrieval quality and neighboring regions held fixed.

## Reproduction

Frozen plan c9372d7. DECODER.md predates outcome measurement. OTHER.md marks post-measurement diagnostics. Run sh replay.sh under Python 3.12.13 with requirements.txt. Raw NASA responses in raw/, URLs, processing revisions and SHA-256 in sources.csv. Original 412/555 nm files copied from the authorized raw cache only. For separate network regeneration in an empty copy run python acquire.py --network-only. Independent verification uses scalar coordinate bins and standard-library XDR decoding. Attributes specify signed Int16 counts, valid −30000 to 25000, fill −32767 and nominal scale 2×10⁻⁶ with offset 0.05. Retain valid negative values. See coverage.csv, spectra.csv, polarity.csv, counts.csv, deletion.csv, overlap.csv, resampling.csv, blocks.csv, dominance.csv, correlations.csv and stress.csv. No external release.
