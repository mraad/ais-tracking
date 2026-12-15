# Can previous errors identify difficult places to track vessels?

[Study code](../spatial.py) · [Tests](../test_spatial.py) · [Detailed scores](spatial.txt) · [Tracking engine](engine.md)

**Yes. The map identified places where the tracker missed more often on later dates.** The study scored 35,972 moving reports across three ports on February 14–16, 2023. A simple local average improved the forecast circles in New York and Houston. The evidence in Los Angeles was inconclusive.

<img src="spatial.png" width="640" alt="Squares with high predicted uncertainty often overlap red areas with frequent later misses. Eight recurrent squares are marked in New York and Houston.">

Each square spans 2 km. Darker red means the baseline missed more often during the test. A dot marks high predicted uncertainty. An X marks a recurrent cluster. All eight recurrent squares also qualified for a dot. Gray indicates fewer than 20 test reports. Each port has its own local origin and map extent.

## Where did the tracker miss?

Each port uses the 75th percentile of its kriging multipliers on February 11–13 as the high threshold. A forecast at or above that value enters the high group. Ties and traffic changes affect group size. The table counts misses from the original baseline circles. The map flags were fixed before scoring the next three days.

| Port | High predicted uncertainty | Other forecasts | Miss rate ratio |
|---|---:|---:|---:|
| New York | 235 / 2,746 (8.56%) | 159 / 5,873 (2.71%) | 3.16 |
| Los Angeles | 75 / 940 (7.98%) | 104 / 3,392 (3.07%) | 2.60 |
| Houston | 549 / 5,834 (9.41%) | 612 / 17,187 (3.56%) | 2.64 |

A high flag measures forecast difficulty. Even in Houston, more than 90% of high-group reports stayed inside the original circle. The flag alone gives little evidence that an individual vessel behaved unusually.

## Did spatial adjustment improve the circles?

| Port | Reports | Baseline loss | Cell loss | Kriging loss | Cell coverage | Kriging coverage |
|---|---:|---:|---:|---:|---:|---:|
| New York | 8,619 | 7.758 m | **7.548 m** | 7.579 m | 95.92% | 95.66% |
| Los Angeles | 4,332 | 4.483 m | 4.477 m | **4.440 m** | 95.80% | 95.78% |
| Houston | 23,021 | 2.493 m | **2.356 m** | 2.389 m | 95.10% | 95.18% |

The simple cell method reduced mean loss by 2.7% in New York and 5.5% in Houston. Both methods beat the baseline on every test day in these two ports. In Los Angeles both methods increased loss on February 14. All Los Angeles comparison intervals included zero.

Kriging produced the smallest mean radius in New York at 65.09 m. The cell method averaged 66.39 m and the baseline averaged 68.46 m. The smaller kriging circles had slightly higher loss than the cell circles. The 95% interval for kriging minus cell loss was +0.001 to +0.065 m in New York and +0.013 to +0.055 m in Houston. These narrow differences need replication.

## Did clusters persist or grow?

| Port | Squares tested | Recurrent squares | Later miss rate in recurrent squares | Later miss rate in other tested squares |
|---|---:|---:|---:|---:|
| New York | 24 | 3 | 83 / 1,000 (8.30%) | 212 / 6,202 (3.42%) |
| Los Angeles | 14 | 0 | No qualifying squares | 120 / 2,971 (4.04%) |
| Houston | 59 | 5 | 258 / 1,766 (14.61%) | 821 / 20,239 (4.06%) |

No trend passed the multiple-testing screen in any region. The ten-day history supports a recurrence check. It provides limited power to detect changes over time. The table excludes squares without sufficient history. Those squares accounted for 99 misses in New York, 59 in Los Angeles and 82 in Houston.

## Decision

Keep the existing tracker unchanged. Use the simple cell method as the next candidate for New York and Houston. Keep the baseline in Los Angeles. Report local error rates beside alerts for review. Validate the selected rules on another period before changing the default. Independent maneuver labels are necessary to measure whether a local adjustment suppresses false alerts or hides genuine changes.

## What the experiment measures

Each report has one predicted center. Three methods estimate the radius of a circle around that center. A miss occurs when the next reported position falls outside the circle. A large error can reflect motion, measurement error, timing or a poor model. The archive has no independent labels for these causes.

The test uses cargo and tanker type codes 70–89. It includes a report if the previous two fixes imply a speed of at least 1 m/s. Each region uses its own history. The [tracker guide](engine.md) defines segment selection, the Kalman model and the signed historical correction. The test uses the actual report time. It withholds the current position from the forecast.

