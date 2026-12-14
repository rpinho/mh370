# Seabed Constructor surface positions at 15 candidate centers

**No center meets the frozen exception rule.** The most useful timestamps to check against actual mission logs are below. Coordinates are snapshots from a third-party surface archive. They cannot establish underwater routes, launches, sonar operation, data acceptance or continuous vessel presence.

* **935 and 931** share the same two closest consecutive observations on 25 February 2018 at 06 and 07 UTC. Distances are 0.995 and 1.208 km from 935, 1.737 and 1.831 km from 931. The next larger requirement of three consecutive observations takes at least 5.878 km at 935. No center has three within 5 km. These two centers yield one lead.
* **1357** has five fixes within 5 km. The closest separated pair is at 09 UTC on 11 March and 22 UTC on 13 March, distances 2.212 and 1.725 km. The intervening track reaches 278 km from the point. The same pair survives a 24-hour separation criterion. Its local and corridor ranks are 0.140 and 0.300 before adjusting.
* **431** has observations at 23 UTC on 17 March and 00 UTC on 29 March within 2.961 km. The archive spans a 16-hour gap between these times. Its unadjusted annulus rank is 0.112. No separated pair meets the frozen exception rule.

## Why the strongest local contrast fails

For 935, only 2 of 8,192 annulus shifts and zero corridor shifts produce a consecutive pair as close. Bonferroni over 30 site/metric combinations yields 0.0110 and 0.0037. Yet a common shift can put *some* candidate and pair type this close in 15.49% and 11.69% of trials including the actual case. The first comparison tests site-specific extremeness and the second tests absolute proximity anywhere in the family. The frozen rule requires both ≤0.05 on both designs.

Excluding the immediate neighborhood makes a difference. Exploratory uniform-area disks of radius 2 km and 10 km give unadjusted ranks of 0.1042 and 0.0045 for 935. A 1–5 km annulus gives 0.0073. All fail Bonferroni. Moving 935 by 200 m in 32 directions changes the consecutive radius to 1.008–1.408 km. The archive shows common coordinate increments of roughly 250 m on each axis in this region. A precise 1 km threshold would be fragile.

## Inputs, comparison, checks

Frozen plan 5026cff preceded measurement. The 15 has_disk=yes rows come from markfullscan/src/primary_refined.csv. Four cached sc1.js through sc4.js archives in markshipdays/src contain 3,182 unique UTC hourly timestamps between January 19 and June 9. Intervals are 3,176 one-hour and one each at 2, 16, 18, 79 and 86 hours. The hourly archive may itself be processed. No tracks were interpolated here. The tested sites were selected by other criteria and the comparison does not account for additional searches outside these 15 points.

For each center, minimize the larger geodesic distance over observations one hour or at least 12 hours apart. Adjacent columns and a running prefix minimum compute those two values. Formal ranks censor at 10 km with inclusive ties. Descriptive estimates are uncensored. WGS84 geodesic displacements preserve common local east/north shifts across all 15 sites, including adjacent centers. The 2–10 km annulus samples uniformly in local area. The second design samples ±2–10 km along a 45° corridor with ±1 km transverse offset. A straight corridor is approximate. Neither design ensures equal seabed, survey priority or exchangeability. Results are spatial comparisons and cannot be treated as calibrated survey probabilities.

Before real measurement, 4,096 irregular trials matched all-pairs enumeration, 4,096 per injection type succeeded, 12,288 broken or absent controls produced zero proximity hits and 4,096 geodesic prefilter checks matched dense computation. Random-index family checks preserve the 30 correlated columns. Among 4,096 pseudo-targets on the actual annulus and corridor designs, the minimum-radius criterion flagged 206 and 195 respectively. Reusing the same shifts makes this a rank implementation check only.

See descriptive.csv, pairs.csv and fixes.csv for timing evidence, ranks.csv for both primary designs, adjacent.csv and jitter.csv for exploratory stress tests. Reproduce locally with Python 3.12 and requirements.txt installed by setting PYTHON to an absolute interpreter path and running sh clone.sh. This reuses the two hashed private sibling caches and checks outputs plus clean Git state. No external actions.
