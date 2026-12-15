# Referee record: dnbside

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; Amendment 1 re-referee with the study's inputs, after a first 12-15 run gave FAIL only because inputs were missing)

* Question: Can a known surface light (gas flare or beacon) produce the dark-sided March 7 2014 VIIRS DNB spot: a bright neighbour plus flanks below background?
* Headline: "Yes in a brightness-rescaling experiment, but with limited support from the observed controls." One persistent offshore light (s_4548), scaled down onto a measured background, reproduces both features. Nonoverlapping backgrounds give none.
* Numbers rerun: Full `replay.sh` with the EOG CSV argument: `catalog.py`, `test.py`, `degrade.py`, `report.py`, `bias.py`. All 16 tracked outputs are byte-identical (SHA256SUMS OK before and after). Every README number I checked matches (about 40 values).
* Referee notes: The template never makes the flank deficit. Every template has positive flanks (minimum +1.48%), and the deficit comes entirely from the background chip. The 6 joint hits come from only 4 background patches, and one patch gives 3 of them. The rate is 6 in 211,566 and 0 in 24,210 nonoverlapping. The raw DNB granules are not present, so `sites.npz` is checked only against the author's hash.

## Referee detail

**Question.** The March 7 2014 (day 66) VIIRS DNB candidate at 5.3686°N 94.1292°E has a 12.559-scale central excess. Its strongest neighbour is +4.894 scales and the mean of its left and right flanks is −1.612 scales. Can a real compact surface light produce that shape?

**Reproduction.**
- `sh replay.sh ../annual_flare_site_records.csv` ran in about 10 s. The EOG CSV matches the published hash in `EOG.sha256`, and `catalog.py` regenerates `anchors.csv` byte for byte.
- `test.py`, `degrade.py`, `report.py` and `bias.py` regenerate `radius.csv`, `shifts.csv`, `fixed.csv`, `degraded.csv`, `injections.csv`, `sets.csv`, `unique.csv`, `variants.csv` and `cases.csv` byte for byte, and every built-in assertion and regression passes.
- `grab.py` (DNB granules → `sites.npz`) could not run because the 36 NASA granules listed in `RAW` are not in the tree. The README marks this step as optional for offline replay.

**Numbers checked against the CSVs (all match).**
- 11 flare sites plus 4 beacons. s_4548 is 412.85 km from the candidate and is the local maximum on 9/9 passes at 82.87–1159.17 scales, at most 297.7 m from the centroid. The day-66 excess is 48.15 vs 0.724 (≈67×).
- s_4548 passes the peak screen 8/9 times and the interior screen 6/9. Day 59 has a 117-pixel patch. Shifted controls pass 0 of 3,961.
- 71/96 site passes vs 2,537/48,090 shifted centres. 56 fully-in-scan associations collapse to 50 distinct templates, with a minimum flank fraction of +1.48% against the candidate's −12.84%. 17 templates have a dark background, and 5 of those have a neighbour ratio in 0.2–0.6 (candidate 0.390).
- Beacons give 1/36. The Perak day-65 hit is 0.729 at 520 m, +9.05 / +7.98 scales, and lies across a scan edge.
- The injection table matches.
- Overlap counts match: 5,788 patches, 4,415 distinct, 505 disjoint.
- The single fixed-light witness uses the day-61 template on the day-61 background at (585, 1217), and that patch appears in both the Benggala and Rondo extracts.

**Caveats a reader needs.**
1. **The light does not produce the deficit; the background does.** Every one of the 50 templates, including all s_4548 templates, has *positive* flanks. In every joint hit, the low flank comes from the background chip's own flank texture: −1.98 to −3.10 scales before adding the template. About 2.2% of the 5,788 backgrounds have flanks ≤ −1.612 on their own. "One persistent offshore light … reproduces both the bright neighbouring row and the unusually low mean of the two flanking pixels" is true of the composite, not of the light. A more accurate summary: a bright neighbouring pixel from the light, combined with a rare low-flank noise patch, can match the candidate's two thresholds.
2. **Very few independent hits.** The 6 distinct-centre hits come from 5 templates on only 4 background patches. Three of the six use one patch: day 66, row 729, column 1422. The rate is 6 in 211,566 (≈0.003%), and 0 in 24,210 when backgrounds do not overlap. For s_4548 the count is 1 hit, and 0 with nonoverlapping backgrounds. The README says the six hits are not independent; a reader should also know they come down to about 4 background chips.
3. The joint thresholds come from this same candidate, the selection rules were tuned after an earlier exploratory result, and the background pool comes from beacon and candidate neighbourhoods. All of this is disclosed.
4. The DNB cutouts (`sites.npz`) cannot be traced back to the NASA granules from what is here. They are pinned only by the author's own hash.
5. The README says "solar-night", but the code applies no solar-zenith cut. The granules (18:30–19:42 UTC, ≈01–02 local) are night-time by construction, so this has no practical effect.

Verdict **PASS-WITH-NOTES**. The hedged headline ("limited support", "neither source identity nor a rate") is mostly appropriate, but caveats 1 and 2 should accompany any citation of it.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `RAW`: type excluded (noext) 3960 37a78a3785f6dd1b0598f91867bd7a5079dc8b0b5f82c838dfa39c56308a9a1e
- `sites.npz`: array over limit 18047215 d522a45f70e1762977a53a452a2cdaa395709409f36936c9cb0734e61555d118

`SHA256SUMS`: 2 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
