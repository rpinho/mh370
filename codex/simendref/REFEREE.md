# Referee record: simendref

**Referee verdict: PASS-WITH-NOTES**

- Question: Does any simulator end-record reach the 0.864 km² southern omission?
- Headline: At one timing scale, requiring both calibrations rules out all ten paths within 10 km. Calibration A alone leaves case 4 open at 10 km.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `check.txt`/`sector.txt` agree: "both 0 10000 … passing []", "A 0 10000 … passing [4]", margins 0.574 / 0.488. Not rerun: `boeing.zip` absent.
- Notes: The result is conditional on the interval model, the common-orientation assumption, and the two timing calibrations (scenarios, not data). The README says it does not exclude another flight history. Doubling the timing tolerance drops the bound to 1.763 km and admits case 4. The −500 m height shift admits a radio-only case-4 example 352 m underwater.

Batch FATAL items naming this study:

- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: check.txt: "both" rows have passing [] at all heights and tails. "A 0 10000" and "A −500 10000" leave case 4. requirements.csv case 3 needs 114.81 m/s². All match the table.
- Rigor notes: Plan came first, but 10 commits in 7 min include post hoc tightening ("after failed direct fit"), all logged in history. Numerical certificate with adversarial controls (8013/8192 shuffles rejected).
- Location relevance: NARROWS. It disfavours a sim-like terminal dive ending at the 37.94°S omission. It does not exclude other flight histories.
- Dropped threads: None beyond physical continuation after the archives stop, which is unknowable.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)
- `tiles.npz`: type excluded (.npz, 2027219 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
