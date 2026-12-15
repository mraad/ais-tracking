# Five-minute forecasts with several possible routes

## Results for January 6–8, 2023

**Keep the direct correction for the next report. Use MPPI when the forecast needs several possible paths.** MPPI improved the five-minute path score on each test day. It made little difference to the mean endpoint.

### Next report

The historical correction reduced mean error by 17% across 18,201 reports. The calibrated 95% circle contained 96.31% of positions. The circles were slightly conservative on these dates.

| Reports | Count | Kalman error | Corrected error | Coverage | Mean radius |
|---|---:|---:|---:|---:|---:|
| Moving | 9,552 | 27.19 m | 21.12 m | 96.68% | 73.06 m |
| Slow | 8,649 | 9.45 m | 9.45 m | 95.91% | 61.44 m |
| All | 18,201 | 18.76 m | 15.57 m | 96.31% | 67.54 m |

The radius multipliers were 3.0644 for moving vessels and 0.9258 for slow vessels. The one-step circles do not describe five-minute uncertainty.

### Five-minute path forecasts

Of 9,212 eligible windows, 8,904 had historical matches. The table reports means for those matches. Lower scores are better for both measures.

| Forecast | Energy score | Mean endpoint error |
|---|---:|---:|
| Straight line | 155.95 m | 260.37 m |
| Single historical mean | 94.77 m | 146.41 m |
| Historical branches | 89.64 m | 146.41 m |
| Halfway toward straight | 104.50 m | 177.51 m |
| MPPI branches | **85.88 m** | **145.93 m** |

Historical routes account for most of the improvement. Keeping branches separate reduced the energy score by 5.13 m. MPPI reduced it by another 3.76 m, or 4.2%. Its mean endpoint error improved by only 0.48 m relative to historical branches.

Repeating the experiment with seeds 43 and 44 gave scores of 85.34 m and 85.01 m. All three seeds improved on the historical branches. This checks sensitivity to sampling. It does not establish statistical significance across independent voyages.

For the 3,945 windows with multiple branches, MPPI improved the energy score from 88.24 m to 85.58 m. Its endpoint error increased from 156.81 m to 157.30 m. Retain each branch if you need to inspect the possible routes.

<img src="paths.png" width="640" alt="The first three-branch forecast. Interpolated positions follow the western branch. The weighted mean would miss this movement.">

The chart shows the first test window with all three groups. Dots mark one-minute intervals. Crosses show the interpolated AIS path. Percentages describe the historical sample. They are uncalibrated as probabilities of future behavior.

## Experiment design

The [previous test](mppi.md) found a direct calculation for a linear endpoint forecast. This experiment changes the vessel heading and speed over time. Each possible route has a separate MPPI forecast. The model has no destination, chart constraints or vessel controls.

### Next report

Keep the Kalman filter and January 1–2 historical correction unchanged. Use the January 3–5 corrected errors to set the circle radius. In each speed class, divide the distance error by the Kalman forecast standard deviation. Multiply the 95th percentile of these ratios by the new forecast standard deviation. Center the circle on the corrected position. Use the original Kalman position when there is no route match. The speed boundary remains 1 m/s.

### Five minutes ahead

The five-minute experiment starts at a received position. The forecast can use that position and the preceding velocity estimate. It has no access to the next report time. This experiment uses the following steps.

1. Estimate velocity from the latest two reports.
2. Select historical starts within 500 m with velocity vectors within 1 m/s.
3. Keep the closest start from each qualifying January 1–5 segment.
4. Express each historical path as displacement from its start.
5. Group paths by lateral displacement at five minutes relative to the current heading.
6. Average the paths within each group.
7. Assign each group its fraction of the matching segments.

The middle group spans −150 m to just below +150 m. The other groups represent deviations to either side. These groups are geometric alternatives. They do not identify a channel fork or a vessel destination. The fractions are historical frequencies, with one vote per segment.

### Nonlinear MPPI

At each minute the simulated vessel changes heading and speed. Speed cannot fall below zero. The vessel advances for 60 seconds at the updated heading and speed. This makes the displacement a nonlinear function of the sampled controls.

The [implementation](../paths.py) reuses the [drone-inspired sampler](../adaptive.py). It draws 256 sequences and their negatives. Heading increments have a standard deviation of 8° per minute. Speed increments have a standard deviation of 0.25 m/s per minute. Consecutive increments have correlation 0.9. All forecasts share the same sample bank for seed 42.

For each branch, sum half the squared position discrepancies in units of 100 m across the five minutes. Apply exponential weights at temperature 1. Average the controls within that branch. Integrate the resulting controls to produce the forecast. The historical branch frequencies stay fixed. The experiment performs one update for each observed start.

### Evaluation

Reserve January 6–8 for evaluation. For both the historical library and evaluation, keep moving starts with five minutes of follow-up in the same segment. Reject gaps over 120 seconds, including the interval used to estimate velocity. Interpolate report positions at one-minute intervals. This selection uses follow-up availability. The forecast inputs exclude follow-up positions.

Use the root mean square distance between two paths over the five minutes. The energy score is the weighted mean distance to the observed path minus half the weighted mean distance between two independently drawn forecast paths. Lower scores are better. This rewards plausible alternatives and charges for misplaced probability. A second metric measures distance from the weighted mean endpoint to the reported endpoint. The mean can fall between branches.

All methods use the same matched windows. The straight baseline holds velocity fixed. The pooled baseline gives one historical mean path. The halfway baseline moves each historical branch halfway toward the straight path at every minute. Overlapping windows share reports. The same physical vessel can appear on different dates.

## Reproduce

1. Complete the [five-day setup](mppi.md#reproduce).
2. Download the additional [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_0[6-8].zip' -o 'output/AIS_2023_01_0#1.zip'`.
3. Run `uv run --locked python paths.py`.
4. Run `uv run --locked python paths_figure.py`.
5. Run `uv run --locked python -m unittest -q`.

[Daily results](paths.txt) · [Tests](../test_paths.py)
