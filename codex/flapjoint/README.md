# How distinctive was the ocean signal around March 8?

Private coordinator check. The **late March peak is reproducible**. The observations also show a large regional elevation already present in February. Treat this as evidence about ocean color. It cannot identify a plane, debris, chemical composition or the cause of the later increase.

### The timing test

On February 10–17, February 18–25 and February 26–March 5, **all three measures were already first of 21 years** in the same region. They remain first after including 2024. In each band the 2014 value exceeded all 58 qualifying year-window comparisons over the same cells in the original panel. Coverage in the box was 58%, 93% and 99.7%, respectively. These comparisons overlap and are highly correlated.

A separate instrument, [Suomi NPP VIIRS](../../flapviirs/src/README.md), independently ranks both carbon and attenuation first of 15 years for the same three earlier periods. On March 5 its daily product covers 96.94% of the region. March 8 covers only 24.76%. This timing constrains hypotheses about the broad elevation. A smaller additional perturbation around March 8 remains unresolved.

### Paper replication

[Tetrick v1, Table 3 and sections 2.5 and 4.1](https://zenodo.org/records/20263776/files/MH370_CSSRDAS_Preprint_Tetrick_2026_FINAL.pdf#page=7) specifies the 21-year Aqua record from 2003 through 2023 and day 81, in 89–94° E and 37–39° S. We replicated the eight tabulated products despite the prose mentioning seven. [Seven of eight ranks match](table3.csv). Chlorophyll, particulate organic carbon and light attenuation rank first. Their unweighted leave-one-out scores are 4.31, 3.47 and 3.34 versus 4.32, 3.48 and 3.36 printed. Particulate inorganic carbon ranks ninth versus seventh printed, even after latitude weighting or retaining every non-fill value. The difference is unresolved.

The same three variables rank first for 2014 in **all five** seasonal bins from March 6 to April 14. Among [103 eligible year and date combinations](panel.csv), all five simultaneous highs belong to one year. The 2024 extension gives the same result. Restricting coverage to 50% drops two dates in 2014. On March 22–29 the weaker of the three standardized scores still exceeds 3.5 at that cutoff. The preprint’s site and variables are selected. Across the other 20 years at day 81, [pairwise correlations](correlations.csv) run from 0.924 to 0.983. Counting three independent tests or treating repeated days in a composite as fresh samples would overstate the evidence. A joint rank is descriptive. This is not a calibrated false-positive rate for the original search.

### Checks and limits

- [Timing and co-observed cells](timing.csv) use the same dates across years and within each band compare the 2014 area-weighted mean to historical peers on at least 25% shared area by pixel count. Variable cloud cover affects ranks. The first eight composite periods finish before March 8. Day 65 straddles it. Days 89 and 97 in 2022 are short products (two days and three hours) and are excluded from comparable full-period tests.
- The [earlier baseline](../../flapearly/src/README.md), [moving boundaries](../../flapspace/src/README.md), [2013–14 maximum](../../flapprior/src/README.md) and [attenuation controls](../../flapopticalhistory/src/README.md) address different alternatives. Results for different products from the same satellite can move together. Independent workers were isolated from this synthesis.
- Run sh replay.sh from a sibling checkout, retaining original folders. [Seasonal inputs](sources.csv) and [earlier inputs](earlysources.csv) list hashes and NASA queries. Total 1,056 grids plus 1,056 metadata responses. 4,096 correlated injections, moved peaks, two algebraic implementations and damaged payload checks are implementation tests only. The observation of elevated color before the loss rejects an onset entirely after March 8. It cannot exclude a separate later event.
