# Does the order of a track help sliced transport?

[Project overview](../README.md) · [Prepare the data](data.md)

**Exploratory study | Commercial traffic in three ports and all vessels in Miami | February 2023**

## Result

Sliced transport compares two sets of points and ignores their order. Two vessels in the same lane with opposite courses therefore look alike. Without the order, 32% to 46% of the similar past tracks it selected went the opposite way. With elapsed time as a third coordinate, 0.3% to 4.3% did.

The order cut the mean error of a 15-minute forecast by 34% to 87%. **It did not beat a simpler comparison.** Measuring the distance between the two tracks position by position gave the same error within 7 m in three ports, and an error 18 m lower in Miami.

![Mean error after 15 minutes in four ports. Sliced transport without order has the largest error in every port. Lifted by time, it matches the position by position comparison.](unraveled.png)

| Mean error after 15 minutes | New York | Los Angeles | Houston | Miami |
|---|---:|---:|---:|---:|
| Straight ahead | 1,359 m | 1,284 m | 1,145 m | **1,200 m** |
| Sliced, no order | 1,892 m | 1,744 m | 3,696 m | 2,454 m |
| Sliced, lifted by time | 830 m | 1,150 m | 488 m | 1,378 m |
| Sliced, lifted by distance sailed | **819 m** | 1,159 m | 484 m | 1,378 m |
| Position by position | 825 m | **1,149 m** | **482 m** | 1,360 m |
| Test windows / tracks | 1,581 / 187 | 637 / 172 | 4,864 / 362 | 6,376 / 905 |

In Miami, moving straight ahead was better than every comparison with past tracks. In Los Angeles, the 95% interval of the difference between straight ahead and position by position contains zero.

The [results file](unraveled.csv) also gives the median error, the share of opposite courses, and a 95% interval of the change against position by position. The interval resamples whole tracks.

## Method

The idea comes from a test on parcel outlines: walk along the shape from a fixed start, and use the walk as an extra dimension. A track already has a start and a direction.

1. Take a window of 35 minutes from a track, with one position per minute. A new window starts every 10 minutes. Windows with a report gap above 180 s are left out, as are vessels that moved less than 1 km in the first 20 minutes.
2. Compare the first 20 minutes with those of all windows from earlier days. Select the five most similar.
3. Forecast the next 15 minutes with the median movement of those five.
4. Measure the distance to the actual position.

**Lifted by time** adds 15 m per second of elapsed time as a third coordinate. **Lifted by distance** adds the distance sailed since the start of the window.

The lifts were compared on February 7–9, with February 1–6 as history. The table gives February 11–16, with February 1–9 as history.

## Limits

- Other studies in this project already used these February dates. They are not a fresh sample.
- The tables have no vessel identifiers. The same vessel can appear in the history and in the test, for example a ferry.
- Positions between reports are interpolated. The first position of a window can use the report just after it, which is still in the past. The last past position can use the next report, up to 180 s later, so the errors are slightly optimistic for all methods.
- The errors are not comparable with the [five-minute route forecast](horizons.md), which uses other windows.
- All tracks here have the same number of positions at the same times. Tracks with missing or irregular reports, where sliced transport needs no interpolation, were not tested.

## Reproduce

1. Prepare the February tables with the [data guide](data.md).
2. Run `uv run --with sliced-transport python unraveled.py test > docs/unraveled.csv`. It takes about 10 s and 2 GB. Use `dev` for February 7–9.
3. Run `uv run unraveled_figure.py`.
4. Run the tests with `uv run --with sliced-transport python -m unittest test_unraveled`. The full suite skips them without PST.
