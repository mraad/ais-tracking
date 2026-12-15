# Can a drone controller improve an AIS forecast?

**Use historical route information. Keep the one-step calculation simple.** On three later days in New York Harbor, the route correction reduced mean position error from 25.75 m to 19.61 m on matched reports. Sampling possible paths helped at one temperature. A direct calculation achieved the same effect with slightly lower mean error.

[Run log](adaptive.txt) · [Python implementation](../adaptive.py) · [Spatial trends](trends.csv)

## What transferred from the drone

The drone demo uses Model Predictive Path Integral control (MPPI). In `mppi.js`, `mppiStep` samples smooth accelerations and scores paths to a known goal. The controller weights each path by cost. Then `applyAndShift` applies one action and shifts the plan.

A vessel observer has no control input or verified destination. In this experiment, the goal is a correction to the Kalman prediction at the next report time. The vessel receives no command. Each forecast starts a new simulation. The experiment omits the drone's action limits, obstacles, A* planner and warm start.

1. Predict the next position with the existing Kalman filter.
2. Find historical forecasts within 500 m of that prediction.
3. Keep forecasts with a velocity difference of at most 1 m/s.
4. Average the signed standardized errors of the nearest five eligible forecasts, or fewer if necessary.
5. Use this vector as the target correction.
6. Convert the chosen correction to meters with the current forecast standard deviation.
7. Add the correction to the predicted position.

Both speeds must reach 1 m/s. Velocity comes from the previous two positions. Unmatched forecasts retain the Kalman prediction. The historical table contains January 1–2 only. The three test days contain no training rows. The same physical vessels may appear on multiple days. The original retrospective segment screening still applies.

## What sampling added

<img src="mppi.png" width="640" alt="At temperature 0.1, sampled and exact forecasts have the smallest mean errors. Effective sample size grows as temperature increases.">

The benchmark covers 7,687 matched forecasts out of 9,224 moving forecasts. Distances use the next reported position as the reference.

| Method | Mean distance error |
|---|---:|
| Extrapolate the last two positions | 26.30 m |
| Kalman filter | 25.75 m |
| Full historical correction | 19.61 m |
| Half historical correction | 20.20 m |
| Sampled MPPI, λ = 1 | 20.41–20.69 m |
| Sampled MPPI, λ = 0.1 | 19.28–19.36 m |
| Exact calculation, λ = 0.1 | 19.20 m |

The full route correction lowered mean error on each test day. Across all 16,531 forecasts, including unmatched reports, it reduced mean error from 20.36 m to 17.50 m. These are pooled results. Repeated reports on a track share information.

The first run used λ = 1. The subsequent sweep used 0.01, 0.1, 1 and 10. The best temperature is exploratory because the sweep used the test days. The ranges show seeds 42–44. They do not measure uncertainty across voyages.

### Why the direct calculation works

Each forecast uses six equal substeps. Draw 256 independent two-axis Gaussian acceleration sequences. Start each axis at unit variance. Update with `u[j] = 0.9 u[j−1] + √(1−0.9²) noise[j]`. Add the negative of each sequence to obtain 512 paths. Reuse this sample bank for all forecasts within a seed.

The correlation and noise scaling preserve marginal variance. The Bayesian path detector uses the same mathematical idea for signed errors. Here the correlation controls simulated accelerations. The detector's break probability does not enter the cost.

Update velocity before position as in the drone. In standardized units the endpoint offset is `aᵀu`, where `a = [6,5,4,3,2,1]/21`. The divisor makes a constant unit input produce a unit displacement. Score each endpoint with half its squared distance to the target. Use the drone's stabilized exponential weights and effective sample size `1/Σw²`. Linear dynamics give the same endpoint whether we average the controls or the endpoints.

