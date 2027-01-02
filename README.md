# AIS tracking and change detection

**When does context help us recognize a real change, and when does it hide one?**

A vessel turns with its neighbors. Another vessel turns alone. A detector that subtracts the movement of the group can give very different answers to those two events. This project studies which alerts that adjustment removes. The companion County Shifts study asks what happens when a regional warning changes the prior probability of a local event.

[Start with the illustrated introduction](docs/introduction.md) · [Working paper (PDF)](docs/change-paper.pdf) · [Literature review](docs/literature-review.md) · [Research proposal (PDF)](docs/change-proposal.pdf) · [Statistical supplement](docs/uncertainty.md) · [Study power](docs/study-power.md) · [Proposed test protocol](docs/change-protocol.md) · [Evidence and reproduction](docs/research.md)

<img src="docs/paired-decisions.png" width="640" alt="Peer subtraction removed 229 alerts in 500 group-turn trials and added two. A regional prior removed 128 isolated-change alerts in 2,000 trials.">

In the vessel simulation, the individual detector issued 245 alerts in 500 group-turn trials. Peer subtraction removed 229 of those alerts and added two. In a separate county simulation, the regional prior removed 128 detections of isolated changes and added none. The experiments use different decisions and time scales.

**Research status.** The pilot measures decisions on known simulated events. In the [matched calibration experiment](docs/matched-trial.md), all three detectors met the quiet alert tolerance. Across six fits at noise correlation 0.5, the combined detector gained 11.33 percentage points on isolated vessel turns and lost 5.92 points on coordinated turns. The county results showed the same trade-off. The [paired bootstrap](docs/uncertainty.pdf) uses the first fit and includes threshold uncertainty. All eight coordinated intervals fell below the proposed two-point loss limit. Confirmation remains on hold. The historical AIS and economic records do not supply independent event labels. The forecasting studies remain available as supporting evidence.

