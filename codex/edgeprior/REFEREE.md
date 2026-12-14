# Referee report: edgeprior

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Does any Boeing engineering-simulator end-of-flight record resemble the long steep-descent, recovery, turn and glide sequence modeled for a set of contacts?

**Headline:** Only parts of the turn. Cases 4 and 10 curve right ≥93 s but are still descending at 22,110–26,340 ft/min when recovery should be complete. No record supports the full sequence. This cannot exclude controlled flight.

**Numbers rerun or recomputed:** Rerun: `geometry.py` in a scratch copy reproduces `geom.txt`, `offsets.csv` and `cells.csv` byte-for-byte (about 1 s). Not rerun: `sim.py`, `bank.py` and `stress.py` need the unstaged `boeing.zip`. Recomputed from CSVs: 56 windows in cases 3/4/5/6/10, max remaining 158 s and 7.974 NM. The `proxy.csv` counts are 15/12/8 windows at smoothing 0/11/21 s (cases 4 and 10; case 10 only at 21 s), with speeds 458–498 kt and 22,110–26,340 ft/min at +31 s. The five qualifying cases end at 484–1,131 ft, with needed tails of at least 398.8 s and 27.3 NM. Offsets, timings and the 250/324 within 25 NM at −63 µs and sea level match `geom.txt` and `curve.txt`.

**Referee notes:** The headline "still descending at 22,110–26,340" is from the 0/11 s smoothers. At 21 s only case 10 survives and the range is 22,110–25,620. The README gives both elsewhere. The rightward-acceleration test is a proxy and the README says so. The Boeing zip is unstaged, so the 15,669-row/1 s-spacing check and any claim about simulator contents rest on the study's own text. The geometry uses an approximated search-datum arc. Offsets in the table are sensitivity, not bounds, as the README states.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS. Location relevance: NARROWS.

The ledger reads the sink rate at +31 s for cases 4 and 10 as 25,620–26,340 ft/min; the README range of 22,110–26,340 covers more windows. A second registration was made after the aggregate scan and is labelled. The Boeing files are a secondary-source copy with a pinned hash. Location: weakly NARROWS. It weakens the case for prioritising the 12 recovered-glide edge cells about 35–38 NM inside the nominal arc, moving weight back toward the ATSB 15–25 NM band. It cannot exclude controlled flight.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `boeing.zip` (281237 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
