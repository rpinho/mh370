# Referee record: shelljoinref

**Referee verdict: PASS-WITH-NOTES** (appeal round, 2026-12-15, blind clean-room referee with the input data). It was FAIL on 2026-12-14 only because the external inputs weren't available to the referee.

## Appeal round (2026-12-15)

The 12-14 verdict said the study "would upgrade to PASS-WITH-NOTES once someone reruns it against the hash-verified release data and gets a diff-clean replay". That has now been done twice, independently:

- **Data.** The USF v4 release files (doi:10.17632/nr4vt4h8gt.4, including the 1.83 GB `feb_all.csv`) were found in a sibling working folder. All eight SHA-256 in `hashes.txt` match.
- **Coordinator replay.** `sh run.sh <usf_v4>` with Python 3.12, NumPy 2.5.5, Pillow 13.0.0: output byte-identical to `results.txt` (45 lines).
- **Blind referee (fresh clean room, data provided read-only).** Full `run.sh` rerun, all 8 hashes verified, all assertions passed, `diff` empty. The referee also wrote its own lower-bound code (explicit per-day windows with index clipping, IDs mapped independently) and reproduced every row: ±0 d 6.587535358 (ID 384, 224 published scores below), ±1 d 4.925455082 (ID 7014, 41), ±3 d 3.351541560 (ID 43676, 8). The five published winners score 2.76859–3.07119.
- **Lower-bound argument checked against the code.** With a Sakoe–Chiba band r=3 every simulated day is matched to some isotope day within 3 days and costs at least the squared distance to that window's [min, max]; the path visits every day, so the sum bounds the DTW cost (LB_Keogh with roles reversed). Edge padding never widens the interval; the ±k-day relaxation and NaN handling can only lower the bound; the minimum is over all 50,000 particles, so no ID mapping can beat it.
- **F2 from 12-14** (C++ files newer than the replay copies) was a staging artefact, as already noted below; the rerun used the current sources.

Caveats a reader needs (referee, appeal round):
1. The bound holds only for unnormalized DTW (square root of the summed squared differences), a band of at most 3 days and the released 155-value `Isotope_day_interpolate.csv` in °C. Path-length normalization, a wider band, scaling, dropping or compressing missing days, or a different isotope profile breaks it. The release also contains `Isotope_day2.csv`, which is neither hashed nor tested. The README says this; read "even an arbitrary permutation fails" with these limits attached.
2. The S4 image comparison uses hand-set calibration constants (x0 = 3752 px, 22.806 px/day, 170 px/°C) checked only through the black-line fit. It is a diagnostic, not a reconstruction.
3. The "312 arrangements" and injection figures are software checks, not statistics.
4. The input data are not in this repository. Get them from the USF v4 release and check them against `hashes.txt`.

## Earlier record (2026-12-14, verdict FAIL, kept for the history)
Two blind referee runs. First run (whole batch):

- Verdict: FAIL
- Numbers rerun: `results.txt` agrees with the README on every number (6.58753536/224, 4.92545508/41, 3.35154156/8, 49,248 complete, 6.85995 at ID 384, 0.00862, 95 of 49,925, conflict table). Nothing rerun.
- Notes: **`run.sh` compiles `parse.cpp` and `dtw.cpp`; neither is in the folder.** `feb_all.csv`, the DOCX and `dump.bin` are also absent. The Python `lb()` and the logic are readable, but the DP engine and parser that produce every number cannot be inspected. This is probably a staging omission and is easy to fix. The reasoning is sound but conditional: it holds only for unscaled DTW on daily temperatures at radius 3 with the stated conventions. The README says so and does not claim to identify why scores differ.

Second run (this study only, after the staging fix):

- Question: Can any relabeling or join of the 50,000 simulated trajectories (v4 release, Feb 25 run) recover the published DTW scores?
- Headline: No consistent join was recovered. Under stated assumptions (unscaled DTW on daily temperatures, Sakoe–Chiba radius 3, 155 isotope days), even an arbitrary permutation fails. A permutation-independent lower bound (min 3.35 at ±3 days, against published winners at 2.77–3.07) and the supplement S4 plot comparison support this. The README says the result does not identify the cause.
- Verdict: **FAIL** (not checkable here; static review found nothing wrong)
- Numbers rerun or recomputed: **None.** `run.sh` needs `feb_all.csv`, the DTW score CSVs, `Isotope_day_interpolate.csv` and the supplement DOCX, all pinned by SHA-256 in `hashes.txt`. None are in the folder, and the README says no data are committed. I did not fetch the external release (outside the rerun rule). `.replay-history/replay.txt` is byte-identical to `results.txt`, but it is the author's own output, not an independent rerun.
- Notes: See below.

Second-run caveats and FATAL items (verbatim):

