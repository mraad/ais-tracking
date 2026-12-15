# Does the gain survive a common alert budget?

**Milestone 5 | Synthetic development study | 14 December 2026**

**Yes for isolated changes at high correlation. No for the full decision rule.** At noise correlations of 0.5 and 0.8, the combined detector found more isolated changes in both domains. It lost more than two percentage points of coordinated detections in every fit. All three detectors met the quiet alert tolerance in every condition.

## 1. Hold the alert budget constant

The individual detector C uses the target path. The relative detector E subtracts the mean peer error. The combined detector F takes the larger of C and E at each update. Both comparisons use a peer scale estimated from quiet training histories at the tested correlation.

![Matched calibration brings the combined quiet rate close to budget. Isolated gains persist at high correlation. Coordinated losses exceed two points.](matched-trial.png)

The orange squares use [Milestone 4 thresholds](correlation-trial.md) fitted at zero correlation. The green circles use thresholds fitted separately for each method and correlation. The left column shows the quiet rate of F divided by its budget. The shaded band marks the allowed range. The other columns show the difference between F and C. The dashed lines mark the proposed decision limits.

Each detector received the same budget within a domain. The vessel budget was 0.10 new alerts per vessel-hour. The county budget was 0.01 per county-month. All 144 verified rates fell between 97.5% and 104.8% of budget. The tolerance was 90% to 110%. Individual rates still differed slightly.

## 2. Measure the trade-off

The table shows the mean of six fits. The three event columns give F minus C in percentage points. Positive values indicate more alerts. A negative value helps in the fault column. The rate column gives the mean verified quiet rate of F as a percentage of budget.

| Domain | Correlation | Rate | Isolated | Coordinated | Fault |
|---|---:|---:|---:|---:|---:|
| Vessel | 0 | 99.7% | −2.62 | −5.71 | −10.11 |
| Vessel | 0.2 | 102.4% | −0.06 | −5.96 | −10.61 |
| Vessel | 0.5 | 101.6% | +11.33 | −5.92 | −10.71 |
| Vessel | 0.8 | 100.4% | +56.98 | −5.70 | −10.54 |
| County | 0 | 99.9% | −1.36 | −5.50 | −1.93 |
| County | 0.2 | 100.8% | +3.49 | −7.64 | −2.35 |
| County | 0.5 | 101.5% | +18.02 | −9.12 | −2.83 |
| County | 0.8 | 99.8% | +47.32 | −9.53 | −2.81 |

### Why calibration matters

At county correlation 0.8, the old threshold allowed F to use 131.3% of budget. Matching increased its mean threshold from 0.340 to 0.376. The verified rate fell to 99.8% of budget. The isolated gain declined from 48.69 to 47.32 points. The coordinated loss increased from 4.87 to 9.53 points. Excess quiet alerts explained only part of the isolated gain. They also concealed some of the coordinated loss.

### What the individual detectors saw

At correlation 0.8, C detected 10.13% of vessel turns whether the target turned alone or with its peers. E detected 69.12% of isolated turns and 0.15% of group turns. F detected 67.11% and 4.43%, respectively.

A shared turn cancels in E. F can still use C, but the threshold for the maximum is higher than the threshold for C alone. At the same correlation, those mean thresholds were 0.731 and 0.585. This explains how a larger score can produce fewer alerts.

### Implication for the paper

The results support a conditional claim. Shared noise can make peer subtraction useful for an isolated change. A coordinated change can disappear in the same subtraction. The tested maximum rule recovers some coordinated detections and still exceeds the proposed loss limit. Four correlation levels cannot identify an exact crossover.

Keep confirmation on hold. The [power study](study-power.md) assumed a calibration standard deviation of 0.25 points. The coordinated county difference reached 0.32 points at correlation 0.2 and 0.40 points at 0.8. Check the uncertainty of these estimates with more independent fits before using the planning assumption for correlated conditions. The paired bootstrap and practical margins still need validation.

## 3. Reproduce the comparison

Run each command from the repository root. The first command creates the matched ledger. The second command reads that ledger and the saved Milestone 4 ledger. The third command runs the tests.

```sh
uv run --locked python correlation_trial.py --matched
uv run --locked python correlation_figure.py --matched
uv run --locked python -m unittest -q
```

To regenerate the fixed thresholds, run `uv run --locked python correlation_trial.py` before the figure command. The two modes write separate files.

### Keep the data paired

The [trial](../correlation_trial.py) repeats the [Milestone 4 simulation](correlation-trial.md). Seed 41027, domain index and split ID identify each random stream. The vessel index is 0. The county index is 1. The same random draws supply every correlation level. Reusing the development histories isolates the effect of threshold selection. This comparison supplies no independent replication.

| Split ID | Purpose | Vessel windows | County windows |
|---|---|---:|---:|
| 0 | Estimate the peer scale | 16,000 | 16,000 |
| 1 through 6 | Calibrate each fit separately | 2,400,000 per fit | 66,667 per fit |
| 100 | Verify the quiet rates | 2,400,000 | 66,667 |
| 101 | Score each event class | 16,000 | 16,000 |

Each window contains six scored updates after warm-up. A vessel window covers one minute. A county window covers six monthly releases. The [protocol](change-protocol.md) specifies the event sizes and onset rules.

### Fit and verify the thresholds

1. Set the simultaneous noise correlation for the condition.
2. Estimate the standard deviation of the target error minus the peer mean on split 0.
3. Compute C, E and F on each calibration split.
4. Search the upper decile of each score for the highest threshold that gives 4,000 new quiet alerts.
5. Freeze the thresholds for this condition.
6. Count new alerts on split 100.
7. Compare the verified rates with the domain budget.
8. Count episodes with a new alert on split 101.

The [ledger](matched-trial.csv) contains one row per domain, correlation, fit and method. The onset count covers every quiet crossing. Each event count includes at most one hit per episode. For each event, subtract the removed count from the added count. Divide the result by 160 to get the difference from C in percentage points. Average those differences across the six fits.

The fits share one verification sample and one event panel per condition. They measure threshold variability. They do not multiply the independent panel size by six. No confirmation episodes or external observations enter this analysis.
