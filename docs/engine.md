# How the AIS tracker forecasts vessel motion

[Project overview](../README.md) · [Tracker](../engine.py) · [Replay](../replay_engine.py) · [Recorded results](engine-results.txt) · [Tests](../test_engine.py)

An Automatic Identification System (AIS) report gives a vessel position at a specific time. The tracker uses earlier reports to answer three questions.

- Where should the next report fall at a given time?
- Has the pattern of position errors changed?
- Which paths could the vessel follow during the next five minutes?

**Keep the channel preference for this research baseline. Keep change alerts available for review.** On February 10, 2023, the alert rule removed the channel preference in 252 test windows. Only six of those windows contained an observed exit. The rule missed 47 of the 53 exit windows. It also increased the average path error score.

Use these results for offline research. The tracker cannot establish vessel intent, water depth, safe clearance or the cause of a change.

## Follow one report

A *fix* is one time and one position. A *segment* is a sequence of fixes for one vessel. A *window* starts at a fix and extends five minutes. Each segment has its own tracker. Trackers in the same region can share the fitted settings.

| When | Input | Operation | Output |
|---|---|---|---|
| Before replay | Completed days | Fit route history, error scales and path selection rules | Regional settings |
| At the second fix | First two positions and times | Estimate velocity | Initial Kalman state |
| Before reading the next position | Requested time and past state | Predict position | Raw center and standard deviation |
| Before reading the next position | Historical errors and last completed error | Correct the center and size the circle | Forecast center and radius |
| At the next fix | Observed position and raw forecast | Measure the error along and across the prior course | Two change probabilities |
| After scoring | Observed position | Update the Kalman state and the last measured velocity | State for the next report |
| At the new position | Measured velocity, earlier routes and channel grid | Generate five-minute paths | Positions and branch weights |
| During evaluation only | Later reports | Interpolate observed positions | Five reference points |

The replay knows the time of the next report. It withholds its position until scoring. It does not predict the arrival time. The segment filter uses the full track to select the study sample. A live system cannot know in advance which segments will pass that filter.

## Read a real example

<img src="engine-timeline.png" width="640" alt="At minute zero the corrected error falls to 14.7 meters. The along-course break probability remains above 0.5.">

The chart shows the first scored window in replay order where the experimental rule removed the channel preference. The vertical line marks the start of that window. The dashed line shows the radius around the corrected center. The lower panel starts when the motion and time checks first pass.

At second 50,317 of the archive day, the raw forecast missed by 37.99 m. The corrected forecast missed by 14.74 m. The circle radius was 134.24 m. The along-course probability was 0.762. The across-course probability was 0.404.

The detector had already crossed 0.5 during warm-up. This report had a high probability but no new alert onset. A recent break can remain probable after the current error decreases. The experimental rule used this high state. The alert counter counted only new onsets.

## Run a small example

This example needs Python 3.12 or later and uv. It uses invented positions in meters. It needs no AIS files, channel map or vessel identifiers.

1. Open a terminal in the `ais-tracking` folder.
2. Install the locked environment with `uv sync --locked`.
3. Run this example.

```sh
uv run --locked python - <<'PY'
import numpy as np
from engine import Settings, Tracker
from forecast_data import from_tracks

t = np.arange(12) * 60
xy = np.column_stack((2*t, 5*np.sin(t/60)))
day = from_tracks([(None, t, xy)])
settings = Settings.fit([day]*5, [day]*3)
track = Tracker(settings, 0, [0, 0], 60, [120, 0])
event = track.observe(120, [240, 15])
forecast = event.forecast
print("Center and radius", forecast.center, forecast.radius)
print("Error and onset", event.error, event.onset)
paths = track.paths()
print(paths.method, paths.free.shape, paths.weights)
PY
```

The example retrieves the forecast from the observation result. The tracker calculates that forecast before it updates the state with the new position. Call `track.forecast(120)` before `observe()` if you need the prediction in advance. Each explicit forecast call performs a separate calculation.

The example repeats one synthetic day to show the interface. These data cannot validate the model. The sample is too small to authorize route planning. Expect `straight (1, 5, 2) [1.]`. The five points represent 60, 120, 180, 240 and 300 seconds after the last fix.

