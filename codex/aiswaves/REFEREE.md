# Referee: aiswaves

## Verdict: PASS-WITH-NOTES

Blind referee (clean-room Claude, saw only the staged files):

- **Question:** How rough was the sea under the 2015 passes compared with the Discovery windows?
- **Headline:** Private sensitivity test. Wave height on 15 Apr 08–11 UTC is 3.39–3.49 m.
- **Numbers rerun:** No. Matches `results.txt`: Apr15, Apr17 (3.64–3.99), Jul10 (2.53–2.60), 2351 and 2930 of 4096, medians 4.88 and 4.66.
- **Notes:** The README quotes only 15 Apr. `results.txt` also has Apr16 (683/4096, unusually well aligned) and Apr17 (4027/4096, unusually misaligned). That is selective and weakens "unremarkable". Both 2015 passes exceed the README's 3 m illustrative limit. Site headings are hard-coded. The 13–22 May strict window medians (4.94 and 4.84) are not quoted. `model.das/.dds` are not staged.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS.
- The study swapped mean direction for peak direction after the plan (disclosed).

## Excluded from staging

- folder .git (1): git history
- *.das (1): OPeNDAP raw header
- *.dds (1): OPeNDAP raw header
- Source folder used: `src/` (the `fresh/` rerun clone and top-level logs were not staged).

Raw inputs are listed with hashes in the study's SHA256SUMS, so a later rerun can be checked.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
