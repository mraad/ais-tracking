# Forecast vessel motion in nine US ports

[Study program](../nine_ports.py) · [Tests](../test_nine_ports.py) · [Forecast scores](nine-ports.csv) · [Alert scores](nine-alerts.csv) · [Group counts](nine-groups.csv) · [Intervals](nine-intervals.csv) · [Thresholds](nine-thresholds.csv)

**Route history reduced the mean five-minute position error in eight of nine ports.** Across 23,828 windows, the mean error fell from 289.50 m for straight motion to 148.76 m for the route forecast. Seattle was the exception. The Kalman filter gave the lowest mean error there.

**Reported course over ground (COG) helped size the forecast circle.** The best pooled rule compared reported COG with the course calculated from the last two positions. At five minutes, this rule reduced mean quantile loss by 4.6% relative to one radius per port. Coverage was 95.06%. The rule changed only the radius.

Use these results for historical research. The test covers two days. The reference positions come from the same Automatic Identification System (AIS) reports as the forecasts. The study cannot establish vessel intent, true position or the cause of a change.

## Compare position forecasts

<img src="nine-ports.png" width="640" alt="The route forecast has the lowest mean five-minute error in eight ports. New Orleans shows the largest reduction. The Kalman forecast has the lowest error in Seattle.">

Each row uses the same starts for all three methods. A match requires at least one eligible historical segment. The route method uses straight motion when it finds no match. Lower mean distance error is better.

| Port | Test windows | Route matches | Straight, m | Kalman, m | Route, m |
|---|---:|---:|---:|---:|---:|
| New York | 3,184 | 2,873 | 261.5 | 256.2 | 163.0 |
| Los Angeles | 1,155 | 872 | 229.9 | 224.3 | 195.0 |
| Houston | 8,906 | 8,784 | 236.1 | 232.0 | 118.1 |
| Miami | 1,885 | 350 | 145.6 | 142.9 | 139.8 |
| New Orleans | 4,001 | 3,906 | 518.9 | 505.2 | 150.9 |
| Savannah | 1,438 | 1,360 | 357.0 | 350.5 | 151.5 |
| San Francisco | 1,426 | 1,183 | 304.0 | 297.7 | 229.4 |
| Norfolk | 1,405 | 1,245 | 221.8 | 216.7 | 169.2 |
| Seattle | 428 | 198 | 205.4 | 200.1 | 231.3 |
| **All ports** | **23,828** | **20,771** | **289.5** | **283.3** | **148.8** |

The pooled mean gives each window equal weight. Houston supplied 37% of all test windows. A vessel that reported often could contribute many windows. These averages describe forecasts, not an average vessel or port.

### Interpret the differences

- **New Orleans.** The route forecast reduced mean error by 368.0 m. The estimated 95% interval for the reduction was 307.0 to 426.0 m. The study did not use a channel map. It cannot separate the effects of river geometry and repeated traffic.
- **Miami.** Only 350 starts had route matches. The mean reduction was 5.8 m. The interval for route error minus straight error ran from −17.6 to +5.8 m. The data do not establish a reliable gain.
- **Seattle.** Route error exceeded straight error by 25.8 m. The interval ran from +8.6 to +41.4 m. Check route performance on earlier dates before enabling it in a new area.
- **Unmatched starts.** The 3,057 unmatched forecasts had a mean error of 207.5 m. The COG rule covered only 88.2% of these endpoints. A separate radius for unmatched starts needs a new test.

### Compare lead times

The table gives the mean distance to the reference position. The last two columns use the route center and the reported COG rule.

| Lead | Straight, m | Kalman, m | Route, m | Mean radius, m | Coverage |
|---|---:|---:|---:|---:|---:|
| 1 min | 29.02 | 28.06 | 21.51 | 50.23 | 94.67% |
| 2 min | 71.89 | 69.38 | 46.67 | 107.77 | 94.46% |
| 3 min | 130.56 | 126.65 | 75.75 | 180.65 | 94.73% |
| 4 min | 203.67 | 198.54 | 108.18 | 269.97 | 94.81% |
| 5 min | 289.50 | 283.31 | 148.76 | 377.27 | 95.06% |

