# Does the combined detector retain coordinated changes?

**Milestone 3 | Synthetic development study | 14 December 2026**

**Keep the confirmation study on hold.** At separately calibrated thresholds, the combined detector F issued fewer fault alerts than the individual detector C. It also detected fewer coordinated changes in both domains. The average loss exceeded the proposed two-point margin. The small quiet samples often failed verification. These results describe development runs only.

## 1. Compare the decisions

Each cell gives the mean percentage of episodes with a new alert in six updates. Higher values help in the first two columns. Lower values help in the fault column. Each domain uses the same 2,000 episode IDs across 20 threshold fits. The repeats measure calibration variability. They do not provide 40,000 independent events.

| Domain and method | Isolated | Coordinated | Fault |
|---|---:|---:|---:|
| Vessel A, absolute error | 6.08 | 6.08 | 28.38 |
| Vessel B, independent path | 14.32 | 14.32 | 31.80 |
| Vessel C, individual path | 9.94 | 9.94 | 25.17 |
| Vessel D, lagged peer prior | 10.02 | 10.84 | 27.06 |
| Vessel E, relative path | 6.63 | 0.16 | 0.16 |
| Vessel F, maximum of C and E | 7.72 | 5.20 | 14.65 |
| County A | 60.70 | 60.70 | 19.75 |
| County B | 49.64 | 49.64 | 15.98 |
| County C | 43.57 | 43.57 | 16.32 |
| County D | 43.64 | 46.92 | 16.82 |
| County E | 38.39 | 5.44 | 5.44 |
| County F | 43.21 | 38.98 | 13.44 |

**Why can a maximum lose detections?** F is always at least as large as C before thresholding. Quiet peer fluctuations also raise F. A higher threshold can remove alerts that C would have issued. In the first vessel fit, the threshold rose from 0.573 for C to 0.691 for F. Coordinated hits fell from 206 to 119. Both detectors recorded 20 calibration onsets. Verification rates reached 0.12 and 0.14 per vessel-hour. Both exceeded the upper limit of 0.11.

The target follows the same path in the isolated and coordinated cases. Only peers change. A, B and C therefore produce equal rates in those columns. E cancels the common displacement. D uses the previous peer evidence and can react after the first affected report. Keep the primary comparison fixed. A high result for a secondary method does not qualify it for promotion.

## 2. Check the quiet budget

![Quiet rate verification and paired event differences across 20 threshold fits.](development.png)

The green band spans 90% to 110% of the budget. On the right, the dashed line marks the coordinated loss limit. A negative fault difference means fewer false alerts. Lines connect independent repeats for readability.

| Per fit and per split | Vessel | County |
|---|---:|---:|
| Quiet windows | 12,000 | 2,000 |
| Exposure | 200 hours | 12,000 months |
| Expected onsets | 20 | 120 |
| C within tolerance on verification | 7/20 | 14/20 |
| F within tolerance on verification | 9/20 | 11/20 |
| Both within tolerance | 4/20 | 8/20 |

Use the full set of development fits to assess instability. Selecting only successful fits would change the sample. In confirmation, stop before event scoring if either primary method fails the quiet check.

| F minus C in percentage points | Mean | Calibration SD |
|---|---:|---:|
| Vessel isolated | −2.23 | 1.15 |
| Vessel coordinated | −4.74 | 1.11 |
| Vessel fault | −10.52 | 2.00 |
| County isolated | −0.36 | 1.19 |
| County coordinated | −4.59 | 1.19 |
| County fault | −2.89 | 0.67 |

The sample standard deviation across fits exceeds the 0.25-point planning assumption in every row. These small samples cannot establish the variance at 4,000 expected quiet onsets. The event panel and training scale also stayed fixed.

## 3. Reproduce the experiment

Run the commands from the repository root.

```sh
uv run --locked python development.py
uv run --locked python development_figure.py
uv run --locked python -m unittest -q
```

The [generator](../development.py) uses seed 30127 with domain index 0 for vessels and 1 for counties. Each domain has separate random streams for training, the event panel and 20 calibration and verification pairs. Estimate the relative error scale once from all available errors in 2,000 quiet training windows. Exclude the target from the peer mean.

Use independent Gaussian noise. The vessel model processes the north component with the pilot motion filter. The east component does not enter this score. County inputs are standardized errors. The [protocol](change-protocol.md) specifies the warm-up, shifts, faults and budgets. The batch calculation uses normalized likelihoods for these short synthetic sequences. Tests compare all six scores with the sequential detector.

For each method, search distinct scores in the upper decile of the seven retained observations per window. Use the final warm-up score only as the starting state for counting transitions. Count an onset when the previous score is at or below threshold and the current score exceeds it. Keep the highest threshold among candidates with the largest permitted count.

The [results table](development.csv) has one row per domain, repeat and method. Rates count all onsets per exposure unit. Event columns count episodes with at least one onset. Added and removed columns compare each method with C on the same episode IDs. Subtract removed from added to recover the paired count difference.

## 4. Decide whether to register

The development run took about 46 seconds locally. Each calibration and verification pair took about 1.7 seconds for vessels and 0.52 seconds for counties. Linear scaling suggests about six minutes for one full quiet pair across both domains. Sorting and memory costs can increase that estimate. Storing seven double-precision scores per method across 2.4 million vessel windows takes about 806 MB per split before temporary arrays.

1. Repeat calibration at the planned exposure on development streams.
2. Check whether calibration SD falls to 0.25 points.
3. Repeat the comparison with correlated errors at the prespecified levels.
4. Validate the bootstrap at each decision boundary.
5. Review the practical loss margins before registration.

The next question is whether shared noise changes the trade-off. Preserve the independent-noise result in the paper even if another condition favors F. No historical labels, confirmation outcomes or forecast changes enter this analysis.
