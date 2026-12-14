# Private historical coverage audit

Prespecified in PLAN.md, commit b9079dc. Run sh verify.sh from the checkout with Python 3.12 and numpy, pyproj, shapely, pymupdf and Pillow on PATH. Inputs pinned by SHA256SUMS.

A (32.6388 S, 97.3478 E) and B (31.6801 S, 95.7251 E) both lie outside all three tested Geoscience Australia Phase 2 coverage layers. Each 10 NM disk has zero overlap. The Phase 1 background bathymetry layer includes A and 39.53% of that disk, versus zero for B. Neither result establishes whether a wreck would have been detectable.

The 2018 government Site 2 survey outline in Update 18, Diagram 2, lies 62.6 km from A and 15.0 km from B. About 4.9% of B's disk falls inside that outline. A separate public tracing of shaded coverage places the edge at 58.9 km and 12.4 km, giving 0 and 7.5% overlap respectively. A ±3 km stress on the trace gives B 1.0–16.8%. These estimates share one map. Eight manual graticule marks give an affine residual of 0.15 km, which excludes cartographic error. A native pixel color test varied sharply with the threshold and only part of A's disk fits this panel. It cannot refine these estimates. The robust finding is that B clips the 2018 map edge, with both centers outside. Update 18 stops on 27 May 2018.

No sampled ship fixes in either disk among 3,182 observations from 2018, 2,211 from 2025 through January 2026 and 1,055 from the latest track through 13 December 2026 20:30 UTC. Vessel data include transits and may contain interpolated locations. They cannot resolve vehicle tracks, swath width, acoustic shadows or missing operations. Malaysia's March 2026 report gives 7,571 km² surveyed under contract and mentions earlier operations without providing geolocated coverage. No claim that either disk was never surveyed is warranted.

## Sources and checks

- GA WFS via https://warehouse.ausseabed.gov.au/geoserver/ausseabed/ows with layer identifiers in GeoJSON. Files copied from agy_swarm_1213/mh370_sonar_audit/data/raw. All three Phase 2 geometries equal independently cached work/seabed files. The deep-tow layer self-intersects, so its northernmost latitude gives a conservative bound. Product envelopes can include holes. Separate AUV coverage remains unresolved.
- work/surveyinfill/src/data contained unchanged snapshots of the JS vessel series, u18.pdf and the external CC BY 4.0 lilani-dk/mh370-open-search-map tracing. Source details and government archive URLs in the trace metadata. chart.py uses the original Site 2 panel independently of trace coordinates.
- work/oi_update/motMarch.pdf from https://www.mot.gov.my/en/Kenyataan%20Media/Year%202026/MH370%20Search%20Operation%202025-2026%20-%20Update%20to%20Families.pdf
- WGS84 azimuthal equidistant overlap versus 40 m grid projected back to geographic coordinates. Offsets for 6,000 synthetic disks validated against analytic circle segments. Vessel distances cross-checked with WGS84 geodesics. No probability or likelihood derived.
