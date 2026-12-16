# A coarse search misses many synthetic arrivals

**Holds** · 15 December 2026 · Hub README lines 23, 67 at `7b0bba2`

A 5 s pulse at five times baseline RMS was injected on six island channels, leaving eight Australian channels at background. The published search recovered 5/90 off-node events injected on a different reference arc. That test mixes arc offset and spacing. The referee’s random off-node injections on the published arc gave 21/120 on its own coarse grid. Injecting all 14 channels gave 120/120. These are conditional stack tests. The published single-station 5σ amplitude-to-energy conversions do not depend on the grid. The real search yielded no coherent detection.

## Evidence and limits

between.py and fine.py use the same injections and change the search. validate.py tests the second draw including timing jitter. See between_recovery.csv, fine_recovery.csv, validation.csv and fine_target.csv. Lossless samples.py preserves samples, IDs, rates and nanosecond times for 14 EarthScope channels from AU, G, II and IU. recording_hashes.json identifies the original files. The additional land comparison uses saved beam vectors. On the reference arc the coarse 0.5° search recovered 17/90 and 35/180. At 0.05° and 1 s the ideal matched travel times give 90/90 and 180/180 by design. With ±8 s station scatter those counts fall to 52/90 and 97/180. The additional referee results are table checks in own_arc.py using referee_trials.csv. Those trials use their own pulse and random draw.

## What would change this conclusion

Demonstrated recovery across off-grid travel-time errors, coupling and noise at a controlled false-alarm rate.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before running and rechecks that inventory afterwards. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with the versions in requirements.txt, including ObsPy.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 19 successful file checksum checks. This result covers the replay scope above. The blind review requested a correction to the scope or interpretation. This revision incorporates it and passed final review on 16 December 2026.

## Sources

Reanalysis of [Study 03](../../studies/03_iris_tphase_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
