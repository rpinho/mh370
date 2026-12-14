# Referee report: flaparchfilm

## Referee verdict: PASS-WITH-NOTES

**Question (referee's reading):** Do archived CSIRO fieldwork directories hold other flaperon drift recordings (beyond clip 12.2)?

**Headline:** No additional recording or georeferenced still recovered. This documents archive access, not absence.

**Numbers rerun or recomputed:** Not rerun: `verify.py` needs the unstaged raw payloads (`raw/index2021`, `raw/cdx`, `raw/pt` and others). Recomputed: the 26 `raw/*.json` request records agree with `availability.csv` (status and outcome). 503 for the two legacy candidates, "no route to host" for the HTTPS requests, CDX 200 with 489 bytes, the 2021 listing 200 with 1,431 bytes, alt listing 429, Common Crawl 504, NLA challenge, Arquivo 200 (274 B), archive.org API timeout.

**Referee notes:** The null result is correctly worded as an access limit. Every request to the first-party host failed from the study's network, so "none found" says nothing about the files themselves. The two positive claims (2021 listing has Feb07, Feb08 and March23 folders, and the CDX has exactly two keys) rest on payloads that are not staged. Only their hashes and byte counts are visible. File names tried for 11.1, 12.1 and 13.x are guesses from a naming pattern.

## Ledger notes (independent re-review, read after the blind verdict)

Ledger verdict: HOLDS (null, access-limited). Location relevance: NONE.

Dropped thread: the four August folders (08, 09, 25, 26) in the 2021 CSIRO listing were never probed. They are the only unexplored lead to more flaperon field-trial data. Retrying the CSIRO host when reachable is also open.

## What was excluded and why

Staged from the study's `src` folder. Only write-ups, code and small result files (<500 KB) were copied.

### Not staged

- `raw/cdx` (489 bytes): type not published (data/binary/other)
- `raw/csiro` (8 bytes): type not published (data/binary/other)
- `raw/actualdir` (62 bytes): type not published (data/binary/other)
- `raw/urlroot` (11832 bytes): type not published (data/binary/other)
- `raw/old` (62 bytes): type not published (data/binary/other)
- `raw/wp` (164 bytes): type not published (data/binary/other)
- `raw/index2021alt` (8 bytes): type not published (data/binary/other)
- `raw/legacy11` (62 bytes): type not published (data/binary/other)
- `raw/common` (168 bytes): type not published (data/binary/other)
- `raw/pt` (274 bytes): type not published (data/binary/other)
- `raw/arcau` (28 bytes): type not published (data/binary/other)
- `raw/legacy12` (62 bytes): type not published (data/binary/other)
- `raw/index2021` (1431 bytes): type not published (data/binary/other)

### Scrubbed

Absolute local paths were replaced with relative paths or `<local>` in: none. SHA256SUMS lines for these files will not match the staged copies.

## Credit

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
