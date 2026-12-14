# Referee record: simbound

**Referee verdict: PASS-WITH-NOTES**

- Question: How large a frequency change can each of the 10 simulated end-of-flight paths produce?
- Headline: The 184 Hz change can occur in cases 3,4,5,6,10 only with little recorded flight left (≤~172 s). Cases 1,2,7,8,9 cannot exceed 71.23 Hz.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: Recomputed from `bounds.csv`. Cases 3,4,6,10 cross 184 in every row. Case 5 crosses in every row except lag 7 s (README admits this). Small cases (1,2,7,8,9) have `peak_upper` max 68.4 Hz at lag 8.027 (500 µs). I could not reproduce **71.23** from `bounds.csv`: the file's maxima are 72.34 (lag 9, 500 µs), 71.34 (lag 9, 150 µs) and 67–68 at 8.027. The 71.23 may come from `smooth.py` output not shipped. The README's "nominal" table (e.g. case 1 58.2–62.2) matches lag 8.0, not 8.027. Controls not rerun (`boeing.zip` absent).
- Notes: The result is a necessary-condition bound with generous noise (−28/+18 Hz) and restart allowances. It is not a fit. The bound ignores arbitrary between-sample motion except where the "loophole" paragraph quantifies it. Header says "Private referee": it is a self-review, not independent.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.
- 7. **Shared input risk**: ten simulation studies depend on a single third-party archive (Iannello's Dropbox zip, SHA pinned). Their results are only as good as that file's timing and unit conventions (projected distance read as NM, altitude as feet; the simbound README flags this as secondary-source).

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: bounds.csv (tolerance 150 µs, lag 8.027, spline, width 2): case 1 58.3–62.2, case 3 319.0–341.8, case 10 336.5–356.6, which matches the table after outward rounding. can_cross = 1 only for cases 3, 4, 5, 6 and 10.
- Rigor notes: Freeze commit (e3ee600) came 7 min before results. The plan admits the earlier altitude-rate screen was known. The "additional check after the planned test" is labelled post hoc. Analytic bounds with 16k–32k controls.
- Location relevance: NARROWS, weakly. Under these simulator traces, the final BFO pair implies little recorded flight left after 00:19:37, which supports an end close to the 7th arc. This is not a position.
- Dropped threads: None stated.

Ledger checked the 115.47 Hz bound and the table rows and found them matching; it did not address the referee's point that 71.23 Hz is not in bounds.csv. Both kept.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