The 95% target applies separately at each lead. A circle for minute five gives no coverage guarantee for the complete path.

## Compare the seven methods

A forecast has a center and a radius. The first three methods change the center. Each has its own radius calibration. Methods D through G use the same route center as C. This isolates the effect of the radius rule.

| Code | Calculation | Five-minute mean error, m | Median, m | RMSE, m | Mean radius, m | Coverage | Loss, m |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Straight motion | 289.50 | 176.48 | 438.33 | 892.94 | 94.75% | 43.701 |
| B | Kalman motion | 283.31 | 170.43 | 430.47 | 878.38 | 94.70% | 43.277 |
| C | Historical routes | 148.76 | 111.70 | 209.00 | 392.83 | 95.33% | 21.274 |
| D | Heading difference | 148.76 | 111.70 | 209.00 | 383.86 | 94.78% | 20.391 |
| E | Reported COG difference | 148.76 | 111.70 | 209.00 | 377.27 | 95.06% | 20.301 |
| F | Largest of six direction differences | 148.76 | 111.70 | 209.00 | 382.52 | 94.74% | 20.410 |
| G | Method F with local cells | 148.76 | 111.70 | 209.00 | 377.02 | 94.17% | 20.416 |

Root mean square error (RMSE) gives more weight to large errors. Coverage is the percentage of distances at or below the radius. Quantile loss charges 0.95 m per meter outside the circle and 0.05 m per meter of excess radius. Lower loss is better. For example, a 10 m shortfall costs 9.50 m. A 10 m excess costs 0.50 m.

### Calculate the center

**A. Straight motion.** The program divides the displacement between the two latest fixes by elapsed seconds. It multiplies this velocity by the lead time. It adds the result to the latest measured position.

**B. Kalman motion.** The [motion filter](../tracking.py) updates position and velocity with the latest fix. It projects the filtered position at constant filtered velocity. The measurement standard deviation is 5 m per axis. The process noise parameter is 0.002 m²/s³.

**C. Historical routes.** The [route search](../paths.py) selects historical starts within 500 m. Their velocity vectors must differ from the measured velocity by no more than 1 m/s. Each historical segment contributes at most one start. The search uses the nearest eligible start in that segment.

The program groups the historical paths by lateral displacement at minute five. The group boundaries are −150 m and +150 m. Each branch receives the fraction of matched segments in its group. The [path planner](paths.md) uses 512 candidate control sequences with seed 42. It estimates a path for each branch. The forecast center is the weighted mean of the branch positions. It can fall between two routes.

The study accepts every supported match. It disables the channel preference and the [daily route selection rule](policy.md). This isolates the effect of the historical library. The forecast uses the branch center at each minute. It does not use the next-report correction as a five-minute displacement.

## Calculate direction disagreement

| Quantity | Source | Interpretation |
|---|---|---|
| Heading | AIS `Heading` | Direction the bow points |
| Reported course | AIS `COG` | Reported direction of travel over the ground |
| Calculated course | Last two accepted fixes | Average direction of displacement over the preceding interval |
| Filtered course | Updated Kalman velocity | Estimated direction of motion at the forecast start |

All angles increase clockwise from north. The local coordinate order is east, north. The calculation uses the shorter arc between two angles.

```text
course = degrees(atan2(east_velocity, north_velocity)) mod 360
difference = abs(((first_angle - second_angle + 180) mod 360) - 180)
```

A reported course of 359° and a calculated course of 2° differ by 3°. Method E selects the low group. If heading is 12°, method D measures 10° and selects the high group. The two rules can select different radii for the same center.

### Select a group

- **D** compares heading with calculated course.
- **E** compares reported COG with calculated course.
- **F** compares every pair of the four directions. It uses the largest of the six differences.
- **G** starts with F. It also uses the 2 km square that contains the latest observed position.

A difference below 5° selects the low group. A difference of 5° or more selects the high group. A missing input selects the missing group. The reader rejects angles below 0° or at least 360° for this calculation. Thus, heading 511 and COG 360 do not represent directions. A filtered speed below 1 m/s makes the filtered direction unavailable for F and G.

### Fit each radius

