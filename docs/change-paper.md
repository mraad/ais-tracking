# When Context Conceals Change: Calibration, Signal Cancellation, and Target Attribution in Multistream Change Detection

**Paired evidence from simulated vessel motion and county unemployment shifts**

*Working paper · Exploratory simulation study · Prepared for methods review*

## Abstract

Peer subtraction can remove shared noise and coordinated changes. We compared an individual detector with a rule that retains the larger of the individual and peer-relative scores. We used 16,000 paired synthetic episodes per domain and calibrated each method on separate quiet histories. At simultaneous noise correlation 0.5, the combined rule gained 11.30 percentage points on isolated vessel turns and 17.96 points on isolated county shifts. It lost 5.93 and 9.22 points, respectively, on coordinated changes. Across four tested correlations, every pointwise 95% bootstrap interval for coordinated changes fell below a proposed loss limit of two points. In a secondary control at correlation 0.8, the combined rule flagged 67.11% of isolated vessel turns and 66.12% of unchanged vessels when all peers turned. On fresh synthetic episodes a target check reduced false vessel alerts during peer turns from 65.88% to 12.42% at the same correlation. With rolling scores after 90 reports at correlation 0.8, the checked rule flagged 12.16% of unchanged targets and 5.60% of turning targets when all peers turned.

## 1. The decision

A vessel turns with four nearby vessels. A county experiences an employment shock while neighboring counties remain stable. In each case a reviewer wants to know whether the target changed. In the first case, agreement with neighbors can conceal the change. In the second, the lack of a regional warning can weaken evidence for the change.

The distinction matters because forecast quality and event detection answer different questions. A model can predict frequent local behavior accurately and still miss the one departure that requires attention. We therefore measure decisions on the same event under two rules.

### Relation to prior work

