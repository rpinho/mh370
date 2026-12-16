# A coarse search misses many synthetic arrivals

**Holds** · 15 December 2026 · Hub README lines 23, 67 at `7b0bba2`

On a diagnostic draw the published grid recovered 5 of 90 between-node injections made on a reference arc. Changing only the geometry recovered 17 of 90. Each geometry recovered 90 of 90 on its own nodes. With the reference geometry and finer sampling the same off-grid test gave 90 of 90. A second 180-trial draw gave 35 versus 180 on the reference geometry, and zero of 180 shuffled trials on either grid. No real candidate appeared. These conditional simulations do not set an aircraft energy limit.

## Evidence and limits

between.py and fine.py use the same injections and change the search. validate.py tests the second draw including timing jitter. See between_recovery.csv, fine_recovery.csv, validation.csv and fine_target.csv. Lossless samples.py preserves samples, IDs, rates and nanosecond times for 14 EarthScope channels from AU, G, II and IU. recording_hashes.json identifies the original files. The additional land comparison uses saved beam vectors.

## What would change this conclusion

Demonstrated recovery across off-grid travel-time errors, coupling and noise at a controlled false-alarm rate.

## Replay

Use a fresh working copy of the checkout. Run `sh replay.sh` from this directory with `PYTHON` set to the interpreter if needed. The script verifies the supplied inputs and reference outputs in `inputs.sha256` before regenerating results. Use a fresh copy again for subsequent runs. Some numerical comparisons use byte hashes and can vary across library versions.

Python 3.12 with the versions in requirements.txt, including ObsPy.

## Clean replay

Passed in a separate copy on 15 December 2026. The default replay exited successfully after checking the input inventory. The run also reported 19 successful file checksum checks. This result covers the replay scope above. Independent review is pending.

## Sources

Reanalysis of [Study 03](../../studies/03_iris_tphase_audit/REPORT.md) as available at hub revision `7b0bba2`. The added calculations and tests are retrospective. Hub code is covered by the [repository license](../../LICENSE).
