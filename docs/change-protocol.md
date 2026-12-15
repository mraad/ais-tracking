# Prospective protocol for change detection

**Status: proposed version 0.11.** This document is a plan for new trials. It has no registration date. The [pilot and development studies](change-paper.md) informed the design. Their outcomes are ineligible for confirmation. Version 0.11 adds [rolling peer controls](rolling-context.md) to the secondary comparisons. Record any change to this plan before looking at new test results.

[Initial development](development.md) · [Full calibration and correlation](correlation-trial.md) · [Matched calibration](matched-trial.md) · [Bootstrap checks](uncertainty.md) · [Chart comparison](chart-trial.md) · [Target check](target-trial.md) · [Staggered changes](stagger.md) · [Proposal](change-proposal.md) · [Research record](research.md) · [Existing simulation](../motion_trial.py)

## Primary question

At a common false-alert budget, can a detector that retains local and contextual evidence reduce missed isolated events without increasing false alerts during a shared disturbance?

The unit is one target in one independent episode. The intervention is a change to the detector input or prior. Keep the forecast, report sequence, noise and event fixed within each comparison. Report vessel and county results separately.

## Define the target before scoring

The primary decision is whether to flag a persistent change in the target's underlying motion or economic state. A measurement fault deserves a quality check. It is a negative example for this decision. Keep a separate count of alerts during faults. An unchanged target with changing neighbors is also a negative example.

| Episode | Vessel intervention | County intervention | Target label |
|---|---|---|---|
| Quiet | Retain steady motion and noise | Retain baseline errors | Negative |
| Routine pattern | Follow a scheduled bend on a known route | Follow the prespecified seasonal baseline | Negative for unexpected change |
| Measurement fault | Add a single position jump or a common observation offset | Add a single release error or common reporting offset | Negative for state change |
| Isolated | Change the target course or speed only | Shift the target level only | Positive |
| Shared | Turn all vessels together | Shift the target and neighbors together | Positive |
| Arriving | Change peers first and the target later | Propagate a shift to the target | Positive from target onset |
| Stopped | Change peers only | Stop a regional wave before the target | Negative |

A routine bend is a real direction change. Call it routine only when the reference route was known before the event. Report it separately from quiet controls. Otherwise leave it unlabeled. For a common offset, change only the observation layer. For coordinated motion, change the latent trajectories before measurement noise. Include an adversarial pair with identical observed positions under both explanations. Score it as an identifiability check. Do not train a classifier to infer a distinction absent from its inputs.

## Freeze the detector comparisons

Use the same one-step forecast for all methods within a domain. Supply the signed error divided by the forecast standard deviation. Retain the pilot tracker parameters. Do not refit the forecast after an injection. Continue the normal sequential state updates after each report.

| ID | Score before thresholding | Purpose |
|---|---|---|
| A | Absolute standardized error | Simple benchmark |
| B | Recent-change probability at correlation zero | Independent residual benchmark |
| C | Recent-change probability with correlations −0.5, 0 and +0.5 | Primary reference |
| D | C with a prior based on the previous neighbor warning | Test geographic information available in advance |
| E | C applied to a standardized target-minus-peer error | Test suppression of common motion |
| F | Maximum of the C and E scores | Test the value of retaining both signals |

For D, use the County Shifts local prior. Let p be the base hazard and s the mean of the last available peer probabilities. Multiply the base odds by exp(2 × (s − [1 − (1 − p)³])). Convert odds to probability. Use only peer scores from strictly earlier times. Compare D with a fixed permutation of peer assignments within a region. This control tests whether locality contributes information beyond broad changes.

For E, subtract the mean contemporaneous peer error from the target error. Divide by the standard deviation of this difference estimated on training controls. For vessels, use the same local east and north axes for every peer before rotation to the target frame. For counties, use the same release vintage. For F, calibrate the maximum as a single score. Its two inputs share data. The maximum is a decision statistic, not a posterior probability.

For the primary controlled experiment, use one cross-course component for vessels and one signed component for counties. Use four synchronized vessel peers and six county peers. Never include the target among its own peers. For a later asynchronous study, use only observations already available at the decision time. Record stale or absent peers. Define peer age and location limits before extraction. If peer inputs are unavailable, use C and mark the fallback. Report fallback frequency.