## Use the tracker

### Input contract

Use one east/north coordinate frame for all positions, route history and map cells. Supply seconds on a continuous time axis. The daily replay uses seconds since midnight. Start a separate segment for each archive day.

| Call | Required input | Result |
|---|---|---|
| `Settings.fit(history_days, recent_days, grid=None)` | Five route days and three completed calibration days, oldest first | Shared settings |
| `Tracker(settings, t0, first, t1, second)` | Two time-ordered fixes | One independent state |
| `track.forecast(time)` | Future time up to 300 s ahead | A forecast without a state update |
| `track.observe(time, xy)` | New time and finite position pair | Evidence and a state update |
| `track.paths()` | Current state | Path alternatives or `None` |

The caller must associate each fix with the correct track. The tracker does not match detections to vessels. It rejects a nonpositive interval, a gap above 300 s or a measured speed above 20 m/s. A rejected transition leaves the last accepted state intact. Check a suspect fix before reuse. Start a new tracker after a confirmed discontinuity.

Use [from_tracks](../forecast_data.py) to create each daily table. Keep the rows for each segment together. The first two fixes initialize the filter. Each later fix supplies one row. The tracker reads the first ten columns. Extra metadata can follow them.

| Zero-based columns | Content | Unit |
|---|---|---|
| 0 | Time of the report being scored | s |
| 1 | Local segment number | Integer |
| 2–3 | Raw predicted east and north position | m |
| 4–5 | Velocity from the two previous fixes | m/s |
| 6 | Predicted standard deviation on each axis | m |
| 7–8 | Raw east and north errors divided by column 6 | Dimensionless |
| 9 | Error distance for constant measured velocity | m |

### Output contract

| Field | Meaning |
|---|---|
| `Forecast.raw`, `Forecast.center` | Kalman position and route-corrected position in meters |
| `Forecast.sd`, `Forecast.radius` | Per-axis standard deviation and calibrated circle radius in meters |
| `Forecast.matches` | Number of historical error rows used, from zero to five |
| `Evidence.forecast` | The forecast that the tracker used to score this fix |
| `Evidence.error` | Distance from the corrected center to the new fix in meters |
| `Evidence.z` | Raw standardized error in east/north order |
| `Evidence.probabilities` | Along-course and across-course break probabilities, or `None` after a reset |
| `Evidence.onset`, `Evidence.direction` | New alert flag and dominant error direction. Direction is absent between onsets. |
| `Paths.free`, `Paths.channel` | Absolute positions in meters with shape (branches, 5, 2). The channel array can be absent. |
| `Paths.weights` | Historical branch frequencies. They sum to one. |
| `Paths.support` | Number of distinct matching historical segments |
| `Paths.method` | `straight` or `mppi` |
| `Paths.released` | The experimental rule would use the free paths despite an available channel forecast. |

Use `paths.channel` when available for the channel baseline. Use `paths.free` otherwise. A missing path result means the motion or time check failed. A straight path means the check passed but route evidence was absent or insufficient.

## Calculate the next position

### Kalman filter

The [motion model](../tracking.py) maintains position and velocity on each axis. Both axes share a covariance matrix. The filter uses position noise standard deviation 5 m and white acceleration spectral density 0.002 m²/s³. For interval Δ in seconds, the transition and process covariance are

```text
F = [[1, Δ], [0, 1]]
Q = 0.002 × [[Δ³/3, Δ²/2], [Δ²/2, Δ]]
P_prior = F P Fᵀ + Q
sd = sqrt(P_prior[0,0] + 25)
z = (observed position − raw predicted position) / sd
```

The initial position is the second fix. The initial velocity is the displacement divided by elapsed time. The initial position and velocity share measurement error because both use the second fix. The filter retains that covariance. The Kalman update uses the raw error. A historical correction affects the reported center only.

### Route correction and radius

The [route search](../adaptive.py) uses the measured velocity from the last two fixes. At speeds below 1 m/s, the center stays at the Kalman position. For moving tracks, the search accepts past moving forecasts within 500 m of the raw forecast and within 1 m/s in velocity vector distance. It uses up to five nearest positions.

