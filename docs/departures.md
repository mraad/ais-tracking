# Can a map explain a vessel change alert?

[Tracker guide](engine.md) · [Study code](../departures.py) · [Results](departures.txt) · [Tests](../test_departures.py)

**Yes, geographic context helps predict channel crossings. We cannot tell whether the crew intended a maneuver.** In New York Harbor, a crossing followed 25% of high change signals when the route forecast also indicated a crossing. The rate was 0.82% when it did not.

<img src="departures.png" width="640" alt="Among alerts with a predicted exit, 12 of 48 windows contained a crossing and 24 contained an in-channel turn. Without a predicted exit, four of 487 windows contained a crossing.">

The chart counts five-minute windows during a high change probability. A single event can produce several windows. The two bars omit windows with neither outcome. The route signal uses a 50% branch-weight threshold.

## What did the map add?

The February 11–13 test covered 7,492 windows across 98 eligible track segments. A crossing occurred in 146 windows across 36 segments. The original change signal flagged 16 of these 146 windows. The free MPPI route forecast flagged 90. It also flagged 278 windows without a crossing.

| Forecast signal | Windows flagged | Crossings | Crossing rate | In-channel turns |
|---|---:|---:|---:|---:|
| All windows | 7,492 | 146 | 1.95% | 1,218 |
| High change probability | 535 | 16 | 2.99% | 158 |
| Straight path crosses | 2,179 | 73 | 3.35% | 841 |
| Earlier segments crossed nearby | 184 | 47 | 25.54% | 70 |
| Route forecast crosses | 368 | 90 | 24.46% | 144 |
| Route forecast crosses and earlier segments crossed nearby | 74 | 31 | 41.89% | 25 |

The groups overlap. The last row identifies a smaller group with more frequent crossings. It misses 115 of the 146 crossing windows. A requirement for both a high change probability and a route crossing would miss 134 of 146. Use geographic context to prioritize review. Keep other alerts available.

Among the 48 alert windows with a predicted crossing, 24 contained an in-channel turn and only 12 contained a crossing. A route forecast can identify a location where movement changes without identifying which maneuver will occur. Only four alert windows also had both geographic signals. Two of those four crossed. That sample is too small to validate an alert classification for known departures.

## Did the result hold on later dates?

| Test windows | Alert only | Route only | Geography | Geography and alert |
|---|---:|---:|---:|---:|
| February 11 | 0.016025 | 0.014666 | 0.014369 | 0.014485 |
| February 12 | 0.018714 | 0.016485 | 0.014131 | 0.013975 |
| February 13 | 0.021955 | 0.019158 | 0.019277 | 0.019189 |
| All 7,492 | 0.019113 | 0.016958 | 0.016389 | 0.016360 |
| 1,575 non-overlapping windows | 0.021142 | 0.018817 | 0.018664 | 0.018641 |

The table gives Brier scores. Geography reduced the pooled score by 14.3% relative to the alert alone. The constant forecast scored 0.019123. The alert alone barely improved on that value. A straight path with the same map scored 0.019076. The route history supplied useful information beyond a straight projection.

The estimated 95% interval for geography minus alert was −0.004563 to −0.001115. Adding the alert to geography changed the score by −0.000029. Its interval was −0.000168 to +0.000084. The data support the geographic comparison. They do not establish an additional benefit from the binary change signal.

The non-overlap check retained 34 crossings. Among high change signals, three of eight windows with a predicted route crossing crossed. One of 110 windows without a predicted crossing crossed. These counts are small.

## What can we observe?

An AIS fix records a reported position. The archive gives no independent label for an intended departure or an unexpected maneuver. This study tests whether a forecast can distinguish a future mapped crossing from a change in course inside the channel.

A **crossing** means that at least one reference point falls outside the mapped channel within five minutes. The scorer interpolates the AIS positions at each minute. It samples the line between these points every 15 seconds. A brief boundary crossing counts. A vessel can return before the window ends.

An **in-channel turn** means that the reference path stays inside and its final minute of motion differs by at least 30° from the initial velocity. Final speed must reach 1 m/s. A normal bend can meet this definition. Neither outcome establishes intent.

## How the test works

The tracker uses route history from January 1–5, 2020. The filter settings and route selection use the [earlier study](engine.md#evaluate-february-10). February 10 supplies 3,479 mapped calibration windows with 53 crossings. February 11–13 supply the test windows. No test date updates the model.

All forecasts use the same starts. A start must lie inside the channel. It must qualify for MPPI and have enough later reports for scoring. This excludes unmatched traffic. The channel map includes 2026 revisions applied to 2023 tracks. The grid has 10 m cells.

| Signal | Information available at the start |
|---|---|
| Alert | Either directional Bayesian change probability reaches 0.5 after three warm-up updates. The signal stays active while the probability remains high. |
| Straight | The current velocity projects a crossing within five minutes. |
| Repeat | At least two distinct historical segments crossed from a start within 500 m and 1 m/s of the current position and velocity. Each historical path uses its original coordinates. |
| Route | At least half the forecast branch weight crosses the boundary. The forecast uses free MPPI paths before applying any channel penalty. |
| Geography | The joint state of Route and Repeat. |
| Combined | The joint state of Route, Repeat and Alert. |

For each state the estimated crossing probability is (crossings + 1) / (windows + 2) on February 10. An unseen state uses the corresponding pooled estimate. The constant forecast uses this pooled estimate everywhere. The Brier score is the mean squared difference between this probability and the observed binary outcome. A lower score is better.

The non-overlap check takes the first eligible window in each segment. It skips starts until the previous five minutes have elapsed. The bootstrap draws whole segments with replacement within each date. It uses 2,000 samples and seed 42. It holds the calibration day fixed. The intervals describe variation across the sampled segments. They omit uncertainty across new dates and repeated vessels.

## Reproduce the study

1. Complete the [archive preparation](engine.md#reproduce-the-archive-replay) through the source hash check.
2. Download the later [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_[11-13].zip' -o 'output/AIS_2023_02_#1.zip'`.
3. Run `uv run --locked python -m unittest -q test_departures`.
4. Run `uv run --locked python departures.py`.
5. Compare the output with the tables above.

The program reads each ZIP archive directly. It writes aggregate counts and scores to `docs/departures.txt`. It saves the chart in `docs/departures.png`. Keep the raw archives in the ignored output directory.


## What would settle the remaining question?

Obtain time-matched channel geometry and independent records of intended routes or verified maneuvers. Assign labels without viewing tracker alerts. Reserve complete vessels and dates for evaluation. Compare intended departures, unplanned maneuvers and position errors separately. The present test validates a crossing forecast only.
