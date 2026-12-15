# When should a forecast error surprise us?

**Research record and publication plan**

[Read the paper](change-paper.md) · [Paper PDF](change-paper.pdf) · [Read the proposal](change-proposal.md) · [Proposal PDF](change-proposal.pdf) · [Review the planned experiment](change-protocol.md)

## Primary question

Does geographic or peer information improve detection at a fixed false-alert budget without hiding isolated or coordinated changes?

The paper combines two pilot studies with a matched simulation. Context improved isolated detection at high correlation. The combined rule still lost coordinated detections at a common quiet budget. The combined detector has not passed a prospective test. Keep the forecast architecture fixed during the next study.

## Milestone 1. Mathematical foundation

[Derivation](signal-loss.md) · [Technical note PDF](signal-loss.pdf) · [Numerical grid](signal-loss.csv) · [Checks](../test_signal_loss.py)

The result compares quiet noise reduction with signal attenuation. With four independent peers, full subtraction reduces an isolated standardized shift to 89.44% of its original size. With four peers and quiet correlation 0.50, it increases an isolated standardized shift to 126.49%. If two of those peers share the change, it retains only 63.25% of the standardized shift.

<img src="signal-loss.png" width="640" alt="The correlation needed for full subtraction to help increases with the fraction of affected peers.">

### Reproduce the analytical grid

1. Open a terminal in the repository root.
2. Run `uv run --locked python -m unittest -q test_signal_loss test_paired_pilot`.
3. Generate the table with `uv run --locked python signal_loss.py`.
4. Generate the chart with `uv run --locked python signal_loss_figure.py`.

The [calculation](../signal_loss.py) writes one row for each peer count, affected count, quiet correlation and shift. The field `rho_equal` is the boundary. A value of 1 marks a singular endpoint. The field `gain` is the ratio of standardized shifts. Both power columns are probabilities between zero and one. The two-sided false-alert probability is 0.05 per observation.

The grid uses analytical probabilities. It contains no prospective test data. The next protocol must distinguish correlation between streams from correlation over time. The best partial weight in the note uses the true affected fraction. Keep that information out of online decisions.

## Milestone 2. Prospective design and power

The [design report](study-power.md) ([PDF](study-power.pdf)) sizes the [prospective experiment](change-protocol.md). It tests the planning assumptions with simulated counts. The comparison is the combined detector F against the individual detector C. The proposed sample is 64,000 paired episodes per event class per domain. The power target depends on the calibration error and the true effect.

Before registration, benchmark the full detector and threshold search on development data. Measure calibration variability. Check the practical cost of the two-point margins. Keep confirmation outcomes sealed.

## Milestone 3. Detector implementation and calibration

The [development report](development.md) ([PDF](development.pdf)) compares all six detectors across 20 threshold fits per domain. The combined detector lost 4.74 percentage points of coordinated detections for vessels and 4.59 points for counties. It also reduced fault alerts. These are descriptive differences on fixed synthetic panels. The small quiet samples did not reliably match the alert budgets.

Milestone 4 repeats the quiet checks at full development exposure. The original small-sample results remain available for comparison.

## Milestone 4. Shared noise and full calibration

[Development report](correlation-trial.md) · [PDF](correlation-trial.pdf) · [Decision counts](correlation-trial.csv) · [Study code](../correlation_trial.py)

All six independent threshold fits passed quiet verification for C and F at zero correlation in each domain. With correlated noise, the original peer scale suppressed quiet alerts. A scale estimated from local quiet data restored the rate for E. The rate for F often exceeded the budget. Keep these scale choices separate in the paper.

At correlation 0.5, local scaling gave E an isolated gain over C of 11.84 points for vessels and 20.68 points for counties. Common motion still canceled. F exceeded the two-point coordinated loss limit throughout the grid.

## Milestone 5. Matched quiet alert budgets

[Study report](matched-trial.md) · [PDF](matched-trial.pdf) · [Decision counts](matched-trial.csv) · [Study code](../correlation_trial.py)

