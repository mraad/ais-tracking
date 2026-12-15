# What is new about the cost of context?

**Systematic scoping review for the working paper | 14 December 2026**

## 1. Novelty assessment

**The strongest contribution is an empirical comparison of decisions at a common quiet alert budget.** The review found direct precedents for the inputs, the loss of shared signals and the use of parallel alarms. The evidence supports a methods evaluation paper. A claim to have invented a detector or discovered the cancellation effect would be difficult to defend.

The review asked whether earlier studies evaluated the same designated target under isolated changes, coordinated changes and shared faults. The critical comparison holds the target history fixed across methods. It compares an individual score with the maximum of that score and a standardized peer contrast. Each rule must satisfy the same quiet onset budget in its domain.

| Candidate claim | Judgment | Closest evidence |
|---|---|---|
| Peer subtraction creates a new input | Established equivalent | [Simões and Epprecht, equations 5–7](https://doi.org/10.1590/1806-9649-2021v28e062) |
| A common shift can disappear | Explicit precedent | [Thyregod, equation 8 and following discussion](https://www2.imm.dtu.dk/pubdb/edoc/imm788.pdf#page=83) |
| Monitoring common and individual changes together is new | Established objective | [Liu, MacKay and Steiner](https://doi.org/10.1080/08982110802035404) |
| Parallel alarms solve sparse and dense alternatives | Prior designs exist | [Xie and Siegmund, section 6](https://arxiv.org/pdf/1207.2386) |
| Correlation changes the value of a contrast | Established theory | [Kotekal and Gao, section 2](https://doi.org/10.1093/imaiai/iaad044) |
| The calibrated maximum can lose target detections in the tested settings | Supported development result | [Matched trial](matched-trial.md) and [paired uncertainty](uncertainty.md) |

### Wording for the paper

We quantify how a separately calibrated maximum of individual and peer-relative change scores redistributes target alerts. We pair the same histories across rules. We measure isolated hits, coordinated hits and fault alerts at a common quiet onset budget. We also measure uncertainty from threshold fitting. In two synthetic settings, stronger shared noise improved isolated sensitivity while coordinated sensitivity remained lower than for the individual rule.

No reviewed passage established this complete comparison. That finding is conditional on the search and access limits in Section 4. The exact combination of design choices has scientific value only if it resolves a question that simpler comparisons leave open.

## 2. The closest precedents

### The relative input has a classical equivalent

[Mortell and Runger (1995)](https://doi.org/10.1080/00224065.1995.11979554) model correlated production streams. [Runger, Alt and Montgomery (1996)](https://doi.org/10.1080/00207549608905074) use principal components. [Colbeck (1999), chapter 2](https://mspace.lib.umanitoba.ca/bitstream/handle/1993/1941/MQ41655.pdf#page=11) explicitly distinguishes a shift in one stream from a shift in every stream. [Thyregod (2001)](https://www2.imm.dtu.dk/pubdb/edoc/imm788.pdf#page=83) explains why between-stream variance ignores a uniform shift.

[Epprecht, Barbosa and Simões (2011)](https://doi.org/10.1590/S0103-65132011005000022) use deviations from a common level. [Simões and Epprecht (2021)](https://new.scielo.br/j/gp/a/nNXQS3QnmXg5Wn7YyRg5FTM/?lang=en) give the residual equations and apply exponential smoothing. Their construction exposes a direct equivalence.

Let $x$ be the target error, $m$ the mean of $n$ peers and $g$ the mean across all $n+1$ streams. For equal weights,

$$
g = (x + n m)/(n+1),\qquad x-m = \frac{n+1}{n}(x-g).
$$

The positive scale factor cancels when each contrast is divided by its own quiet standard deviation. With the same fixed peers, histories and downstream detector, both standardized inputs therefore give identical decisions. This identity applies to the input. A chart that monitors extrema across streams can still make different decisions from a sequential detector for one target.

The [mathematical supplement](signal-loss.md) expresses the trade-off in terms of affected peer weight. This is a useful interpretation of the variance calculation. The review cannot establish priority for the formula. [Kotekal and Gao (2023)](https://doi.org/10.1093/imaiai/iaad044) already separate the common direction and its orthogonal complement in equicorrelated Gaussian testing. [Liu, Gao and Samworth](https://arxiv.org/abs/1907.10012) study sparse changepoint detection limits. A fixed contrast with a specified target answers a different question from a minimax test over unknown alternatives.

### Retaining both channels also has precedents

[Liu, MacKay and Steiner (2008)](https://uwaterloo.ca/statistics-and-actuarial-science/sites/default/files/uploads/documents/2008_monitoring_multiple_stream_processes_qe.pdf) monitor overall and individual means. [Barigozzi, Cho and Fryzlewicz (2018)](https://stats.lse.ac.uk/fryzlewicz/cpf/cpf.pdf) separate common and idiosyncratic changes in factor models. [Mirhosseini (2025)](https://stars.library.ucf.edu/etd2024/350/) describes online monitoring of both components in economic series. The dissertation abstract supports this architectural comparison. It does not establish how the proposed target-level endpoints would compare.

The manuscript's individual score still contains both the target and shared components. It is not a pure common-factor score. This distinction matters when choosing a comparator.

## 3. What the paper can add

### Separate the alert budget from the event response

[Xie and Siegmund (2013), section 6](https://arxiv.org/pdf/1207.2386) run mixture rules for different affected fractions in parallel. They account for the joint false alarm requirement. [Chen, Wang and Samworth (2022)](https://doi.org/10.1111/rssb.12447) address sparse and dense changes online. [Halme and Koivunen (2026)](https://doi.org/10.3390/e28050566) review multi-stream quickest detection. These are strong precedents for combining evidence across alternatives.

A global alarm asks whether some stream changed. Our endpoint asks whether a particular target produced a new alert in the next six updates. Average run length measures time to an alarm under specified conditions. The study counts upward crossings per quiet exposure after warm-up. Persistence and reset rules matter. No conversion between those quantities is assumed. See [Shin, Ramdas and Rinaldo (2024)](https://doi.org/10.51387/23-NEJSDS51) for formal run-length guarantees.

At a single update, thresholding a maximum is equivalent to testing whether either score exceeds the same threshold. For onset counting, the previous maximum must also be at or below threshold. A continuing peer alarm can therefore hide a new individual crossing. A separately fitted threshold can also remove an individual alert. The current event totals combine these mechanisms. They do not estimate the share attributable to each.

### Distinguish the applications

[Historical AIS research](https://arxiv.org/abs/2004.03722) already covers vessel behavior anomalies. [Group discovery in maritime AIS](https://escholarship.org/uc/item/77v9d9kz) addresses coordinated groups. [Kim et al.](https://arxiv.org/abs/2512.20086) describe node, edge and graph anomalies. These studies rule out broad claims about introducing maritime group analysis. Our simulated vessel cases assign the same target turn to two peer configurations. No external labels establish operational sensitivity.

[Rajala et al. (2023)](https://link.springer.com/article/10.1007/s13253-023-00546-1) use spatial dependence in changepoint estimation. The county pilot uses a lagged warning prior. The matched county simulation uses a contemporaneous residual. Keep those effects separate. The [GNSS review](https://www.mdpi.com/1424-8220/26/17/5557) also explains why shared observations may contain physical signals. Agreement alone cannot label a disturbance as a fault.

### Most informative comparison before submission

1. Add a common-level chart alongside a centered residual chart.
2. Define how each chart assigns an alarm to the target.
3. Calibrate the combined onset rule on separate quiet histories.
4. Verify the achieved rate on fresh histories.
5. Compare paired target decisions on the three event classes.
6. Separate losses from threshold changes and losses from an already active alarm.

Treat this as a proposed comparison. The current evidence establishes a cost for the tested maximum rule. It cannot establish an unavoidable cost for every combination rule.

## 4. Search and screening record

**Scope.** This is a single-reviewer, rank-limited systematic scoping review. It addresses overlap with earlier methods. It does not pool effect sizes or certify priority. The search occurred after the experiments. No review protocol was registered.

**Sources.** On 14 December 2026, the review used 35 general web queries and four arXiv literature queries. English search terms covered process control, sparse and dense detection, factor models, common-mode filtering, spatial dependence, peer comparison, maritime groups and evaluation. No lower publication year was imposed. Some strings name recent years. Follow-up searches used references and terminology from earlier results. Source openings and bibliographic checks do not count as additional records.

**Sampling.** Retain the first five displayed records per query in returned order, including duplicates. An arXiv excerpt can repeat the same paper. Use the underlying paper for extraction. Combine copies by DOI, arXiv identifier, matching publication details or the same document on different hosts. Preserve the first representative ID. A duplicate may supply a better accessible copy. Replace temporary signed links with stable article links.

| Stage | Count | Interpretation |
|---|---:|---|
| Ranked records | 195 | 39 searches times five positions |
| Duplicates (D) | 95 | Repeated works, excerpts or versions |
| Distinct records screened | 100 | Title and available summary or text |
| Related technique (T) | 26 | No direct comparison for a selected claim in the inspected material |
| Adjacent application (A) | 27 | Context only, outside the focused synthesis |
| Unresolved (U) | 14 | Insufficient access, identity or usable detail |
| Outside scope (N) | 6 | Unrelated topic or software guidance |
| Retained (K) | 27 | Direct evidence for a mechanism, comparator, application or evaluation claim |

**Extraction.** Include primary studies, reviews and theses when the inspected material identifies a specific precedent. Use the evidence table to distinguish abstract-level support from selected equations and passages. A source can establish a precedent from its abstract. An abstract cannot establish that the full study omitted a comparison. The counts describe this sample. The unresolved records remain open.

**Limits.** Ranked searches can miss papers that use different terms. The two search interfaces overlap. No independent reviewer checked the classifications. Subscription databases, exhaustive citation tracing and non-English searches remain outstanding. Before asserting a priority claim, expand the search in Scopus, Web of Science and IEEE Xplore. Retrieve the unresolved records. Request independent screening.

[Exact queries](review-searches.csv) · [Screening decisions](review-screening.csv) · [Evidence by study](review-evidence.csv) · [Working paper](change-paper.md)
