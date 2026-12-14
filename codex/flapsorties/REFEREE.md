# Referee record: flapsorties

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** What spatial/temporal layers can the ATSB/AMSA aerial surface-search records support for approximate intersection checks?
- **Headline:** Two daily searched-area charts (18, 19 Mar 2014) usable approximately; 28 Mar–2 Apr portion only as a six-day collective; no per-sortie footprints/POD; model-origin pixels are a different quantity
- **Numbers rerun or rechecked:** No script run (raw/ PDFs, footprints.npz, model_origin_pixels.csv absent; maps.py etc. need PDFs/OpenCV-type libs). Audited files: daily.csv has 42 rows and totals/18-19 Mar table areas 65,938/320,855; traced vs table +8.4%/−3.6% recomputed from README areas ✓; recomputed polygon areas from intervals.geojson (own spherical formula): 71,638 / 308,717 / 130,846 km² vs stored 71,489 / 309,297 / 129,108 (≤1.3% method differences) and bounding boxes 83.78–87.58E/35.24–40.70S, 83.70–92.91E/36.90–43.37S, 92.05–99.36E/32–35.54S ✓; masks.csv Jaccard 0.898–0.929 ✓, boundary p95 15.9–20.2 km (18th) and up to 91 km (19th) ✓; bidirectional.csv RMS 10.2/11.0 km, p95 2.13/2.88 px ✓; registration.csv Figure 14 p95 4.24 px (failed first test) ✓; sensitivity.csv 18 Mar has 0 cells at −100 km ✓. SHA256SUMS: 14 present files OK, 4 absent.
- **Notes:** Digitization from figures cannot be rechecked here (no source PDFs). README is consistently hedged ("approximate", "not a 95% boundary", "no per-sortie footprints"), which the evidence supports. Caveats: tip-outline overlap only 75% (stated); footprint and model-origin-pixel products named in README are not in the folder; the −100 km erosion removes the 18 Mar shape entirely so any conclusion for that day depends on ≥35 km margin choices.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS (as "approximate")
- **Ledger check:** My own spherical-polygon area from intervals.geojson: 71,638 / 308,717 / 130,846 km², vs README 71,489 / 309,297 / 129,108 (within 1.3%). footprints.npz fig17 = 130,601 km² at 92.08–99.33E, consistent. footprints.csv row 3 still lists 32,036 km² at 91.9–95.5E: a stale or alternative trace that disagrees with the README.
- **Rigor notes:** The preregistered 4-pixel registration gate failed on Fig 14 (4.24 px). A different high-pass check was then adopted. This is disclosed, but the shapes are only "approximate". Good separation of model-POD maps from searched areas.
- **Location relevance:** NONE (no detection model). Usable layer for drift-vs-search intersection checks.
- **Open threads:** (1) The SAR coordinator's dated search-area files, aircraft GPS logs and sweep widths are named as the decisive missing inputs. That is an external records request, not made. (2) Fix the footprints.csv fig17 row (32,036 vs 129,108 km²).

## What was excluded and why

- Codex source: `work/flapsorties/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.npz): 1
- excluded type (.pdf): 2
- `model_origin_pixels.csv`: over 500 KB (991838 bytes, sha256 9ba80b05cd403f3830acd5b85c3e8c8f8a13abd00698ad838333ab06df8ee104)
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
