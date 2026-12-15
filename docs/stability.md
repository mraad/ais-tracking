# Does calibration hold as reports accumulate?

**Milestone 13 · Exploratory vessel simulation**

[Results](stability.csv) · [Simulation](../stability.py) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. Detector history and motion initialization both matter

The individual detector C used the original thresholds on uninterrupted quiet tracks. All six fits met the budget after 30 reports. All six exceeded the upper limit at every longer history we tested. After 90 reports the mean rate reached 0.132 new alerts per vessel-hour, about 32% above budget.

![Quiet alert rates by history length. The left panel varies the input history. The right panel varies the threshold. The green band marks the allowed range.](stability.png)

Each row gives new alerts per vessel-hour. The first three columns of rates average the six original fits. The final two use one new threshold each with full history. The allowed range is 0.090 to 0.110.

| Prior reports | Full | Short | Restart both | Mixed fit | Late fit |
|---:|---:|---:|---:|---:|---:|
| 30 | 0.1011 | 0.1011 | 0.1011 | 0.0853 | 0.0749 |
| 42 | 0.1145 | 0.1134 | 0.1031 | 0.0985 | 0.0870 |
| 54 | 0.1183 | 0.1093 | 0.1008 | 0.0997 | 0.0876 |
| 66 | 0.1271 | 0.1112 | 0.1024 | 0.1084 | 0.0969 |
| 78 | 0.1248 | 0.1074 | 0.0982 | 0.1056 | 0.0932 |
| 90 | 0.1318 | 0.1115 | 0.1036 | 0.1124 | 0.1001 |

With 90 prior reports, shortening the detector history removed about 0.020 alerts per vessel-hour. Restarting the motion filter on the same recent positions removed another 0.008. These differences apply to this sequence of replays.

The mixed fit averaged 0.1016 across the six ages. It failed at both ends of the range. A pooled rate can therefore conceal changes in the cost of monitoring.

## 2. Separate the three effects

The [five-minute follow-up](persistence.md) found excess quiet alerts without missing reports. We therefore removed gaps, peer decisions and turns. The individual detector C uses only target measurements. The marginal distribution of target noise is the same at every peer correlation. We chose the six existing C thresholds from the zero-correlation [matched study](matched-trial.csv).

Each simulated vessel travels east on a fixed course. Its true north position stays constant. Independent Gaussian north-position errors have a standard deviation of 5 m. The motion filter receives a fix every ten seconds. It uses two positions to initialize motion. Each subsequent report supplies a standardized prediction error to C.

We evaluated six ages from 30 to 90 prior reports. Each test covers the next six reports. For each age, we replayed the same measurements three ways.

| Replay | Motion filter | Change detector before the test |
|---|---|---|
| Full | All prior fixes | All available prediction errors |
| Short | All prior fixes | Most recent 28 prediction errors |
| Restart both | Last 30 prior fixes | 28 errors from the restarted motion filter |

Full minus short measures the effect of retaining earlier errors. The two detectors receive identical recent inputs. Short minus restart measures the effect of motion initialization with equal detector history length. The first two fixes in the restart initialize the motion filter. They do not generate errors.

The three calculations agree by construction at 30 reports. At later ages each replay includes the decision immediately before the test. A transition from inactive to active counts once. A high score carried into the test does not count as a new alert. These replays do not implement a continuously sliding detector.

### Fit two additional thresholds

The mixed fit uses one test window per history with 400,000 histories at each age. The late fit uses the window after 90 reports on the same calibration histories. Both use full detector history. Each fit reaches 4,000 onsets in 40,000 vessel-hours. The threshold stays fixed during independent verification.

The budget is 0.10 new alerts per vessel-hour. At each age, a fit passes when its verification count lies between 3,600 and 4,400 inclusive. An average across ages can hide a failure.

## 3. Interpret the paired evidence

At 90 reports, the first original fit produced the following counts on the same 2,400,000 verification histories.

| Replay | New alerts | Difference from next row per hour | Paired 95% interval |
|---|---:|---:|---:|
| Full | 5,347 | +0.02038 | +0.01722 to +0.02353 |
| Short | 4,532 | +0.00785 | +0.00595 to +0.00975 |
| Restart both | 4,218 | — | — |

The two components act differently at shorter ages. At 42 prior reports, shortening the detector history changed the six-fit mean by only 0.0011 per hour. Restarting motion changed it by 0.0103. The contribution from older detector inputs grew over the tested range. The experiment does not show that the rate will continue to increase indefinitely.

The mixed threshold was 0.602691. It passed at 42, 54, 66 and 78 reports. The late threshold was 0.615760. It passed at 66, 78 and 90 reports. Neither fit preserved the budget across all ages. We did not search every possible threshold.

### Publication limit

The matched comparison remains specific to its original warm-up. Restarting both components passed all 36 age and threshold checks. This result is a control for startup effects. A live rolling calculation could create a new onset when its window moves. Test those transitions on continuous quiet tracks before comparing event detection. Keep the original 60-second response limit.

### Reproduce the files

1. Install the environment with `uv sync --locked`.
2. Run `uv run python -m unittest test_stability test_development`.
3. Run `uv run stability.py`.
4. Run `uv run stability_figure.py`.

The script uses eight random streams per split. Split 13000 supplies calibration histories. Split 13001 supplies 2,400,000 independent verification histories. The same histories support every age and replay. Each age contributes 40,000 vessel-hours per threshold. Do not treat the six ages or the thresholds as independent replications.

Each [result row](stability.csv) gives a threshold, an onset count and a rate per vessel-hour. The reference field names the replay subtracted from that row. The difference and its interval use paired episode counts. Each interval is a pointwise normal 95% interval conditional on the thresholds. It excludes threshold estimation uncertainty.