For a Gaussian endpoint with covariance `vI`, multiplying its density by the exponential weight gives another Gaussian. Its mean is `v/(v+λ) × target`, where `v = aᵀRa` and `R[i,j] = 0.9^|i−j|`. This is the infinite-sample result. The gain is 0.459 at λ = 1 and about 0.895 at λ = 0.1.

Sampling becomes worth another test when the path has nonlinear costs. A useful case is a channel fork with several plausible destinations. Keep separate forecasts for each branch. Averaging the branches can place a forecast between navigable routes.

## Compare nearby vessels on the same reports

The [earlier peer rules](field.md#vessel-comparisons) yielded 568 reports with both a recent peer and a historical match. Mean error was 19.11 m for Kalman, 27.63 m after subtracting a peer's standardized error and 16.17 m with historical guidance. The peer comparison allows other reports up to the target report time. It is a retrospective diagnostic. Historical guidance can run before the target report arrives.

## Estimate forecast uncertainty

These circles center on the original Kalman forecast. They require new calibration before use with a route-corrected center. The filter's internal covariance and detector inputs remain unchanged.

| Circle | Overall coverage | Moving | Slow | Mean radius | 95% quantile loss |
|---|---:|---:|---:|---:|---:|
| Original | 93.00% | 88.06% | 99.23% | 86.46 m | 6.586 m |
| Speed class | 94.21% | 93.98% | 94.50% | 67.39 m | 4.715 m |
| Speed and location | 93.25% | 92.91% | 93.68% | 57.99 m | 4.344 m |

**Choose speed class when coverage matters most.** The spatial model had the smallest quantile loss, but its circles missed more than 5% of reports. The loss charges 0.95 per meter beyond the circle and 0.05 per unused meter inside it.

The speed model takes the training 95th percentile of standardized error length in each class. The spatial model estimates the local error scale separately in each class. It uses predicted positions to avoid seeing the next observation. Each 2 km cell needs 20 forecasts.

The [empirical Bayesian kriging approach](https://pro.arcgis.com/en/pro-app/3.3/help/analysis/geostatistical-analyst/what-is-empirical-bayesian-kriging-.htm) accounts for uncertainty in spatial dependence. This Python experiment uses a simplified version. Fit nine exponential covariance models to centered cell means of log error length. Simulate 200 fields under the best fit. Refit each field. Combine simple kriging estimates using refit frequency times observed likelihood. Calibrate the 95th percentile after dividing training errors by local scale. The fit and scale calibration share two training days. This implementation has no ArcGIS dependency and does not reproduce its local subset algorithm.

## Check for emerging clusters

The [trend script](../trends.py) divides five days into 20 six-hour windows. It calculates Getis–Ord Gi* for original miss rates in observed 2 km cells. Each cell needs five reports. Each window needs ten eligible cells and nonzero variation. A neighborhood includes the center and cells sharing an edge or corner. It needs one eligible neighbor.

Of 78 scored cells, 25 had ten or more usable windows. **None passed the 5% Benjamini–Hochberg screen** on two-sided, tie-corrected Mann–Kendall trend tests. Blank bins indicate insufficient observations. Changing traffic and serial dependence limit inference. The earlier recurrence result can coexist with a flat trend. This short series supports an exploratory trend screen only. Full [Emerging Hot Spot Analysis](https://pro.arcgis.com/en/pro-app/3.5/tool-reference/space-time-pattern-mining/learnmoreemerging.htm) also classifies the history of significant bins.

## Reproduce

1. Complete the [first two days of setup](field.md#reproduce-the-comparison).
2. Download the remaining [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_0[3-5].zip' -o 'output/AIS_2023_01_0#1.zip'`.
3. Run `uv run --locked python adaptive.py`.
4. Run `uv run --locked python trends.py`.
5. Run `uv run --locked python mppi_figure.py`.
6. Run `uv run --locked python -m unittest -q`.

The [forecast cache](../forecast_data.py) stays in the ignored output folder. It stores numeric forecasts and errors without vessel identifiers.