[Adams and MacKay (2007)](https://arxiv.org/abs/0710.3742) give a Bayesian method for online run-length inference. [Tatbul et al. (2018)](https://arxiv.org/abs/1803.03639) examine the role of event intervals in evaluation. Our question concerns the change in a designated target's decisions when the detector also uses its peers.

[Mortell and Runger (1995)](https://asq.org/quality-resources/articles/statistical-process-control-of-multiple-stream-processes?id=f7fb5a369f284ca68738ff30e583962b) model correlated process streams. [Liu, MacKay and Steiner (2008)](https://uwaterloo.ca/statistics-and-actuarial-science/sites/default/files/uploads/documents/2008_monitoring_multiple_stream_processes_qe.pdf) monitor overall and individual means. [Simões and Epprecht (2021)](https://www.scielo.br/j/gp/a/nNXQS3QnmXg5Wn7YyRg5FTM/?lang=en) smooth centered residuals. Our equal-weight peer input is equivalent after standardization. Section 5 gives the identity.

[Xie and Siegmund (2013), section 6](https://arxiv.org/pdf/1207.2386) combine parallel alarms for different affected fractions. [Chen, Wang and Samworth (2022)](https://arxiv.org/abs/2003.03668) study sparse and dense changes online. We measure target-level crossings in a fixed window. A global stopping time can indicate a change elsewhere.

The contribution is a paired evaluation of the cost of adding a peer score. At a common quiet onset budget we count isolated gains, coordinated losses and responses to shared faults. We include uncertainty from fitting the thresholds. The [scoping review](literature-review.md) documents the closest precedents and search limits.

## 2. Pilot methods

### 2.1 Paired decisions

One trial supplies the same target observations to the reference and alternative methods. A decision is positive if any score exceeds its method's threshold during the response window. A trial with several exceedances contributes one positive decision. This pilot does not require a new threshold crossing after onset.

A **removed** alert occurs only under the reference. An **added** alert occurs only under the alternative. With N paired trials, the difference in percentage points is 100 × (added − removed) / N. The sum of added and removed counts measures how frequently decisions change. Two methods can have equal alert rates while disagreeing on individual trials.

We resampled the four paired outcomes 10,000 times with replacement. Each draw retains the original trial count. The reported intervals are the 2.5th and 97.5th percentiles of the paired rate difference. They describe simulation variability conditional on the fitted thresholds. They exclude threshold estimation, real-world sampling error and adjustment for multiple comparisons.

### 2.2 Vessel motion

Five vessels travel east at 4 m/s. They report every 10 s. Independent Gaussian position noise has a standard deviation of 5 m per axis. Each target has 30 initial reports. A constant-velocity Kalman filter supplies a signed, standardized north-position error. The detector tracks a recent change with candidate correlations −0.5, 0 and +0.5. The independent comparison fixes correlation at zero.

The reference detector receives the target error. The alternative receives the target error minus the mean of four peer errors, divided by √1.25. This scale assumes independent unit-variance errors. The same noise appears in every scenario within a trial.

The method-specific threshold is the 95th percentile of the six-report maximum in 500 steady calibration trials. A separate set of 500 trials per scenario supplies the results. The response window contains the first six received reports after the intervention. A gap can change its elapsed duration.

### 2.3 County shifts

The county simulation generates seven standardized monthly error streams. One is the target. Six represent neighbors. A 36-month history initializes each detector. A persistent target shift adds 1.5 standard deviations. In an arriving wave, pairs of neighbors change before the target. In a stopped wave, the neighbors follow the same pattern and the target remains unchanged.

The reference uses a fixed prior probability of change. The local method adjusts the prior odds using the previous mean neighbor warning. The confirmed method prevents an increase unless the previous absolute target error reached one standard deviation. It still permits a decrease.

Each method uses the 90th percentile of the maximum score in 1,000 stopped-wave calibration trials. Evaluation uses 2,000 new paired trials per scenario. The response window contains six monthly observations. The vessel and county designs have different control conditions and budgets. Pooling their rates would have no operational interpretation.

## 3. Pilot results

![Added and removed decisions per 100 paired trials. The two panels use different scales.](paired-decisions.png)

Orange bars show alerts that only the reference issued. Green bars show alerts that only the contextual method issued. The desirability of a removed alert depends on the intervention.

### 3.1 Vessel decisions

| Scenario | Individual | Relative | Removed | Added | Change in points (95% interval) |
|---|---:|---:|---:|---:|---:|
| Steady | 3.6% | 3.6% | 9 | 9 | 0.0 [−1.6, 1.6] |
| Target turns | 49.0% | 41.4% | 64 | 26 | −7.6 [−11.2, −4.0] |
| One bad fix | 71.4% | 58.8% | 80 | 17 | −12.6 [−16.4, −9.0] |
| Shared offset | 68.6% | 3.6% | 327 | 2 | −65.0 [−69.2, −60.8] |
| Group turns | 49.0% | 3.6% | 229 | 2 | −45.4 [−49.8, −41.0] |

The shared offset moved every reported north coordinate by 20 m from the intervention onward. The group turn changed every course by 12° at constant speed. The individual detector saw the same target trajectory in the isolated and group turns. The peer observations determined the difference between those two relative responses.

The independent detector detected 63.0% of isolated turns. The path detector detected 49.0%. The independent detector also flagged 79.0% of single bad fixes, compared with 71.4% for the path detector. A method that responds more often to turns can also respond more often to measurement faults.

### 3.2 County decisions

| Scenario | Fixed | Local | Removed | Added | Change in points (95% interval) |
|---|---:|---:|---:|---:|---:|
| Quiet | 11.30% | 8.65% | 53 | 0 | −2.65 [−3.35, −1.95] |
| Isolated | 57.95% | 51.55% | 128 | 0 | −6.40 [−7.50, −5.35] |
| Simultaneous | 57.95% | 54.90% | 79 | 18 | −3.05 [−4.05, −2.15] |
| Arriving | 57.95% | 57.35% | 47 | 35 | −0.60 [−1.50, 0.25] |
| Stopped | 11.30% | 10.75% | 25 | 14 | −0.55 [−1.15, 0.05] |

For isolated changes, the confirmed method removed 38 alerts and added one relative to the fixed method. It detected 56.10% of events. For arriving waves, it detected 58.45%. Its stopped-wave rate was 11.55%. The observed trade-off depends on both the prior and the achieved alert budget.

An earlier descriptive comparison chose thresholds on the evaluation sample to force exactly 200 stopped-wave alerts per method. It reported a 0.90-point gain on arriving waves and a 5.40-point loss on isolated shifts. The independently calibrated comparison above takes precedence. Neither comparison establishes an improvement for arriving waves at a fixed deployment budget.

### 3.3 Reproducibility

The accompanying repository contains the paired decision counts in `docs/ais-pairs.csv` and `docs/county-pairs.csv`. The analysis uses `paired_pilot.py` and `paired_figure.py`. The vessel generator is `motion_trial.py`. The companion County Shifts snapshot is `a15a0bc55c2ada9ac007822f23d274f6564d580d`. The research record contains the seeds, source checks and reproduction commands. The prospective experiment is separate from these results.

## 4. Matched calibration experiment

### 4.1 Design

The pilot motivated a separate development experiment. We held the individual forecast fixed. Method C scores the individual path. Method E scores the target error minus the mean peer error, divided by its standard deviation in 16,000 quiet training windows. Method F uses the maximum of C and E at each update.

We mixed a common Gaussian component with independent noise to give simultaneous correlations of 0, 0.2, 0.5 and 0.8. These correlations describe dependence between streams. The path model describes dependence over time. The vessel target turned 12° alone or with four peers. A shared measurement fault displaced all positions 20 m north. The county target shifted by 1.5 standard deviations alone or with six peers. The county fault affected all streams for one release.

We counted new upward threshold crossings in six scheduled updates. Each method received its own threshold in each condition. We allowed 4,000 quiet onsets per 40,000 vessel-hours or 400,002 county-months. All 144 thresholds across six calibration fits met the 10% tolerance on separate verification histories.

For inference we used the first calibration split in every condition. We resampled its quiet windows and refitted both thresholds together. We independently resampled 16,000 episode IDs while keeping all three scenarios together. We used 10,000 paired draws per condition. Intervals condition on the fitted scale. The six fits share the event panel. We report their variability separately.

![Combined minus individual alert probabilities with pointwise 95% bootstrap intervals.](uncertainty.png)

Dashed lines show the proposed limits. Negative fault differences indicate fewer false alerts. The three horizontal scales differ. The figure uses the first fit. The matched calibration report gives the six-fit means.

### 4.2 Results at a common budget

At correlation 0.5, the paired differences in percentage points were as follows.

| Endpoint | Vessels [95% interval] | Counties [95% interval] |
|---|---:|---:|
| Isolated | +11.30 [10.63, 12.03] | +17.96 [16.99, 18.92] |
| Coordinated | −5.93 [−6.31, −5.51] | −9.22 [−10.01, −8.40] |
| Fault alerts | −10.70 [−11.27, −10.14] | −2.85 [−3.40, −2.35] |

At zero correlation the isolated differences were negative in both domains. At 0.2 the vessel interval included zero. At 0.5 and 0.8 the isolated intervals were positive in both domains. All eight coordinated intervals fell below −2 points. This limit is a provisional design choice. We did not adjust the pointwise intervals for selection across correlations.

In 60 additional county fits per condition, the standard deviation of the coordinated difference was 0.28 points at correlation 0.2 and 0.32 points at 0.8. Both exceeded the 0.25-point planning assumption. A separate one-update simulation checked the percentile rule at known boundaries. Error rates for the full sequential rule remain unverified. The repository includes the calculations in `uncertainty.py` and the statistical supplement in `docs/uncertainty.md`.

## 5. Why a shared event disappears

[Thyregod (2001), equation 8](https://www2.imm.dtu.dk/pubdb/edoc/imm788.pdf#page=83) describes the insensitivity of between-stream variance to equal shifts. [Kotekal and Gao (2023)](https://arxiv.org/abs/2110.12966) analyze equicorrelated Gaussian signals through common and orthogonal components. For a target error $z$ and the mean $m$ of $n$ peers, the grand mean is $g=(z+nm)/(n+1)$. Thus $z-m=(n+1)(z-g)/n$. The scale factor cancels after division by the corresponding quiet standard deviation. Changing the reference from the grand mean to the peer mean alone cannot improve this standardized score.

Let z be the target error, m the mean peer error and c an equal contribution to every error. The numerator of the relative statistic becomes

**(z + c) − (m + c) = z − m.**

The synthetic filters have identical parameters and synchronized updates. A common displacement therefore contributes the same error term to every stream. The relative detector receives the same sequence it would receive under steady motion. Its remaining alerts come from the noise. This result follows from the construction. It does not establish that real vessels always cancel.

Partial participation gives a testable boundary. Let $p$ be the fraction of $n$ equal-weight peers that share a target shift. Suppose all quiet errors have unit variance and pairwise correlation $\rho<1$. Full subtraction retains $1-p$ of the signal. Its quiet variance is $(1-\rho)(1+1/n)$. The standardized shift increases exactly when

$$
\rho > 1 - \frac{(1-p)^2}{1+1/n}.
$$

With four peers, the critical correlation rises from 0.20 for an isolated event to 0.80 when two peers share the event. Under a Gaussian mean shift, this boundary orders single-observation power at equal false-alert probability. The grid in Section 4 tests the sequential rule at four levels. It cannot locate an exact crossover. Technical Note 1, *When does peer subtraction conceal change?*, gives the derivation and the partial-weight case.

A stronger limit applies when a physical event and a measurement fault generate identical observed histories. Any rule that sees only those histories must give them the same decision distribution. An independent observation can help break that ambiguity. In the pilot the step offset and turn have different temporal shapes. Peer subtraction removes a distinction that the original histories still contain.

The county mechanism differs. A quiet neighborhood can lower the prior for a target change. Evidence from an isolated target then faces a different threshold for action. The county experiment cannot attribute the entire effect to the prior because the calibrated score thresholds also differ.

## 6. Secondary comparison and target attribution

We compared the path detectors with a pair of Shewhart charts that use two-sided limits. The first monitors the grand mean of the forecast errors. The second monitors the target error minus that mean. We divided each input by its own quiet training standard deviation. We applied a common limit to the larger absolute standardized value. A group alarm flags every target. The combined state must cross the limit to issue a new alert. All 48 fits met the quiet tolerance on separate verification histories.

![Target alert rates across noise correlations. The last column holds the target unchanged while every peer changes.](chart-trial.png)

The two charts respond to individual updates. The path detectors accumulate evidence. Rates here average all six development fits. At correlation 0.5 the two charts detected 75.77% of coordinated county shifts. F detected 33.90%. When only neighboring counties shifted, the two charts flagged 89.14% of unchanged targets. F flagged 53.96%. The quiet budget controls neither of these conditional rates.

At correlation 0.8, F flagged 91.04% of isolated county shifts and 88.83% of unchanged targets with shifting peers. The relative score E alone gave 92.79% and 92.57%. Moving the target or moving all peers by the same amount gives opposite contrasts. Under symmetric noise E has the same distribution in both cases. The individual input makes F sensitive to more than the contrast. Its observed rates still show little separation in these cases.

### Replay the missed coordinated events

For each C hit missed by F, we first restored the lower C threshold while retaining the maximum. In a separate replay we applied the higher F threshold to C alone. Only the first intervention recovered 22,624 of 22,648 lost vessel decisions and 36,217 of 36,656 lost county decisions. Only the second recovered 18 and 335, respectively. The remaining 6 and 104 required both changes. Neither domain had a case in which both single interventions succeeded.

These counts span four correlations and six fits on repeated histories. The replays diagnose losses and do not qualify as budget-matched alternatives. The [secondary report](chart-trial.md) gives the methods and raw counts.

## 7. Can individual evidence help identify the target?

We developed a secondary check after observing the peers-only errors in Section 6. For each update, we summed the three latest signed target errors. We computed the corresponding sum of the mean peer errors. When the target sum had larger absolute value, we used the maximum F. Otherwise we used C. This rule G can admit evidence from the relative score in either direction. It does not require the true course change or event time.

We independently calibrated G on the same quiet splits. All 48 fitted thresholds passed quiet verification. We then froze C, F and G and drew a fresh development panel of 16,000 IDs per domain. An ID supplies the same noise for a target-only change and an equal change in all peers with the target unchanged.

![Individual, maximum and target-check rules on fresh development episodes.](target-trial.png)

Separation is the target-only alert percentage minus the peers-only alert percentage. At correlation 0.8, G increased separation over F by 54.53 points for vessels and 58.83 points for counties. Pointwise 95% intervals were [53.65, 55.42] and [57.95, 59.72]. We resampled paired episode IDs 10,000 times with all six fits together. These intervals condition on the fitted thresholds. Section 4 uses a different bootstrap that also refits thresholds.

At the same correlation G detected 67.86% of isolated vessel turns and 88.48% of isolated county shifts. It falsely flagged 12.42% of unchanged vessels and 27.94% of unchanged counties when their peers changed. C had better separation at zero correlation in both domains.

Compared with C, G lost 4.94 points on coordinated vessel turns and 7.74 points on coordinated county shifts at correlation 0.8. Losses exceeded the two-point limit throughout the grid. This [exploratory comparison](target-trial.md) leaves the primary test unchanged.

## 8. Partial participation and staggered changes

Section 7 compared two different peer histories. We next held peer changes and noise fixed in each pair. One target changed at update zero. The other stayed unchanged. We measured separation as the target alert rate in the changed member minus the rate in its control. This asks whether adding a target change makes an alert more likely under the same peer conditions.

We used 16,000 fresh synthetic IDs per domain. We varied the number of changing peers from zero to all. Peers changed together two updates early, at target onset or two updates late. We also tested waves of two peers per update. The six threshold sets stayed fixed. Event times varied while observations remained synchronized.

![Separation by participation and timing. The left panels show G. The right panels compare C, F and G at correlation 0.8.](stagger.png)

At correlation 0.8, G had 10.36 points of separation when two of four vessel peers turned with the target. With three peers the difference fell to −3.30 points. With four, G flagged 5.15% of turning targets and 12.50% of unchanged targets. The difference was −7.35 points with a pointwise 95% paired interval of [−7.97, −6.74]. When all peers turned 20 seconds later, separation rose to 43.35 points [42.47, 44.23]. Intervals use 10,000 draws of episode IDs conditional on the six fits.

For equal simultaneous shifts of size $d$ and peer participation $p$, the change in the contrast is $(1-p)d$ when the target changes and $-pd$ otherwise. Above half participation the control has the larger absolute contrast. The full rule also uses C. The county result remained positive at full synchronous participation, with 6.98 points of separation at correlation 0.8.

Early alerts require separate accounting. When all county peers changed two releases early at correlation 0.8, G alerted in 24.62% of episodes before target onset. Only 6.47% of unchanged targets had a new alert in the following six releases. The [study report](stagger.md) gives all schedules, clocks and controls.

## 9. Delayed and missing vessel reports

We held turn times fixed and varied report delivery. Each decision used only peer reports available at target receipt with measurement times no later than the target measurement. We kept the synchronized scales and six threshold sets. We tested 16,000 paired episodes per intervention and 4,000 quiet vessel-hours per schedule and correlation.

![Quiet alert rates for G relative to the budget of 0.10 onsets per vessel-hour. The vertical axis uses a logarithmic scale.](delivery.png)

At correlation 0.8, a five-second delay left each peer one measurement behind. When G accepted those reports, isolated sensitivity rose from 67.88% to 91.52%. The quiet rate rose from 0.95 to 308.38 times the budget. Requiring exact timestamps reduced the ratio to 1.04. All six decisions then used C. Isolated sensitivity fell to 10.21%.

When peers missed three fixes, the exact-time rule gave 31.07 times the budget. At the first match after the gap, peer errors covered 40 seconds and target errors covered ten seconds. The [delivery study](delivery.md) reports the eight schedules and the fallback rule. These diagnostic exposures cannot verify a common alert budget.

## 10. Recovery after a reporting gap

We tested when to resume peer decisions after the first three scheduled reports were missing from all peers or from the target. The first complete update arrived at 30 seconds. F and G resumed at 30, 40 or 50 seconds, or stayed with individual decisions through the deadline. Paired scores updated during the wait.

![Quiet rates for G after a gap. Lines show means across six fits. The band marks the 10% tolerance. A wait of three leaves no peer decision.](recovery.png)

We verified each schedule on 40,000 fresh quiet vessel-hours. The rule and C each had to meet the tolerance in all six fits. After a peer gap, both rules could resume immediately at zero correlation. At 0.2, both first passed at 50 seconds. On 16,000 paired episodes at this correlation, G flagged 10.73% of isolated turns and C flagged 10.57%.

At correlations 0.5 and 0.8, every return to peer scoring exceeded tolerance. Even a single decision with G at 50 seconds yielded 6.64 times the budget at 0.8. After a target gap, C fell below tolerance at every correlation. We withheld those event comparisons. The [recovery study](recovery.md) covers one gap length and cannot establish when later recovery occurs.

## 11. Five minutes of quiet follow-up

We started a separate clock at the first complete report after the gap. We retained both motion and detector histories or cleared the two detector scores while keeping the motion filters. Each minute supplied 40,000 quiet vessel-hours. We required every fit to meet the tolerance for at least two consecutive minutes through the end of follow-up. The event deadline stayed at 60 seconds.

![Quiet rates at noise correlation 0.8. The green band marks the allowed range. The logarithmic scale shows the first-minute excess and subsequent decline.](persistence.png)

At correlation 0.8, resetting G reduced the first-minute rate after a peer outage from 35.17 to 24.39 times budget. After a target outage it increased the rate from 15.83 to 20.86 times budget. Reset G met the criterion from minute four for both outages. Retained G qualified from minute three after a target outage. It did not qualify after a peer outage.

In the uninterrupted control, C reached 1.21 to 1.23 times budget in minute five across the four correlations. The [follow-up](persistence.md) therefore cannot isolate the effect of the outage from changes in calibration as histories grow. The observed times describe completed windows. They do not establish a safe time to resume peer decisions.

## 12. Calibration across history lengths

We isolated the individual detector C on uninterrupted quiet tracks. At six ages we compared full history, the most recent 28 prediction errors from the continuing motion filter, and a fresh motion filter initialized on the last 30 reports. Each replay scored the next six observations. We reused the six original zero-correlation thresholds on 2,400,000 independent verification histories.

![Mean quiet rates by prior report count. The left panel changes history. The right panel changes the threshold with full history. The band marks the allowed range.](stability.png)

All six original fits passed at 30 reports. All exceeded tolerance at every longer age tested with full history. At 90 reports the mean hourly rates were 0.1318 with full history, 0.1115 with short detector history and 0.1036 when both components restarted. Both detector history and motion initialization contributed to the excess.

A fixed threshold fitted on a separate mixture of ages averaged 0.1016 alerts per hour in verification. It fell below tolerance at 30 reports and exceeded tolerance at 90. A threshold fitted at 90 reports failed at the three shortest ages. The [paired study](stability.md) evaluates separate one-minute replays. Continuous monitoring requires verification across successive window boundaries.

## 13. Continuous rolling decisions

We recomputed C from the latest 30 reports at every update. We preserved the preceding alarm state across window changes. A single threshold fitted on the first minute gave 0.0955 to 0.1008 new alerts per vessel-hour over 11 consecutive verification minutes. Each minute provided 40,000 vessel-hours. The full-history control used a separate threshold for each of six test ages. All six controls passed quiet verification.

![Quiet rates and paired differences for the rolling rule. The bars show pointwise 95% intervals conditional on fitted thresholds.](rolling.png)

We compared 16,000 paired turns at each age. The rolling rule detected 0.34 to 1.09 percentage points fewer turns. All six pointwise intervals excluded zero. At 90 prior reports, rolling detected 9.94% of turns and full history detected 11.03%. Rolling added 318 detections and removed 492. The difference was −1.09 points [−1.43, −0.74].

At the same age, the rolling rule flagged 22.85% of position faults and the control flagged 22.76%. The difference was +0.09 points [−0.34, +0.54]. The [rolling study](rolling.md) used 10,000 paired bootstrap draws. The controls represent separate age-specific comparisons. They do not verify a live schedule of threshold changes.

## 14. Peer context under continuous rolling decisions

We applied the same 30-report window to C, F and G. We fitted one individual threshold and separate F and G thresholds at each known correlation. All nine settings passed all 11 quiet minutes. Observed rates ranged from 0.0951 to 0.1068 new alerts per vessel-hour.

![Target alerts after 90 prior reports. Each condition uses 16,000 paired episodes. The lower panels show false target alerts.](rolling-context.png)

At correlation 0.5 after 90 reports, F gained 11.21 percentage points on isolated turns and lost 5.91 on coordinated turns. Across six test ages and four correlations, all 48 pointwise 95% intervals for coordinated differences between either peer rule and C fell below −2 points.

At correlation 0.8 after 90 reports, G detected 67.38% of isolated turns. When only peers turned, G flagged 12.16% of unchanged targets. When the target also turned, G flagged 5.60%. The paired difference was −6.56 points [−7.18, −5.95]. All six ages showed this reversal. The [rolling peer study](rolling-context.md) used 10,000 paired bootstrap draws conditional on fitted thresholds. The same episode IDs supported all ages.

## 15. Historical evidence and limits

In the county forecasting study the path model improved mean log density over the independent detector in all 49 state codes. In the nine-port AIS study, historical routes improved five-minute position error in eight ports. Both results concern prediction.

The New York channel study came closer to the decision problem. A crossing followed 12 of 48 high-alert windows with a predicted crossing and 4 of 487 without one. The paired interval for the change in Brier score after adding the alert to geography ran from −0.000168 to +0.000084. The incremental contribution remains uncertain. Several windows can describe one crossing.

These archives lack independent labels for the target events. The synthetic trials establish effects for known interventions. Their frequencies, geometries and shared noise do not estimate the prevalence of real events. The two pilot studies illustrate different mechanisms. The matched study applies one common rule to synthetic streams. Reusing development panels permits paired comparisons and leaves independent confirmation outstanding.

### Limits of the comparison

[Barigozzi, Cho and Fryzlewicz (2018)](https://stats.lse.ac.uk/fryzlewicz/cpf/cpf.pdf) separate common and idiosyncratic changes. [Mirhosseini (2025)](https://stars.library.ucf.edu/etd2024/350/) monitors both components online. Our individual score contains both components. The secondary chart comparison changes both the input and temporal processing. It cannot attribute differences solely to the input. Broadcasting a group alarm is appropriate for group inspection. A target diagnosis requires additional evidence.

The chart comparison reuses development histories. The target check uses fresh events from the same generators. The intervals in Section 4 apply only to the original endpoints. An independent study should include peers-only episodes and specify which stream receives each alarm.

## 16. Conclusion

Context helped detect isolated changes when streams shared enough noise. The combined rule retained some evidence of coordinated changes. Its higher threshold still removed individual alerts. At the tested budgets the loss exceeded the proposed limit in both domains. An evaluation that reports only isolated sensitivity or fault suppression would miss this cost. Future confirmation should also hold peer histories fixed across target interventions. A rule that separates isolated events can reverse its decisions when most peers change at the same time. After a three-report peer gap, the two highest correlations permitted no return to peer decisions within the minute at the specified quiet tolerance. The original quiet budget held for the specified warm-up. A 30-report rolling rule stabilized quiet rates on uninterrupted streams. Both peer rules still lost coordinated detections. A quiet budget alone cannot establish that an alert identifies the vessel that changed.