[The five-ship experiment](https://thunderheadxpler.blogspot.com/2026/12/did-ship-turn-or-did-i-move-dots.html) shows why a shared position error and a coordinated turn can produce the same alerts.

## Which vessel changed?

At noise correlation 0.8, the combined detector flagged 67.11% of vessels that turned alone. It also flagged 66.12% of vessels that kept their course when all four peers turned. The [chart comparison and replay](docs/chart-trial.md) explains why a detector can identify disagreement and still flag the wrong vessel.

On a fresh synthetic panel at the same correlation, a [three-update target check](docs/target-trial.md) reduced false alerts on unchanged vessels from 65.88% to 12.42%. It detected 67.86% of isolated turns. It still missed more coordinated turns than the individual detector.

The [participation and timing study](docs/stagger.md) held peer turns fixed in both histories. At correlation 0.8, when all four peers turned together, the checked rule flagged 5.15% of turning targets and 12.50% of unchanged targets. With peer turns 20 seconds later, those rates were 55.17% and 11.82%.

The [report delivery study](docs/delivery.md) tested late and missing vessel reports. At correlation 0.8, reusing ten-second-old peer reports raised the quiet alert rate for G to 308 times the budget. Matching timestamps after a peer gap still gave 31 times the budget. [PDF](docs/delivery.pdf) · [Results](docs/delivery.csv)

The [recovery trial](docs/recovery.md) tested when to resume peer decisions after three missing reports. At correlations 0.5 and 0.8, every return to peer scoring within the minute exceeded the quiet alert tolerance. [PDF](docs/recovery.pdf) · [Results](docs/recovery.csv)

The [five-minute follow-up](docs/persistence.md) compared retained scores with a detector reset. Resetting helped after some gaps and hindered recovery after others. Even with uninterrupted reports, the individual detector exceeded its quiet budget by 21–23% in minute five. [PDF](docs/persistence.pdf) · [Results](docs/persistence.csv)

The [history-length study](docs/stability.md) traced the change in quiet alerts to both detector history and motion initialization. With 90 prior reports, C averaged 0.132 new alerts per vessel-hour against a budget of 0.10. Neither new fixed threshold passed at all six ages. [PDF](docs/stability.pdf) · [Results](docs/stability.csv)

The [rolling-window test](docs/rolling.md) kept 30 reports. It met the quiet alert budget for 11 consecutive minutes. It detected 0.34 to 1.09 percentage points fewer turns than the full-history controls. [PDF](docs/rolling.pdf) · [Quiet rates](docs/rolling.csv) · [Paired events](docs/rolling-events.csv)

The [rolling peer study](docs/rolling-context.md) passed all 99 quiet checks. Both peer rules lost more than two percentage points of coordinated detection at every test age and correlation. At correlation 0.8 after 90 reports, G flagged 12.16% of unchanged targets when peers turned and 5.60% of targets turning with them. [PDF](docs/rolling-context.pdf) · [Quiet rates](docs/rolling-context.csv) · [Paired events](docs/rolling-context-events.csv)

## When does peer subtraction help?

The [mathematical supplement](docs/signal-loss.md) derives the balance between shared noise and shared movement. With four equally weighted peers, full subtraction improves an isolated standardized shift when quiet error correlation exceeds 0.20. If two peers also change, the required correlation exceeds 0.80. This is an analytical benchmark for the proposed sequential study.

[Technical note (PDF)](docs/signal-loss.pdf) · [Numerical examples](docs/signal-loss.csv) · [Reproduction steps](docs/research.md#reproduce-the-analytical-grid)

## Select a task

| Task | Instructions | Required data |
|---|---|---|
| Reproduce the paired decisions | [Pilot analysis](docs/research.md#reproduce-the-paired-analysis) | Original simulation code |
| Run a simulation | [Run the simulated trial](#run-the-simulated-trial) | None |
| Inspect a recorded track | [Use the offline replay](#new-york-harbor-replay) | Included HTML file |
| Process a sequence of positions | [Run the tracker example](docs/engine.md#run-a-small-example) | Included example |
| Prepare historical reports | [Prepare the data](docs/data.md) | Source files for the selected study |
| Calculate course from consecutive positions | [Clean Miami reports with DuckDB](docs/data.md#calculate-course-from-miami-positions) | January 2009 Miami geodatabase |
| Forecast the next report | [Replay February 10](docs/engine.md#reproduce-the-archive-replay) | Route history, calibration data, channel map and test archive |
| Export five positions per segment | [Run the archive example](docs/horizons.md#run-the-archive-example) | New York history, channel map and February tables |
| Check the calculations | [Review the verification results](docs/audit.md) | Included reports |

## Run the simulated trial

Use Python 3.12 and `uv`. The project uses NumPy for calculations and Matplotlib for figures. The simulation needs no network connection after installation.

1. Open a terminal in the repository root.
2. Install the locked dependencies with `uv sync --locked`.
3. Run the tests with `uv run --locked python -m unittest -q`.
4. Run the simulation with `uv run --locked python motion_trial.py`.
5. Compare the printed fractions with [the saved report](docs/tracking-trials.txt).

The first row identifies the four methods. A value of `0.490` in the `turn` row means that the method produced an alert in 245 of 500 trials. The [simulation table](#synthetic-positions) gives the same results as percentages.

### Rebuild the simulation figure

The following commands replace the saved report and figure. The figure program reads the report from disk.

1. Save the trial output with `uv run --locked python motion_trial.py > docs/tracking-trials.txt`.
2. Generate the chart with `uv run --locked python motion_figure.py`.
3. Inspect [the chart](docs/tracking.png).

## Forecasting studies and technical notes

This project uses Automatic Identification System (AIS) reports to forecast vessel positions. It compares the forecast with each new report. It also detects changes in the pattern of forecast errors.

**Use this project for offline research only.** The reports give measured positions. The true positions are unknown. A change alert cannot identify the cause of a change or establish vessel intent.

<img src="docs/horizons.png" width="640" alt="Mean position error increases with forecast time. At five minutes the route forecast has a mean error of 153.73 m. Straight motion has a mean error of 255.31 m.">

In New York Harbor, the route forecast reduced the mean five-minute error by 101.58 m. The test used 8,278 windows from February 14–16, 2023. The five-minute circle contained 95.53% of the reference positions. The [forecast guide](docs/horizons.md) gives the results for each minute.

## Nine-port validation

The [January 2020 study](docs/nine-ports.md) compares seven methods on 23,828 forecast windows. Historical routes reduced mean five-minute error from 289.50 m to 148.76 m. Seattle favored Kalman motion. The radius rule that compared reported and calculated course gave 95.06% coverage across all ports. Coverage fell to 88.2% on starts without a route match.

<img src="docs/nine-ports.png" width="640" alt="Five-minute route error was lower than straight motion in eight ports. New Orleans had the largest reduction.">

[Reproduce the study](docs/nine-ports.md#reproduce-the-study) · [Compare radius rules](docs/nine-ports.md#compare-the-seven-methods) · [Inspect alert timing](docs/nine-ports.md#evaluate-changes-in-motion)

## Select a forecast

| Property | Next report | Fixed time |
|---|---|---|
| Question | Where will the vessel be at a specified report time? | Where will the vessel be in one to five minutes? |
| Input | Current filter state and requested time | Last two accepted positions and their times |
| Method | Kalman forecast with an optional route correction | Historical routes with a straight motion fallback |
| Uncertainty | Standard deviation times a fitted scale | Separate error percentile for each lead time |
| Reference | Next reported position | Position interpolated from later reports |
| Entry point | `track.forecast(time)` | `track.paths()` |

The tracker uses seconds for time and meters for distance. Each position contains the east coordinate first and the north coordinate second. A **fix** is a position with a time. A **segment** is a sequence of fixes for one vessel. A **window** is the part of a segment used to evaluate one forecast.

### Read the tracker output

<img src="docs/engine-timeline.png" width="640" alt="The position error decreases at the start of the window. The probability of a recent change along the course remains above 0.5.">

The upper plot compares the position error with the forecast radius. The lower plot shows the probability of a recent change along and across the course. These quantities answer different questions. A report can fall inside the circle while the detector still shows a recent change.

At 50,317 seconds after midnight on February 10, the raw error was 37.99 m. The route correction reduced the error to 14.74 m. The radius was 134.24 m. The probability of a recent change along the course was 0.762. It had already crossed the threshold during the first three updates. This report did not start a new alert.

See [the tracker guide](docs/engine.md) for the calculation order, the reset rules and the fitted settings.

## Compare the studies

Each row links to the method, sample dates, limitations and reproduction steps. The studies use different samples. Compare methods within the same sample.

| Study | Main result |
|---|---|
| [New York Harbor, January 1–2](docs/field.md) | Five of seven selected cells had a high miss rate on both days. |
| [Route correction, January 1–5](docs/mppi.md) | Mean error fell from 25.75 m to 19.61 m on 7,687 matched forecasts. |
| [Multiple routes, January 6–8](docs/paths.md) | The route correction reduced mean next-report error by 17%. |
| [Channel preference, January 9–11](docs/channels.md) | The mean path score improved from 80.11 m to 79.52 m. The score increased for the 199 exit windows. |
| [Heading and forecast radius, February 14–16, 2023](docs/direction-radius.md) | Local radii based on heading and course reduced five-minute quantile loss in all four ports across 65,109 windows. |
| [Miami direction comparison, January 9–11, 2009](docs/direction.md) | A heading and course difference of at least 5° identified windows with 50% higher mean five-minute error. |
| [Regional comparison](docs/regions.md) | Route history helped in New York, Los Angeles and Houston. Straight motion gave the lowest five-minute score in Miami. |
| [Daily calibration](docs/policy.md) | Daily updates moved coverage closer to 95% in all four regions. |
| [Miami investigation](docs/february.md) | Large errors remained more frequent in Miami after matching vessels, report intervals and locations. |
| [Alert interpretation and validation](docs/attribution.md) | The previous error improved the radius score in all 12 region-day comparisons. |
| [Integrated tracker, February 10](docs/engine.md#evaluate-february-10) | Route history reduced mean error from 23.71 m to 21.38 m. Coverage was 93.20%. |
| [Channel exits, February 11–13](docs/departures.md) | An exit followed 12 of 48 alerts with a predicted exit and 4 of 487 alerts without one. |
| [Spatial validation, February 14–16](docs/spatial.md) | The baseline missed 2.6 to 3.2 times as often in areas with high predicted uncertainty. |
| [Fixed times, February 14–16](docs/horizons.md) | The route forecast reduced mean error at all five lead times. |
| [Order of a track, February 11–16](docs/unraveled.md) | Sliced transport needs the order of the positions to separate opposite courses. A position by position comparison was as good. |
| [Two weeks of traffic, February 1–14](docs/weeks.md) | No port showed a clear change. Grid counts with course found planted changes better than sliced transport. |
| [Similar past tracks, February 14–16 and 20–26](docs/similar.md) | They beat the route forecast in Houston, also for new ships. In Miami the gain came from few known ships. |

### Interpret the scores

- **Position error** is the distance between the forecast center and the reference position. A smaller value indicates a closer forecast.
- **Coverage** is the fraction of reference positions inside or on the forecast circle. The target is 95%. A larger radius can increase coverage.
- **Quantile loss** measures the cost of a radius that is too small or too large. At the 95% target, a 1 m shortfall costs 0.95 m. A 1 m excess costs 0.05 m.
- **Energy score** measures the accuracy and spread of a set of forecast paths. Lower scores are better. The [path study](docs/paths.md) gives the calculation.

## New York Harbor replay

[Open the offline replay](docs/harbor.html) in a browser. The file contains the map and the reports.

<img src="docs/harbor.png" width="640" alt="New York Harbor track, next position forecast and separate east and north change probabilities">

1. Select a track.
2. Click a peak in the probability chart.
3. Compare the observed position with the forecast circle.
4. Press **Play** to inspect subsequent reports.

The replay starts at the highest change probability on either axis. The dashed track shows later reports for context. The filter only uses earlier positions to predict the next report at its recorded time. The detail view centers on that forecast. Its scale changes with the error and the circle radius. Playback advances one report per frame.

### What the historical data showed

On 1 January 2023, nine qualifying segments supplied 2,396 reports. Two reports per segment initialized the filter. The median forecast interval was 70 seconds.

| Forecast | Median distance error | Root mean square distance error |
|---|---:|---:|
| Velocity from the last two positions | 9.23 m | 27.94 m |
| Kalman filter | 9.59 m | 28.42 m |

**The simpler forecast had a small advantage on this sample.** The Kalman filter also supplied a forecast circle. It contained 94.91% of the 2,378 next reports. Its nominal 95% radius is `SD × √(−2 ln 0.05)` for two independent Gaussian axes. This measures agreement with the reported position. True position is unknown.

The [path detector](model.py) scored −1.1042 per axis, compared with −1.2083 for the independent detector. Each score is the mean log density assigned to the next standardized error before the detector saw it. Higher is better. The path model predicted the error distribution better here. It did not feed corrections back into the Kalman filter. The change probabilities use the new report. They describe changes in the error pattern on each axis. We have no independent turn labels.

### How one report changed the result

The first run included a position about 18.4 km east of its neighbors. The implied speed exceeded 100 m/s in both directions. With this segment, the Kalman root mean square error was 998.53 m across 2,856 forecasts. The two-position forecast scored 836.14 m. The cause of the jump is unknown.

The revised procedure starts a new segment when the speed exceeds 20 m/s. The remaining parts of that segment failed the movement or length checks. This removed 478 forecasts, including many small errors. The Kalman median rose from 7.20 m to 9.59 m. The comparison shows how much the selection rule matters. The screened results describe this sample only. The speed rule uses the arriving position and excludes that crossing from scoring.

### Data and processing

[NOAA AIS archive](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) → [track preparation](harbor.py) → [Kalman forecast](tracking.py) → [path detector](model.py) → [results](docs/harbor-results.txt) and [replay](docs/harbor.html).

- The window spans 40.48–40.80° N and 74.30–73.90° W. The [US Coast Guard guide](https://navcen.uscg.gov/sites/default/files/pdf/AIS/USCG_Encoding_Guide_7_1_26.pdf) describes ship types 70–79 for cargo and 80–89 for tankers.
- The script groups reports by vessel identifier. It keeps the first eligible report at each second. It sorts each group by UTC time. It converts coordinates to approximate local meters from 40.64° N, 74.10° W.
- A gap above 300 seconds or a speed above 20 m/s starts a new segment. Each segment needs 30 reports and at least one position 1 km from its start. These checks use the complete track. Longer segments contribute more forecasts.
- Both detectors restart with each segment. The filter keeps the synthetic settings of σ = 5 m and q = 0.002 m²/s³. The field experiment uses individual tracks. The simulated peer comparison requires synchronized observations.
- [Census county outlines](https://www.census.gov/geographies/mapping-files/2023/geo/carto-boundary-file.html) give geographic context. They are too coarse for navigation. The replay omits vessel identifiers and names. Public tracks can still be matched by time and position.

### Rebuild the historical experiment

Run each command in the project directory. Keep the raw files in the ignored output directory.

1. Install dependencies with `uv sync --locked`.
2. Create the directory with `mkdir -p output`.
3. Download the reports with `curl -fL https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_01.zip -o output/AIS_2023_01_01.zip`.
4. Download the outlines with `curl -fL https://www2.census.gov/geo/tiger/GENZ2023/kml/cb_2023_us_county_500k.zip -o output/counties.zip`.
5. Run the harbor study with `uv run --locked python harbor.py`.
6. Print the original comparison with `uv run --locked python harbor.py --no-speed-check`.

## Synthetic peer experiment

<img src="docs/tracking.png" width="640" alt="Subtracting peer errors reduces alerts for a shared position error from 68.6 to 3.6 percent. It also reduces alerts for a real group turn from 49.0 to 3.6 percent.">

**Keep two signals.** The first asks whether the object departed from its own predicted course. The second asks whether it departed from the movement of comparable objects. A shared change can be a measurement error or real motion. The relative signal alone cannot distinguish the two.

| Individual signal | Relative signal | What to investigate |
|---|---|---|
| High | High | A local maneuver, a bad fix or a wrong track assignment |
| High | Low | A common turn, shared coordinate error or current |
| Low | High | An asset that stayed still while its peers moved |
| Low | Low | No strong evidence of a change on the measured axis |

These are investigation prompts. The signals share observations. Multiplying their probabilities would count evidence twice.

## Motion model

The [Kalman filter](tracking.py) estimates east and north positions and velocities. The [Bayesian change-point detector](model.py) tests whether the pattern of signed forecast errors has changed.

The first two observations initialize position and velocity. Between reports the motion model predicts constant velocity. For an interval d, each axis has process covariance `q × [[d³/3, d²/2], [d²/2, d]]`. Measurement variance is σ² per axis. The model assumes independent axes and identical noise scales. It keeps the covariance between position and velocity. Forecast uncertainty grows over a gap. Missing reports do not count as observed errors.

The detector receives the signed error before the filter corrects the position. It uses the variance-preserving path model with correlations −0.5, 0 and +0.5. The independent control fixes correlation at zero. Both measure a break within the last three **received updates**. The prior is 1/36 per report. The motion filter uses elapsed time. The detector still measures time in observations. A long gap can carry stale evidence into the next decision.

## Synthetic positions

Five vessels travel east at 4 m/s. Each reports every 10 seconds. Their north coordinates differ by 100 m. Each position has independent Gaussian noise with SD 5 m per axis. The filter uses q = 0.002 m²/s³. North is the initial cross-track axis. This test does not decode AIS messages.

The [trial](motion_trial.py) uses 30 initial reports. A turn changes the heading by 12° at constant speed. A jump moves one fix north by 20 m. A shared bias moves all subsequent reports north by 20 m. A gap removes four reports from every vessel. The first return follows a 50-second interval. The six-report scoring window starts at the first available report after the event. No alert can occur during the gap.

For four synchronized peers the relative input is `(z_target − mean(z_peers)) / √(1 + 1/4)`. The scaling gives unit variance for independent unit-variance errors. Real peers can share noise. Estimate that covariance before applying the same scale to field data.

Each method uses its own 95th percentile of the maximum score over six steady reports. Calibration uses 500 trials with seed 501. Evaluation uses 500 fresh trials with seed 502. Each scenario uses the same random errors within a trial. The table gives the percentage of trials with at least one alert.

| Scenario | Single absolute error | Independent detector | Path detector | Relative path |
|---|---:|---:|---:|---:|
| Steady | 4.4 | 3.4 | 3.6 | 3.6 |
| One turn | 40.6 | 63.0 | 49.0 | 41.4 |
| One bad fix | 76.2 | 79.0 | 71.4 | 58.8 |
| Shared bias | 73.0 | 80.0 | 68.6 | 3.6 |
| Group turn | 40.6 | 63.0 | 49.0 | 3.6 |
| Gap, steady | 5.0 | 3.4 | 2.2 | 3.4 |
| Turn during gap | 65.0 | 65.4 | 50.8 | 38.0 |

[Recorded results](docs/tracking-trials.txt). The independent detector found more turns than the path model. Every method alerted more often for one bad fix than for one turn. A break alert is a poor substitute for a maneuver label. Exact cancellation of common movement follows from the identical linear filters, synchronized reports and identical imposed shifts. It is a useful control.

## Further research

The [research plan](docs/research.md) identifies the evidence needed to distinguish a shared measurement error from a real change in vessel motion. Independent acquisition times and verified maneuver labels would help test these explanations.
