# Which stream changed?

**Milestone 7 | Common-level and residual charts | Synthetic development study**

## 1. Detecting a difference and identifying the target

The combined detector F often issued an alert when only the peers changed. At noise correlation 0.8, F flagged 67.11% of isolated vessel turns and 66.12% of episodes in which only the other vessels turned. For counties the corresponding rates were 91.04% and 88.83%. High sensitivity to a target change gives little assurance about which stream changed in this setting.

![Target alert rates for four methods when the target changes alone, all streams change, a shared fault occurs or only peers change.](chart-trial.png)

Each point averages six threshold fits on the same 16,000 episodes per domain and condition. The vertical axis shows the percentage with a new target alert within six updates. A higher rate helps in the first two columns. A lower rate helps in the last two. Lines connect the tested correlations.

### Target alerts at correlation 0.8

| Domain and rule | Target alone | All change | Fault | Peers alone |
|---|---:|---:|---:|---:|
| Vessel C, individual | 10.13% | 10.13% | 22.92% | 0.16% |
| Vessel E, relative | 69.12% | 0.15% | 0.15% | 68.78% |
| Vessel F, maximum | 67.11% | 4.43% | 12.38% | 66.12% |
| Vessel, two charts | 55.44% | 4.68% | 31.62% | 55.59% |
| County C | 43.72% | 43.72% | 14.96% | 6.04% |
| County E | 92.79% | 6.14% | 6.14% | 92.57% |
| County F | 91.04% | 34.19% | 12.15% | 88.83% |
| County, two charts | 99.57% | 56.22% | 17.15% | 99.73% |

## 2. Compare the rules at a common quiet budget

The two-chart comparator uses the grand mean of all streams and the target error minus that mean. Divide each component by its own quiet training standard deviation. Apply two-sided Shewhart limits to the standardized values. A crossing of the combined maximum flags the target. A common alarm therefore flags every target in the group. This attribution choice makes the peers-only control essential.

The comparator adapts the common-level and residual approach in the [literature review](literature-review.md). It has no temporal smoothing after the forecast errors enter the charts. C, E and F use sequential path probabilities. Differences between the comparator and F reflect both the input and temporal processing. This experiment cannot separate those two effects.

All 48 chart thresholds produced 4,000 quiet calibration onsets each. On independent quiet data, verified rates ranged from 97.7% to 103.6% of budget for vessels and 95.4% to 102.7% for counties. All passed the 10% tolerance. The [existing comparison](matched-trial.md) supplies C, E and F at the same budgets.

At correlation 0.5 the two charts detected 75.77% of coordinated county shifts. F detected 33.90%. The charts also flagged 89.14% of unchanged targets when peers shifted. F flagged 53.96%. Matching quiet rates does not control alerts during a real change elsewhere.

### Why the relative score cannot locate the change

Write the signed difference as target minus peer mean. Let the change in standardized errors follow a path $d$. A target-only shift adds $d$ to the difference. An equal shift in every peer with the target unchanged adds $-d$. Under symmetric noise, a detector invariant to sign reversal has the same distribution of scores in these two cases. This applies to E in the synchronized simulation. It does not require the paired noisy histories to give identical decisions.

F has a second input, C, so this symmetry does not force its two rates to agree. Their observed proximity at high correlation is evidence about the tested rule. It is not a general impossibility result for using peers.

### Why coordinated detections disappeared

For every episode that C detected and F missed, replay two settings independently. First, keep the maximum and restore the lower C threshold. Second, monitor C alone at the higher F threshold. Count a recovery if any new onset occurs in the same six-update window. Its time may differ from the original alert.

| Recovery on coordinated episodes | Vessel | County |
|---|---:|---:|
| Lower threshold alone works, separating C alone fails | 22,624 | 36,217 |
| Separating C alone works, lower threshold alone fails | 18 | 335 |
| Either change works | 0 | 0 |
| Both changes required | 6 | 104 |
| Total C hits lost by F | 22,648 | 36,656 |

Only lowering the threshold worked in 99.89% of vessel losses and 98.80% of county losses. When C crosses the higher threshold and F misses, the peer score must have exceeded that threshold on the preceding update. The joint state was already active. The replay identifies which changes recover an episode. It does not prove a unique causal mechanism or preserve the quiet budget at the lower threshold.

## 3. Reproduce the study

Run each command from the repository root. The trial reads the [matched ledger](matched-trial.csv). It uses up to seven worker processes. The [figure script](../chart_figure.py) checks the paired count identities.

```sh
uv run --locked python chart_trial.py
uv run --locked python chart_figure.py
uv run --locked python -m unittest -q
```

### Data and calibration

1. Reuse the [matched simulation](../correlation_trial.py) with seed component 41027.
2. Set simultaneous noise correlation to 0, 0.2, 0.5 or 0.8.
3. Estimate both chart scales on 16,000 quiet windows from split 0.
4. Fit one joint chart threshold on each of splits 1 through 6.
5. Verify each fit on split 100.
6. Score the four event cases on split 101.
7. Check the original three cases against the saved C, E and F counts.

Each calibration or verification split supplies 40,000 vessel-hours or 400,002 county-months. The budget is 0.10 new alerts per vessel-hour or 0.01 per county-month. Use the final warm-up score and six scheduled updates. Count a new onset only when the previous maximum is at or below the limit and the current maximum exceeds it. Switching between channels during one continuous alarm adds no onset.

For the peers-only case, take the peer histories from the coordinated event. Replace the target with the quiet target from the same noise draw. The target forecast remains unchanged. The four peers turn 12° in the vessel case. All six neighbors shift by 1.5 standard deviations in the county case. The fault cases retain the original common position offset and single erroneous county release.

### Read the ledger

The [192 rows](chart-trial.csv) each identify a domain, correlation, fit and event class. Quiet rates repeat across four event classes. Count each fit once for verification. The columns C, E, F and chart contain episode counts. Added and removed counts compare the two charts with C and F separately.

The four recovery columns partition C hits lost by F. The field `lower_only` counts recoveries unique to restoring the C threshold. The field `separate_only` counts recoveries unique to monitoring C separately at the F threshold. The fields `either` and `neither` record the two remaining possibilities. Subtract their combined four-column total from `F_added_C` to recover F minus C in counts.

Totals in Section 2 count episode decisions across four correlations and six fits. The same histories recur across conditions. Do not treat these counts as independent observations. The [earlier bootstrap](uncertainty.md) covers the original F versus C endpoints only.

### Publication decision

Keep the primary comparison unchanged. Include peers-only episodes as a separate negative control in future confirmation. Require a target attribution rule before presenting a group alarm as a local diagnosis. A group alert can still be useful when the decision is to inspect the whole group.
