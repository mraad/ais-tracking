# Forecast the next five vessel positions

[Program](../horizons.py) · [Test results](horizons.txt) · [Tracker](engine.md) · [Tests](../test_horizons.py)

The route forecast reduced mean position error at all five horizons in New York Harbor. Five minutes ahead, mean error fell from 255.31 m to 153.73 m. The comparison uses 8,278 complete moving windows on February 14–16, 2023.

<img src="horizons.png" width="640" alt="The gap between straight motion and the route forecast grows with lead time.">

| Minutes ahead | Straight motion | Route forecast | Radius for 95% target | Observed coverage |
|---:|---:|---:|---:|---:|
| 1 | 27.41 m | 22.17 m | 50.53 m | 95.57% |
| 2 | 66.38 m | 48.13 m | 114.07 m | 95.61% |
| 3 | 118.44 m | 77.95 m | 197.26 m | 95.68% |
| 4 | 181.89 m | 111.77 m | 293.57 m | 95.54% |
| 5 | 255.31 m | 153.73 m | 402.33 m | 95.53% |

The routes come from February 1–10, 2023. An earlier version used January 1–5, 2020 and had a five-minute mean error of 166.88 m. The [comparison of histories](similar.md) covers four ports. The [tracker replay](engine.md), [channel exits](departures.md) and [direction studies](direction-radius.md) keep the 2020 routes, so their published results do not change. The tracker replay tests February 10, which is inside the new history.

## How to use the forecast

The forecast uses the last two accepted fixes. It does not need the next report time. The [existing tracker](engine.md#generate-five-minute-paths) matches the measured velocity and position to historical routes. The planner uses a soft channel preference where available. It falls back to free MPPI or straight motion. The alert release rule stays disabled.

Create the tracker with `horizons.update_routes(replay_engine.fit())` to get the settings of this page. For a tracker that has already received the latest fix, use this code.

```python
from horizons import centers
from paths import MINUTES

proposal = track.paths()
positions = centers(proposal)
if positions is not None:
    for lead, point in zip(MINUTES, positions):
        print(track.time + lead, *point)
```

Each center is a branch-weighted mean. It can lie between routes. Use the original branches to examine alternatives. A missing result means the latest interval exceeded 120 seconds or speed was below 1 m/s.

## Run the archive example

1. Complete the [New York archive preparation](engine.md#reproduce-the-archive-replay) through the channel download.
2. Prepare the [February daily tables](spatial.md#reproduce-the-comparison) through February 16.
3. Run `uv run --locked python horizons.py`.
4. Run `uv run --locked python horizons_figure.py`.
5. Open `output/ais-forecasts.csv`.

## Read the forecast CSV

The February 16 export contains 55 rows. Each of 11 eligible segments contributes five rows. The program writes the rows in order of increasing lead time within each segment.

| Field | Meaning |
|---|---|
| `segment` | Local segment index for this day. Skipped segments can leave gaps in the sequence. |
| `start_second` | Time of the last accepted fix in seconds after midnight UTC. |
| `lead_s` | Seconds from the last fix to the forecast position. Values are 60, 120, 180, 240 and 300. |
| `east_m`, `north_m` | Forecast center in meters from 74.10° W, 40.64° N. Negative values indicate west or south. |
| `radius95_m` | Radius in meters for this lead time. The target coverage is 95%. |
| `longitude`, `latitude` | Approximate geographic coordinates in degrees. |
| `method` | `straight` for constant velocity, `mppi` for the free route plan or `channel` for the channel plan. |
| `support` | Number of matching historical segments. The selection rule can reject a route even when support is positive. |

### Calculate the forecast time

The first row in the reference export has segment index 4. Its last fix occurred at second 77,964. The lead time is 60 s.

1. Add the lead time to the start time. The result is 78,024 s.
2. Convert the result to UTC. The forecast time is 21:40:24 on February 16, 2023.

The forecast center is 16,913.23 m east and 17,573.45 m south of the origin. The radius is 50.53 m. The method is `straight`. No historical segment matched this start.

If the sum reaches 86,400 s, the forecast falls on the next UTC day. The CSV has no date field. Keep the archive date with the export.

## Evaluate uncertainty

The script recovers observed positions from the daily table using the raw forecast plus its signed error. The table omits the first two fixes. The first scored start is the fourth fix. The evaluator checks [the interpolation and gap rules](engine.md#five-minute-results) before planning a route. Across February 11–16, 89 of 16,778 moving starts with enough remaining time failed the gap check. The tracker sees only the last two fixes at each start. Later fixes determine which windows can be scored and supply the reference positions. The same starts supply both model errors at all five horizons.

The program estimates the 95th percentile of route forecast distance error separately at each horizon on 8,411 earlier windows from February 11–13. The circles apply to single positions. They do not enclose 95% of complete paths. Coverage was slightly above target at all horizons. February 11–13 also selects which route matches to trust, so these days are not fully independent of the forecast.

The windows overlap. The forecast dates appeared in earlier spatial research. These are historical checks. The 55 terminal projections have no subsequent positions within their segments. They are examples of unscored forecasts. Segment ends can coincide with gaps or departure from the study area. Avoid navigation use.
