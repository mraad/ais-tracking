# How long does quiet recovery take?

**Milestone 12 · Exploratory vessel simulation**

[Results](persistence.csv) · [Simulation](../persistence.py) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. The same wait did not work for every detector

At noise correlation 0.8, resetting the target check G after a peer outage reduced its first-minute quiet rate from 35.17 to 24.39 times budget. After a target outage the same reset increased the rate from 15.83 to 20.86 times budget. Neither result supports an immediate return to peer decisions.

![Mean quiet rates at correlation 0.8 on a logarithmic scale. The green band shows the allowed range. Each point averages six fits.](persistence.png)

We required all six fits to stay within 0.09 to 0.11 new alerts per vessel-hour for at least two consecutive minutes through the end of follow-up. The table gives the start of the first qualifying minute in seconds after reports resumed. A dash means that no interval qualified. Each pair gives **retained history / reset**.

| Correlation | Peer gap F | Peer gap G | Target gap F | Target gap G |
|---:|---:|---:|---:|---:|
| 0.0 | 180 / 180 | — / 180 | — / 180 | — / 180 |
| 0.2 | 180 / 180 | 120 / 180 | 180 / 180 | 180 / 120 |
| 0.5 | 120 / 180 | 120 / 180 | 120 / 180 | 120 / 120 |
| 0.8 | — / 180 | — / 180 | — / 180 | 120 / 180 |

At correlation 0.8, retained G passed minutes three and five after a peer gap. In minute four, two fits gave 3,584 and 3,552 onsets. Both fell below the lower limit of 3,600. The mean rate alone would have hidden this failure.

These times describe completed windows. A result of 180 seconds means minutes four and five passed. We could verify that result only after 300 seconds. It does not authorize a switch at 180 seconds.

## 2. Two clocks for two questions

The [short recovery trial](recovery.md) counted decisions in the first minute after a scheduled change. Three missing reports left only three complete updates in that minute. The new trial asks how the quiet alert rate evolves when all streams report again.

| Time from first missing report | Observation |
|---|---|
| −300 through −10 s | Five vessels supply 30 complete reports each. |
| 0, 10 and 20 s | Either the target or all four peers miss three fixes. The uninterrupted control supplies every fix. |
| 30 s | All vessels report. The recovery clock starts. |
| 60 s | The original event deadline expires. |
| 90 s | The second minute of quiet follow-up starts. |
| 330 s | The five-minute follow-up ends. |

Each minute contains six decisions. Minute one includes the reports at 30 through 80 seconds. Only the first three of those reports fall inside the original response window. The trial contains no turns or measurement faults. No later alert can receive credit for detection.

### Compare three decisions

**Continue individual detection.** C uses the target error sequence. It keeps the history of observed target fixes. Missing peer reports cannot affect C.

**Resume with history.** F uses the larger of the individual and relative scores. G uses this maximum when the target has stronger evidence over the last three paired fixes. Otherwise G uses the individual score. The relative path skips missing pairs. The target path continues on every target report. During a peer outage the system uses C and its threshold.

**Reset the change detector.** Clear the individual and relative score histories immediately before the first complete return. Start both histories with that report. The first score is zero. Until three new pairs are available, G uses the individual score with the G threshold. The reset retains each motion filter. The first returning error still reflects the elapsed time since the last measurement.

All methods preserve the preceding alarm state when counting new alerts. A transition from inactive to active counts once. Neither a minute boundary nor an uninterrupted high score creates a new onset.

The uninterrupted control uses the same noise at the same scheduled times. It provides a check on the frozen thresholds as histories grow longer.

## 3. Check the baseline before selecting a recovery rule

The budget is 0.10 new alerts per vessel-hour. Each minute uses 2,400,000 episodes, equivalent to 40,000 vessel-hours. The permitted range is 3,600 to 4,400 onsets per fit.

Even without a gap, the individual detector C exceeded the upper limit late in follow-up. Each cell below gives a mean rate divided by the budget. The columns refer to minutes after the scheduled return.

| Uninterrupted C | Minute 1 | Minute 5 |
|---:|---:|---:|
| 0.0 | 1.026 | 1.206 |
| 0.2 | 1.025 | 1.223 |
| 0.5 | 1.015 | 1.227 |
| 0.8 | 1.014 | 1.208 |

Continued C failed the sustained check for both outage types at every correlation. The peer outage gave exactly the same C counts as uninterrupted reporting. Reset C qualified after 120 seconds for every peer outage. After a target outage it qualified after 120 seconds at correlations 0 and 0.2 and after 180 seconds at 0.5 and 0.8.

Uninterrupted F passed every minute. Uninterrupted G passed every minute except the last at correlation 0.8. Two fits gave 4,404 and 4,401 onsets. These small departures illustrate the sensitivity of the all-fit rule to sampling variation.

The original thresholds came from short histories. Their performance can change as histories grow. The study cannot attribute every late failure to the outage. Before comparing turn sensitivity, verify thresholds on independent uninterrupted histories of different lengths. Keep the 60-second event deadline fixed.

### Reproduce the experiment

1. Install the locked environment with `uv sync --locked`.
2. Run `uv run python -m unittest test_persistence test_recovery test_delivery`.
3. Run `uv run persistence.py`.
4. Run `uv run persistence_figure.py`.

The simulation uses seed 12000 with four independent random streams. Each stream supplies 600,000 episodes in batches of 500. The same draws support each schedule and correlation. The six threshold fits use the same episodes. Do not add the exposures across fits.

The [CSV](persistence.csv) gives one row per correlation, schedule, mode, method, minute and fit. Divide onsets by 40,000 vessel-hours to obtain the hourly rate. The fields lo and hi give pointwise normal 95% intervals from the sample variance of episode counts. They condition on the thresholds. The field passed applies to all six fits in the minute. A blank recovery_s means the trial did not establish sustained recovery.
