# Reaggregating the archived island trials gives no gain in accurate recoveries

**Fragile** · 15 December 2026 · Hub README lines 117 at `7b0bba2`

Across 65 noise windows at simulated signal-to-noise 5.5 the wider origin search gives 58 crossings versus 56 using the hint. Tight joint location and timing recoveries are 36 versus 39. Across tested strengths all five additional crossings miss the planted origin by 175–2,243 seconds. The real non-detection stands.

## Evidence and limits

summarize.py and check.py reaggregate archived injection, noise and time-shift trials. They do not rerun the original waveform simulations. The stricter location rule uses 30 seconds, 0.5° latitude and 1° longitude. Public earthquake catalogue location labels were omitted.

## What would change this conclusion

Representative source injections with independently validated timing, propagation and false-alarm performance.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with the versions in requirements.txt, including ObsPy.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 13 successful file checksum checks. This result covers the replay scope above. The blind review upheld the scoped result. The revised wording passed final review on 16 December 2026.

## Sources

Model inputs and adapted analysis code follow [the archived study](https://github.com/rpinho/mh370-island-seismic-tphase-2026/tree/b9c68dee9432a1e93a019d02f4e49e53bad94474) and its [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/). The additional comparisons and compact replay are changes for this review. The unused place column was omitted from catalog.csv. The original digest is in source_hashes.json.
