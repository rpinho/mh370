# Referee record: disposition

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: What happened to the 41 Level-2 contacts in the GA Phase 2 layer?
* Headline: None is verified as wreckage. 13 of 41 have no follow-up code; 8 of those are >5 px from any investigation symbol in 2017 Fig. 66.
* Numbers rerun: Scripts blocked (PDFs, ship-track `*.js`, shapely). Recomputed from `p2.geojson` and `audit.csv`: 41/43 Level 2; code split 11/2/15/13; 10/8/7 beyond 1/5/10 px. December AIS column 86/86 match
* Referee notes: "FD0177 second contact 370 m away" is unsupported by any file here. The report omits that FE0194 and FE0196 lie inside the OI2018 and ATSB polygons. FE0086 (6.43 px) is marginal at the 5 px threshold

## Referee detail

- **Rerun:** none possible (PDFs and ship-track `*.js` excluded; shapely). The input hashes in `sources.csv` match. Recomputed:
  - 43 rows, 41 Level 2.
  - Follow-up codes: 11 ROV only, 2 AUV+ROV, 15 AUV only, 13 blank.
  - Distances: FE0194–FE0196 8.957 km; GP-038 39.74 NM from the 2022 review centre.
  - `audit.csv`: all 30 coded rows within 0.78 px of investigation ink; 10/8/7 blank rows beyond 1/5/10 px.
  - December AIS column: 86/86 match.
- **Caveats:**
  - "FD0177: second contact 370 m away" has no supporting file.
  - The page and pixel columns rest on the PDFs, accepted from `checks.log` and `replay.log`.
  - FE0194 and FE0196 are inside the reconstructed OI2018 and ATSB polygons (`tracks.csv`). This is unreported, and it weakens the "open records question" framing.
  - The 5 px (~5.5 km) "well clear" threshold is arbitrary; FE0086 at 6.43 px is marginal (flagged in the report).

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `__pycache__/`: excluded dir (vendored/cache/git/raw)  
- `2017c.pdf`: type excluded (.pdf) 41685870 bb6ccea27d83d42caeaea2dfaad9c8b0b8e9e12c7e75c103fbf0e09628509bf3
- `2017c.txt`: over 500 KB 889094 ecd6038586a238336394611f85451d6b003c7d6abeaf56ca6caecd1cca5c53b2
- `2018.pdf`: type excluded (.pdf) 8399521 b39fa554b38c8e156fbb0f09567de0baf32bafaf012b0f2b80133745f3ed1f32
- `2018.txt`: over 500 KB 807683 c2af8f3fcdfa3dcdcbaa095d2dcd57e515152d23cbd665f1d3636d3f54968dd4
- `2025.html.temp`: type excluded (.temp) 159 1ff727c73b51aeb20dffb7693cea276aac3eca6826211359ce92be3621b2d2dd
- `2026.html.temp`: type excluded (.temp) 159 1ff727c73b51aeb20dffb7693cea276aac3eca6826211359ce92be3621b2d2dd
- `GP.pdf.temp`: type excluded (.temp) 159 1ff727c73b51aeb20dffb7693cea276aac3eca6826211359ce92be3621b2d2dd
- `Iannello.html.temp`: type excluded (.temp) 159 1ff727c73b51aeb20dffb7693cea276aac3eca6826211359ce92be3621b2d2dd
- `MH370-disposition.zip`: type excluded (.zip) 32078 83aef65b9cd40a03d19cdad4363e8c63a4a922274736813be9edae2e203d4da6
- `fig66.png`: type excluded (.png) 1479649 ff322743dcac0fb57feae205ed8966eaa6d8848282075e6ee76a18103466f820
- `map.jpg`: type excluded (.jpg) 206695 7850202b523009a31e32b04ceb465ed239a34d81cacefc3823fab991efda686a

Line endings: the copy the referee saw had CRLF converted to LF by a staging bug (the referee flagged that this breaks checksums). The files published here keep Codex's original bytes.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
