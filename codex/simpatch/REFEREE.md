# Referee record: simpatch

**Referee verdict: PASS-WITH-NOTES**

- Question: How much extra travel past a simulation endpoint is needed to reach the enclosed blank?
- Headline: At least 7.28 km (case 5) at one scale (1.78 km at 2× tolerance; 6.88 / 1.38 km with a 500 m altitude sensitivity).
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `bounds_patch.csv`, `regional.txt`, `rotate.txt` agree: case 5 tails 7,289 / 1,787 m (datum 1), 6,885 / 1,382 m (datum 501), 7,356 m regional (7,342 m with ±10 Hz) and "30204 0". The README rounds down by about 10 m (7.289 shown as 7.28). Not rerun: `boeing.zip` absent.
- Notes: These are conservative lower bounds on travel, not fitted tails. The README says the calibration scales are sensitivity choices, the larger altitude sensitivity ran only on the primary test, and the tighter screen was developed after seeing results.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS. Consistent with the later simendref.
- Ledger check: result.txt case 5 patch 1: 7289/1787 m (spline 7290/1788); +500 m: 6885/1382. regional.txt 7355/7342 m. All match 7.28/1.78/6.88/1.38/7.35/7.34 km.
- Rigor notes: Five commits in 5 min, and the tightenings were added "after seeing timing results". The plan text discloses this.
- Location relevance: NARROWS (same site as simendref).
- Dropped threads: None. Superseded in strength by simendref, which agrees.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)
- `pre.py.bak`: type excluded (.bak, 940 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
