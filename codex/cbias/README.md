# Which phone records count?

**Every route passes the two phone epochs listed by the Australian modelling team at the nominal bias. Every route fails if each of the 80 readings must individually stay within 7 Hz.** Both are tests of our 153 existing candidate routes. The published model treats 7 Hz as a standard deviation. It does not require every reading to pass this cutoff.

## What the source records establish

* [ATSB, December 2015, printed p. 21](https://www.atsb.gov.au/sites/default/files/2022-12/AE-2014-054_MH370-Definition%20of%20Underwater%20Search%20Areas_3Dec2015.pdf#page=25) describes controlled calls to a sister aircraft. Investigators judged C-channel and R-channel bias equivalent. This supports a common nominal bias. That passage gives no individual values, uncertainty bound, or measured correction specific to MH370.
* [Davey et al., 2016, printed pp. 30–31, §5.3 and Table 5.1](https://phlconnect.ched.gov.ph/admin/uploads/add217938e07bb1fd8796e0315b88c10/2016BookBayesianMethodsInTheSearchForM.pdf#page=43) report 3,392 in-flight errors from 20 prior flights of this aircraft. The statistics concern R1200 and R600 messages and exclude climb and descent. The standard deviation is 5.4840 Hz with outliers, 4.3177 Hz without. Applying the latter as a measured C-channel error would be unjustified. Bias varied during flights. The model gave the common bias an initial uncertainty of 25 Hz around the tarmac value, with 7 Hz residual standard deviation.
* [Davey et al., printed p. 88, Table 10.1](https://phlconnect.ched.gov.ph/admin/uploads/add217938e07bb1fd8796e0315b88c10/2016BookBayesianMethodsInTheSearchForM.pdf#page=101) lists the two C-channel observations at 18:39:55 and 23:15:02 UTC. The table excludes the final two frequency readings. It does not state exactly which early fraction of a second, whether a mean was used, or how the authors handled individual call bursts.
* [ATSB communications log, PDF pp. 40–42](https://www.atsb.gov.au/sites/default/files/media/5772619/public_mh370-data-communication-logs.pdf#page=40) has four incoming readings within the first second, at .354, .664, .862 and .999, with 88, 87, 87 and 87 Hz respectively. The final release at 23:15:02.032 reads 219 Hz. The .354 and .032 entries occur in the main log. See the [numeric extract](../twocalls/calls.csv).

## Using those observations

We paired each early reading in turn with the sole reading in the late second. All four choices gave the same counts. For comparison we also computed errors for each complete call's mean and the largest error over both calls. The diagnostic below uses a 7 Hz cutoff on frequency. The last column adds the existing earlier timing tests to the pair, four hourly frequency measurements and 00:11.

| Route fit, 51 trials each | Phone pair | Two call means | All 80 phone records | Seven frequencies plus timing |
|---|---:|---:|---:|---:|
| Least squares | 51 | 47 | 0 | 29 |
| Smallest worst timing error | 51 | 36 | 0 | 51 |
| Joint timing and frequency | 51 | 46 | 0 | 46 |

We also integrated a single Gaussian bias correction with a zero-mean 25 Hz prior and independent 7 Hz Gaussian errors for the seven readings. For the .354 entry, conditional means ranged from −1.51 to −0.98 Hz with a 2.63 Hz conditional standard deviation. In the smallest worst timing error family, within each weather field the largest and smallest negative log likelihoods differed by less than 0.19 across the 17 locations. Those small differences give little reason to select a location.

The seven-reading experiment omits 18:28 and the final bursts. Our fitted tracks share measurements including 00:11. One family used the phone calls for fitting. The reported conditional standard deviation follows from the seven assumed error scales and prior. It is not an independent calibration, and no probability of finding wreckage follows. The Australian team used a much broader model and observations outside this experiment.

## Offline replay

Run `sh replay.sh` with Python 3.12, NumPy, SciPy and PyProj. Include the sibling earlierarc, twocalls, longwidth, uniformfit, allchannels and dynamics directories. An alternative root can be supplied as an argument. For 4,096 synthetic injections we checked bias recovery, zero-mean errors, shuffled pairs and embedded outliers. Analytical marginalization agrees with sequential updates and a covariance solve. The Doppler calculation agrees with a finite difference of ranges to 0.0001 Hz. All methods share the trajectory assumptions.

[Plan](PLAN.md) · [Results](results.csv) · [All-record comparison](../twocalls/README.md) · [Common-bias sensitivity](../allchannels/README.md)
