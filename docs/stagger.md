# When does the order of change matter?

**Milestone 9 | Partial participation and staggered changes | Synthetic development study**

## 1. When the target joins the group

At simultaneous noise correlation 0.8, the target check G issued **fewer alerts when the target turned with all four peers** than when the target stayed on course and the same four peers turned. Rates were 5.15% and 12.50%. Moving all four peer turns 20 seconds later changed those rates to 55.17% and 11.82%.

The [previous experiment](target-trial.md) compared a target-only change with a peers-only change. Both the target and the peers differed between those cases. Here we keep peer movement and noise identical in each pair. Only the target intervention changes. We ask whether adding the target change makes a new alert more likely.

![Target separation by number of participating peers and timing of peer changes.](stagger.png)

**Separation** is the alert percentage with a target change minus the alert percentage without it. The same peers change in both histories. Negative separation means the detector flags unchanged targets more often. Rates cover the six updates starting at the actual or scheduled target onset.

Left panels show G for peers that change at the target time. Right panels compare the individual detector C, maximum F and target check G. Early and late mean two updates before and after target onset. Wave in and wave out move two peers per update before and after onset, respectively.

G exceeded F on separation in 142 of 144 conditions. G exceeded C in 52. These counts summarize a chosen grid of dependent conditions. They are not probabilities of success in service. A rule can improve on F and still have negative separation.

## 2. Separate participation from timing

### How many peers changed?

The table gives G at correlation 0.8. Each participating peer changes at target onset. The control keeps the target unchanged. The last column is in percentage points. Brackets indicate pointwise 95% intervals.

| Domain | Changed peers | Target changed | Control | Separation |
|---|---:|---:|---:|---:|
| Vessel | 1 of 4 | 39.09% | 0.71% | 38.38 [37.61, 39.14] |
| Vessel | 2 of 4 | 14.04% | 3.69% | 10.36 [9.75, 10.97] |
| Vessel | 3 of 4 | 5.94% | 9.24% | −3.30 [−3.88, −2.72] |
| Vessel | 4 of 4 | 5.15% | 12.50% | −7.35 [−7.97, −6.74] |
| County | 1 of 6 | 81.07% | 7.34% | 73.73 [72.99, 74.46] |
| County | 3 of 6 | 53.73% | 17.75% | 35.97 [35.00, 36.95] |
| County | 6 of 6 | 34.81% | 27.82% | 6.98 [5.94, 7.98] |

For an equal synchronous change of size $d$ and affected peer fraction $p$, the target-minus-peer input shifts by $(1-p)d$ in the changed history and by $-pd$ in its control. Above half participation the control has the larger absolute contrast. This orders the contrast amplitudes. It cannot predict the exact crossover of the sequential rule. C remains active in G, and the two domains have different signal paths and budgets.

### When did all peers change?

The table gives G at correlation 0.8. Pre is the percentage with a new alert in the three updates before target onset. It is identical for both members of each pair. Delay includes misses at the full window length.

| Domain | Peer schedule | Pre | Target changed | Control | Separation | Delay |
|---|---|---:|---:|---:|---:|---:|
| Vessel | Early | 8.99% | 43.92% | 12.52% | 31.40 | 42.80 s |
| Vessel | Wave in | 5.33% | 17.12% | 10.24% | 6.88 | 53.39 s |
| Vessel | Same | 0.04% | 5.15% | 12.50% | −7.35 | 57.75 s |
| Vessel | Wave out | 0.04% | 28.27% | 9.79% | 18.48 | 45.83 s |
| Vessel | Late | 0.04% | 55.17% | 11.82% | 43.35 | 32.90 s |
| County | Early | 24.62% | 50.84% | 6.47% | 44.37 | 3.85 mo |
| County | Wave in | 18.05% | 46.89% | 6.87% | 40.01 | 4.01 mo |
| County | Same | 3.12% | 34.81% | 27.82% | 6.98 | 4.45 mo |
| County | Wave out | 3.12% | 75.48% | 23.58% | 51.89 | 2.11 mo |
| County | Late | 3.12% | 84.49% | 28.78% | 55.71 | 1.65 mo |

The low post-onset county control rate with early changes needs context. Nearly a quarter of those episodes already produced an alert before target onset. A continuing alarm does not count as a new detection. The pre and post percentages can overlap.

## 3. Reproduce the study

Run each command from the repository root. The trial reads the [matched thresholds](matched-trial.csv) and [target-check thresholds](target-trial.csv). It needs no external observations.

```sh
uv run --locked python stagger.py
uv run --locked python stagger_figure.py
uv run --locked python -m unittest -q
```

### Generate matched histories

1. Use development split 9101 with seed component 41027.
2. Generate 16,000 independent episode IDs per domain.
3. Set simultaneous noise correlation to 0, 0.2, 0.5 or 0.8.
4. Select zero through four vessel peers or zero through six county peers.
5. Apply the selected peer schedule to both members of each pair.
6. Apply the target change at update zero in the positive member only.
7. Score C, F and G using all six previously fitted threshold sets for that domain and correlation.

Each vessel starts eastbound at 4 m/s. A turn changes course by 12° toward north. The first affected observation includes one interval of displacement. The vessel filter receives the changed north positions before scoring. County errors increase by 1.5 standard deviations from the first affected release onward. The schedule changes event times. Report delivery stays synchronous and complete.

For every nonempty subset size, change the participating peers together at update −2, 0 or +2. The equally weighted peers are exchangeable in this model. Use the first k peers for a subset of size k. Also test all peers in pairs. The vessel arrival offsets are −2, −2, −1, −1. County arrival offsets are −3, −3, −2, −2, −1, −1. Reverse the order and sign for outgoing waves. When no peers change, use a quiet control.

### Read the results

The [432 rows](stagger.csv) cover 60 vessel and 84 county conditions, each with three methods. The [trial](../stagger.py) records crossings at updates −3 through −1 separately. Count a hit at updates 0 through 5 only if the score moves from at or below threshold to above it. Delay starts at zero. Assign misses 60 seconds or six months. Calculate differences before rounding.

The fields `lo` and `hi` bound separation. The fields `vs_C` and `vs_F` give paired differences from each reference. The corresponding limits use suffixes C and F. Resample 16,000 episode IDs with replacement 10,000 times per interval. Keep the two histories, compared methods and six fits together for each ID. Bootstrap streams use the split, domain and correlation indices. Intervals condition on the fitted thresholds. They have no adjustment across the grid.

### Decision

Keep G exploratory. Require separate results for coordinated, partial and staggered events. Count alerts before the target changes. Distinguish changes in event time from delays in receiving reports. These trials do not establish performance under missing reports, unequal peer weights, opposing turns or field conditions.
