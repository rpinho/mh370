# Referee record: flapsegment

## Blind referee (Claude, clean room, 2026-12-14)

- **Verdict:** PASS-WITH-NOTES
- **Question:** Does a C routine return the correct earliest fraction of a straight lon/lat step that touches the GSHHG L1 full-resolution coast (17–66E, 37–2S)?
- **Headline:** Matches Shapely STRtree on 129,983 segments both directions (max non-grazing fraction discrepancy ≤1.06e-11), plus controls; 0.045 s / 1.295 s per 1M steps
- **Numbers rerun or rechecked:** Could not compile/run: coast.c needs shore.h/coast.h/shore.bin (in absent ../../flapcoastgeo) and verify.py needs Shapely + the GSHHG zip. SHA256SUMS: 11 present files OK, 6 external files absent. Checked by reading: audit.txt path counts sum to exactly 129,983 (40000+10000+19998+19997+19998+8192+8192+1800+1800+6); max error 1.054e-11 ≤ 1.06e-11; 151,928 edge-endpoint tests; and the code's subsegment arithmetic (count=1+int(extent·10.25) ⇒ per-axis step <0.0976° <0.098°; ±0.049° < 0.05° bin padding) is consistent with the stated conservativeness argument.
- **Notes:** audit.txt is a stored log, not reproduced. Timing claims unverified. Caveats a reader needs: coast.c returns NaN for any step with clipped extent >50° (undocumented in README); edge culling before the exact test uses no tolerance so a segment grazing an edge by <5e-13° could be culled (negligible); validation shares the same GSHHG source so it validates implementation not coastline; no longitude wrap; straight lon/lat lines only.

## Ledger notes (independent re-review, read after the verdict)

- **Ledger verdict:** HOLDS
- **Ledger check:** audit.txt: test-path counts sum to 129,983 (40,000+10,000+19,998+19,997+19,998+8,192+8,192+1,800+1,800+6), as stated. Max injected-crossing discrepancy 1.054e-11. fresh.log hash checks OK.
- **Rigor notes:** Plan frozen first. It is a tool, honestly scoped ("does not validate the mapped coastline").
- **Location relevance:** NONE (tool). Used by flaparrival TOUCH and flappaired.
- **Open threads:** None of its own.

## What was excluded and why

- Codex source: `work/flapsegment/src` (the `fresh/` rerun clones, logs and figures outside it were not staged).
- directories (`.git`, `.venv`, `__pycache__`, `.cache`): 1
- excluded type (.so): 1
- excluded type (noext): 1
- Raw archive inputs (.nc, .das, .dods, .npz, .npy, images, extensionless raw files) are excluded by rule. Scripts that need them cannot be rerun from this folder.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
