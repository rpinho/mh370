# Referee batch: MH370 w5 (blind)

Referee date: 2026-12-15. Reruns used `referee_appeals_1215/venv312/bin/python` on copies in `/tmp/ref_w5/`. The study folders were not modified and the network was not used.

| Study | Question | Headline | Verdict | Numbers rerun | Notes |
|---|---|---|---|---|---|
| `deadline` | Suppose the missing IFE connection at about 00:21:06 means impact had already happened. Could the aircraft reach each probe site from the second-burst locus in the 88.557 s left? | Minimum straight-line average speeds (10 km start, 180°) of A 566, B 538, C 706, W 882, SE 996 kt. A and B exceed an illustrative 500 kt under the nominal fit, and a −1σ timing shift reverses that. At least 20,923 ft/min of descent would be needed. | **FAIL** (cannot be checked) | `bounds.py` could not be rerun because it imports `../timing/timing.py`, which is not present. From `minimum.csv` I recomputed every derived column for all 135 rows: time window, speed, 500 kt shortfall, sink rate and 587 m height loss. All match. Every table entry in the report matches the CSV. | The core numbers are the nearest distances to the locus. They come only from the missing `timing.py`, as do the site coordinates (except C), so they cannot be checked. The wording is otherwise careful. "A and B exceed 500 kt nominally" holds only for the 10 km and 11.5 km starts. |
| `turnweb` | Does the public AusSeabed 5 m web tile service agree with the downloaded native products about where the 420 simulated endpoints fall on blank or imaged seabed? Does a box west of the endpoints show imagery? | Agreement at 420 of 420 points (51 transparent, 369 opaque and varied). For 39 points the whole tile is transparent, and 8 of the 12 other blank points sit on tiles with some pixels. All 21 west-grid centres are opaque and varied. | **PASS-WITH-NOTES** | `control()` rerun: 4,096 projection checks pass. The module-level set and count asserts pass (370+50=420, 51 blank, 39 disks). From `comparison.csv` I re-derived every group count in `result.txt`, and recomputed every row's tile name, pixel u,v and group from the code: 0 mismatches. All 288 manifest hashes match the hashes in the staging record, and `SHA256SUMS` passes. | The 288 tiles were not staged, so the pixel values and `audit.py` end to end were not re-executed. All 39 "disk" points, and 4 of the 12 other blank points, use one byte-identical 190 B transparent tile. That looks like the server's placeholder for no data. The "690 square kilometres" figure has no source, and the sampled box is about 4,830 km². |

## FATAL items

1. **deadline**: the result cannot be checked from what is here. `bounds.py` does `sys.path.insert(0,'../timing')` and gets `Case`, `replace`, `sites`, `nearest`, `pair` and `save` from `timing.py`. That folder is not in this batch. Every distance in the table, the 587 m height loss, and the coordinates of A, B, W and SE come from that missing code. The arithmetic after those inputs is correct, but the claim's substance (the nearest-locus distances) cannot be checked. Supplying `../timing` would probably be enough to rerun it.

(turnweb: no fatal items.)

---

## deadline

**Question.** The ATSB (Dec 2015, p. 14) expected an IFE connection at about 00:21:06 UTC, and none came. As a conditional stress test: if impact came before that time, could the aircraft reach five probe sites from the 00:19:37.443 second-burst locus?

**Headline.**
- The study's long-glide examples all still have the aircraft airborne at 00:21:06, so "if impact prevented the connection, all those examples fail."
- Under the deadline, the minimum straight-line speeds are A 566 kt, B 538, C 706, W 882 and SE 996. At −1σ they are 416, 388, 556, 732 and 1,146.
- Reaching sea level would need at least 20,923 ft/min of descent.

**What I checked.**
- Time window: 21:06 − 19:37.443 = 88.557 s. At 500 kt that is 12.30 NM. Both correct.
- `minimum.csv` has 135 rows (5 sites × 3 altitudes × 3 tracks × 3 z), as stated.
- For every row, `min_avg_ground_kt = |signed_nm|·3600/88.557` and `shortfall = |nm| − 12.2996`. Both reproduce to float precision.
- `min_avg_sink_fpm` implies a height at the second burst of 4,412.8 m, 9,412.8 m and 10,912.8 m for the three starting heights. That is a 587.19 m loss in every case, matching "loses about 587 m". 9,412.8 m in 88.557 s is 20,923 ft/min, as stated.
- Every number in the report's table matches the CSV rows for 10,000 m, 180° (to rounding).
- "A and B exceed 500 kt nominally; −1σ reverses both" is true for the reference motion.

**Could not check.**
- `nearest()`, the second-burst locus and the paired-burst timing model all live in `../timing/timing.py`, which is absent. So are the coordinates of sites A, B, W and SE; only C is hard-coded.
- The "long-glide examples" behind the bold "all those examples fail" are not in this folder either. Whether they are all airborne at 00:21:06 cannot be verified here.
- The ATSB page citation was not checked (no network).

