# Referee record: simmap

**Referee verdict: PASS-WITH-NOTES**

- Question: Does any simulated end-point reach public sonar-image blanks?
- Headline: All 80 previous centres fail the 2 km screen. A 1.030 km-radius omission at 93.2025°E 34.5613°S, inside two reconstructed 2018 areas, is found by native check.
- Verdict: PASS-WITH-NOTES
- Numbers rerun or recomputed: `native.txt`, `perimeter.txt`, `masks.txt`, `checkfit.txt` agree (1029.6 m, 1018.5 m, 899.3 m, 5.73 km², 52 positive witnesses). One small mismatch: the README says maximum normalised residual 0.628 and the printed value is 0.6272. Not rerun: `tiles.npz` and `boeing.zip` absent.
- Notes: The "lead" was selected post hoc (the ADDENDUM says so), and a 40 m display threshold is falsified as definitive. The result is conditional on the common-rotation radio model and two timing calibrations (scenarios). The point is inside the public historical gap and later outlines. The README says that no unsearched area follows. **`joint.csv` carries "restricted © AMSA 2013 derivatives" (README).** See FATAL.

Batch FATAL items naming this study:

- 4. **Publication/licence flag (simmap, verdict unaffected)**: `simmap/joint.csv` includes, per its README, "restricted © AMSA 2013 derivatives" (columns `rec`, `fix`, `speed` on candidate rows), with "keep private, noncommercial, local only". It should not be published as-is.
- 5. **Privacy labels**: shellmovie ("Keep private"), simmap ("Keep private, noncommercial, local only") and several others say "Private". The READMEs also contain internal cross-references to sibling directories that are not part of this release (`../early_check`, `../endurance`, `../darkcontext`, …). Dead links must be fixed or removed before any public listing.
- 6. **Replays do not run as shipped**: 10 studies (simbound, simclock, simdelay, simdisk, simendref, simfreq, simjoint, simmap, simpatch, simsmall) read `boeing.zip`, which is absent. I confirmed the failure by running simdelay and simbound; for the other eight I read the code. The SHA256SUMS checks in those replays also fail on the missing file. Most other studies' replays also need unstaged caches (see "How the checks were done"). radarclock fails because `points.npz` is absent. Each README reports a "clean replay", which this staged copy cannot show. A reader can verify the tables but not regenerate them.
- 8. **Cross-study tension to resolve (not fatal)**: simsmall says four centres outside the later outlines fit both radio messages with no travel past the endpoint. simmap says none of 10,605 and 9,932 permissive outside centres pass calibration B alone. They use different radio tests (free clock vs both timing calibrations), so they do not contradict. A reader should not take simsmall's "fit" as passing simmap's screen.

## Ledger notes (independent re-review, read after the verdict)

- Ledger verdict: HOLDS, with a nuance
- Ledger check: screen.csv: 80 names. At tail 2000, nAB > 0 in 0 rows and nB > 0 in 0 rows. tight.txt minimum violations are all positive (N11838 0.19–0.39, B 0.12–0.69, N7166 0.52–2.70). Nuance: with the 1 km site pad, the projected A-only screen still leaves A, B, N7166, N9342, N11838 and N12062 open (nA > 0). The README only says "A alone is weaker". overlay.txt 10,605/9,932 candidates, closest exterior 18.5/18.625 km inboard, which matches.
- Rigor notes: Plan came first. The addendum labels the marginal disk as post hoc selection. Bug fixes are documented (90 to 96 km/deg metric, rotation broadcast).
- Location relevance: NARROWS. It disfavours the 80 earlier sites (incl. A, B, N12062) for sim-like endings. It points only to the known marked gap at 34.56°S 93.20°E.
- Dropped threads: Sensor logs and quality masks for 34.56°S, which the study calls decisive. Unobtained.

Ledger flag not raised by the referee: with the 1 km site pad, the projected calibration-A-only screen still leaves A, B, N7166, N9342, N11838 and N12062 open; the README only calls A alone "weaker".

## Staging

Staged from the Codex `src/` folder
Absolute local paths were replaced with `<local>` placeholders.

Withheld from staging: `joint.csv` (8,727 B, sha256 1ce6f3d18f3a211934e64e53d2ed040dc3de1d55ad6beaf4ee156a7840509692). Its own README says it contains restricted (c) AMSA 2013 derivatives, "keep private, noncommercial, local only". Removed after the referee run (the referee saw it). No other staged CSV has its rec/fix/speed columns.

Excluded (not published):

- `.git/`: excluded dir (vendored/cache/git)
- `boeing.zip`: type excluded (.zip, 281237 B)
- `display.npz`: type excluded (.npz, 928891 B)
- `tiles.npz`: type excluded (.npz, 2700627 B)

Reasons: git metadata, caches and virtual environments; raw or cached data (.npz, .zip, .gz, rasters, PDFs, images, video); logs; anything over 500 KB (sha256 listed above). Results that live only in excluded caches are summarised by the staged CSV/TXT outputs the referee checked; the binary caches (`boeing.zip`, `tiles.npz` and similar) are needed to regenerate them.

Referee process note: before starting, the batch referee opened the staging rules file one level up (process rules only, no findings or ledgers); it disclosed this in its report.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-14. Not peer reviewed.
