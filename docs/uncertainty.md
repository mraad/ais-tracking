# How uncertain is the cost of retaining both signals?

**Milestone 6 | Statistical checks on synthetic development data**

At correlation 0.5, the combined rule detected more isolated changes in both domains. It lost about six percentage points of coordinated vessel detections and nine points of coordinated county detections. **Every pointwise 95% interval for coordinated changes lies below the proposed loss limit of −2 points.** The combined rule remains unsuitable for a general benefit claim under this criterion.

## 1. Read the intervals

C uses the individual path. F takes the larger of the individual and peer-relative scores. Both use thresholds calibrated at the tested correlation. The [matched study](matched-trial.md) averaged six fits on one panel. This analysis uses the first fit in split order in every condition. It estimates uncertainty for a single calibration and a new panel of the same size. The intervals do not describe the six-fit average.

![Paired bootstrap intervals for isolated changes, coordinated changes and measurement faults.](uncertainty.png)

Green marks show F minus C. Horizontal lines show pointwise 95% percentile intervals. Dashed lines mark the proposed decision limits. Higher values help in the first two columns. Lower values help for faults. The horizontal scales differ.

| At correlation 0.5 | Vessel difference [95% interval] | County difference [95% interval] |
|---|---:|---:|
| Isolated | +11.30 [10.63, 12.03] | +17.96 [16.99, 18.92] |
| Coordinated | −5.93 [−6.31, −5.51] | −9.22 [−10.01, −8.40] |
| Fault | −10.70 [−11.27, −10.14] | −2.85 [−3.40, −2.35] |

All values are percentage points. At correlation 0.2 the vessel isolated interval spans zero, from −0.62 to +0.39. The grid does not identify an exact crossover. The [complete table](uncertainty.csv) includes the first estimate, both percentile limits, one-sided bounds, bootstrap standard deviation and the earlier six-fit mean.

## 2. Check calibration variability

Keep the training scale and event panel fixed. Generate 60 fresh calibration histories per county condition using splits 7 through 66. Each fit uses 66,667 six-month windows. Refit C and F jointly on each quiet history. Measure their paired difference on the same 16,000 episodes. This isolates the contribution of threshold fitting. Each row below gives the sample standard deviation in percentage points.

| Correlation | Endpoint | Original 6 fits | New 60 fits | Planning value |
|---|---|---:|---:|---:|
| 0.2 | Isolated | 0.32 | 0.29 | 0.25 |
| 0.2 | Coordinated | 0.32 | 0.28 | 0.25 |
| 0.2 | Fault | 0.15 | 0.15 | 0.25 |
| 0.8 | Isolated | 0.29 | 0.37 | 0.25 |
| 0.8 | Coordinated | 0.40 | 0.32 | 0.25 |
| 0.8 | Fault | 0.23 | 0.16 | 0.25 |

The larger sample reduced the estimated variability of the coordinated effect at 0.8. Both detection endpoints still exceeded the [planning value](study-power.md) at both correlations. The largest new estimate was 0.374 points. At 0.8 the correlation between the fitted C threshold and the isolated difference was 0.98 across the 60 fits. A higher C threshold removes reference hits. The two thresholds also move together. This association cannot isolate the causal contribution of either threshold.

Do not extend the original power claim to these conditions. Use the [new fits](county-refits.csv) to set a range of calibration variability for the next power analysis. Additional event episodes alone cannot remove uncertainty in a fixed calibration sample.

### Boundary check

Use independent uniform values U for quiet and event episodes. Set the two quiet scores to U and 1 − U. Start each window below both thresholds. Allow 250 alerts in 5,000 quiet episodes. In event episodes add the boundary difference to the second score. The population thresholds are 0.95. The resulting difference in alert probabilities equals the specified boundary.

For each boundary, generate 3,000 trials with 5,000 event episodes each. Use 2,000 paired resamples per trial. Draw the two calibration ranks jointly from the uniform order statistics. Draw paired event counts from the resulting empirical categories. This one-update construction permits an independent check of the percentile rule.

| Boundary | False advances | Rate | Coverage of 95% interval |
|---|---:|---:|---:|
| Isolated, 0 | 47/3,000 | 1.57% | 96.10% |
| Coordinated, −2 points | 49/3,000 | 1.63% | 96.03% |
| Fault, +2 points | 38/3,000 | 1.27% | 95.40% |

The nominal one-sided rate is 1.67%. Its Monte Carlo standard error is about 0.23 points. These [counts](boundary-check.csv) check a simple known case. They cannot certify error rates for sequential scores or repeated crossings.

## 3. Reproduce the paired bootstrap

Run the commands from the repository root. The first command rebuilds the score histories, resamples the panels and writes three CSV tables. Allow about 1.2 GB of local disk for ignored intermediate arrays under `output/recheck/uncertainty/`.

```sh
uv run --locked python uncertainty.py
uv run --locked python uncertainty_figure.py
uv run --locked python -m unittest -q
```

### Resampling unit

1. Regenerate the [matched study](matched-trial.md) with the same seeds and local scales.
2. Verify the added and removed counts against the original ledger for all six fits.
3. Use split 1 as the empirical calibration population.
4. Sample quiet windows with replacement at the original exposure.
5. Refit both thresholds using the same window multiplicities.
6. Draw 16,000 episode IDs with replacement from split 101.
7. Apply the same IDs to both methods and all three event classes.
8. Compute the paired difference for each event class.
9. Repeat steps 4 through 8 for 10,000 draws per condition.

The [implementation](../uncertainty.py) uses seed components 61027, domain index and correlation index. The boundary check uses seed 61239. Each domain and correlation receives a separate bootstrap. These draws do not support paired comparisons between correlations. The scale estimate, generator and warm-up remain fixed. No verification windows enter the threshold search.

### Threshold search checks

For each method, sort the top 18,000 scores in descending order. Count rising transitions at each candidate. Include each window as often as the bootstrap selected it. Exclude a candidate if its source window has zero weight. Select the highest candidate with the largest permitted count.

The search retains every window with a candidate for either detector. The other windows contribute only their counts above each original 88th percentile. Group them by both counts. The multinomial draw preserves the total number of windows and the dependence between detectors.

Check that the retained scores fall inside the resampled upper decile. Check that the resampled 90th percentile exceeds the original 88th percentile. Require more than 4,000 weighted transitions from below that lower reference to above the retained range's lower edge. These transitions exclude every lower eligible threshold. Stop if any check fails.

The weighted search matched direct resampling on one full-size draw per condition. Unit tests also check duplicate window counts and threshold ties. The calculation uses continuous original scores. A data source with tied original scores needs a grouped score sweep.

### Interpretation limits

The one-sided columns use tail probability 0.05/3 within a domain and condition. Compare the lower bound with zero for isolated changes and −2 for coordinated changes. Compare the upper bound with +2 for faults. The grid has no adjustment across correlations. It remains exploratory. The proposed confirmation experiment requires independent histories, application-specific margins and validation of sequential boundary behavior.
