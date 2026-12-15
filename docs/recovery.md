# When can peer decisions resume?

**Milestone 11 · Exploratory vessel simulation**

[Results](recovery.csv) · [Simulation](../recovery.py) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. A short wait did not restore calibration at high correlation

After four peers missed three reports, the target check G could resume immediately at zero noise correlation. At correlation 0.2 it had to wait until the last decision. At 0.5 and 0.8 every tested return to peer scoring exceeded the quiet alert budget. The combined rule F gave the same pass and fail pattern.

![Quiet rates for G on a logarithmic scale. The green band marks the allowed range. At three updates the system uses no peer decisions.](recovery.png)

The table gives the mean quiet rate for G divided by the budget of 0.10 new alerts per vessel-hour after a **peer gap**. Bold values passed the check in every fit. The last column uses individual decisions throughout the response window.

| Noise correlation | Resume at 30 s | At 40 s | At 50 s | Stay with C |
|---:|---:|---:|---:|---:|
| 0.0 | **1.00** | **0.95** | **0.99** | **1.01** |
| 0.2 | 1.27 | 1.13 | **1.04** | **1.03** |
| 0.5 | 3.27 | 2.46 | 1.23 | **1.01** |
| 0.8 | 31.30 | 23.49 | 6.64 | **1.02** |

At correlation 0.8, about 59% of the immediate rule's quiet onsets occurred at the first complete update. Even one peer decision at 50 seconds left all six fits between 6.59 and 6.69 times budget.

After a **target gap**, C had three decision opportunities instead of six. Its mean rate ranged from 0.27 to 0.29 times budget. The individual control failed at all four correlations. We withheld all target-gap event comparisons.

## 2. How the rule works

The [delivery study](delivery.md) showed that current timestamps can hide different measurement histories. We tested whether waiting after a gap restores the synchronized quiet rate.

Five simulated vessels travel east at 4 m/s. Each vessel supplies 30 complete reports ten seconds apart. At time zero, either all four peers or the target miss the reports due at 0, 10 and 20 seconds. All streams report at 30, 40 and 50 seconds. The response window ends before 60 seconds.

A target report triggers a decision. If a peer report is missing, the detector uses the individual score C and its threshold. If the target report is missing, the detector makes no decision. A new gap restarts the wait.

| Wait | At 30 s | At 40 s | At 50 s | Peer decisions |
|---:|---|---|---|---:|
| 0 | Resume | Peer rule | Peer rule | 3 |
| 1 | C | Resume | Peer rule | 2 |
| 2 | C | C | Resume | 1 |
| 3 | C | C | C | 0 |

Resume means that the system can use the peer rule at that update. F selects the larger of the individual and peer-relative scores. G requires additional evidence from the target before it accepts that maximum. Each uses its own threshold.

During the wait the motion filters and both scores continue to update on complete observations. No state resets. A new alert requires a transition from inactive to active. A threshold switch can cause this transition. The previous state comes from the rule in use at the preceding decision. For this reason, three updates with C can yield a different count from continuous C.

### Quiet verification

We used split 11000 for 2,400,000 independent one-minute episodes per condition. Each condition represents 40,000 elapsed vessel-hours. The same noise draws support all comparisons. The six sets of thresholds come from the [matched study](matched-trial.csv) and the [target check](target-trial.csv). We did not adjust thresholds.

Each fit must produce 3,600 to 4,400 new alerts, inclusive. C must pass all six fits in the same condition. A low rate can fail this test when observations are missing. This rule checks comparability at a common budget. It does not set a minimum operational alarm rate.

## 3. What did the eligible rules detect?

After quiet verification, we used split 11001 to simulate 16,000 episodes per intervention. Each comparison used the same noise and the same gap. The table shows the earliest eligible return for each correlation that allowed a peer decision. Each cell gives the mean percentage of episodes with a new alert across six fits.

| Correlation | Rule | Target turns | All turn | Peers turn | Shared fault |
|---:|---|---:|---:|---:|---:|
| 0.0 | C | 10.37 | 10.37 | 0.18 | 23.07 |
| 0.0 | F at 30 s | 10.12 | 10.10 | 6.32 | 24.67 |
| 0.0 | G at 30 s | 10.18 | 9.77 | 1.70 | 24.46 |
| 0.2 | C | 10.57 | 10.57 | 0.15 | 23.49 |
| 0.2 | F at 50 s | 10.73 | 10.58 | 1.91 | 23.60 |
| 0.2 | G at 50 s | 10.73 | 10.54 | 0.23 | 23.59 |

The turn is 12°. The fault moves all reported positions 20 m north. In the peers-only control the target stays on course. An alert in that column is a false target alert.

At correlation 0.2, G gained 0.16 percentage points on isolated turns relative to C. These descriptive rates cannot establish an improvement. At higher correlations no eligible rule used peer evidence during the response window.

### Reproduce the study

1. Install the locked environment with `uv sync --locked`.
2. Run `uv run python -m unittest test_delivery test_recovery`.
3. Run `uv run recovery.py`.
4. Run `uv run recovery_figure.py`.

The CSV contains 432 quiet rows and 480 event rows. Each row represents one fit. The field first_return_onsets counts new alerts at 30 seconds. The field peer_decisions counts opportunities to apply F or G. G can still select the individual score. The field delay_s assigns 60 seconds to missed turns.

For each quiet fit, lo and hi give an approximate 95% interval for the hourly rate. We used the sample variance of episode onset counts and a normal approximation. The eligibility check uses observed rates. The intervals condition on the fitted thresholds.

### Limit of the result

We tested one gap length at one time. No trial observed recovery beyond 50 seconds. A follow-up should measure later quiet rates with a separate clock. Keep the original 60-second event deadline fixed.
