# How many episodes can resolve a two-point gain?

**Milestone 2 | Development study | 14 December 2026**

Use **64,000 paired episodes per event class per domain** for the proposed comparison. Reserve separate quiet histories for threshold calibration and verification. These numbers depend on the assumptions below. The simulation uses decision counts. It gives no estimate of the actual benefit of adding peer information.

## 1. Define success

Detector C follows the individual path. Detector F uses the larger of the individual and peer-relative scores. Each detector has its own threshold at the same quiet alert budget. Count a hit when a new alert starts within six scheduled updates.

| Test | Favorable difference | Planning value | Required lower bound |
|---|---|---:|---:|
| Isolated change | F minus C hit rate | +2 points | Above zero |
| Coordinated change | F minus C hit rate | 0 points | Above −2 points |
| Common fault | C minus F alert rate | 0 points | Above −2 points |

All points are percentage points. Reversing the fault difference makes a reduction favorable. The isolated gain is a design alternative. The test establishes superiority over zero. It cannot establish a minimum gain of two points.

Use a one-sided error probability of 0.05/3 per test within each domain. Require all three tests and both quiet checks in each domain. A common claim needs both domains. If each of the ten checks passes with probability at least 98%, the probability of any failure is at most 10 × 2% by the union bound. This gives an 80% joint planning target without assuming independence. The bound applies only if the actual procedure achieves those individual probabilities.

![Paired power falls as disagreement increases. Quiet rate verification improves with exposure.](study-power.png)

The dashed line marks 98%. Panel A assumes equal hit rates and a two-point loss margin. Panel B compares two independent quiet samples. Each point uses 100,000 simulated draws.

## 2. Size the paired comparison

Use one observation per episode pair. Assign +1 to a favorable disagreement, −1 to an unfavorable disagreement and zero to agreement. Let q be the probability of disagreement and d be the mean signed difference. The squared observation has mean q. Its variance contribution to the mean is therefore (q − d²)/n. See the [paired proportions reference](https://www.ncss.com/wp-content/themes/ncss/pdf/Procedures/PASS/Confidence_Intervals_for_the_Difference_Between_Two_Correlated_Proportions.pdf) for the role of discordant pairs.

Let g be the distance from d to the decision boundary. Let s be the standard deviation of the change in d caused by repeated threshold calibration. Assume this error is independent, normal and centered at zero. Let z(p) be the standard normal quantile. Use probability units in the calculation.

```text
k = z(1 - 0.05/3) + z(0.98)
n = ceiling((q - d²) / ((g/k)² - s²))
```

A zero or negative denominator means that adding episodes alone cannot reach the target. The planning value of s is 0.0025, or 0.25 percentage points. The pilot compared other methods. It cannot establish s, q or the gain for F against C.

| Disagreement | Required pairs | Power at 5,000 | At 32,000 | At 64,000 |
|---:|---:|---:|---:|---:|
| 20% | 12,032 | 79.1% | 100.0% | 100.0% |
| 50% | 30,078 | 42.5% | 98.4% | 99.9% |
| 75% | 45,117 | 30.1% | 93.8% | 99.5% |
| 100% | 60,156 | 23.0% | 87.2% | 98.4% |

The table uses d = 0 and g = 0.02. Values round to one decimal place. A displayed 100% can include failures. At maximum disagreement, a two-point isolated gain gives 98.4% power at 64,000 pairs. A one-point gain gives only 50.4%. If s rises to 0.005, power for the two-point gain falls to 84.3%. Improve calibration before increasing the event sample in that case.

For each draw, sample favorable, unfavorable and tied counts with probabilities (q + d)/2, (q − d)/2 and 1 − q. Add the calibration error to the estimated difference. Combine the sample variance of the mean with s². Count a pass when the normal lower bound exceeds the boundary. The Monte Carlo standard error is at most 0.16 percentage points per cell. The proposed paired bootstrap still needs a separate check.

## 3. Size the quiet samples

Use a separate calibration sample and verification sample. Each row gives the exposure **per sample**. At budget, multiply vessel-hours by 0.10 or county-months by 0.01 to obtain the expected onset count.

| Expected onsets | Vessel-hours | County-months | Pass at variance = mean | Pass at twice the mean |
|---:|---:|---:|---:|---:|
| 100 | 1,000 | 10,000 | 52.3% | 38.6% |
| 1,000 | 10,000 | 100,000 | 97.4% | 88.8% |
| 2,000 | 20,000 | 200,000 | 99.8% | 97.4% |
| 4,000 | 40,000 | 400,000 | 100.0% | 99.8% |

Approximate the verified rate relative to budget by the verification count divided by the calibration count. Require a positive denominator and a ratio from 0.90 through 1.10. For variance ratio r and expected count m, draw each count as r times a Poisson variable with mean m/r. The factor cancels in the ratio. This approximation omits threshold selection and dependence between successive scores. In the actual experiment, compare each verified rate directly with the budget.

## 4. Check feasibility before registration

1. Benchmark a batch of independent development histories. Each quiet phase needs 2,400,000 one-minute vessel windows and 66,667 six-month county windows.
2. Estimate runtime and storage for all windows and 10,000 bootstrap draws.
3. Repeat the complete threshold search on independent calibration samples.
4. Measure the variation of each paired difference on a fixed development panel.
5. Check the quiet rate tolerance with fresh verification histories.
6. Check bootstrap error rates at each decision boundary.
7. Revise the design before registration if calibration uncertainty, quiet failures or compute cost exceed the plan.
8. Document the operational cost of accepting two additional misses or fault alerts per 100 episodes.

## 5. Reproduce the projections

Run each command from the repository root. The count generator uses seed 20261214. It needs no AIS or county files.

```sh
uv run --locked python study_power.py
uv run --locked python study_power_figure.py
uv run --locked python -m unittest test_study_power
```

[Paired grid](study-power.csv) · [Quiet grid](quiet-power.csv) · [Protocol](change-protocol.md) · [Calculation](../study_power.py)
