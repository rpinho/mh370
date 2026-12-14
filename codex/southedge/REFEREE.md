# Referee record: southedge

**Referee verdict: PASS-WITH-NOTES**

- Question: Where does the public southern sonar image end?
- Headline: Two points (A 89.90228°E 38.02104°S, B 89.91167°E 38.01586°S) have multibeam depth but no visible return in either high-res mosaic, tens of metres from visible Deep Tow pixels.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `CHECK.txt` agrees (16.66 m / 23.94 m; 511 of 1,241 and 448 of 1,250 visible within 100 m; depths −3,851.9 and −3,657.4 m; AUV 0 of 1,292; GEBCO TID 11). Not rerun: `sample.npz` absent.
- Notes: The sentence refers to display products. Zero is a display mask convention. Depth grid is compiled and does not establish swath acceptance. The 1-km TID classification may share the same source.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: CHECK.txt: depth −3851.9/−3657.4 m. DT nearest 16.66/23.94 m. DT disk 511/1241 and 448/1250. AUV disk 0/1292. GEBCO TID 11. All match.
- Rigor notes: Freeze came before inputs and results. It says plainly that a depth grid cannot stand in for side-scan coverage.
- Location relevance: NONE. It describes a display edge, not a gap shown to be unsearched.
- Dropped threads: Towfish navigation and accepted-swath records. Unobtained.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `register.json.gz`: type excluded (.gz, 342701 B)
- `depth.npz`: type excluded (.npz, 8906 B)
- `sample.npz`: type excluded (.npz, 108031 B)
- `tid.npz`: type excluded (.npz, 778 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