## Generate new episodes

Use independent random streams for training, calibration and evaluation. Pair the same latent history and noise across detectors. Pair positive and negative scenarios where the design permits it. Use one intervention per episode. Do not reuse pilot seeds 501, 502, 271 or 272.

**Primary design.** Use 64,000 independent episode IDs per domain. Each ID supplies one isolated event, one coordinated event and one common fault with the same baseline noise. This gives 384,000 event histories across both domains. The [power analysis](study-power.md) gives the assumptions and failure cases. Keep these histories separate from quiet verification.

Start with independent Gaussian noise across streams and times. This tests the cost of using peer information when the peers carry no shared noise. Record the last warm-up score for each method. Use six scheduled updates after warm-up.

| Parameter | Vessels | Counties |
|---|---|---|
| Baseline | Use the eastbound scene in `motion_trial.py` at 4 m/s | Use seven zero-mean standardized error streams with unit variance |
| Warm-up | 30 reports at 10 s intervals, 5 m noise per axis | 36 monthly releases |
| Isolated | Turn the target 12° toward north at constant speed | Add 1.5 standard deviations to the target from onset onward |
| Coordinated | Apply the same turn to all five vessels | Apply the same persistent shift to all seven streams |
| Common fault | Add 20 m north to all observed positions from onset onward | Add 1.5 standard deviations to all streams for the first release only |

The county fault is transient. A persistent common reporting error would match the coordinated shift exactly. Include that pair in the identical-observation control. Report the county and vessel fault effects separately.

**Secondary checks.** Repeat with simultaneous noise correlations of 0.2, 0.5 and 0.8 between streams. Keep noise independent over time. Report the quiet rate at each correlation with the primary thresholds. Distinguish changes in quiet rate from changes in sensitivity. Vary the affected peer count and halve or double the intervention sizes in separate runs. Include missing vessel reports and the two-counties-per-month wave. Score the wave at actual or scheduled target arrival. Use the longitudinal component for a separate 25% speed reduction check.

A historical replay with an injected shift tests whether the detector responds to the addition. The background may already contain an unknown event. Compare the modified history with its unmodified twin. Report incremental alarms. Do not label every unmodified historical interval as known quiet.

## Calibrate the alert budget

The following budgets are design choices for review. They are not estimates of deployment costs. Use 40,000 vessel-hours and 400,000 county-months for calibration. Repeat these exposures with independent quiet histories for verification. Each phase targets 4,000 expected onsets per method at budget. Use independent six-update windows with the same warm-up as the events. Round up to complete windows. Exclude warm-up from exposure.

| Domain | Proposed quiet budget | Primary response horizon | Delay unit |
|---|---|---|---|
| Vessels | 0.10 new alerts per vessel-hour | 60 elapsed seconds from the first affected observation time on the schedule | Seconds |
| Counties | 0.01 new alerts per county-month | Six monthly releases including onset | Months |

1. Generate the calibration histories.
2. Compute each score in chronological order.
3. Count an onset when a score moves from at or below its threshold to above it.
4. Divide onset count by eligible exposure.
5. Select the highest threshold with the largest onset rate at or below budget among the candidates.
6. Save the thresholds with the calibration manifest.
7. Apply each threshold once to the new test histories.

Use every distinct score at or above each method’s calibration 90th percentile. An upward transition contributes one onset for thresholds from the previous score inclusive to the current score exclusive. Onset counts can fall when the threshold falls. Check all candidates. If C or F misses the tolerance in calibration or verification, stop before opening event outcomes. Record the failure. Do not tune on verification data. Report the achieved rate and its interval. A continuously high state counts once. An alarm already active before onset is not a new detection.

For the vessel response window use elapsed times from 0 inclusive to 60 s exclusive. A reporting gap contributes to delay. A complete gap counts as a miss. For a county use releases 0 through 5. Count alerts before the target change separately. A negative episode has the same event clock as its positive twin.

## Estimate the effect