1. The headline is conditional on the assumed score definition. For example, dividing by √path length would invalidate the 3.35 threshold. The README says so.
2. The ±3-day row allows ±3 days of simulation slack on top of the DTW band. That is generous but deliberate.
3. The S4 comparison uses pixel extraction from a DOCX figure. It is a calibration diagnostic (4 of 133 black-trace days off), and the conflict threshold of 0.50 °C is a free choice. The lower bound is the stronger evidence.
4. The correlation screen imputes the mean for missing or infinite scores. Exact-match counts use complete cases only.
5. The README's "permutation of the 50,000 trajectories fails" is demonstrated by the bound, not by exhaustive search, which is fine. "Arbitrary permutation" holds only for the five daily conventions tested.
6. `dtw.cpp` and `parse.cpp` have later modification times than the other files (15:56 against 15:48). `.replay-check` holds copies of only the other files, so it cannot confirm these two sources. The README does not mention the later edit.
7. The replay requires Python 3.12 (`hashlib.file_digest`), a C++17 compiler, and the external v4 release files.

## FATAL items
- **F1. The result cannot be checked from what is here.** The repo has no inputs, and `run.sh` fails without the external v4 release files. Under the rubric this is a FAIL. It would upgrade to PASS-WITH-NOTES once someone reruns it against the hash-verified release data and gets a diff-clean `replay.txt`. Nothing I read contradicts the claim.
- **F2. `dtw.cpp` and `parse.cpp` changed after the other files were packaged.** The replay record in `.replay-check` and `.replay-history` may not reflect the current sources. Re-verify the replay against the current files.

Batch FATAL items naming this study:

- 2. **shelljoinref**: `run.sh` needs `parse.cpp` and `dtw.cpp`, which are not in the folder. Neither is any input. The core DTW scores and the lower-bound table cannot be regenerated or inspected. The numbers in `results.txt` are consistent with the README, so adding the two source files would likely move it to PASS-WITH-NOTES.

Coordinator note: the second run applied "cannot be checked from what is here" strictly. The first run gave PASS-WITH-NOTES to 21 studies whose inputs were equally absent, on the basis that their shipped result files match the README; on that standard this study's numbers also match (both referee runs and the ledger agree). The FAIL verdict stands as given; a rerun against the hash-pinned USF v4 files would settle it.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS (conditional on the stated DTW convention)
- Ledger check: results.txt: min LB 6.5875 / 4.9255 / 3.3515 at 0/±1/±3 d, with 224/41/8 published scores below them. The five S4 scores are 2.7686–3.0712, all under 3.3515. ID 384 is the best midnight DTW at 6.85995. Named IDs score 17.39–28.61. Every number matches the README.
- Rigor notes: Single commit with no separate plan, but the result is negative and every alternative convention (path normalisation, scaling, dropped days) is named as able to break it. 4,096-pair DP/C++ agreement.
- Location relevance: NONE directly. It weakens trust in the published barnacle-SST ranking of origin trajectories, so it adds no location constraint.
- Dropped threads: The real explanation (preprocessing or other run) needs the authors' code or preprocessing. Not done, and it needs outreach, which is outside the rules.

### Staging (12-14)

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

`dtw.cpp` and `parse.cpp` (the study's own C++ code) were missed by the first staging pass; the first referee run gave FAIL for that reason. They were added (byte-identical to the source) and the referee rerun on this study alone, which gave FAIL again for a different reason (no inputs present). Its F2 item (C++ files newer than the rest) was a staging artefact: the copies had fresh mtimes; the source hashes match the .replay-check copies, and mtimes were restored.

Excluded (not published):

- `.venv/`: excluded dir (vendored/cache/git)
- `.git/`: excluded dir (vendored/cache/git)
- `dtw.cpp`: type excluded (.cpp, 694 B)
- `parse.cpp`: type excluded (.cpp, 648 B)
- `dtw.so`: type excluded (.so, 33512 B)
- `parse`: type excluded (noext, 34056 B)
- `.gitignore`: type excluded (noext, 47 B)
- `.replay-check/.git/`: excluded dir (vendored/cache/git)
- `.replay-check/dtw.cpp`: type excluded (.cpp, 694 B)
- `.replay-check/parse.cpp`: type excluded (.cpp, 648 B)
- `.replay-check/dtw.so`: type excluded (.so, 33512 B)
- `.replay-check/parse`: type excluded (noext, 34056 B)
- `.replay-check/.gitignore`: type excluded (noext, 47 B)
- `.replay-history/orig.png`: type excluded (.png, 781271 B)
- `.replay-history/fig.png`: type excluded (.png, 214983 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

## Staging (appeal round)

Published files: README.md, audit.py, dtw.cpp, parse.cpp, hashes.txt, requirements.txt, results.txt, run.sh. Excluded: `.git/`, `.venv/`, `.replay-check/`, `.replay-history/` (Codex's own replay copies and two figure PNGs), `.gitignore`, and the compiled `dtw.so` (sha256 d198c97d6bc92ac58004fcb95a4cd01bf93102ab7e324defb1bdce14a4fb393c) and `parse` (490cfc596eba7fc4280a04c03b67e24c549e221ec618d6f589f3b044acdf7b6c); `run.sh` rebuilds both.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14 and, on appeal with the input data, on 2026-12-15. Not peer reviewed.