Each method received a separate threshold at each noise correlation. All 144 thresholds met the quiet tolerance on independent verification histories. The zero-correlation results reproduced Milestone 4 exactly. The event histories were the same in both studies.

At correlation 0.5, F gained 11.33 percentage points for isolated vessel changes and 18.02 points for isolated county changes relative to C. It lost 5.92 and 9.12 points on coordinated changes. The two-point loss limit failed in every fit. Keep the conditional result in the paper. Do not advance F for a general benefit claim.

## Milestone 6. Uncertainty and manuscript revision

[Revised manuscript](change-paper.pdf) · [Statistical supplement](uncertainty.md) · [Supplement PDF](uncertainty.pdf) · [Interval table](uncertainty.csv) · [County fits](county-refits.csv) · [Boundary checks](boundary-check.csv)

The paired bootstrap refits thresholds and resamples episode IDs. Its point estimates use the first calibration split. Milestone 5 reports the mean of six fits. All eight coordinated intervals fell below the proposed two-point loss limit. The intervals are pointwise and conditional on the training scale.

In 60 additional calibration fits at each county correlation of concern, the standard deviation exceeded 0.25 points for both detection endpoints. Revise the power assumptions before planning confirmation under correlated noise. The known-boundary check uses a single update. Validate the sequential rule separately before registration.

## Literature review and novelty

[Scoping review](literature-review.md) · [PDF](literature-review.pdf) · [Search log](review-searches.csv) · [Screening](review-screening.csv) · [Evidence](review-evidence.csv)

The review retained 27 of 100 distinct records. Classical residual charts use the same standardized equal-weight input. A shared shift cancels by construction. The paper evaluates the effect on a designated target when the alert budget must cover two scores. Avoid claims of priority for the detector, cancellation or parallel testing.

## Milestone 7. Common-level charts and target attribution

[Report](chart-trial.md) · [PDF](chart-trial.pdf) · [Paired counts](chart-trial.csv) · [Trial](../chart_trial.py)

All 48 common-level and residual chart fits passed quiet verification. For coordinated C hits lost by F, restoring the lower threshold alone succeeded where separating C alone failed in 99.89% of vessel decisions and 98.80% of county decisions. These replay settings serve as diagnostics.

At correlation 0.8 the combined rule flagged 66.12% of unchanged vessels and 88.83% of unchanged counties when only their peers changed. Include that negative control in confirmation. Report group detection separately from correct target attribution. Keep the primary F versus C comparison fixed.

## Milestone 8. Target evidence and peer changes

[Study report](target-trial.md) · [PDF](target-trial.pdf) · [Original panel](target-trial.csv) · [Fresh panel and intervals](target-check.csv)

G uses the larger score only when the target has the larger absolute three-update error sum. All 48 thresholds passed quiet verification. On fresh development histories at correlation 0.8, G reduced peers-only alerts from 65.88% to 12.42% for vessels and from 89.47% to 27.94% for counties relative to F. The coordinated loss against C exceeded two points in every condition.

Preserve the primary test. Check partial participation and asynchronous changes before generalizing the attribution result. Set an operational tolerance for false local alerts when peers change.

## Milestone 9. Participation and timing

[Study report](stagger.md) · [PDF](stagger.pdf) · [Paired results](stagger.csv) · [Simulation](../stagger.py)

The new control keeps peer interventions identical in both histories. At correlation 0.8, adding a simultaneous target turn to four peer turns reduced the chance of an alert by 7.35 points under G. When those peers turned two updates later, adding the target turn increased it by 43.35 points. The model varies event timing. It still delivers observations on schedule.

The comparison with C matters. G exceeded F on separation in 142 of 144 grid conditions but exceeded C in only 52. Preserve the negative cases in the manuscript. Evaluate delayed reporting separately before interpreting timing effects on historical data.

## Milestone 10. Report delays and missing fixes

