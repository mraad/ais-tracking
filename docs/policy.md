# When should the forecast adapt?

**Check how well a route has worked locally before running MPPI.** Straight motion did better on weak matches in Los Angeles and Miami. Updating uncertainty each day also helped in some regions. Changing the detector clock gave mixed results.

<img src="policy.png" width="640" alt="Updating the radius brought all four areas closer to 95 percent coverage. Selecting MPPI by prior performance improved the path score in Los Angeles and Miami.">

## January data sources

The [history loader](../policy.py) uses January 2020 for New York, Houston and Los Angeles. The comparison uses January 2023 for the later days in those regions. Miami uses January 2009 for both periods. The study separates Miami dates by day of the month. The [February study](february.md) has a separate February 2023 evaluation set.

Use `load_history(name, day)` for the route library. Use `load_miami_2009(day)` for a specific January 2009 Miami day. For compatibility, `load("Miami", year, day)` still ignores the year argument.

## When to use the route model

This comparison covers all 60,025 eligible windows. Both policies use straight motion when there is no route match. The selected policy can also reject a match. Lower five-minute energy scores are better.

| Region | Windows | MPPI on all matches | Selected policy | Matched windows switched to straight |
|---|---:|---:|---:|---:|
| New York | 10,333 | 102.53 m | 102.53 m | 0 |
| Los Angeles | 3,034 | 129.66 m | 125.09 m | 309 |
| Houston | 31,791 | 74.01 m | 74.01 m | 0 |
| Miami | 14,867 | 244.22 m | 234.77 m | 2,654 |

Only one-segment matches failed the reliability check in Los Angeles and Miami. Among those Miami matches, straight motion scored 171.65 m and MPPI scored 224.57 m. All three groups passed in New York and Houston. A universal rule to reject one-segment matches would make different decisions.

For a live decision, fit `policy.reliable` on the last three completed validation days. Pass the resulting flags to `policy.predict` with the route library, current position, velocity and sampled controls. The study freezes the flags for three test days.

## How much did the circles grow?

Across 102,872 next-report forecasts, daily calibration moved coverage closer to 95% in each region. The table lists fixed and updated results in that order.

| Region | Coverage | Mean radius | Quantile loss |
|---|---:|---:|---:|
| New York | 86.87% → 93.82% | 46.47 → 64.69 m | 4.404 → 4.367 m |
| Los Angeles | 93.37% → 94.24% | 55.80 → 63.14 m | 7.197 → 7.247 m |
| Houston | 94.47% → 95.03% | 44.72 → 46.16 m | 2.756 → 2.740 m |
| Miami | 85.79% → 95.05% | 80.79 → 241.18 m | 29.050 → 19.319 m |

In New York, coverage for slow reports rose from 79.24% to 94.59%. Moving coverage fell from 94.09% to 93.10%. Los Angeles lost a small amount on quantile loss. The biggest tradeoff occurred in Miami. Moving vessels needed a mean radius of 394.08 m for 94.40% coverage. The wider circles do not improve the center forecast. Check the large Miami residuals before using these ranges for decisions.

## Study design

The [regional validation](regions.md) identified two problems. The old New York circles missed many slow reports. The Miami route model performed worse than straight motion. This study tests both decisions and compares two ways to measure the time since a change.

| Use | Commercial vessels in three regions | Miami, all vessel types |
|---|---|---|
| Fit the route library | January 1–5, 2020 | January 1–5, 2009 |
| Estimate route reliability | January 9–11, 2023 | January 9–11, 2009 |
| Test forecasts | January 12–14, 2023 | January 12–14, 2009 |
| Test change alerts | January 12–14, 2023 | January 15–31, 2009 |

