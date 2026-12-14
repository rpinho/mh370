# Are the cruise frequency differences unusually large?

**Each of the four proposed tracks misses a strict 7 Hz limit. Under the 7 Hz independent Gaussian error model, 68.4–70.9% of six-observation samples have a range at least this large.** Missing that limit does little to exclude these scenarios under that model. This test cannot verify a route or a wreckage location.

The [independent cruise calculation](../joint_ref/README.md) compares four hourly readings, 00:10:59.928 and one phone record at 23:15:02.032 UTC. The received signals use different channels. The six signed errors span 14.16–14.54 Hz. Half the range is the best possible worst absolute error after one common correction. It is 7.08–7.27 Hz. A common additive offset cancels from the range and the centered sum of squares, even for a large unknown calibration error.

| Assumed scatter | Independent range exceedance | One-hour correlation time | Independent pair exceedance |
| --- | ---: | ---: | ---: |
| 7 Hz | 68.4–70.9% | 54.2–57.2% | 14.2–15.3% |
| 5.484 Hz | 41.8–44.9% | 27.7–30.5% | 6.1–6.8% |
| 4.3177 Hz | 16.3–18.6% | 8.7–10.3% | 1.7–2.0% |

The pair is 19:41 versus the last call in the primary comparison. They are also the observed extremes, so treating them as a pair chosen in advance would exaggerate the discrepancy. Under the 7 Hz model the five R messages alone have a range exceedance of 79.8–81.1%. Replacing the final phone reading with the mean of all 29 phone residuals gives 60.2–62.8%. This is a stress test using one effective phone observation. The mean has no measured uncertainty here. [Davey et al., §5.3 and Table 5.1](https://phlconnect.ched.gov.ph/admin/uploads/add217938e07bb1fd8796e0315b88c10/2016BookBayesianMethodsInTheSearchForM.pdf#page=43) model 7 Hz residual scatter. The smaller scales come from earlier flights on R channels with and without outliers. Transferring them to the phone channel is a sensitivity assumption. See the [channel review](../cbias/README.md). The assumed exponential time correlation is illustrative. No frequencies are probabilities for flight hypotheses.

## What the same aircraft tells us

[Eight logged receptions](obs.csv) within a minute of 17:07:19 use the same R1200 uplink and unit as the five R messages, with different message codes. They span 129–132 Hz and their sample standard deviation is 1.126 Hz. [Ashton et al., Table 8](https://doi.org/10.1017/S037346331400068X) report a 17:07 prediction of 129.7 and a measurement of 132 Hz, consistent with the 17:07:19.407 record. There is only one such published nominal comparison here. The short sequence measures local variation in received frequency, with shared errors and possible changes in true frequency. It cannot supply eight independent trajectory errors or calibrate long-term drift through the outage.

## Replay

Run `sh replay.sh` with NumPy and SciPy to reproduce [scores](scores.csv) and [stress results](stress.csv). Each model uses 65,536 simulated samples. Independent Gaussian checks use numerical integration of the range law, exact independent maxima and pair differences and a chi-square comparison for the centered sum. The largest absolute simulation difference was below 0.0034. A separate 4,096 random injection test checks cancellation and scrambled associations. Time is in UTC across midnight. Inputs are copies of [call records](../twocalls/calls.csv) and [frequency residuals](../joint_ref/residuals.csv). Optional `python3 extract.py LOG.pdf` checks the original [ATSB communication log](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf) hash and prints the selected rows via PyMuPDF.
