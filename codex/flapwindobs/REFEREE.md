# Referee record: flapwindobs

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, 2026-12-15; first omitted from the 12-14 release)

* Question: Build satellite-only (ASCAT) monthly 10 m wind vectors for March–June 2014 over 10–125°E, 52°S–10°N, with a WindSat check for May.
* Headline: All 122 days from both ASCATs were recovered, and 28 WindSat May days. Monthly fields are "ready to use". The May WindSat/ASCAT median vector difference is 1.101 m/s.
* Numbers rerun: Independent recompute of the WindSat cross-check from windsat201405.npz: n=32,947, median 1.101, p90 2.081, reversed 12.325, angle 7.37° (n=32,265), the ≥16-day masks and matching NaN masks. Everything matches. Support tables and domain means match the 2014xx.csv files and domain.csv.
* Referee notes: **The delivered ASCAT monthly arrays (201403–201406.npz) are not staged**, so the main product cannot be inspected here. wind.py, audit.py and domain.py cannot run. The README makes no aircraft claim.

## Referee detail

- **Claim vs files.** The support table matches 201403.csv through 201406.csv. The 38,947/39,038 and 16,840/48,984 split counts and the May domain means ((2.230, 0.650), (0.507, 1.343), (2.267, 0.585)) match domain.csv. The am/pm 1.783, platform 1.258 and strict/dry 0.643/1.367 figures match audit.txt. Direction consistency of 0.37–0.39° and scalar speed 0.05 m/s match audit.txt. There are 122 daily files per satellite in sources.tsv. From windsat201405.npz I recomputed n=32,947, median 1.101 m/s, p90 2.081, reversed 12.325 and angle 7.37° (n=32,265). The 16-day minima hold and the NaN masks match.
- **Caveats.**
  - The headline deliverable, 201403–201406.npz, is not staged. Its contents can be judged only through the summary CSVs.
  - The strict mask drops about 37% of cells in May and is strongly biased toward the south (stated).
  - WindSat and ASCAT share RSS processing and NCEP ancillary inputs, so they are not fully independent (stated).
  - The README records a fixed earlier regression (WindSat missing v set to 0). The staged windsat npz has matching u/v NaN masks, so the fix is present.

## Staging

Staged from Codex's working folder under the release rules (files over 500 KB, logs, caches and raw data left out). Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `201403.npz`: array over limit 6248371 4d8bdeb9acf5ef17a4c5afcb1270c1684a6af1a04a10c4ea290538201a7058b0
- `201404.npz`: array over limit 5977971 4409be0fbe9179b532fdd0e26d5c0d8e0fc51c72b90c1305d4c62d1da4fb88d9
- `201405.npz`: array over limit 6003234 392982bc380004b5e84adf5c8f18dfe5d7f48943d4420c1c7cad86446c17362b
- `201406.npz`: array over limit 6429451 4bafb6a455a6a4b0448be704875844b9b620061997233989b0e624b7f1e8108c

`SHA256SUMS`: 290 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