Each port uses its own calibration data. The radius is the 95th percentile of the distance error at the selected lead time. Methods A, B and C use all calibration windows in the port. Methods D, E and F use [the group fallback rules](direction-radius.md#calculate-the-radius).

1. Count the calibration windows in the selected group.
2. Use the group percentile if the count is at least 100.
3. For a smaller low or high group, use the combined valid group if it has at least 100 windows.
4. Otherwise, use the port percentile.

Method G uses the percentile for a cell and its F group if the combination has at least 100 calibration windows. Otherwise, it keeps the F radius. The cell index is the floor of each local coordinate divided by 2,000 m. Only 7,565 test starts qualified for a local radius. Houston supplied 6,206 of them. The local rule increased pooled loss slightly relative to F.

## Check regional differences

<img src="nine-intervals.png" width="640" alt="Changes in five-minute loss relative to the pooled route radius. The reported course rule improves the score in eight ports. Its Seattle interval crosses zero.">

Each point shows the change in five-minute loss relative to C. A negative value favors the direction rule. The horizontal line gives the central 95% of 2,000 resampled estimates. Green indicates an interval entirely below zero.

| Port | C loss, m | D loss, m | E loss, m | F loss, m | G loss, m | E coverage |
|---|---:|---:|---:|---:|---:|---:|
| New York | 27.87 | 26.41 | 25.00 | 26.34 | 25.76 | 95.4% |
| Los Angeles | 24.60 | 22.75 | 23.34 | 23.04 | 23.04 | 95.8% |
| Houston | 14.87 | 14.56 | 14.65 | 14.56 | 14.74 | 94.9% |
| Miami | 29.94 | 30.28 | 27.37 | 30.79 | 30.79 | 94.9% |
| New Orleans | 18.67 | 18.20 | 18.37 | 18.04 | 18.08 | 96.6% |
| Savannah | 19.53 | 19.35 | 19.44 | 19.37 | 19.51 | 94.1% |
| San Francisco | 37.69 | 33.67 | 34.70 | 33.56 | 33.56 | 94.3% |
| Norfolk | 20.46 | 19.89 | 19.81 | 19.95 | 19.95 | 94.4% |
| Seattle | 36.40 | 28.30 | 38.17 | 28.67 | 28.67 | 89.5% |

The interval for E minus C fell below zero in seven ports. It included zero in Savannah and Seattle. The difference between the pooled scores for D and E was only 0.09 m. The study did not establish that E is superior to D in every port.

The [interval calculation](nine-intervals.csv) keeps each segment intact. It samples segments with replacement within each port and test day. It sums the paired score differences and divides by the number of sampled windows. It repeats this procedure with seed 42. This preserves overlap within a segment. It does not remove dependence between segments from the same vessel. The intervals exclude uncertainty in the fitted library and calibration. They have no adjustment for multiple comparisons.

### Check the angle threshold

The main comparison uses the 5° threshold from the [Miami study](direction.md). The sensitivity check changes only this threshold. The table gives the pooled five-minute loss in meters.

| Threshold | D. Heading | E. Reported COG | F. All directions |
|---|---:|---:|---:|
| 2.5° | 20.699 | 20.480 | 20.809 |
| 5° | 20.391 | 20.301 | 20.410 |
| 10° | 20.330 | 20.734 | 20.369 |

For E, each threshold gave the lowest loss in three ports. Seattle had only 30 high-group calibration windows at 5°. The high group therefore used the radius for all valid COG reports. Only 12 test starts entered the high group. Do not select a local threshold from these test results and then use the same dates to claim an improvement.

### Compare vessel types and dates

| Subset | Windows | Straight error, m | Route error, m | C loss, m | E loss, m | E coverage |
|---|---:|---:|---:|---:|---:|---:|
| Cargo | 14,314 | 297.8 | 151.9 | 21.69 | 20.80 | 95.4% |
| Tanker | 9,514 | 277.1 | 144.0 | 20.65 | 19.55 | 94.5% |
| January 6 | 14,228 | 286.9 | 148.5 | 21.50 | 20.65 | 95.2% |
| January 7 | 9,600 | 293.3 | 149.2 | 20.94 | 19.79 | 94.6% |

The vessel type comes from the start report. Codes 70–79 identify cargo vessels. Codes 80–89 identify tankers. The study uses the same radius tables for both types. The daily rows and vessel-type rows describe the same observations in two ways. Do not add all four rows.

## Evaluate changes in motion

The [tracker](engine.md) measures the prediction error before it updates the filter. It rotates the error into components along and across the preceding course. Each component has a separate Bayesian change detector. The score is the larger probability of a recent change. The first three consecutive detector updates are warm-up observations.

The study sets the threshold at the 95th percentile of eligible scores on January 4–5 in each port. An alert starts when the score reaches or exceeds the threshold after a score below it. A continuing high score produces no new alert. A threshold at the 95th percentile does not imply a 5% false alarm rate.

The alert calculation uses the baseline detector for all seven methods. The direction groups change only the forecast radius. They do not change the detector. An alert check needs no five-minute reference path. Its sample size therefore differs from the forecast count.

| Port | Checks | New alerts | Heading events | Events with an alert | Mean delay for hits, s |
|---|---:|---:|---:|---:|---:|
| New York | 3,124 | 71 | 245 | 26 | 97.73 |
| Los Angeles | 1,132 | 14 | 95 | 8 | 118.50 |
| Houston | 8,936 | 230 | 906 | 141 | 74.99 |
| Miami | 1,904 | 28 | 98 | 17 | 80.12 |
| New Orleans | 4,061 | 120 | 574 | 69 | 96.71 |
| Savannah | 1,433 | 32 | 174 | 23 | 73.78 |
| San Francisco | 1,440 | 38 | 150 | 22 | 78.45 |
| Norfolk | 1,389 | 33 | 107 | 16 | 87.69 |
| Seattle | 442 | 13 | 28 | 8 | 70.12 |
| **All ports** | **23,861** | **579** | **2,377** | **330** | **83.29** |

A reference event requires three valid headings. The first change must be below 5°. The second must be at least 5°. The detector must remain eligible for two more reports. A hit requires a new alert at the event report or either of the next two reports. Delay is the elapsed time to the first hit. Missed events do not enter the mean delay.

The detector produced an alert in 13.9% of these event windows. Cargo vessels had 200 hits in 1,432 events. Tankers had 130 hits in 945 events. A report may fall in more than one event window. Report timing varies. A heading change is a reference signal from AIS. Independent maneuver labels are unavailable. The results do not measure true maneuver detection accuracy.

## Prepare the input

The source consists of seven NOAA CSV files from January 1–7, 2020. The files contain 48,734,843 reports before geographic and vessel filters. All nine ports use cargo and tanker reports. The January 2009 Miami geodatabase is not an input to this study.

| Dates in January 2020 | Use | Data retained |
|---|---|---|
| 1–3 | Build the local route library | Historical paths and motion forecasts |
| 4–5 | Calibrate the radii and detector thresholds | 23,267 complete forecast windows and the eligible detector scores |
| 6–7 | Evaluate the frozen methods | 23,828 complete forecast windows and 23,861 alert checks |

A port uses only its own history. This tests the same procedure in different places. It does not transfer a fitted New York model to another port. The first three ports appeared in the [earlier regional study](regions.md). The six additional areas came from a preliminary count of available tracks. The sample is exploratory.

### Select a geographic area

The bounds are inclusive decimal degrees. West and east are longitudes. South and north are latitudes.

| Port | West | South | East | North |
|---|---:|---:|---:|---:|
| New York | −74.30 | 40.48 | −73.90 | 40.80 |
| Los Angeles | −118.32 | 33.65 | −118.10 | 33.82 |
| Houston | −95.30 | 29.25 | −94.65 | 29.79 |
| Miami | −80.30 | 25.59 | −79.75 | 25.96 |
| New Orleans | −90.25 | 29.80 | −89.90 | 30.10 |
| Savannah | −81.20 | 31.95 | −80.75 | 32.20 |
| San Francisco | −122.55 | 37.65 | −122.25 | 37.90 |
| Norfolk | −76.50 | 36.80 | −76.10 | 37.10 |
| Seattle | −122.52 | 47.47 | −122.30 | 47.75 |

### Apply the track rules

The [DuckDB reader](../regions.py) selects rows by vessel type and location. It keeps the report time, vessel identifier, position, heading, COG and type. The reader uses a separate option for this study. The original regional tables still have ten columns.

1. Group reports by nine-digit vessel identifier within each day and port.
2. Keep the first eligible report at each second.
3. Sort the fixes by UTC time.
4. Project each position into the local east and north frame in meters.
5. Split the track at a gap above 300 s or a speed above 20 m/s.
6. Exclude segments with fewer than 30 fixes.
7. Exclude segments that never reach 1 km from the initial position.

New York uses the [harbor projection](../harbor.py). The other ports use the center of the study box as the origin. One degree of latitude represents 111,195 m. The longitude scale uses that value times the cosine of the center latitude.

The earliest forecast start is the fourth fix. The latest interval must be at most 120 s. Speed must be at least 1 m/s. The evaluator requires five minutes of later reports. It rejects reference paths with a gap above 120 s. Linear interpolation supplies the five reference positions. No later report enters a prediction. The full track determines study eligibility. These filters can exclude unusual movements.

## Reproduce the study

Use Python 3.12, uv and the DuckDB command-line program. The study reads the original CSV files. The older prepared tables do not contain COG. No Miami geodatabase, channel polygons or Spark installation are required.

1. Open a terminal in the repository root.
2. Install the locked dependencies with `uv sync --locked`.
3. Check the DuckDB installation with `duckdb --version`.
4. Set the input directory with `export AIS_CSV="/Volumes/990PRO/Data/GeoData/AIS0"`.
5. Check the input names with `ls "$AIS_CSV"/AIS_2020_01_0[1-7].csv`.
6. Run the tests with `uv run --locked python -m unittest -q`.
7. Run the study with `uv run --locked python nine_ports.py "$AIS_CSV"`.
8. Generate both figures with `uv run --locked python nine_ports_figure.py`.
9. Compare the test counts with the [group report](nine-groups.csv).

Each progress line gives the combined calibration and test count for one port. For example, New York prints 5,428. Its calibration sample has 2,244 windows. Its test sample has 3,184 windows.

### Read the output files

| File | Contents |
|---|---|
| [nine-ports.csv](nine-ports.csv) | Position and radius metrics by port, subset, method and lead time. The field `local_n` counts uses of a local cell radius for G. |
| [nine-groups.csv](nine-groups.csv) | Calibration and test counts by port. Each set of low, high and missing counts sums to the row total. |
| [nine-alerts.csv](nine-alerts.csv) | Thresholds, new alerts, heading events, hits and mean delay. A blank delay means that no event had a hit. |
| [nine-intervals.csv](nine-intervals.csv) | Five-minute paired differences with lower and upper resampling limits. |
| [nine-thresholds.csv](nine-thresholds.csv) | Five-minute loss and coverage at each candidate angle threshold. |
| `output/nine_<port>.npz` | Local working arrays for forecast windows and detector updates. Keep these files private. |

The study replaces its own working arrays and reports. The figure program reads the aggregate CSV files. It does not require the original vessel reports. For a pooled result, select `port=All` and `subset=All` in the forecast file. Select one lead time and one method. Adding subset totals would count the same windows more than once.

## Apply the result to another dataset

Use method E as a candidate when the source supplies COG. Keep the port-wide radius as the comparison. Use method D when only heading is available. If neither field is available, retain the pooled radius. A course copied from the same two positions as the calculated course cannot supply an independent difference.

1. Confirm the units and missing-value codes for each direction field.
2. Define the study area before inspecting the forecast scores.
3. Add the geographic bounds to `PORTS` for another port in the same files.
4. Select a separate history period for the new area.
5. Fit the local radii on completed calibration days.
6. Freeze the direction threshold before the test.
7. Evaluate the methods on later dates.
8. Check coverage for starts without a route match.
9. Compare the route forecast with straight motion and Kalman motion before selecting a production method.

The current reader expects the seven January 2020 file names. Other dates require a change to the reader and the date split. Other vehicle types require a check of speed, reporting interval and motion assumptions. Reported COG can share GPS errors with calculated course. The observed association does not establish independent sensor accuracy.