[Study report](delivery.md) · [PDF](delivery.pdf) · [Results](delivery.csv) · [Simulation](../delivery.py)

We held turn times fixed and changed report availability. At correlation 0.8, G flagged 91.52% of isolated turns when it reused older reports from four delayed peers. It also flagged 42.10% of quiet minutes. Requiring exact timestamps caused six individual decisions per minute in this condition.

After three missing peer fixes, even exact matches gave 31.07 times the quiet budget. Next, compare continued individual decisions with a fixed period of synchronized updates before peer scoring resumes. Verify quiet rates and report coverage before comparing event sensitivity.

## Milestone 11. Recovery after missing reports

[Study report](recovery.md) · [PDF](recovery.pdf) · [Results](recovery.csv) · [Simulation](../recovery.py)

After a peer gap, both F and G passed quiet verification immediately at zero correlation. At 0.2 they first passed at 50 seconds. At 0.5 and 0.8 only continued individual decisions passed. After a target gap, C failed the lower tolerance because the elapsed window included missed observations. We withheld event comparisons for these schedules.

The result limits the original claim. The conditions that made synchronized peer information most useful for isolated turns also produced the largest quiet rate increases after a gap. Measure recovery over a longer quiet period while preserving the original event deadline. Keep these development episodes out of confirmation.

## Milestone 12. Five minutes after reports resume

[Study report](persistence.md) · [PDF](persistence.pdf) · [Results](persistence.csv) · [Simulation](../persistence.py)

At correlation 0.8, G with retained history met the sustained quiet criterion from minute three after a target gap. It did not meet the criterion after a peer gap. Reset G met the criterion from minute four in both cases. The first minute after reset still produced more than 20 times the budget in both cases.

Even without a gap, the mean quiet rate for C reached 1.21 to 1.23 times budget in minute five. The earlier short-window results remain specific to their observation histories. Next, isolate the effect of history length on uninterrupted streams. Verify the frozen thresholds before any new event comparison. Keep the original response deadline.

## Milestone 13. Calibration across history lengths

[Study report](stability.md) · [PDF](stability.pdf) · [Results](stability.csv) · [Simulation](../stability.py)

All six original C thresholds passed after 30 reports. Each exceeded tolerance after 42, 54, 66, 78 and 90 reports. At 90 reports the mean quiet rate fell from 0.1318 to 0.1115 per hour when only the detector history was shortened. Restarting the motion filter as well reduced it to 0.1036.

A threshold fitted to mixed ages passed in aggregate and failed at 30 and 90 reports. A threshold fitted at 90 reports failed at the three shortest ages. Retain the original warm-up in the paper. Test continuous rolling decisions against uninterrupted controls before extending the claim to long streams.

## Milestone 14. Continuous rolling decisions

[Study report](rolling.md) · [PDF](rolling.pdf) · [Quiet rates](rolling.csv) · [Paired events](rolling-events.csv) · [Quiet simulation](../rolling.py) · [Event simulation](../rolling_events.py)

The 30-report rule passed in all 11 minutes with a single threshold. The full-history controls required separate calibration at each age for this comparison. All six turn differences favored full history. After 90 prior reports, rolling added 318 detections and lost 492 among 16,000 paired turns. The fault difference was +0.09 points with an interval that included zero.

Retain the original primary comparison. The rolling rule provides a stable individual baseline for further study. Before testing peer rules against it, specify an acceptable sensitivity loss. Reserve fresh histories for confirmation.

## Milestone 15. Peer context with continuous rolling decisions

[Report](rolling-context.md) · [PDF](rolling-context.pdf) · [Quiet rates](rolling-context.csv) · [Paired events](rolling-context-events.csv) · [Calibration](../rolling_context.py) · [Events](../rolling_context_events.py)

All nine threshold settings passed all 11 quiet minutes. At correlation 0.5 after 90 prior reports, F gained 11.21 points of isolated sensitivity and lost 5.91 points on coordinated turns. All 48 coordinated intervals for F and G fell below the proposed −2 point limit.

