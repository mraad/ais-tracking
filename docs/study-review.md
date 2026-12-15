# Study review after Milestone 15

**Decision.** Retain the exploratory methods paper. Do not advance F under the proposed success rule. Do not claim field performance, universal harm from peers or a new detection algorithm.

The strongest finding is that a rule can meet a quiet alert budget and still misidentify which vessel changed. The [working paper](change-paper.md) supports this claim for specified synthetic interventions. The [proposal](change-proposal.md) needs to distinguish testing that failure from establishing a general benefit.

## Findings in priority order

### 1. The proposed primary comparison already has negative development evidence

The [protocol](change-protocol.md) starts with independent noise and requires an isolated gain plus acceptable coordinated and fault differences in both domains. At zero correlation, first-fit F minus C isolated sensitivity was −2.74 points for vessels and −1.28 for counties. Both pointwise intervals excluded zero. All eight [matched coordinated intervals](uncertainty.csv) fell below −2 points. The positive isolated results at high correlation answer a conditional question.

Keep the primary result visible in the abstract. A negative result can support the paper. Choosing a favorable correlation or G after seeing the results would change the question. A prospective replication should specify whether it tests benefit or quantifies the failure.

### 2. Separate cancellation from the cost of threshold calibration

Equal synchronized shifts cancel from the peer difference by construction. The combined rule F still receives the individual score C. Its decision can change because its calibrated threshold is higher.

I recounted upward crossings from the saved first-fit event arrays at correlation 0.5. Each row contains 16,000 episodes. The middle column applies the F threshold to C alone. It diagnoses the mechanism and has no independent budget guarantee.

| Event | C at C threshold | C at F threshold | F at F threshold |
|---|---:|---:|---:|
| Isolated vessel turn | 1,643 | 680 | 3,451 |
| Coordinated vessel turn | 1,643 | 680 | 694 |
| Isolated county shift | 6,886 | 5,148 | 9,759 |
| Coordinated county shift | 6,886 | 5,148 | 5,411 |

Raising the vessel threshold from 0.58485 to 0.72937 cost 963 coordinated detections on net. Adding the relative score at that threshold restored only 14 on net. The same addition produced 2,771 more isolated detections. These are differences in counts. A change in the preceding alarm state can also affect onset counts. Avoid attributing the entire F loss directly to subtraction.

### 3. The attribution reversal survived a separate implementation check

I simulated five explicit streams with four peers, bypassing the compressed peer generator in [Milestone 15](rolling-context.md). The check used 16,000 new episodes, correlation 0.8, the existing thresholds and scale, and seven consecutive overlapping windows of 30 reports. Each window used the existing motion and detector routines. The target and peer turns were identical 12-degree changes at 4 m/s.

| Condition | C alerts | F alerts | G alerts |
|---|---:|---:|---:|
| Quiet | 28 | 30 | 29 |
| Target alone | 1,679 | 10,603 | 10,783 |
| All five | 1,679 | 688 | 829 |
| Peers alone | 28 | 10,297 | 1,961 |

For G, coordinated minus peers-only alerts equaled −7.08 percentage points with paired standard error 0.31 points. C produced identical decisions for identical target histories. The separate simulation checks the mechanism. It shares the model, thresholds and assumptions. Reserve audit seed 161515 from confirmation.

To reproduce the check, use NumPy default_rng with that seed. For each of 32 batches draw standard normal arrays of shapes (1, 36, 500) and (5, 36, 500) in that order. Multiply the first by the square root of 0.8 and the second by the square root of 0.2. Sum and multiply by 5 m. For each turning vessel add 40 sin(12°) metres times the report number from 1 to 6 after warm-up. Apply vessel_errors and target_trial.detectors with width 1 to each sliding window. Count any inactive-to-active transition over six decisions.

### 4. Verify the strength of the inference before registration

- The 99 [rolling quiet checks](rolling-context.csv) use repeated minutes and shared histories. They document tolerance compliance. They are not 99 independent replications. At correlation 0.8 the mean rates were 0.1006 for C, 0.0981 for F and 0.0991 for G per vessel-hour.
- The 48 [coordinated contrasts](rolling-context-events.csv) share episodes and thresholds. Their intervals are pointwise and conditional. The closest upper endpoint to zero was −4.375 points. For confirmation, choose a primary age and resample entire histories across ages, rules and cases. Jointly refit thresholds. Specify whether training-scale uncertainty is included.
- The [power plan](study-power.md) assumes 0.25 points of calibration variability. [Additional county fits](uncertainty.md) reached 0.28 and 0.32 points on coordinated changes. Recalculate operating characteristics with observed disagreement and calibration variation. The one-update boundary check cannot establish coverage for the sequential rule. Treat 64,000 as provisional.
- Justify the two-point margin and a separate limit for false target alerts during peer changes before registration. The primary success rule currently lacks that attribution endpoint.

### 5. Keep the external claims narrow

The vessel simulation uses a fixed cross-course direction and known noise correlation. In the county experiment standardized Gaussian shifts stand in for actual releases. Neither supplies independent field labels. [Reporting gaps](delivery.md), [filter recovery](recovery.md) and [history length](stability.md) affect calibration. Those experiments diagnose limitations. They cannot establish deployment reliability. The [literature search](literature-review.md) still lists 14 unresolved records and lacks independent screening. Avoid a priority claim.

## Verification scope

All 137 tests passed. I checked both pilot count tables, the arithmetic and tolerance of 144 matched verification rows, the C and F event counts for all six fits, and 24 first-fit percentile intervals against saved bootstrap draws. I checked all 99 rolling quiet counts and all 192 paired rolling event rows for count consistency. I also ran the separate simulation above.

I did not regenerate every calibration, resample every bootstrap draw, rerun the external county pilot or verify the bibliography against new sources. The workspace includes untracked study scripts and reports. A clean checkout of the current commit cannot reproduce the full paper. Before submission, archive the exact sources, input metadata, dependency lock, seeds and results. Test reproduction from that snapshot.