The three commercial test dates are new. Miami uses later observations from a month already examined in the earlier alert study. The route library is local to each region. Overlapping windows and repeat vessels limit independence. The [screening rules](regions.md#study-design) use complete tracks.

## Which clock should the detector use?

The original detector assigns a change probability of 1/36 per observation. It reports the probability that a new error segment started in the last three updates. The alternative assigns probability `1 − (35/36)^(d/60)` to an interval of d seconds. It sums posterior mass for observed segment starts in the last 180 seconds, excluding the left boundary. It keeps the original variance-preserving correlation model per update. At a regular 60-second cadence both methods agree. The detector can only signal a change when a report arrives.

Pass aligned timestamp seconds to `tracking.breaks(z, times=t)` to use the new clock. Omit the argument to use the original detector. Each axis receives signed standardized Kalman errors. An alert starts when either axis reaches 50% from below. Continued alerts are excluded from the onset and below-threshold groups.

### Did heading change by at least 5° in the next minute?

The Miami results below use reported heading in column 10. The [preparation procedure](data.md#prepare-miami-heading-tables) explains how to prevent a rate-of-turn field from entering this comparison.

| Region | Original onset | Timed onset | Below timed threshold |
|---|---:|---:|---:|
| New York | 104/248 (41.94%) | 108/260 (41.54%) | 25.66% |
| Los Angeles | 46/104 (44.23%) | 50/110 (45.45%) | 29.03% |
| Houston | 306/838 (36.52%) | 318/885 (35.93%) | 22.35% |
| Miami | 784/4,808 (16.31%) | 835/5,229 (15.97%) | 12.12% |

The timed detector produced more onsets in all four regions. Only Los Angeles had a higher proportion followed by a large heading change. The experiment gives no consistent reason to replace the original clock.

The Miami reversal persisted. With intervals up to 60 seconds, 17.56% of timed onsets preceded a large change, compared with 11.77% below threshold. At 61–120 seconds the rates were 11.30% and 20.06%. The commercial samples had at most 11 short-interval timed onsets per region. These counts cannot resolve that comparison.

This study measures the next minute. The previous study measured the interval ending at the alert. We require prior speed of at least 1 m/s, a preceding interval up to 120 seconds and valid headings through the 60-second target. Interpolate along the shorter arc between headings. Reject gaps above 120 seconds. Future heading is used only for evaluation. These figures measure association with a subsequent AIS heading change. They do not establish maneuver detection accuracy.

## How the forecast rules work

### Update the radius each day

The next-position correction uses the first two library days. For each completed report, divide the corrected distance error by the Kalman forecast standard deviation. Separate slow and moving reports at 1 m/s. Calculate the 95th percentile for each class using the previous three complete days. Multiply today's forecast standard deviation by the corresponding factor. Update only after each day ends. The fixed comparison uses days 3–5 of the original library period. Both forecasts use the same center.

The 95% quantile loss charges 0.95 per meter beyond the radius and 0.05 per unused meter inside it. Lower loss is better. Check this measure alongside coverage because larger circles can cover more positions.

### Decide whether to run MPPI

Use the [five-minute model](paths.md#experiment-design) with seed 42. Count distinct matching segments before grouping them into branches. Split matches into one, two to four, and five or more supporting segments. For each region and group, enable MPPI only if all three checks pass.

- At least 50 matching windows occurred during the three reliability days.
- MPPI beat straight motion on at least two days.
- MPPI had a lower mean energy score across the three days combined.

Freeze these decisions before the test. Use straight motion when no segment matches or the group fails a check. The `policy.predict` function makes the decision before generating rollouts. The benchmark also computes the unused alternative to measure the difference. Both policies use straight motion for unmatched windows. The channel penalty is disabled.

## Reproduce

Use the [regional setup](regions.md#reproduce-locally) for DuckDB, GDAL and local source paths. Run the commands from the project directory with the locked environment. The preparation scripts write numeric positions, velocities, errors and headings into the ignored output directory. These files contain no vessel identifiers. Keep them local because trajectories may identify a vessel.

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Install the Python dependencies with `uv sync --locked`.
2. Prepare the commercial library with `uv run --locked python study_data.py csv "$AIS_CSV"`.
3. Prepare the [Miami heading tables](data.md#prepare-miami-heading-tables).
4. Download any missing [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) for January 9–14, 2023 into `output/` using the original names.
5. Prepare the daily files with `for d in 9 10 11 12 13 14; do uv run --locked python study_data.py archive "$d" || break; done`.
6. Run `uv run --locked python policy.py`.
7. Run `uv run --locked python timed.py`.
8. Run `uv run --locked python policy_figure.py`.
9. Run `uv run --locked python -m unittest -q`.

[Forecast log](policy.txt) · [Detector log](timed.txt) · [Selection code](../policy.py) · [Detector comparison](../timed.py) · [Tests](../test_policy.py)
