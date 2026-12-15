# Did the target change or did its peers change?

**Milestone 8 | Exploratory target attribution | Synthetic development study**

## 1. Test the source of a disagreement

The original maximum rule F often flagged an unchanged target when all peers changed. The new rule G lets the peer-relative score raise the target score only when the target has the larger cumulative error magnitude over three updates. The individual detector C remains active. Each rule receives its own threshold.

On a fresh vessel panel at noise correlation 0.8, the check reduced alerts on unchanged targets from **65.88% to 12.42%** when peers turned. It detected **67.86%** of isolated turns. The individual detector still issued fewer false target alerts in the peers-only case and detected more coordinated turns.

![Target-only and peers-only alert rates and their difference for the individual, maximum and target-check rules.](target-trial.png)

The right column shows separation. Subtract the peers-only alert percentage from the target-only alert percentage. A rule that always alerts has zero separation. A rule that never alerts also has zero separation. This measure describes two specified event classes. It does not give the probability that a target changed after an alert.

### Fresh development panel at correlation 0.8

| Rule | Target alone | Peers alone | Separation | Coordinated | Fault |
|---|---:|---:|---:|---:|---:|
| Vessel C | 10.18% | 0.15% | 10.03 | 10.18% | 23.78% |
| Vessel F | 66.78% | 65.88% | 0.91 | 4.29% | 12.88% |
| Vessel G | 67.86% | 12.42% | 55.43 | 5.24% | 14.65% |
| County C | 43.12% | 5.65% | 37.47 | 43.12% | 14.85% |
| County F | 91.17% | 89.47% | 1.70 | 33.41% | 11.83% |
| County G | 88.48% | 27.94% | 60.53 | 35.38% | 12.39% |

Separation is in percentage points. Calculate differences before rounding. Each row averages six fits over the same 16,000 episode IDs per domain. The fresh draws use the same simulation assumptions as the earlier [chart study](chart-trial.md).

## 2. Measure what the check changes

All 48 G thresholds produced 4,000 quiet calibration onsets each. On independent quiet histories, vessel rates ranged from 96.2% to 102.7% of budget. County rates ranged from 98.1% to 103.7%. Each passed the proposed 10% tolerance. The quiet check places no limit on false attribution when peers really change.

### Separation on the fresh panel

The last column compares G with F in percentage points. Brackets show paired 95% intervals conditional on the fitted thresholds. Larger differences favor G.

| Domain | Correlation | C | F | G | G minus F [95% interval] |
|---|---:|---:|---:|---:|---:|
| Vessel | 0 | 10.14 | 1.38 | 7.01 | +5.64 [5.28, 5.99] |
| Vessel | 0.2 | 10.32 | 1.71 | 9.74 | +8.03 [7.61, 8.46] |
| Vessel | 0.5 | 10.02 | 1.74 | 20.27 | +18.53 [17.93, 19.14] |
| Vessel | 0.8 | 10.03 | 0.91 | 55.43 | +54.53 [53.65, 55.42] |
| County | 0 | 36.64 | 9.11 | 33.65 | +24.54 [23.88, 25.20] |
| County | 0.2 | 36.61 | 9.17 | 37.40 | +28.23 [27.53, 28.93] |
| County | 0.5 | 37.46 | 6.90 | 47.30 | +40.40 [39.57, 41.24] |
| County | 0.8 | 37.47 | 1.70 | 60.53 | +58.83 [57.95, 59.72] |

At zero correlation, C separated the two cases better than G in both domains. At 0.5 and 0.8, G separated them better than both earlier rules. The four levels do not locate the crossover.

### What remains unresolved

At 0.8, G gained 1.07 points of isolated vessel sensitivity over F and lost 2.69 points of isolated county sensitivity. Fault alerts increased by 1.76 and 0.56 points, respectively. In the county case, G still flagged more than one in four unchanged targets when their peers shifted.

Compared with C, G lost 4.94 points of coordinated vessel detection and 7.74 points of coordinated county detection at 0.8. Losses exceeded the proposed two-point limit in all eight conditions. Retaining C as an input does not retain its threshold.

The original development panel also showed the effect. At 0.8, G flagged 12.61% of unchanged vessels and 27.62% of unchanged counties in the peers-only case. The fresh panel used new noise histories with the same scales and thresholds. This checks sensitivity to event sampling within the model.

### Decision

Keep G as a secondary research comparison. Preserve the original F versus C decision rule. Before confirmation, specify a tolerable false target alert rate during peer changes. Test partial peer participation and delays between peer changes. The present controls move all peers simultaneously.

## 3. Reproduce the experiment

Run the commands from the repository root. The first command needs the [matched thresholds](matched-trial.csv) and the [chart study counts](chart-trial.csv). It uses up to seven worker processes.

```sh
uv run --locked python target_trial.py
uv run --locked python target_check.py
uv run --locked python target_figure.py
uv run --locked python -m unittest -q
```

### Define the target check

Let $x_t$ be the target's signed standardized forecast error. Let $m_t$ be the mean signed error across the other streams. Use four vessel peers or six county peers. Vessel errors use the fixed north axis. County errors use the simulated monthly release. At each update compute

$$
X_t = x_t + x_{t-1} + x_{t-2}, \qquad
M_t = m_t + m_{t-1} + m_{t-2}.
$$

If $|X_t| > |M_t|$, use the larger of the individual score C and the peer-relative score E. Otherwise use C. A tie selects C. This defines score G. Apply the same rule to the last warm-up update. Count a new onset only when G crosses its own threshold from below or at the limit. A change in which score is selected can produce a crossing.

The rule adds signed values before taking the absolute value. Opposing errors can cancel. Three updates match the recent-change horizon of the path detector. We did not search for a window that maximizes detection. A larger cumulative target error is evidence for attribution under this rule. It cannot establish the physical cause of a change.

### Assign histories

1. Reuse the [matched simulation](correlation-trial.md) with seed component 41027.
2. Use the relative scale trained on split 0 at each correlation.
3. Fit G independently on quiet splits 1 through 6.
4. Verify each threshold on split 100.
5. Reproduce the C and F counts on development split 101.
6. Freeze the thresholds.
7. Evaluate the same rules on development split 8101.

Each quiet split has 40,000 vessel-hours or 400,002 county-months. Each event split has 16,000 independent episode IDs per domain. Reuse an ID's noise across cases and methods. Reuse the underlying draws across correlations. The vessel intervention turns the course 12°. The county intervention adds 1.5 standard deviations. Peers-only episodes retain the quiet target and change all peers. The [previous report](chart-trial.md) specifies the shared faults.

### Interpret the files

The [first ledger](target-trial.csv) has one row per domain, correlation, fit and case. Count each quiet rate once per fit. The added and removed columns compare G with C or F on the same history. Their difference equals the change in detected episode count.

The [fresh panel](target-check.csv) gives mean percentages for C, F and G. The separation rows give target-only minus peers-only percentages in points. The difference columns compare G with each reference. The lower and upper columns give pointwise 95% percentile intervals for those paired differences.

For each fresh episode, sum the paired differences across the six fits. For separation, subtract the paired peers-only difference from the paired target-only difference for the same ID. Resample the resulting episode totals 10,000 times. The [calculation](../target_check.py) uses multinomial counts of identical totals. Divide by the number of episodes and fits. These intervals omit calibration uncertainty and have no adjustment across conditions.
