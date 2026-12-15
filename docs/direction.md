# Vessel direction and forecast error in Miami

[Study program](../direction.py) · [Results by day](direction.txt) · [Tests](../test_direction.py) · [Data preparation](data.md#prepare-miami-heading-tables)

**Keep the current tracker for five-minute forecasts.** In this comparison, the combined direction reduced mean next-report error by 0.15 m. It increased mean five-minute error by 8.75 m. The difference in next-report error is small relative to the mean error of approximately 50 m.

## Compare the forecasts

The study used January 2009 reports from Miami. January 1–5 supplied the route library. January 6–8 supplied the radius calibration and route selection scores. The tracker used the same settings for all four methods on January 9–11. No channel map was used.

| Method | Next report, mean error | Five minutes, mean error | Next-report coverage | Mean radius |
|---|---:|---:|---:|---:|
| A. Current tracker | 49.713 m | 214.930 m | 91.55% | 120.70 m |
| B. Restart after a rejected interval | 49.712 m | 214.930 m | 91.55% | 120.68 m |
| C. Average two courses | 49.787 m | 221.931 m | 91.65% | 120.68 m |
| D. Combine course, filtered velocity and heading | 49.559 m | 223.678 m | 91.71% | 120.68 m |

All methods used the same 6,637 next reports and 6,439 five-minute endpoints. The next-report circle missed the 95% target in all four cases. The radius calibration stayed fixed to isolate the effect of the direction changes.

## Calculate direction

- **A** uses the displacement between the last two fixes to estimate velocity. It retains the tracker state across accepted fixes in the original segment.
- **B** uses the same velocity calculation. It starts a new tracker at the first accepted pair after an interval fails the screen.
- **C** uses the restarts from B. It averages the unit vectors of the last two accepted displacements.
- **D** uses the two vectors from C. It adds a unit vector for the Kalman velocity when its speed is at least 1 m/s. It adds the reported heading vector when the heading is valid. A missing heading contributes no vector.

Each available vector has equal weight. The tracker scales the resulting direction to the latest measured speed. If the vectors cancel, it uses the latest displacement direction. A vector average handles the transition from 359° to 0°.

Direction affects the historical route search, the axes of the change detector and the five-minute paths. The Kalman filter still uses positions. A restart can change the filter state. Methods A and B give identical endpoint forecasts because the path calculation uses the last measured velocity and the same route library.

## Select common forecast starts

Each interval must have status 0 at both ends. The time must be 50–70 s, the distance 15–500 m and the speed 1–20 m/s. The [DuckDB export](data.md#calculate-course-from-miami-positions) selects status 0 before it forms pairs. This comparison keeps the original report sequence so that a rejected fix cannot join two separate runs.

A start requires five consecutive accepted intervals. The first initializes velocity. The next three allow the detector to initialize. The fifth permits an alert. The baseline uses the same starts but retains earlier observations. This design tests the effect of restarting on a shared sample. It cannot measure performance on excluded traffic.

The next report supplies the reference position even if it ends the accepted run. The five-minute comparison uses the [standard interpolation rules](engine.md#five-minute-results). It measures distance to the weighted mean endpoint. Future positions determine the reference and the availability of a score. They do not determine the direction at the start.

## Measure alert timing

The archive has no verified maneuver times. The reference event is the first reported heading change of at least 5° after a change below 5°. The calculation requires three valid headings. It measures the shorter arc across north.

A hit is a new alert at the event or either of the next two accepted reports. All three reports must qualify for scoring. Delay starts at the event report. The mean includes only hits. The set of hits can differ between methods.

| Method | New alerts per 6,679 checks | Events with an alert out of 217 | Mean delay for hits |
|---|---:|---:|---:|
| A | 314 (4.70%) | 73 (33.64%) | 58.4 s |
| B | 353 (5.29%) | 77 (35.48%) | 56.1 s |
| C | 350 (5.24%) | 75 (34.56%) | 59.2 s |
| D | 354 (5.30%) | 76 (35.02%) | 58.4 s |

Method B produced 39 additional alerts and covered four more reference events than A. An alert can fall in two overlapping event windows. These counts cannot establish the false alarm rate. Method D also uses reported heading as an input. Its comparison with heading changes is not independent.

## Use disagreement to identify difficult forecasts

<img src="direction.png" width="640" alt="Mean baseline error rises from 170 m below 5 degrees to 256 m at or above 5 degrees. The combined direction increases the latter error to 278 m.">

| Difference at the start | Windows | Current tracker | Combined direction |
|---|---:|---:|---:|
| Below 5° | 3,059 | 170.12 m | 169.95 m |
| At least 5° | 2,397 | 255.65 m | 277.64 m |
| Missing heading | 983 | 255.08 m | 259.29 m |

The difference uses the latest reported heading and the course over the preceding interval. A difference of at least 5° identified a group with 50% higher mean baseline error. The same ordering held on each test day. The combined direction increased overall five-minute error on all three days.

Use disagreement as a reason to inspect a forecast. Keep missing headings in a separate group. The comparison covers three days with overlapping windows. Traffic, speed and route geometry can affect the result. Test the threshold on other dates before using it to change a radius or trigger an alert.

## Reproduce the comparison

1. Prepare the [January Miami tables](data.md#prepare-miami-heading-tables).
2. Run `uv run --locked python -m unittest -q test_direction`.
3. Run `uv run --locked python direction.py "$MIAMI_GDB"`.
4. Generate the chart with `uv run --locked python direction_figure.py`.
5. Compare the [daily results](direction.txt) with the pooled results above.

See the [four-port radius comparison](direction-radius.md) for the February test of heading and course as indicators of uncertainty.
