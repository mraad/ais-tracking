# Two days in New York Harbor

## Results for January 1–2, 2023

The [NOAA reports](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) supplied 6,699 forecasts across 32 segments. January 2 used the same screening rules, Kalman parameters and Bayesian models as January 1.

| Measure | Jan 1 | Jan 2 |
|---|---:|---:|
| Forecasts | 2,378 | 4,321 |
| Median error from two positions | 9.23 m | 7.84 m |
| Median Kalman error | 9.59 m | 8.11 m |
| Kalman root mean square error | 28.42 m | 97.90 m |
| Overall coverage | 94.91% | 94.38% |
| Moving coverage | 88.79% | 89.43% |
| Slow coverage | 99.21% | 99.76% |
| Independent log density per axis | −1.2083 | −1.3735 |
| Path log density per axis | −1.1042 | −1.2417 |

**The uncertainty estimate depends on motion.** The 95% circle missed about one report in nine during movement. It rarely missed a slow report. The overall result hides both effects. Intervals above 90 seconds also had over 99% coverage. Speed and reporting interval may be related. These comparisons do not isolate a cause.

The simple velocity forecast had the smaller median error on both days. The variance-preserving path detector assigned higher mean log density to the signed errors on both days. That score measures how well the detector predicted the errors. The position forecast did not use its output.

### One large miss dominated January 2

The speed screen split tracks at two transitions on January 1 and six on January 2. These counts cover all eligible in-window reports before the length and movement checks. The screen limits speed between reported positions. It does not limit forecast error.

On January 2, four forecasts missed by more than 500 m. One miss of 5,049 m after a 210-second interval accounted for 61.6% of total squared Kalman error. The 99th percentile was 129 m. I retained the extreme case to keep the screening rules fixed. The cause remains unknown.

### Five areas recurred

<img src="field.png" width="640" alt="Seven selected cells sorted north to south. Five exceeded the 10 percent miss threshold again.">

All seven selected squares had enough traffic for a second test. Five again had at least 10% misses. Four formed two adjacent pairs. The largest rate appeared in the same cell both days, 5 km west and 1 km north of the grid origin. It fell from 15 of 24 to 46 of 96. The peak rate exceeded all 999 rotated peaks on each day. Route bends and differences in speed are plausible explanations. These results cannot identify a local sensor fault.

### The choice of comparison matters

No recent peer qualified on January 1. On January 2, 239 of 408 matched errors pointed in broadly similar directions. Subtracting the peer error increased the mean squared standardized distance from 1.256 to 2.035.

For prior-day route matches, 1,091 of 1,645 pairs aligned. Subtraction reduced the same measure from 1.927 to 1.732, about 10%. Each comparison uses its own matched reports. Test both methods on common reports before ranking them. Use the original error alongside any corrected signal.

### Follow-up supports changed motion

The latest velocity was closer on both subsequent reports for 25 of 27 events on January 1 and 53 of 56 on January 2. Across the two days it won 78 of 83 alert cases (94%) and 4,406 of 6,376 complete below-threshold cases (69%). These percentages describe path agreement. They cannot establish turn detection accuracy.

## How to read the experiment

A miss means that the next AIS position falls outside the Kalman filter's 95% forecast circle. A change means the Bayesian detector found evidence of a new pattern in the signed forecast errors. Either can occur without the other.

### Reproduce the comparison

1. Complete the [January 1 setup](../README.md#rebuild-the-historical-experiment).
2. Download the second [NOAA archive](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_02.zip -o output/AIS_2023_01_02.zip`.
3. Run `uv run --locked python field.py`.
4. Run `uv run --locked python field_figure.py`.
5. Run `uv run --locked python -m unittest -q`.

[Study code](../field.py) · [Run log](field.txt) · [Cell counts](cells.csv)

### Selection and timing

Apply the January 1 filters and motion parameters separately to each UTC day. Restart the filter and both detectors at segment boundaries. Classify a forecast as moving if the last two positions imply a speed of at least 1 m/s. The screening rules use complete segments. This is a retrospective study.

### Spatial test

Use 2 km squares with a grid corner at 40.64° N, 74.10° W. Assign each report to its observed location. Count a cell only if it contains at least 20 forecasts from at least two segments. Segments can belong to the same vessel.

Select cells with a miss rate of at least 10% on January 1. Check these same cells on January 2. Count pairs of recurring cells that share an edge. The chart gives misses divided by forecasts. A cell with low support remains unclassified.

For each day, compare the highest tested cell rate with 999 random rotations of the miss sequence within each segment. Use seed 2023. A rotation keeps the number and runs of misses on a circular track while changing their positions along the route. The reported p-value counts rotations with an equal or higher peak, adds one and divides by 1,000. It tests the maximum across the selected cells. It gives no individual cell a significance label. Speed changes and route geometry can violate the assumption that these rotations are interchangeable.

Two days can show recurrence. [Emerging Hot Spot Analysis](https://pro.arcgis.com/en/pro-app/3.5/tool-reference/space-time-pattern-mining/learnmoreemerging.htm) uses local Getis–Ord Gi* statistics and a Mann–Kendall trend test. A longer series with repeated traffic in each location is needed to assess trends.

### Vessel comparisons

At each report time, compare the target's predicted position with the latest forecast on each overlapping track. Use reports at or before the target time. Allow a delay of up to 120 seconds. Both tracks must be moving. Select the nearest eligible neighbor within 3 km whose velocity vector differs by at most 2 m/s. The comparison uses the error after each report arrives.

Separately, match each moving January 2 forecast with the closest moving January 1 forecast within 500 m. Limit the velocity difference to 1 m/s. These route matches can reuse a report or include the same vessel on both days. Count an alignment when the signed error vectors have a positive dot product. Compare the mean squared length of the standardized error before and after subtracting the matched error. Subtraction can add noise.

### Two more reports

Start an event when either axis reaches 50% recent-change probability after both were below 50%. Count each uninterrupted run once. The threshold selects review cases. It has no calibrated false alarm rate.

From the position immediately before the alert, extend the previous velocity and the velocity measured over the alert interval. Compare both paths with the next two reports at their actual times. A path wins if it is closer on both reports. Record ties and split decisions as mixed. Exclude incomplete pairs from percentages.

Repeat the test for every below-threshold report. These windows can overlap. The new velocity uses one more report than the old velocity. A win can reflect noise reduction, acceleration or a turn. Neither the alert nor the follow-up supplies an independent maneuver label.