At correlation 0.8, G flagged fewer targets when all five turned than when only the four peers turned. This held at all six ages. Stable quiet rates did not resolve target attribution. Keep this negative result in the paper. Before confirmation, define an acceptable rate for false target alerts during peer changes and identify independent event labels.

## Original thesis

A forecast error has a history and a location. The sequence of earlier errors can change the probability we assign to the next observation. Geography can tell us where errors recur and which routes are plausible. The test that matters is whether this information helps us recognize a real change without hiding an isolated event.

## The idea to preserve

The Kalman filter gives us an expectation and a scale for the error. The Bayesian detector asks whether the sequence of signed errors has changed. The variance-preserving model lets us vary how strongly one error follows another while holding the residual variance fixed. That makes the order of observations a testable part of the forecast.

The map adds another expectation. Is this deviation common for this place, route or group of neighbors? Keep both the original error and the contextual estimate. When many objects move together, subtracting their shared movement can erase the event we want to find.

## Evidence worth carrying into the article

| Observation | Interpretation and limit |
|---|---|
| In the original County Shifts study, the path model improved average log density over the independent detector in all 49 state codes tested. | Error order helped probability forecasts. The Kalman estimate still led the original point comparison. See the companion project's `FINDINGS.md` and `VALIDATION.md`. |
| Under independent calibration, the local prior lost 6.40 percentage points on isolated changes and 0.60 points on arriving waves. | The earlier matched comparison used evaluation outcomes to set thresholds. Its 0.90-point gain for arriving waves and 5.40-point loss for isolated changes are descriptive. |
| In [New York Harbor](departures.md), a crossing followed 12 of 48 high-alert windows with a predicted exit and 4 of 487 without one. | The map helped interpret an alert. Half of those 48 windows contained an in-channel turn. The data cannot tell us what the crew intended. |
| The [spatial study](spatial.md) found 2.6 to 3.2 times as many baseline misses per forecast in high-uncertainty areas across three ports. | Forecast difficulty recurred geographically. A simple cell average beat kriging on mean loss in two ports. No trend passed the multiple-testing screen. |

The geographic forecast alone scored almost as well as geography plus the alert. The interval for the difference included zero. We have evidence for geographic context in crossing prediction. We still need evidence that combining all components improves anomaly detection.

## Blog outline