```text
center = raw + sd × mean(matched historical z)
radius = sd × fitted scale
```

An empty match set gives a zero correction. The [scale calculation](../february.py) uses the 95th percentile of corrected distance divided by sd. A large previous error means the length of the previous raw z vector reached 2. The first forecast in each segment uses the small-error group.

| Prior speed | Previous error below 2 | Previous error at least 2 |
|---|---:|---:|
| Below 1 m/s | 0.8681 | 0.9135 |
| At least 1 m/s | 1.8298 | 6.1010 |

Each group needs 100 completed forecasts. Smaller groups use the speed class alone. A sparse speed class uses all calibration rows. These scales apply to this replay. For example, a moving track with sd of 20 m receives a radius of 36.60 m after a small error or 122.02 m after a large error.

### Bayesian online change-point detection

The detector uses the prior measured course. Let u be its unit vector. The along-course input is the dot product of u and z. The across-course input is `u_east × z_north − u_north × z_east`. A positive across-course error points left of the prior course.

Each axis has a separate [Bayesian detector](../model.py). The detector keeps a probability for each possible segment start and correlation. It compares continuation with a new segment at each eligible report. The prior break probability is 1/36 per report. The score sums the posterior probability of a break within the last three updates. It excludes the initial segment.

The variance-preserving model uses a segment mean μ and correlation ρ from −0.5, 0 or 0.5.

```text
x[t] = μ + ρ (x[t−1] − μ) + sqrt(1 − ρ²) ε[t]
ε[t] ~ Normal(0, 1)
```

For a fixed mean and unit residual variance, the two independent variance terms sum to one. This preserves residual variance as correlation changes. At a break, a new mean has a standard normal prior. The first observation then has predictive variance 2. The model does not guarantee unit variance for real AIS errors.

Both the current and previous intervals must be at most 120 s. Prior speed must reach 1 m/s. A failed check resets both detectors. The first three eligible updates cannot issue an onset. A later transition from below 0.5 to at least 0.5 on the maximum of the two probabilities starts an alert. The larger absolute current error component supplies the direction. This direction can differ from the axis with the larger probability.

The [Miami study](attribution.md) used a different interval screen. Its receiver and heading results cannot identify the cause of a New York alert. This replay uses report counts, so three updates can cover different durations.

## Generate five-minute paths

The [path model](../paths.py) uses model predictive path integral sampling (MPPI) to forecast possible motion. It sends no commands to a vessel.

1. Find historical starts within 500 m and 1 m/s of the current measured state.
2. Retain the nearest example from each historical segment.
3. Group five-minute endpoints by signed lateral displacement at −150 m and +150 m.
4. Average the relative paths in each occupied group.
5. Assign each group its observed share of the matched segments.
6. Check the [selection rule](../policy.py) for the number of matched segments.
7. Generate candidate paths for each accepted group.
8. Compute a weighted mean of the control changes for each group.
9. Integrate each mean control sequence from the current position.

The support groups are one segment, two to four segments and five or more segments. A group needs at least 50 calibration windows. MPPI must beat straight motion on at least two calibration days and in the pooled sample. All three groups passed here. Zero matches always give straight motion.

The [control generator](../paths.py) supplies the same control changes to each study. For a start inside a channel, the planner integrates the candidate paths once. It calculates the free weights first. It then adds the channel penalty to the cost and calculates a second set of weights. Each set of weights produces its own final path.

Each candidate has five one-minute steps. The model adds heading and speed changes at each step. Speed cannot fall below zero. A fixed seed of 42 generates 256 random sequences and their opposites. Adjacent control perturbations use correlation 0.9 and noise multiplier √(1 − 0.9²). The marginal scales are 8° and 0.25 m/s. This second use of variance preservation smooths simulated controls. It is separate from the change detector.

The free cost is half the sum of squared distances to the group path divided by (100 m)². The rollout weight is proportional to exp(−cost). These weights combine controls within a branch. The historical frequencies combine branches for scoring.

The [channel grid](channels.md) contains 4,800 by 4,800 cells. Each cell spans 10 m. The channel calculation applies only to an MPPI start inside a mapped polygon. Each 15-second sample outside adds 0.25 to cost. A full minute outside adds one. The penalty permits a departure. The map includes 2026 revisions applied to 2023 traffic.

