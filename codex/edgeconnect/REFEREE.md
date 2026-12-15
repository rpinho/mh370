# Referee record: edgeconnect

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Are the 12 empty disks one region open to the map exterior?
* Headline: One blank region, connected to the outside of both Phase 1 grids
* Numbers rerun: `inject()` and backscatter-only check rerun: identical to result.txt; walk.csv verified as a 1,849-step 4-neighbour path to the west edge
* Referee notes: depth.npz and global5.npz not staged: the depth, combined-mask and full-extent flood fill cannot be rerun

## Referee detail

- **Can't run:** depth.npz and global5.npz were not staged (SHA256SUMS fails for exactly those two), so replay.sh cannot run. Rebuild scripts need `../../records` and similar.
- **Rerun:**
  - `check.inject()`: 4,096 rings pass.
  - `check.run('back')` on back.npz: identical to the backscatter block of result.txt. Distance range 2,395.8–3,055.4 m; nearest WGS84 centres 2.40–3.06 km; one component holding all 12, exits N/E/W at 0, 250, 500 and 1,000 m dilation; 2,233 / 2,150 / 0.
  - walk.csv: 1,850 distinct cells, 1,849 unit 4-neighbour moves, from (1325, 4549) to column 0 (west edge), as in proof.txt.
- **Not checkable:** the depth, centre and any-overlap blocks (1.06–2.32 km; N/E exits; 1,712 of 4,096 sampled cells with 0 enclosed), and the full-extent flood fill (proof.txt). The README numbers do match the shipped result.txt and proof.txt (245,994 + 5,109,366 = 5,355,360 cells).
- **Caveats:** opening.png is referenced in the README but not staged. The walk cannot be checked against the mask.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `depth.npz`: array over limit 4955 13cc63c12c03c489f7774bb36436116f19fcb055dcb9550812c247a74f77a851
- `global5.npz`: array over limit 95781 778647a3d72ea9c96fe5ba4da9f43596f5b05d2c3f0a50d3a5acb7ba6d184e07
- `opening.png`: type excluded (.png) 130247 3614010e54312b2b7b56ef15298b28cc3210d8cb9c8e81ad55179cd49013c958

`SHA256SUMS`: 2 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
