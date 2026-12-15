# When Context Conceals Change: Calibration, Signal Cancellation, and Target Attribution in Multistream Change Detection

**Research proposal for a paired evaluation of online change detection**

## Decision requested

Approve a controlled comparison of individual and contextual alerts in vessel motion and county unemployment. Freeze the existing forecast models. Direct the next research effort to event labels, calibration and the cost of missed changes.

## Problem

A reviewer sees a large forecast error. Nearby objects show similar errors. That agreement can indicate a common measurement fault. It can also indicate a real coordinated change. A different failure occurs when a target changes alone and its neighbors remain quiet.

The proposed study asks a decision question. **At a common false-alert budget, can we retain sensitivity to isolated and coordinated changes while reducing alerts caused by shared measurement faults?**

## Preliminary evidence

In a paired vessel simulation, peer subtraction removed 327 alerts during 500 shared position faults. It also removed 229 alerts during 500 coordinated turns. In each case it added two alerts. The same operation had opposite consequences for the reviewer.

In the independently calibrated county simulation, a regional prior removed 128 detections of isolated changes and added none in 2,000 trials. For arriving waves, it removed 47 detections and added 35. Control rates differed between methods. These results motivate a new comparison with an explicit alert budget.

## Proposed contribution

[Earlier process control studies](https://doi.org/10.1590/1806-9649-2021v28e062) use the same standardized residual. [Parallel sequential tests](https://arxiv.org/pdf/1207.2386) already combine alarms. The [literature review](literature-review.md) supports a narrower contribution.

1. Quantify the target decisions gained and lost at a verified quiet alert budget.
2. Separate isolated changes, coordinated changes and shared measurement faults.
3. Estimate uncertainty from calibration and event sampling.
4. Compare the maximum rule with a common-level chart and a residual chart as a secondary analysis.

The [staggered study](stagger.md) found that a target turn could reduce the alert rate when all peers turned together. Keep peer histories identical across target interventions. Record alarms before target onset. Test the target check as a secondary rule. Set a false target alert limit before registration.

[Report gaps](delivery.md) and [long histories](stability.md) changed quiet rates. The [rolling peer trial](rolling-context.md) passed all 99 quiet checks. Both peer rules still lost more than two points of coordinated detection in every comparison. At correlation 0.8 after 90 reports, G flagged 12.16% of unchanged targets and 5.60% of turning targets when peers turned.

## Study design

Use the same target history for every detector in a trial. Hold the forecast fixed. Vary whether the change affects the target, peers, the observation process or a combination. Include unchanged controls, expected route turns, isolated changes, coordinated changes, arriving changes and stopped changes.

Compare an error threshold, an independent Bayesian detector, a detector with serial dependence, a regional prior, peer subtraction and a joint rule. The joint rule takes the larger individual or relative score. Calibrate that maximum on separate controls. Preserve both component scores for interpretation.

Measure one decision per event. Report detection probability, missed events, delay, alerts during measurement faults and false alerts per exposure unit. Keep vessel-hours separate from county-months. Report loss of sensitivity to isolated and shared events even if the overall result improves.

## Work packages

| Stage | Deliverable | Condition for completion |
|---|---|---|
| Evidence audit | Paired pilot tables and a working paper | Reproduce the original event rates from both projects. |
| Design review | Dated protocol and analysis manifest | Justify margins and sample size before opening new outcomes. |
| Controlled evaluation | Event ledger and calibrated comparisons | Run every prespecified scenario with disjoint seeds. |
| External validation | Held-out replay with independently adjudicated labels | Document the source and uncertainty of each event time. |
| Submission | Manuscript, figures, methods appendix and reproducibility package | Trace each claim to a result and disclose all failed criteria. |

## Decision criteria

The primary comparison is the joint rule against the individual path detector. Require evidence of more isolated detections. Require acceptable losses on coordinated changes and acceptable increases in measurement-fault alerts. Verify the quiet alert budget in each domain. The protocol proposes two-percentage-point margins for review. An operational owner must justify these margins before registration.

If results differ by domain, report the difference. If the models improve only prediction or uncertainty estimates, confine that finding to the forecasting appendix. If independent event labels remain unavailable, frame the submission as a controlled methods study.

## Resources and risks

The existing repositories supply the generators, detectors, data readers and historical examples. The main external need is independent event evidence. Candidate sources include vessel maneuver logs with synchronized times and documented economic disruptions with release histories. Neither source is secured.

The highest scientific risk is that two causes produce the same observed data. The protocol includes an identical-observation control to demonstrate this limit. A second risk is repeated use of familiar data. The existing port and county results are development evidence. The confirmation study requires new trials and reserved observations.

## Publication plan

Prepare a methods article for readers who evaluate sequential decisions in spatial data. Lead with a paired example that changes a reviewer's decision. Present the cancellation argument before the results. Give both domains separate methods and results sections. Put route planning, geographic calibration and forecast accuracy in the supplement.

Before submission, extend the ranked search to bibliographic databases. Resolve the outstanding source records. Confirm authorship. Check source permissions. Archive the reproducible analysis. The pilot and proposal have not been submitted or registered.
