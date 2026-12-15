# When does shared noise make peer information useful?

**Milestone 4 | Synthetic development study | 14 December 2026**

Peer subtraction improved detection of isolated changes at high noise correlation when the detector used a scale learned from representative quiet data. The same subtraction removed the signal of coordinated changes. Combining the two scores retained some coordinated detections. **No tested condition met all the proposed criteria for the combined detector.**

## 1. Compare the two kinds of change

Method C follows the target alone. Method E subtracts the mean error of its peers. Method F takes the maximum of C and E. All three use separate thresholds calibrated at zero correlation. The horizontal axis shows correlation $\rho$ between streams at the same time.

![Quiet rate relative to budget and changes in detection for F compared with C.](correlation-trial.png)

The left column shows the quiet rate of F. Green marks the allowed range. The other columns show F minus C in percentage points. Dashed lines mark zero gain for isolated changes and the two-point loss limit for coordinated changes. Each dot averages six threshold fits. Lines connect tested levels. They do not locate an exact crossover.

**At zero correlation**, all six fits passed quiet verification in each domain. F detected 7.75% of isolated vessel turns and C detected 10.37%. F detected 40.64% of isolated county shifts and C detected 42.00%. F reduced fault alerts in both domains. It also lost more than five points of coordinated detections in each domain.

**With the original scale**, all fits failed the joint quiet check at every positive correlation. Subtraction removed shared noise. The training scale then overstated the remaining variation. At correlation 0.8, F used only 24.2% of the vessel budget and 68.2% of the county budget. Lower alert rates alone cannot establish better discrimination.

## 2. Separate the effect of scale from the effect of the threshold

The exploratory local scale uses separate quiet training histories at each correlation. Thresholds stay fixed. Each difference below is the mean for F minus C in percentage points. Negative fault values indicate fewer false alerts. The rate column shows the mean quiet rate of F divided by budget. Pass counts include both C and F.

| Domain | $\rho$ | Rate | Pass | Isolated | Coordinated | Fault |
|---|---:|---:|---:|---:|---:|---:|
| Vessel | 0 | 1.00 | 6/6 | −2.62 | −5.71 | −10.11 |
| Vessel | 0.2 | 1.07 | 6/6 | +0.31 | −5.77 | −10.18 |
| Vessel | 0.5 | 1.11 | 2/6 | +12.11 | −5.63 | −10.25 |
| Vessel | 0.8 | 1.11 | 2/6 | +58.14 | −5.42 | −9.89 |
| County | 0 | 1.00 | 6/6 | −1.36 | −5.50 | −1.93 |
| County | 0.2 | 1.13 | 0/6 | +5.96 | −5.54 | −1.15 |
| County | 0.5 | 1.26 | 0/6 | +22.05 | −5.14 | −0.68 |
| County | 0.8 | 1.31 | 0/6 | +48.69 | −4.87 | +0.04 |

The combined score depends on how often C and E rise together. Restoring the scale of E need not restore the quiet rate of their maximum. Keep all fits in the table. Treat gains in rows with failed checks as sensitivity results only.

### Check the prediction from the mathematical supplement

For an isolated change, the [single-observation model](signal-loss.md) predicts a benefit above 0.20 for four peers and above 1/7 for six peers. E and C stayed within tolerance on every local-scale fit. Their sequential comparison therefore gives a useful exploratory check.

The table shows isolated detection rates for E minus C in percentage points.  | Domain | $\rho$ = 0 | $\rho$ = 0.2 | $\rho$ = 0.5 | $\rho$ = 0.8 |
|---|---:|---:|---:|---:|
| Vessel | −3.88 | −0.80 | +11.84 | +58.96 |
| County | −4.53 | +2.54 | +20.68 | +49.22 |

At 0.8, E detected only 0.15% of coordinated vessel changes and 6.14% of coordinated county changes. C detected 10.16% and 43.58%, respectively. E removes an equal change in every stream. The remaining alerts come from the noise. This mechanism explains why a strong isolated result can coexist with a large coordinated loss.

### Registration decision

At zero correlation the sample standard deviations of the three F minus C effects ranged from 0.08 to 0.19 points across fits. All fell below the planning assumption of 0.25 points. Six fits give limited evidence about this variance. Keep confirmation on hold. The next development check should fit thresholds on independent quiet training conditions matched to each correlation. Preserve the fixed-threshold results. Validate the bootstrap before registration.

## 3. Reproduce the development study

Run each command from the repository root. The calculation uses up to seven worker processes. It needs no external observations.

```sh
uv run --locked python correlation_trial.py
uv run --locked python correlation_figure.py
uv run --locked python -m unittest -q
```

The [trial](../correlation_trial.py) uses seed components 41027, domain index (0 for vessels, 1 for counties) and split ID. Split 0 trains the scale. Splits 1 through 6 calibrate the thresholds independently. Split 100 verifies quiet rates. Split 101 supplies the development event panel. All draws use batches of 500 with a final partial batch where necessary.

**Generate noise.** At each update, draw an independent standard normal value for each stream and one shared standard normal value. Multiply each independent value by the square root of 1 − $\rho$. Multiply the shared value by the square root of $\rho$. Add the two components. This preserves unit variance and sets the simultaneous correlation to $\rho$. Reuse the underlying draws across levels. Correlation over time in the detector has a separate meaning.

**Train the scale.** Estimate the standard deviation of target error minus mean peer error on 16,000 quiet training windows. The original scale uses independent noise. The exploratory local scale uses the training data at each correlation. In this model the shared component cancels exactly. The local scale equals the original scale times the square root of 1 − $\rho$. The scale change affects E and F only.

**Calibrate once per fit.** Apply the [protocol](change-protocol.md) to independent noise. Method C uses the individual path. Method E uses the standardized difference. Method F uses the larger score at each update. Fit a separate threshold for each method. Each fit obtained exactly 4,000 onsets in 2,400,000 vessel windows or 66,667 county windows. Keep the three thresholds fixed across noise levels and scale choices.

**Verify independently.** Use the same exposure again on fresh quiet histories. Count every new crossing in the six updates. Compare each method with its own domain budget. A fit passes the quiet check when both C and F fall within 10% of budget. The six fits share one verification sample at each level. Their pass counts describe sensitivity to calibration.

**Score the panel.** Reuse 16,000 development episodes per domain across fits and scenarios. Count each episode once if a new alert starts in the response window. The [ledger](correlation-trial.csv) records counts added and removed relative to C. Divide their difference by 160 to obtain percentage points. The [figure script](../correlation_figure.py) verifies these identities. Standard deviations measure the spread across six threshold fits conditional on the same training, verification and event histories. They exclude event sampling uncertainty.

No confirmation episodes enter this experiment. Keep the existing forecast and the original comparison unchanged.
