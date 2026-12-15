# Does peer context help a rolling detector?

**Milestone 15 · Exploratory vessel simulation**

[Quiet results](rolling-context.csv) · [Paired events](rolling-context-events.csv) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. Context helped isolated turns but concealed coordinated turns

All 99 quiet checks passed. Both contextual rules still missed more coordinated turns than the individual detector. Across 48 comparisons, every pointwise 95% interval for the change in coordinated detection fell below the proposed limit of −2 percentage points.

![Target alerts after 90 prior reports. Individual detection stays constant as noise correlation increases. Both peer rules gain isolated detections and lose coordinated detections.](rolling-context.png)

The table shows the percentage of episodes with a new target alert at noise correlation 0.8 after 90 prior reports. A turn changes course by 12°. A shared measurement fault moves all reported positions 20 m north. The last two rows measure false target alerts.

| Intervention | Individual C | Combined F | Target check G |
|---|---:|---:|---:|
| Target turns alone | 10.51% | 66.11% | 67.38% |
| All five turn | 10.51% | 4.46% | 5.60% |
| Only peers turn | 0.14% | 64.63% | 12.16% |
| Shared position fault | 24.31% | 12.89% | 14.83% |

**The target check still reversed the expected result.** With identical peer turns, adding a target turn reduced G alerts from 1,946 to 896 in 16,000 paired episodes. The difference was −6.56 points [−7.18, −5.95]. The direction held at all six test ages at correlation 0.8.

## 2. Hold the target history fixed

Five simulated vessels travel east at 4 m/s. They report every ten seconds. North-position errors have a standard deviation of 5 m. Noise is independent over time. Every pair of vessels has the same simultaneous noise correlation. The four peers stay fixed. Reports arrive together without gaps.

Each rule uses the [rolling calculation](rolling.md). The first two reports in a 30-report window initialize each motion filter. The remaining 28 supply signed, standardized prediction errors. Each new fix advances the window by one report. A new alert requires an inactive decision followed by an active decision. The alarm state continues across minute boundaries.

| Rule | Decision score |
|---|---|
| C | Use the target score. |
| F | Use the larger of C and the score from the scaled difference between target and mean peer errors. |
| G | Use F if the target has the larger absolute three-error sum. Otherwise use C. Apply the G threshold in either case. |

For G, sum the last three signed target errors before taking the absolute value. Compare this with the absolute sum of the three corresponding peer means. The relative score uses the [existing training scale](matched-trial.csv) at each correlation.

### Generate the peer mean

Let $X$ and $U$ be independent zero-mean Gaussian position errors with standard deviation 5 m. The target receives $X$. For four peers at correlation $r$, their mean error has the following representation.

$$
M = r X + \sqrt{(1-r)(1/4+r)}\,U .
$$

Its variance is $25(1+3r)/4$. Its covariance with the target is $25r$. The shared update times make the filter linear with the same coefficients for all vessels. We can therefore filter the mean directly. We add the target and peer interventions separately. The [tests](../test_rolling_context.py) compare all scores with explicit five-vessel replays.

### Verify before scoring events

We fitted one C threshold and one threshold for each F and G correlation. Each fit used the first quiet minute and reached 4,000 onsets in 40,000 vessel-hours. Independent verification followed 2,400,000 histories for 11 consecutive minutes. The threshold stayed fixed throughout. Both C and the contextual rule had to produce 3,600 to 4,400 onsets in **each** minute to enter the comparison.

## 3. What the result supports

The hourly quiet rate ranged from 0.0951 to 0.1068 across all 11 minutes and nine threshold settings. C used the same target measurements at every correlation. F and G used separate thresholds at each known correlation. The test assumes that correlation is known in advance.

At correlation 0.5 after 90 reports, F gained 11.21 percentage points on isolated turns [10.59, 11.84]. It lost 5.91 points on coordinated turns [−6.28, −5.54]. With no shared noise, F lost 2.17 points even on isolated turns. The benefit depends on the noise and the type of change.

### Why the target matters

When all vessels turn together, subtraction removes the common displacement from the relative path. The individual path still contains the turn. F and G use higher thresholds than C. At correlation 0.8 after 90 reports, F gained 13 coordinated detections relative to C and removed 982. G gained 10 and removed 796.

When only peers turn, subtraction creates a large contrast for an unchanged target. The target check reduces this error. It still flagged more unchanged targets than turning targets when the four peers turned at correlation 0.8. A quiet alert budget alone cannot measure this error.

The study preserves the 60-second deadline. The intervention starts after 30, 42, 54, 66, 78 or 90 reports. Only the last 30 enter each rolling score. These ages give repeated checks on the same design. The test excludes missing reports, changing neighbors and unknown correlation. It does not establish historical AIS performance.

### Reproduce the study

1. Install the environment with `uv sync --locked`.
2. Run `uv run python -m unittest test_rolling_context test_rolling`.
3. Run `uv run rolling_context.py`.
4. Run `uv run rolling_context_events.py`.
5. Run `uv run rolling_context_figure.py`.

Use [quiet results](rolling-context.csv) for thresholds, onset counts and rates per vessel-hour. A blank correlation identifies C. The normal 95% intervals use episode onset counts. Splits 15000 and 15001 supply independent calibration and verification histories.

Use [event results](rolling-context-events.csv) for paired decisions. Added and removed count episodes with only a contextual or only an individual alert. Mean delay assigns 60 seconds to missed turns. Delay fields are blank for negative controls. Separation on the peers-only rows equals the coordinated alert percentage minus the peers-only percentage.

Split 15002 supplies the same 16,000 episode IDs across ages, cases and correlations. Split 15003 supplies 10,000 paired bootstrap draws per contrast. Intervals are pointwise and conditional on the fitted thresholds. Do not pool repeated IDs as independent observations.
