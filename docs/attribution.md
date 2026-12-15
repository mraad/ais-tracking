# Can a change alert distinguish a turn from a receiver change?

**The direction of the error helps with review. It cannot establish the cause.** In Miami, the current error direction separated two reporting patterns better than the larger Bayesian probability. The detector still selected the alerts in both comparisons.

<img src="attribution.png" width="640" alt="Most along-course alerts have neither marker or incomplete data. A heading change alone accompanies 43 percent of cross-course alerts.">

[January counts](attribution.txt) · [Attribution code](../attribution.py) · [February validation](holdout.txt) · [Validation code](../holdout.py)

## What did each alert coincide with?

The January 2009 Miami analysis found 5,993 alert onsets. A receiver marker means the reported receiver type changed between b and r. A heading marker means the absolute wrapped heading difference reached 5° in that same minute. Unknown means at least one required field was missing or invalid.

| Marker | Along course | Across course |
|---|---:|---:|
| Receiver only | 847 | 25 |
| Heading only | 441 | 564 |
| Both | 108 | 78 |
| Neither | 2,369 | 289 |
| Unknown | 913 | 359 |
| Total | 4,678 | 1,315 |

Two questions give different answers.

- Among 872 receiver-only alerts, 847 (97.1%) had the larger break probability along the prior course.
- Among 3,765 along-course alerts with complete fields, only 847 (22.5%) had a receiver change alone. A speed change can also create an along-course error.

Among 956 cross-course alerts with complete fields, 564 (59.0%) had a heading change alone. A heading change can also occur without a course change. The receiver code identifies a type. A code change does not prove a timing fault.

### Did Bayesian probabilities add information about the cause?

For this comparison only, retain the 1,877 alerts with exactly one marker. Associate along-course errors with receiver changes and cross-course errors with heading changes. Calculate the fraction that agrees within each marker group. Average those two fractions with equal weight.

| Direction rule at the same alert onsets | January 1–14 | January 15–31 | Full month |
|---|---:|---:|---:|
| Larger Bayesian break probability | 77.38% | 76.02% | 76.63% |
| Larger absolute current error | 82.54% | 78.92% | 80.61% |

The current error identified 644 of 1,005 heading-only cases. The probability rule identified 564. Both identified 847 receiver-only cases. These figures describe agreement on a selected subset. They are not accuracy estimates for all vessel maneuvers. Both parts of January were examined in the [earlier investigation](february.md). The split checks consistency within the archive.

### Did a nearby vessel show the same problem?

Only 790 of 5,993 onsets had an eligible peer. Of those, 25 peers had a position error of at least ten forecast standard deviations. In the receiver-only group the count was 2 of 74. This sample provides little basis for identifying a shared disturbance. The nearest vessel may use a different receiver. Keep the original signal available.

## How the comparison works

1. Screen tracks using the [Miami study rules](regions.md#study-design).
2. Select moving reports with two consecutive 60-second intervals.
3. Rotate each standardized Kalman error into components parallel and perpendicular to the velocity estimated from the two previous positions.
4. Run the original [path detector](../model.py) on each component.
5. Restart both detectors after an ineligible report.
6. Exclude the first three updates of each run from scoring.
7. Count the first update at or above 50% on either axis after both were below 50%.
8. Compare each onset with changes in the recorded heading and receiver type.

The Kalman filter continues through the original segment. The heading and receiver fields do not influence the filter, the rotation or the detector. The peer test uses the nearest other eligible vessel at the same timestamp within 3 km, measured between predicted positions. Continued alerts may serve as peers. They do not count as new onsets. Ties between axes go to the along-course component.

## Did the previous-error rule work on new dates?

**Yes. Quantile loss decreased on all 12 region-day comparisons.** The independent date check covers 135,926 next-report forecasts on February 7–9, 2023. The original [February study](february.md) used February 4–6 to compare candidate rules. We kept its historical route libraries, speed threshold, previous-error threshold of two forecast standard deviations, 100-report minimum and three-day rolling calibration. Each day uses only completed earlier days to estimate scales. The forecast center stays fixed. The holdout builds only the motion and previous-error groups from the ten forecast columns. It needs no heading, vessel type or interval metadata.

| Region | Reports | Coverage, motion → previous error | Mean radius (m) | Quantile loss (m) |
|---|---:|---:|---:|---:|
| New York | 19,708 | 95.69% → 95.31% | 61.88 → 60.47 | 6.020 → 5.494 |
| Los Angeles | 10,636 | 95.11% → 94.96% | 61.41 → 62.32 | 5.615 → 4.606 |
| Houston | 37,029 | 95.56% → 95.34% | 48.33 → 47.15 | 2.759 → 2.646 |
| Miami | 68,553 | 94.06% → 94.46% | 154.06 → 127.98 | 11.437 → 9.558 |

The score penalizes a missed report more heavily than an oversized circle. Los Angeles used slightly larger circles and still reduced the score. Miami reduced the mean radius by 26.08 m while gaining 0.40 percentage points of coverage. Coverage remained below the nominal 95% target there. Reports share vessels and days. This is a test on later dates, with no claim of independent voyages.

**Recommendation.** Prefer the previous-error rule for subsequent uncertainty experiments. Keep the motion-only comparison for monitoring. Use direction to prioritize alert review. Keep both paths available when a receiver or heading change is plausible. Independent receiver timestamps and maneuver labels are still needed to verify causes.

## Reproduce

Start with the [February preparation steps](february.md#reproduce) for the local histories and February 4–6 arrays. Use the existing locked uv environment.

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Run `uv run --locked python attribution.py "$MIAMI_GDB"`.
2. Run `uv run --locked python attribution_figure.py`.
3. Download the three [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_0[7-9].zip' -o 'output/AIS_2023_02_0#1.zip'`.
4. Prepare the daily files with `for d in 7 8 9; do uv run --locked python study_data.py february "$d" || break; done`.
5. Run `uv run --locked python holdout.py`.
6. Run `uv run --locked python -m unittest -q`.

The Miami comparison processes vessel keys in memory. Only aggregate counts appear in the report. Keep all local position caches private.