The [experimental release rule](../policy.py) drops that penalty when either probability stays at or above 0.5 after warm-up. It also applies on a fresh crossing after warm-up. The rule changes the choice between stored alternatives. It does not alter the Kalman state or branch frequencies.

## Evaluate February 10

The study area extends from 74.30° W to 73.90° W and from 40.48° N to 40.80° N. The local origin is 74.10° W, 40.64° N. The [projection](../harbor.py) uses 84,380 m per degree of longitude and 111,195 m per degree of latitude. Use a suitable local projection before transferring the code to another region.

| Input date | Role |
|---|---|
| January 1–2, 2020 | Historical next-report errors |
| January 1–5, 2020 | Historical five-minute paths |
| February 7–9, 2023 | Error scales and MPPI selection |
| February 10, 2023 | Evaluation only |

The [archive reader](../study_data.py) selects vessel type codes 70–89. It groups records by nine-digit vessel identifier. It keeps the first fix at each duplicate second. It sorts fixes by time. A gap above 300 s or a speed above 20 m/s splits a segment. A retained segment needs at least 30 fixes and a displacement of at least 1 km from its start at some point.

### Next-report results

The replay kept 52 segments. The route search matched 3,570 forecasts. The detector processed 4,053 updates and issued 129 onsets. Of these, 39 had a larger along-course error and 90 had a larger across-course error.

| Group | Forecasts | Mean raw error | Mean corrected error | Coverage | Mean radius |
|---|---:|---:|---:|---:|---:|
| All | 7,634 | 23.71 m | 21.38 m | 93.20% | 57.31 m |
| Slow | 3,576 | 12.87 m | 12.87 m | 92.48% | 54.38 m |
| Moving | 4,058 | 33.27 m | 28.87 m | 93.84% | 59.90 m |
| After a large error | 707 | 79.97 m | 65.60 m | 89.25% | 135.55 m |

Coverage is the fraction of fixes inside or on the corrected circle. The final row overlaps the speed groups. The overall mean distance fell by 9.85%. Coverage fell 1.80 percentage points short of the target. The largest shortfall occurred after a large error.

The [results file](engine-results.txt) also gives quantile loss in meters. Each meter of excess radius costs 0.05. Each meter beyond the radius costs 0.95. This score penalizes both excessively wide circles and missed fixes. Lower values indicate a better balance.

### Five-minute results

The first scored start is the fourth fix. This matches the earlier window study. The latest measured speed must reach 1 m/s. The previous interval and all intervals through the first fix at or beyond five minutes must be at most 120 s. The scorer interpolates a reference position at each minute. It discards incomplete windows.

| Forecast | Mean energy score | Mean endpoint error |
|---|---:|---:|
| Straight motion | 160.938 m | 264.254 m |
| Free MPPI with straight fallback | 110.289 m | 180.405 m |
| Channel preference when available | **109.441 m** | **179.431 m** |
| Remove the preference during high change probability | 109.548 m | 179.567 m |

All four rows use the same 3,880 windows. MPPI ran on 3,543 windows. The other 337 used straight motion. A channel forecast was available on 3,479 windows.

The distance between paths is the root mean square of their five position distances. The energy score is the weighted mean distance to the reference path minus half the weighted mean distance between pairs of forecast paths. Endpoint error measures the distance from the weighted mean final position to the final reference position. Lower values are better for both measures.

<img src="engine-channel.png" width="640" alt="Channel preference lowers mean energy score by 0.85 meters overall. It raises the score by 5.16 meters on observed exits.">

Negative values favor the channel preference. Groups overlap. An exit means at least one 15-second sample on the interpolated reference path fell outside the grid's channel polygons after a start inside. An exit can include a brief crossing or a map discrepancy.

The preference worsened the mean score on 53 exit windows. The free forecast beat the channel forecast on 88 of the 252 release windows. The release rule increased the overall score by 0.107 m. These overlapping windows share observations. The difference is descriptive. One day cannot establish that either rule will win on other days.

## Reproduce the archive replay

