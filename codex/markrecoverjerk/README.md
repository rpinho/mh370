# How fast would the simulated descent have to change?

**A one-second delay rules out recovery above 10 m under the final quadratic estimate, even if full vertical force becomes available instantly afterward. Allowing curvature to evolve before the last sample materially changes this test.** This is a necessary vertical condition for a long continuation of simulated case 4. It gives no aircraft location, probability of recovery, evidence of pilot input or actual control limits. Read beside [terminal velocity](../../markvelocity15/src/README.md) and the independent longer-window check when available.

| Assumed height precision | Delay holding final acceleration | Minimum common jerk bound, floor 10 m | Minimum common bound, floor 0 m |
|---|---:|---:|---:|
| Exact chart values | 0 s | 1.885 m/s³ | 1.441 m/s³ |
| Exact chart values | 1 s | 2.800 m/s³ | 2.087 m/s³ |
| Independent ±0.5 ft | 0 s | 1.488 m/s³ | 1.107 m/s³ |
| Independent ±0.5 ft | 1 s | 2.183 m/s³ | 1.579 m/s³ |

Jerk is the change in acceleration per second. These are optimistic contact thresholds. A smaller bound forces crossing of the floor. A larger one leaves this check undecided. With zero pre-end jerk, exact heights and one second of delay, even an immediate jump to the 2.5g force limit after that delay yields a minimum height of at most 3.228 m. Allowing half-foot errors raises this upper bound to 8.488 m. With no delay, the necessary post-end jerk limits for these two cases are 4.554 and 3.168 m/s³. [Full sensitivity](sensitivity.csv) includes cases where no finite jerk can suffice.

## Derivation

Use case 4 seconds 451, 452 and 453 from the unmodified chart archive. Let x,y,z be ascending-time heights in meters. With upward positive, the quadratic estimate gives v=(x−4y+3z)/2 and a=x−2y+z. Assume absolute vertical jerk ≤J₀ on the last two seconds. The endpoint velocity is bounded above by v+J₀/3 and acceleration by a+J₀. To see this, write the Taylor expansion at the endpoint for a lookback u, with remainder −∫₀ᵘ(u−s)²j(−s)/2 ds. The correction to v has kernel s−3s²/4 on [0,1] and (2−s)²/4 on [1,2]. For acceleration the kernel is 1−s²/2 then (2−s)²/2. Both are nonnegative and integrate to 1/3 and 1. Constant positive jerk saturates both. Rounding signs +,−,+ simultaneously maximize height and both derivative estimates. A strict rounding convention may require approaching this corner as a limit.

Take the best vertical acceleration A, capped at 1.5g net upward for 2.5g specific force. After delay L at constant A, permit acceleration min(1.5g, A+J₁(t−L)). Integrate twice until vertical speed reaches zero. This gives an upper envelope by pointwise comparison. Solve the floor-contact equality for J₁ or require J₀=J₁ and solve jointly. These favorable limits grant the entire force budget to the vertical direction and ignore coupling to other axes, bank, drag, curvature and waves. The source supplies no justified upper bound on jerk. Third differences provide only a lower bound, at least 0.9144 m/s³ over the final ten seconds for exact heights. They cannot justify a hard exclusion. Discrete heights earlier than the last three may tighten the envelope.

[Protocol](PLAN.md) 9c3b80d. Run sh replay.sh in a sibling clone. Fresh clone 414bd83 matched both hashes. [Tests](run.log) included 4,096 cubic injections, 4,096 nonconstant jerk paths, sign and time scrambles, eight rounding corners, independent minimization within 1.3e−13 m and midpoint quadrature within 0.28 mm. Controls measure implementation accuracy within this vertical model. Private only.