## Data split

| Dates | Purpose |
|---|---|
| January 1–2, 2020 | Estimate the route correction for each region. |
| February 1–3, 2023 | Supply the first three days of error history. |
| February 4–10 | Fit spatial error scales. |
| February 4–13 | Measure daily clusters and trends. |
| February 11–13 | Calibrate the three radius methods. Set the high-scale threshold. |
| February 14–16 | Score the frozen forecasts. |

For each historical day from February 4 through 13, the tracker uses only the previous three complete days to set its baseline radius. Each spatial observation is the corrected error distance divided by this radius. The experiment assigns it to the 2 km square containing the raw Kalman prediction. This location is available before the new fix arrives.

## Three radius methods

- **Baseline.** Use the tracker’s existing motion class and previous-error group. A previous standardized error length of at least two selects the large-error group.
- **Cell.** Use the geometric mean of historical error ratios for each square with at least 20 moving reports. Use the overall geometric mean in sparse or unseen squares.
- **Kriging.** Use neighboring squares to estimate the local log error ratio. Combine nine covariance models to account for uncertainty about spatial correlation.

The two spatial methods share one grouping of historical reports into cells, one 20-report threshold and one set of log ratios. The calculation clips ratios below 0.01 before taking logarithms. The [kriging routine](../adaptive.py) uses three ranges of 1, 3 and 8 km and three sill values of 0.04, 0.16 and 0.64. It simulates 200 fields from the best fit with seed 17. Each model weight depends on its refit count and observed likelihood. This is a simplified empirical Bayes approach. [ArcGIS empirical Bayesian kriging](https://pro.arcgis.com/en/pro-app/3.3/help/analysis/geostatistical-analyst/what-is-empirical-bayesian-kriging-.htm) uses a different local modeling procedure.

During calibration each method divides the corrected distance by the Kalman standard deviation and its local multiplier. The baseline multiplier is one. The tracker estimates a 95th percentile for each motion and previous-error group. A group with fewer than 100 forecasts falls back to the motion class and then to all reports. At prediction time the radius equals the fitted percentile times the standard deviation times the multiplier.

### How to read the scores

A radius that covers more reports can also waste space. The quantile loss charges 0.05 per meter of excess radius and 0.95 per meter beyond the circle. Lower mean loss is better. The [score file](spatial.txt) gives coverage, mean radius and mean loss for each date.

The paired bootstrap draws complete segments with replacement within each test day. All three methods use the same draws. The study reports the middle 95% of 2,000 mean loss differences with seed 42. Each forecast has equal weight. The intervals omit variation from refitting, new dates and vessels that appear in more than one segment.

## Hotspot and trend screen

The [cluster calculation](../trends.py) measures the daily fraction of baseline misses in each predicted square. A square needs 20 moving forecasts that day. Each region needs at least ten qualifying squares with variation in miss rates. The Getis–Ord Gi* calculation includes the square and eligible neighbors sharing an edge or corner. It requires at least one neighbor.

A square needs scores on eight of ten days. A **recurrent** square reaches a Gi* score of at least 1.96 on three or more days. This is an exploratory screen. A separate two-sided Mann–Kendall test looks for a consistent change in the scores. The study applies a 5% Benjamini–Hochberg correction to trend tests within each region. A consistently high value can have no trend.

This screen uses separate daily spatial neighborhoods. It omits missing days. [Emerging Hot Spot Analysis](https://pro.arcgis.com/en/pro-app/3.5/tool-reference/space-time-pattern-mining/learnmoreemerging.htm) also uses space-time neighborhoods and classifies the history of significant bins. The study does not assign those categories.

## Reproduce the comparison

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Open the project folder.
2. Install the environment with `uv sync --locked`.
3. Prepare the January history with `uv run --locked python study_data.py csv "$AIS_CSV"`.
4. Download the [NOAA daily archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_[01-16].zip' -o 'output/AIS_2023_02_#1.zip'`.
5. Prepare the daily tables with `for d in {1..16}; do uv run --locked python study_data.py february "$d" || break; done`.
6. Run the tests with `uv run --locked python -m unittest -q`.
7. Calculate the results with `uv run --locked python spatial.py`.
8. Draw the maps with `uv run --locked python spatial_figure.py`.

The January preparation needs DuckDB and seven daily CSV files. The study uses the first two tables. Keep source data in the ignored output folder or on the source volume. The file `output/spatial.npz` stores one table per region. Its six columns contain the two cell indices, report count, baseline miss count, high-scale flag and recurrent flag.
