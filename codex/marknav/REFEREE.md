# Referee record: marknav

**Referee verdict (blind, clean-room Claude): PASS-WITH-NOTES**

- Question: Do operator graphics place the ten equipment-failure points and 12062 inside the old search zone?
- Headline: Yes in both (2019 slide, 2024 proposal); the shading cannot confirm coverage; no new M167 record.
- Numbers rerun / recomputed: Not rerunnable (images and relief grids absent). Recomputed from `sites.csv` (336 rows) and `comparison.csv`: ranges 12062 9.23–16.08 km, A 8.92–15.78, B 10.05–17.08, ten marks 11.49–20.39, Q 0.57–8.72; all 13 gray and more than 3 px from green except Q; 2309/2470 and 753/9168.
- Referee notes: Registration is texture-based on relief with no graticule. The README's own 95th-percentile shift is 1.4–3.4 px (up to ~10 km at 2.91 km/px), comparable to the smallest distance (8.9–9.2 km). The "direct counterexample" wording is fair at the 10–20 km scale, weaker for A and 12062. The 2024 graphic predates the campaigns. The mark/landmark reconciliation was found after scoring.

## Referee FATAL-list items and release flags

- Batch-wide: no replay script runs end to end from the staged files (raw rasters, KML/AIS caches, PDFs, sibling projects and environments are excluded). Verdicts are conditional on the shipped outputs being the genuine output of the code.

## Ledger notes (independent re-review, read after the blind verdict)

- Ledger verdict: HOLDS
- Ledger check: verified/sites.csv min–max green km over 24 fits: 12062 9.23–16.08, A 8.92–15.78, B 10.05–17.08, ten marks 11.49–20.39, mark 5 13.93–18.52, Q 0.57–8.72 (all match).
- Ledger rigor notes: Five staged freezes. Held-out correlation 0.46–0.54 vs ≤0.13 displaced. Pixel scale ~2.9 km, so it can't resolve small gaps (stated). Note: src/ working tree is sparse; outputs live in ../verified.
- Location relevance (ledger): NONE.
- Dropped threads: M167 corrected nav / line acceptance at 12062. Not obtainable without contact.


## Excluded from this staged copy

- Directories: `.git/` (version control, virtual environments, replay/rerun clones, raw downloads, scratch).
- File types not staged: .html (1), .jpeg (1), .pdf (1), .png (1), .jp2 (6), .dods (1), .npz (1), (noext) (16) (raw or cached data, images, PDFs, logs, raw web responses).
- Notable excluded data files (SHA256, size in bytes):
  - `clean.html` 1b6dc4c3b79984bae335228f4541fc54d6a2e779a1b01427f8bd1a54be91ff7d (1,403,571)
  - `operator.pdf` d3749686f29127c6e2d74a2d9a9955dd0835544095077a2a4d5d1162825e69e6 (26,285,991)
  - `clean.png` f4ba97a9dc523107d9344bc86c6a41c62452678767bd229c1b45369b60afd083 (2,165,194)
  - `S30E120.earth_relief_01m_g.jp2` 2f2e49a6af395f2c22267d58e2e9333faefa7c589624bdfd53c3c4eb6f60ae3a (2,246,942)
  - `eto.dods` 15a7a80043432df2cbabd271876185a8e0568435718a2286ca1b0b7c05930750 (15,889,924)
  - `base.npz` 261e5cc38ec6d59931c62e3208fabc66ee5d9118f4fb60108f2a66cbc6f0090e (14,997,520)
  - `S60E120.earth_relief_01m_g.jp2` e1b520605eca96c15550f59b1568b007f4588b36461c5958084ce829e54f8b13 (2,460,140)
  - `S30E060.earth_relief_01m_g.jp2` 1f8ddf5cd635b2060bd587dbdf5f7258060750cabed22fe2185fbf5e06f28132 (2,860,171)
  - `S30E090.earth_relief_01m_g.jp2` d300818a7b150f60169e8489bc63591e25780e7b4c61caa014db0a787bfc222a (2,533,687)
  - `S60E060.earth_relief_01m_g.jp2` 378fb2b9bb1738ab428c39eb37b1cf24040e4de1d9c05b12f4032d8b47f42bc2 (2,505,859)
  - `S60E090.earth_relief_01m_g.jp2` 8dfc16d93bd65e37a57073a785471c84ac5939a9e2cbba1da5319cd63da0ddea (2,525,781)
  - `records/announce` 4b64cd487d16e947480e5495a2526073e4fdb025ce9fa09e6bc9f6caa14164fe (918,909)
  - `records/img9` 964f05a9879426681183fa1696e86fe03d335f3d7e1bdc25aef491b5abd019a6 (1,325,051)
  - `records/img10` b5fc1f832c45f090739b800af1c83ef3563b38ef4f8060e4b10da34b42eabf7f (1,844,787)
  - `records/b2find` 78dba01ae4cb886b1567a8483992287f512fb3d6c2fecce556fbf126c9aefe93 (578,099)
- Absolute local paths were replaced with `<local>/` placeholders. No other wording was changed.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
