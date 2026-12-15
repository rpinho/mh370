## Phase 2, design

Objective is a terminal-only existence test. Sample the actual velocity, height, heading, load, aerodynamic and timing consequences of explicit zero-thrust coordinated trajectories, then test observed terminal frequency and timing. Candidate sites are A, B, C, W, SE in ../north/later.csv. Individual branch success is conditional on assumptions about recovery after the final contact. Failure of selected controls is not a general exclusion. Earlier broad timing/Doppler tests in ../crosscheck address model sensitivity.

## Phase 2, initial solve

Reference trial with 360 kt TAS at 10 km, 30 degree bank, 25 s recovery and 5.6 degree stabilized descent reaches the northern probes under the two-burst model. Without measured flight controls this is a counterexample to impossibility only. The nominal 1.70 Hz per 100 ft/min coefficient gives a 10 Hz mismatch to a more detailed terminal Doppler propagation. Use 1.753 Hz per 100 ft/min from actual satellite elevation and explicitly verify residuals. Include the prior 00:10:59.928 UTC burst by checking a power loss 120 s before the final log-on.

## Phase 2, locked comparison before evaluating 19:41–22:41 fits

Use the baseline zero fuel mass 174,369 kg from the Malaysian investigation, wing 427.8 m², drag coefficients .034 and .051. Use one shared 3.7° pre-terminal descent plateau and 120 s power loss hypothesis across all sites. This is exploratory selection after seeing fits to the latest three bursts. The first A construction and B/C/W/SE controls have already been solved.

For the four earlier regular bursts, compare (i) 00:11 speed and course unchanged, (ii) constant earlier course and speed with smooth 900 s transition before 00:11, (iii) as ii with up to 30 kt difference between earlier and later speed. Fit timing only and report Doppler separately. Earlier TAS 395–485 kt at fixed 00:11 altitude, course 150–210°, zero wind. Recompute same initial movement for 11 relocation controls spaced 0.3° in initial latitude from 33–36°S, A's hold time, initial longitude adjusted only by the paired terminal timing. Report all fits without choosing among them from their scores. Older geometry work has already examined general speed and curve families so this is not a blind test. No new inference about 23:14 C-channel call or earlier radar leg.

## Holdout

The 23:14 UTC C6 call was omitted from all fits. After the earlier results were frozen, the parent requested a new held-out check. Ashton Table 9 explicitly used −33 Hz oscillator/AFC total, 150 Hz bias, −26.6°/+93.0° at 829 kph, true heading 179°, predicted 222 Hz, measured mean rounded 217 Hz. Follow that convention with nominal carrier pair, measure all 29 raw RX times, and test sensitivity to a common additive offset. The absolute C6 bias is not independently verified. No trajectory parameters will be changed.

## Completion

Five explicit conditional paths pass the three latest BTO/BFO screens using a shaped recovery. The 11 relocated controls and C6 holdout show a lack of geographic specificity. See REPORT.md, witness.csv, sensitivity.csv, earlier.csv, holdout.csv and verification.txt. Replay uses only local source and c6.csv. No aircraft contact or coverage claim.
