## Post-measurement attacks

Initial sweep gave 15,318 joint passes with sampled s from −40.75 to +31.25 km. Of 1,202,534 centers only 16,899 pass. Review the following challenges. Keep the original sampled extent separate from numerical estimates of true endpoints.

* Along each s, lower and upper constraints on timing and frequency are monotonic in normal displacement on the sampled grid. Probe monotonicity numerically. Solve lower and upper bounds separately by bisection. Search for thinner feasible strips missed by the grid. Crosscheck the limiting inequalities and evaluate solutions independently at ±0.1 km inside/outside the numerical endpoints.
* For every center, independently recalculate using the earlier implementation, test Hermite-only and linear-only decisions, perturb the two gate edges together by smaller amounts, and record the minimum distance of any center to a threshold. Keep all prescribed parameters frozen.
* Omit the initial diagnostic combining unlike measurement units from the sweep CSV. Replace it with the best frequency margin subject to both timing tests. The sampled acceptance definitions are unchanged.