For each method and event class, report eligible episodes, detected episodes, misses, false alerts per exposure unit and the fraction with an alert in the response window. Report the median delay among hits. Also report mean delay with misses assigned the full horizon. Never compare conditional delay alone.

**Primary comparison.** Compare F with C on isolated events. Report the paired difference in detection probability, F minus C. Report the same difference for coordinated changes. Report the change in the fraction of common measurement faults that trigger a state-change alert. Count both added and removed alerts.

**Decision rule for each domain.** Advance F only if the isolated-event difference has a lower confidence bound above zero, the coordinated-event difference has a lower bound above −2 percentage points, and the fault-alert difference has an upper bound below +2 points. Require the observed quiet rate to be within 10% of the budget for C and F separately. Report all other methods as exploratory. The two-point margin is provisional. Justify it with an application cost before registration. If a condition fails, report the failed condition. Do not replace F with the best secondary method.

Use 10,000 paired bootstrap draws of independent episode IDs. Keep the full family of scenarios for an ID together. Repeat threshold selection on independently resampled calibration histories in each draw. Use one-sided bounds with tail probability 0.05/3 for the three primary comparisons within a domain. Report two-sided 95% intervals for secondary comparisons. Require both domains to pass before claiming a common benefit. Treat D versus C, E versus C, B versus C, shuffled peers and alternative effect sizes as exploratory.

## Secondary checks on target attribution

Repeat the [two-chart comparison](chart-trial.md) on independent development and confirmation splits. Standardize the grand mean and target residual on training data. Calibrate the maximum of their absolute values as one score. Assign a common alarm to all targets. Count target alerts separately when all peers change and the target stays quiet. Keep the F versus C criteria unchanged.

For each C hit lost by F, replay the maximum at the C threshold. Separately replay C at the F threshold. Record which replays restore an onset. Do not select a new threshold from the replay.

For secondary rule G, compare the absolute three-update sum of signed target errors with the absolute three-update sum of mean peer errors. Use F only when the target value is strictly larger. Otherwise use C. Calibrate G as one score. Report target-only minus peers-only alert percentages alongside both rates. Include a separate peers-only tolerance in the design review before registration. Keep development splits 101, 8101 and 9101 out of confirmation.

Also pair target change and no change with identical peer interventions. Test every participation count. For nonzero counts, vary peer onset by −2, 0 and +2 scheduled updates. Include incoming and outgoing waves of two peers per update. Score both histories at the same scheduled target onset. Report separation within each schedule. Count pre-onset alerts in the preceding three updates. Keep this analysis separate from delayed report delivery and from the target-only versus peers-only comparison.

## Keep a record for review

1. Record the source commit for each project.
2. Record the generator parameters and random seeds.
3. Record the definitions of all event classes.
4. Record the eligible exposure and exclusion rules.
5. Verify that no later value can change an earlier score.
6. Verify the score with the identical-observation control.
7. Validate the [planning assumptions](study-power.md) with independent development runs of the full pipeline.
8. Approve the practical margins and calibration tolerance.
9. Archive the dated protocol and its checksum before scoring the test set.
10. Publish all prespecified comparisons, including failed criteria.

The event ledger needs domain, episode ID, scenario, split, method, target onset, first alert time, eligible exposure, number of alerts, hit, delay, threshold and fallback status. Use synthetic IDs. Exclude raw vessel identifiers and restricted source records from public artifacts.

## Verify vessel decisions after report gaps

Keep the primary comparison synchronized. Register the following secondary checks separately.

1. Fix the delivery schedules before generating new episodes.
2. Record measurement time and receipt time for each available fix.
3. Exclude peer measurements after the target measurement.
4. Exclude reports received after the decision.
5. Specify the recovery rule before testing.
6. Measure end-to-end delay from scheduled onset to target alert receipt.
7. Count a target blackout as a missed event.
8. Report decision coverage, fallback counts and peer ages by schedule.
9. Verify quiet onsets per elapsed vessel-hour for each schedule on independent histories.

Include a control that continues individual scoring after a gap. Report the first decision after recovery separately. If a schedule fails quiet verification, exclude it from equal-budget benefit claims. Keep its results in the report.

### Separate recovery from coverage

