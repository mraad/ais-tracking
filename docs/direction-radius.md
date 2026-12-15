# Estimate forecast uncertainty from heading and course

[Study program](../direction_radius.py) · [Daily results](direction-radius.txt) · [Tests](../test_direction_radius.py) · [Original Miami study](direction.md)

The tracker forecasts the same positions for all three radius methods. The new method uses the difference between the reported heading and the direction of travel to select a forecast radius. Each port has its own calibration. The radius applies to one forecast position at one lead time.

<img src="direction-radius.png" width="640" alt="Five-minute radii by port. A difference of at least five degrees gives a larger radius than a smaller difference in each port.">

## Calculate the radius

The study uses January 1–5 route history from 2009 for Miami and 2020 for the other ports. February 7–9, 2023 supplies the tracker settings. Only New York uses the channel map. The [fixed-time forecast](horizons.md) supplies the positions at 60, 120, 180, 240 and 300 seconds.

1. Calculate east and north velocity from the two latest accepted positions.
2. Calculate course in degrees clockwise from north with `degrees(atan2(east_velocity, north_velocity))`.
3. Check the heading at the forecast start. A missing value or a value outside the range from 0° to less than 360° selects the missing group.
4. For a valid heading, calculate `abs((course - heading + 180) % 360 - 180)`.
5. Select the radius for the port, group and lead time.

| Export group | Selection rule | Fallback for fewer than 100 calibration windows |
|---|---|---|
| `aligned` | Difference below 5° | All valid headings |
| `divergent` | Difference of 5° or more | All valid headings |
| `missing` | No valid heading | All windows |

The calibration uses the 95th percentile of distance error for each group at each lead time. If fewer than 100 windows have valid headings, the valid-heading fallback uses all windows. The minimum counts windows. Overlapping windows can describe the same vessel movement.

## Check the result on later dates

February 11–13 supplies the radius estimates. February 14–16 supplies the test windows. These dates appeared in previous studies. No test error enters the calibration.

The pooled method gives all starts in one port the same radius at a given lead time. The availability method separates missing and valid headings. The disagreement method also splits the valid headings at 5°. The comparison with availability isolates the value of the angle from the value of knowing that a heading is missing.

### Five-minute results

Lower quantile loss is better. A meter outside the circle costs 0.95 m. A meter of excess radius costs 0.05 m. Coverage is the percentage of reference positions inside or on the circle.

| Port | Windows | Pooled loss | Availability loss | Disagreement loss | Coverage, pooled → disagreement | Mean radius, pooled → disagreement |
|---|---:|---:|---:|---:|---:|---:|
| New York | 8,278 | 36.780 m | 33.545 m | 32.204 m | 94.55% → 95.16% | 442.06 → 432.50 m |
| Los Angeles | 4,057 | 26.885 m | 26.885 m | 25.624 m | 96.30% → 96.70% | 545.62 → 539.16 m |
| Houston | 22,249 | 17.814 m | 17.814 m | 17.669 m | 94.44% → 94.30% | 274.61 → 275.96 m |
| Miami | 30,525 | 63.531 m | 63.283 m | 61.349 m | 96.05% → 96.06% | 1,226.70 → 1,184.74 m |

The disagreement method reduced five-minute loss on all 12 port-days. The largest relative reduction was 12.4% in New York. Most of the New York gain came from separating missing headings. In Houston, the reduction was only 0.8%. Houston's mean radius increased and coverage fell slightly. A lower loss does not guarantee 95% coverage.

Los Angeles and Houston had no missing headings in the calibration windows. Their 193 and 140 test windows with missing headings used the pooled radius. In Miami, 17,388 of 30,525 test windows had missing headings. The Miami radius for that group was 1,391.08 m.

## Apply the method to another dataset

Use the same forecast algorithm during calibration and use. A change in the forecast center changes the distance errors. New data need local error measurements. The numerical radii above apply only to these samples.

1. Group the reports by object identifier.
2. Sort each group by time.
3. Remove duplicate times.
4. Convert positions to local east and north coordinates in meters.
5. Convert heading to degrees clockwise from the same north reference as course.
6. Mark invalid heading codes as missing.
7. Select a historical calibration period before the test period.
8. Generate forecasts from information available at each start.
9. Measure the distance error at each lead time after the reference positions arrive.
10. Fit the radii from completed calibration windows.
11. Compare all three methods on identical later windows.
12. Inspect coverage and loss separately for each group.

For another AIS port, use the [forecast table layout](data.md#read-a-forecast-table). The `samples` function takes fitted tracker settings and one daily table with heading in column 10. For another forecast model, supply one row per completed window. Each row contains the group index followed by the five distance errors in meters. Indices 0, 1 and 2 select aligned, divergent and missing headings.

```python
import numpy as np
from direction_radius import calibrate, group

# Each calibration row contains a group index and errors at minutes 1 to 5.
tables = calibrate(np.asarray(calibration_rows, dtype=float))
key = group([east_velocity, north_velocity], heading_deg)
radius_m = tables[2, key]
```

For example, a vehicle dataset can use body orientation from an independent sensor and course from consecutive GPS positions. Reverse travel can produce a difference near 180°. Evaluate reverse travel separately. For a dataset with positions only, use the pooled radius. Copying course into the heading field would force the difference to zero.

The 5° threshold and the 100-window minimum are study choices. Validate them for the local sampling interval and sensor precision. The tracker excludes speeds below 1 m/s and intervals above 120 s from path forecasts. At low speeds, small position errors can cause large changes in calculated course.

## Reproduce the comparison

1. Prepare the [January 2020 and February 2023 tables](spatial.md#reproduce-the-comparison) through step 5.
2. Prepare the [Miami history](data.md#prepare-miami-heading-tables).
3. Download the [New York channel polygons](channels.md#reproduce) with step 3.
4. Run `uv run --locked python -m unittest -q test_direction_radius test_horizons`.
5. Run `uv run --locked python direction_radius.py`.
6. Generate the figure with `uv run --locked python direction_radius_figure.py`.
7. Inspect `output/direction-radius.csv`.

The export contains the last eligible segment ends on February 16. Each row gives the region, segment index, UTC start second, lead in seconds, local east and north coordinates in meters, heading group and radius in meters. Segment indices are local to a region and day. Each region uses its own origin. The terminal forecasts have no later observations for scoring. The original New York export remains separate.
