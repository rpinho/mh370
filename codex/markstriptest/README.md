# Private audit of 2018 survey geometry

The model closes a 139-point line whose endpoints are 191 km apart. Its filled area is 148,853 km². The digitized Malaysian progress map covers 104,008 km². Of the 48,520 km² inside the fill but outside the trace, 21,954 km² also lie inside the earlier survey outline. Another 3,675 km² lie in the trace alone. Removing the entire earlier footprint improves intersection over union from 0.658 to 0.754, but also loses some mapped strips. Neither mask establishes accepted vehicle lines. Dates, digitization and the difference between survey bounds and coverage all matter.

Run sh replay.sh in a sibling checkout with the existing local caches and surveygap environment. See INPUTS.sha256, areas.csv, area.log and rebuild.log for source and controls. The source fields match within 8e-8. rank.csv holds all sensitivity cases with top.csv and change.csv. Substituting the trace alone puts block (45,9) first for all three priors. That block has 18 out of 25 cells without source depth samples. See ../../marknative/src and ../../markalltiles/src before interpreting the change. No location inference.

Trace from lilani-dk/mh370-open-search-map at ce76ce314641f8e6443112d59dfd003943b5605e, layers/oi-2018-coverage-traced.geojson, based on Malaysia Update 18. Retain original licensing and attribution. Private local analysis only.