Specify whether paired scores update during the wait. Define the number of consecutive complete measurements required before peer decisions resume. Restart the count on a new loss. Preserve the active alarm state across rule changes. Report the number of decisions that used a peer rule.

Use the original elapsed window for the primary comparison. Report target receipts separately. If the individual control falls outside the tolerance, withhold the event comparison for that schedule. Require each frozen fit to pass. Never count a wait that consumes the remaining response window as evidence of successful peer recovery.

### Check sustained recovery

Use a separate clock for the quiet follow-up. Start it at the first complete return. Use the same scheduled start for a control without missing reports. Compare continued individual scoring, resumed peer scoring with retained history and a reset of the change detector. Keep the motion filters in all three conditions.

1. Freeze the duration and time bins before simulation.
2. Measure the hourly onset rate in each of five successive one-minute windows.
3. Check the 0.09 to 0.11 range for every fit in each window.
4. Find the earliest passing window followed by at least one more window with no later failure.
5. Record an unresolved result if no window qualifies.
6. Check the uninterrupted control for changes in the quiet rate as the history grows.

Report the start of the qualifying window as an estimate with one-minute resolution. A qualifying window does not establish that every update within it meets the budget. Do not use this retrospective measure as a real-time switching rule. Keep the event deadline at 60 seconds from the scheduled intervention.

### Check calibration across history lengths

Keep the original 30-report warm-up for the primary vessel comparison. Before extending a claim to longer histories, check uninterrupted controls.

1. Specify the range of prior report counts before calibration.
2. Freeze the distribution of history lengths used to fit each threshold.
3. Use a separate set of vessels or simulated histories for verification.
4. Count new onsets within each episode along the time axis.
5. Check the tolerance separately at each history length for each method.
6. Report the number of test windows that each history contributes.
7. Resample by history ID when several windows share the same observations.

A threshold fitted to a mixture can meet the overall budget while failing at a specific age. Keep the event deadline fixed. If the control fails at an age, withhold equal-budget sensitivity claims at that age. A successful replay with a short history requires separate verification as a continuous detector.

### Verify continuous rolling decisions

Keep the full-history comparison as a control. Specify the rolling length and threshold before verification. For the 30-report rule, recompute the motion filter and detector from the current window. Keep the preceding alarm state across window changes.

1. Measure new alert onsets in each consecutive minute after initialization.
2. Verify the rolling threshold against the same tolerance in every minute.
3. Apply the same event intervention to both methods at each eligible age.
4. Count episodes where only one method alerts.
5. Report paired changes in turn sensitivity and fault alerts.
6. Include missed turns in the mean delay with a 60-second penalty.

Use age-specific full-history thresholds only as separate matched controls. If a live threshold schedule is proposed, test transitions between different thresholds explicitly. Define an acceptable sensitivity loss before a confirmatory trial.

### Compare rolling peer decisions

Use a common rolling length and the same target observations for C, F and G. Fit the relative scale on separate training histories. Freeze the peer selection rule, scale and thresholds before verification. Require the individual and contextual rule to pass every planned quiet minute. Keep failed checks in the report. Do not select passing minutes after inspection.

1. Fix the primary test age before generating event histories.
2. Change the target alone.
3. Change the target and four peers together in a separate replay.
4. Repeat the same peer changes with the target unchanged.
5. Apply a common position fault to an otherwise quiet replay.
6. Compare each contextual decision with C on the same episode.
7. Report the coordinated minus peers-only contrast for each rule.

Keep F as the primary contextual rule. Treat G as a secondary check. If the study uses a known noise correlation, restrict conclusions to that condition. Test correlation estimation separately before applying the rule to field data. Do not infer operational performance from synchronized simulations.

Exclude development splits 10000, 10001, 11000, 11001, 12000, 13000, 13001, 14000, 14001, 14002 and 15000 through 15003 from confirmation.

## Reserve the external test

The existing January 2009, January 2020 and January–February 2023 AIS examples are development evidence. The examined county releases also belong to development. Reserve unseen dates and locations. Record the independent source of each event time, its uncertainty and the adjudication rule. Do not infer a verified event from the same heading, position, release or map used by the detector. Without independent labels, restrict the claim to controlled sensitivity and historical associations.
