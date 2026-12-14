# Referee record: southauv

**Referee verdict: PASS-WITH-NOTES**

- Question: Are the Deep Tow blank pixels also blank in the AUV mosaic?
- Headline: All 100,288 nominal 5 m Deep Tow blank pixels in three gaps map to populated AUV pixels (also under 8 one-cell shifts).
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `counts.csv` and `paired.csv` agree: Deep Tow zeros 704 + 128 + 99,456 = 100,288; AUV 103,494 centres, none zero; every shifted row has missing = blank = 0; group 16 has 80 repeats. Not rerun: tile data absent.
- Notes: This rules out a joint display hole only; it says nothing on sonar quality, shadow or registration error. 80 repeated assignments in group 16 are reported. Contact distances (3.3–14.6 km) are for context only.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS
- Ledger check: counts.csv: DT 704 + 128 + 99,456 = 100,288 zeros. AUV 728 + 128 + 102,638 = 103,494 cells with 0 zeros, values 61–251. paired.csv summed over 27 shift rows: missing 0, blank 0.
- Rigor notes: Plan came first. The pairing follow-up was registered after the AUV positives, which is disclosed. Corrupted-stream and planted controls.
- Location relevance: NARROWS, slightly. It removes these three DT gaps as candidate holes.
- Dropped threads: Closes southmask's "verify the three DT blanks against AUV" follow-up.

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `blank.npz`: type excluded (.npz, 1371 B)
- `tiles.npz`: type excluded (.npz, 2000536 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