**Wording caveats.** These apply even if the missing code is supplied.
- "A and B exceed that illustrative speed ceiling under the nominal reconstruction" depends on the starting height. At a 5 km start with z = 0, A needs 468–482 kt and B 440–454 kt (all tracks), which is below 500. Only 10 km and 11.5 km starts put them above 500 nominally.
- The CSV also shows C dropping below 500 kt (458–471) at a 5 km start with −1σ. The report does not mention this.
- The −1σ column runs the other way for SE: its speed rises from 996 to 1,146 kt. The table is correct but a reader should notice this.
- The 587 m loss is identical across all tracks and starting heights. It is a property of the single reference motion, not of each scenario.
- The report's own caveats are appropriate:
  - The absence of the IFE connection cannot establish an impact time.
  - The analysis ignores turns, heading and vertical motion.
  - It assigns no probability.
  - It draws no conclusion about aircraft capability.
- "Minimum" speed is a straight-line lower bound from the most favourable locus point, so the bound runs in the stated direction.

**Verdict: FAIL.** The derived numbers are internally consistent, but the result cannot be checked from what is present. The missing sibling code produces every distance.

## turnweb

**Question.** Does the live AusSeabed MH370 Phase 2 5 m web tile service, checked at z15 at each of 420 frozen simulated endpoints, agree with an earlier native-product test about which endpoints sit on blank seabed imagery? And does a 7×3 control grid west of the endpoints (86.7–87.7°E, 38.4–38.9°S) show imagery?

**Headline.**
- 420 of 420 points agree: all 51 native blanks are transparent at the centre pixel, and all 369 others are opaque with local variation.
- For the 39 points with 1 km of empty imagery, the whole tile is transparent.
- 8 blank centres are on tiles that have some pixels.
- All 21 west-grid centres are opaque and varied.

**What I checked.**
- Ran `control()` from `audit.py`: pyproj EPSG:3857 and the hand-written spherical Mercator agree to <1e-7 px on 4,096 random points. There are zero tile coincidences after a one-row shift.
- The module-level asserts pass: 370 native + 50 disk rows, disjoint and covering 0–419. 51 are blank, 39 have `blank_1km`, and every disk row is also a native blank.
- Every row of `comparison.csv` matches the code's recomputed tile file name, pixel u,v, row index and group (0 mismatches). There are 288 unique tiles, matching "288 unique requests".
- Group tallies from `comparison.csv` reproduce `result.txt` exactly:
  - disk: 39, all alpha 0, nonflat 0, no tile has pixels.
  - blank: 12, all alpha 0, nonflat 0, 8 tiles have pixels.
  - visible: 369, all alpha 255, nonflat 369.
  - west: 21, all alpha 255, nonflat 21.
- The manifest records 288 × HTTP 200. Each SHA-256 equals the hash recorded for the same file in `_STAGING.txt`. `shasum -c SHA256SUMS` passes.
- The windows are clipped as stated: 10 visible points and 2 disk points have 15- or 20-pixel windows.
- The west grid lies at 86.77–87.63°E, 38.48–38.82°S, wholly west of the endpoint set (endpoint longitudes 87.95–89.81°E).
- At 38.6°S a z15 pixel is about 3.7 m, so the "5 m" product is sampled at roughly native resolution.

**Caveats a reader needs.**
1. The tiles were not staged, so the pixel values, alpha, spread and "any" were taken from `comparison.csv` without being re-executed. `fetch.py` plus the recorded hashes allow a full replay with network access. `replay.sh` as shipped would fail here because `tiles/` is absent.
2. All 39 "whole tile transparent" points, and 4 of the 12 other blank points, map to tiles that are one identical 190-byte PNG (sha `d552c30f…`, 31 such tiles in total). This looks like the server's generic no-data placeholder served with HTTP 200. "Whole tile transparent" therefore means the service has no imagery for those tiles, not that real imagery happened to be blank. It also means PLAN's goal of telling "absent remote objects" apart from transparent pixels can only be read through this placeholder, since there were no 404s.
3. "Agree" means agreement of the centre pixel's alpha with the native blank flag (and, for the visible points, a nonzero R-channel range in a 5×5 window). That is a delivery-consistency check of closely related products, which the README says plainly.
4. "Not a verification of all 690 square kilometres": the 690 km² figure is not sourced or computed anywhere in the folder. The stated 1° × 0.5° box is about 4,830 km², so 690 presumably refers to the other team's unshared gap polygon. It should be attributed or removed. 21 opaque centres support only "imagery present at these 21 points".
5. The linked `../turncomplete/README.md` (the native-product test that defines the 51 blanks) is not present. The native blank flags are taken from `native.csv` and `disks.csv` as given.
6. The rows are correlated simulated endpoints, as the README states. No search-coverage or aircraft-location inference follows, and none is claimed.

**Verdict: PASS-WITH-NOTES.**