1. Select two counties with the same April unemployment rate and different May rates.
2. Disclose that the selection used the May results.
3. Use the county project's `docs/order.png` to show how error order affects the evidence for a change.
4. Show the [harbor crossing chart](departures.png) with the sample counts.
5. Explain how several overlapping windows can describe one event.
6. Compare an isolated county change with the [shared vessel turn](../README.md#synthetic-positions).
7. Identify the remaining question. When does a local adjustment hide a real change?

## What would justify a paper?

Freeze a common evaluation plan before inspecting new outcomes. Keep the two datasets and their units separate.

- Compare standardized forecast errors, independent Bayesian detection, variance-preserving path detection and path detection with geographic context.
- Inject isolated changes, shared changes and measurement errors into held-out histories. Include unchanged controls and routine channel turns.
- Set thresholds on separate calibration data. Match false-alert rates per county-month or vessel-hour within each domain.
- Score event detection, delay and missed isolated events. Count an event once. Report forecast accuracy and interval coverage separately.
- Reserve new dates and locations. Seek independent economic event records and verified vessel maneuvers before claiming real-world detection skill.

**Decision rule.** Report where the combined model helps and where it loses sensitivity. If the gains only concern forecast uncertainty, describe that narrower finding. A useful result can be a limit on when to trust context.


## Reproduce the paired analysis

The [analysis script](../paired_pilot.py) reruns the original generators. It compares each detector with the reference on the same noise realization. The [vessel table](ais-pairs.csv) contains 21 comparisons. The [county table](county-pairs.csv) contains 10. Each row partitions N into both, removed, added and neither. The last three columns give the change and its interval in percentage points.

| Source | Calibration | Evaluation | Original comparison |
|---|---|---|---|
| [Vessel simulation](../motion_trial.py) | Seed 501, 500 steady trials | Seed 502, 500 trials per scenario | [Recorded rates](tracking-trials.txt) |
| County Shifts, commit `a15a0bc55c2ada9ac007822f23d274f6564d580d` | Seed 271, 1,000 stopped waves | Seed 272, 2,000 trials per scenario | `confirmation.py` and `docs/confirmation.txt`, independent calibration section |

The comparison uses the original settings. No threshold was selected from the new paired tables. Each row uses a multinomial bootstrap over the four decision counts with seed 42. The intervals condition on the original calibration. Do not compare bootstrap draw numbers between rows.

### Vessel pilot

1. Open a terminal in the AIS repository.
2. Install the locked environment with `uv sync --locked`.
3. Create a local results directory with `mkdir -p output`.
4. Run `uv run --locked python paired_pilot.py ais > output/ais-pairs.csv`.
5. Compare the output with `diff -u docs/ais-pairs.csv output/ais-pairs.csv`.

### County pilot

Use a local County Shifts checkout that contains the specified commit. The following example assumes that the two projects share a parent directory. The original county code needs its own environment, including Shapely. The two repositories each contain a file named `model.py`. Running the analysis through standard input from the county snapshot selects the correct module.

1. Open a terminal in the AIS repository.
2. Record the project path with `AIS_ROOT="$PWD"`.
3. Record the county path with `COUNTY_ROOT="$PWD/../county-shifts"`.
4. Create a temporary source directory with `SNAPSHOT=$(mktemp -d)`.
5. Export the pinned sources with `git -C "$COUNTY_ROOT" archive a15a0bc55c2ada9ac007822f23d274f6564d580d -- '*.py' pyproject.toml uv.lock | tar -xf - -C "$SNAPSHOT"`.
6. Open the source directory with `cd "$SNAPSHOT"`.
7. Run `uv run --locked python - county < "$AIS_ROOT/paired_pilot.py" > "$SNAPSHOT/county-pairs.csv"`.
8. Compare the output with `diff -u "$AIS_ROOT/docs/county-pairs.csv" county-pairs.csv`.
9. Return to the AIS project with `cd "$AIS_ROOT"`.

### Verify the analysis

1. Run `uv run --locked python -m unittest -q test_paired_pilot`.
2. Generate the figure with `uv run --locked python paired_figure.py`.
3. Inspect the [paired decisions](paired-decisions.png).

The verification checked both margins of every comparison against the saved simulation rates. For the vessel pilot, the 18 steady alerts from each method included only nine common trials. This is why the paper reports decision changes in addition to net rates.

## Supporting studies

| Evidence | Use in the paper | Limit |
|---|---|---|
| [Nine ports](nine-ports.md) | Establish forecast performance and differences in route support. | A smaller distance error does not establish improved detection. |
| [Direction comparison](direction.md) and [radius calibration](direction-radius.md) | Distinguish position estimation from uncertainty estimation. | The heading reference comes from the same AIS stream. |
| [Channel exits](departures.md) | Assess the added value of a detector over geography alone. | Windows overlap. A crossing does not establish intent. |
| [Miami attribution](attribution.md) | Show competing explanations for an alert. | A receiver change is an association. |
| [Tracker design](engine.md) and [verification history](audit.md) | Document the fixed forecasting system. | A software check does not validate a research claim. |

## Before submission

The paired study uses previously examined scenarios. Identify it as exploratory. Keep a clear boundary between the present results and the [proposed protocol](change-protocol.md). Extend the rank-limited search to bibliographic databases. Resolve the 14 open records. Arrange independent screening. Verify the release status of the county source snapshot before including it in any public package. Confirm authorship, funding, conflicts and source permissions with the contributors.