Use the project folder as the working directory. The full preparation needs uv, the DuckDB command-line program, curl and local storage for the archives. The Python environment contains NumPy and Matplotlib. The original 2020 input folder contains `AIS_2020_01_01.csv` through `AIS_2020_01_07.csv`. The preparation command reads all seven files. The engine uses the first five.

Skip a preparation step if the corresponding input already exists and matches the study. The preparation commands replace their derived files. Keep raw archives and derived tables under the ignored `output/` folder or on the source volume.

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Install the environment with `uv sync --locked`.
2. Confirm DuckDB availability with `duckdb --version`.
3. Prepare the local history with `uv run --locked python study_data.py csv "$AIS_CSV"`.
4. Download the four [NOAA daily archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_[07-10].zip' -o 'output/AIS_2023_02_#1.zip'`.
5. Prepare February 7 with `uv run --locked python study_data.py february 7`.
6. Prepare February 8 with `uv run --locked python study_data.py february 8`.
7. Prepare February 9 with `uv run --locked python study_data.py february 9`.
8. Download the USACE channel polygons with the [channel study command in step 3](channels.md#reproduce).
9. Check both source hashes with `shasum -a 256 output/channels.geojson output/AIS_2023_02_10.zip`.
10. Run the tests with `uv run --locked python -m unittest -q`.
11. Run the replay with `uv run --locked python replay_engine.py`.
12. Generate the figures with `uv run --locked python engine_figure.py`.
13. Compare the printed counts with the tables above.

The replay reads the February 10 ZIP directly. It does not need a February 10 calibration table.

| File | SHA-256 in this study |
|---|---|
| `channels.geojson` | `a6e9862dd3751da9090ffde35e58bd9b8864d5dcb859ff76f2793a26caf26353` |
| `AIS_2023_02_10.zip` | `d77321b0fcd7421099a8234005277c613ec9aeccfe0bffd279122cde47344d0a` |

### Inspect the output

The replay replaces `docs/engine-results.txt` and `output/engine.npz`. The figure script replaces the two PNG files in this guide. The local NumPy archive has no vessel identifiers. It contains the following arrays.

| Key | Column order |
|---|---|
| `fixes` | Moving flag, previous-large flag, raw distance, corrected distance, radius, match count, detector eligibility, onset, along-course onset |
| `paths` | MPPI flag, channel available, observed exit, release flag, then energy and endpoint pairs for straight, free, channel and release forecasts |
| `time` | Start second of the first scored release in replay order |
| `timeline` | Segment time, raw distance, corrected distance, radius, onset, along probability, across probability |

The last two keys require a scored release. If no release occurs, the figure script skips the timeline. Any previous timeline file remains on disk. The comparison chart marks empty groups with “No windows”. Missing detector probabilities appear as NaN. The timeline contains the whole example segment. The chart shows nine minutes on either side of the selected start.

### Resolve common problems

| Symptom | Check |
|---|---|
| Missing history file | Confirm that the 2020 source directory contains all seven daily CSV files. |
| Missing February table | Use the unpadded day number for the preparation command. |
| Empty or incomplete map | Check the GeoJSON response for a service error or transfer limit. |
| Different map hash | Record the new layer version before comparing scores. |
| Forecast exceeds the channel grid | Check the projection and grid extent. The grid extends 24 km from the origin on each axis. |
| No change probability | Check both report intervals and the prior speed. |
| No five-minute score | Check the remaining duration and gaps in the observed segment. |

## Decide what to test next

- **Circle coverage.** Compare the previous-error rule with a motion-only rule on more dates. Report coverage and quantile loss separately after large errors.
- **Channel exits.** Test distance to the channel edge and velocity toward that edge. Compute both from the current fix. Reserve later positions for scoring.
- **Spatial errors.** Map missed circles per eligible forecast. Compare repeated cells across days before fitting a spatial correction. The [earlier spatial study](field.md) found that direct subtraction of a nearby vessel's error increased error on its sample.
- **Uncertainty.** Resample complete vessel tracks or days when estimating score differences. Adjacent windows share most of their reference positions.

The current engine is an offline prototype. It keeps every possible detector start since the last reset. Memory grows with the length of that run. Long continuous feeds need a separate performance test. The project has no independent maneuver labels or time-matched channel survey for this replay.
