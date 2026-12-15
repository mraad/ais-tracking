# Can a rolling detector preserve turn sensitivity?

**Milestone 14 · Exploratory vessel simulation**

[Quiet results](rolling.csv) · [Paired results](rolling-events.csv) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. A stable quiet rate came with fewer detected turns

A rolling version of the individual detector C kept the latest 30 positions. One fixed threshold met the quiet alert tolerance in all 11 consecutive minutes. The hourly rate ranged from 0.0955 to 0.1008. With the same alert budget, the rolling rule detected fewer turns than the full-history control at all six test ages.

![Quiet alert rates and paired differences. Green marks the quiet tolerance. Vertical bars show pointwise 95% intervals. The two rolling curves nearly coincide.](rolling.png)

The table gives the percentage of 16,000 turns that produced a new alert within 60 seconds. Differences are rolling minus full in percentage points.

| Prior reports | Rolling | Full | Difference | Paired 95% interval |
|---:|---:|---:|---:|---:|
| 30 | 10.06 | 10.40 | -0.34 | [-0.60, -0.09] |
| 42 | 9.73 | 10.66 | -0.94 | [-1.24, -0.64] |
| 54 | 10.54 | 11.32 | -0.78 | [-1.11, -0.44] |
| 66 | 9.78 | 10.74 | -0.96 | [-1.29, -0.63] |
| 78 | 9.93 | 10.98 | -1.05 | [-1.38, -0.71] |
| 90 | 9.94 | 11.03 | -1.09 | [-1.43, -0.74] |

At 90 prior reports, the rolling rule detected 318 turns that the control missed. It missed 492 turns that the control detected. The net loss was 174 detections. Median delay among detected turns was 20 seconds for both rules. With misses assigned 60 seconds, mean delay was 55.68 seconds for rolling and 55.19 seconds for full history.

## 2. Move the window at every report

The [history-length study](stability.md) restarted both components once before each test minute. During that minute the number of reports increased. This experiment moves the window at every update.

Each simulated vessel travels east at 4 m/s. The true north coordinate stays constant during quiet monitoring. Independent Gaussian position errors have a standard deviation of 5 m. Reports arrive every ten seconds without gaps.

1. Receive the 30th report.
2. Initialize the motion filter with the first two positions in the window.
3. Compute the 28 standardized north-position errors in time order.
4. Compute the final individual change score C.
5. Save the decision as the preceding alarm state.
6. At the next report, move the window forward by one position.
7. Repeat the calculation on the new 30 reports.
8. Count a new alert only when the preceding state was inactive and the current state is active.

The replay computes 67 scores from 96 reports. The first score establishes the initial state. The remaining 66 decisions span 11 consecutive minutes. The previous decision crosses each minute boundary. No report outside the current window enters the score. The preceding decision can still depend on the report that just left the window.

### Calibration and controls

We fitted one rolling threshold on the first minute. We fitted separate full-history thresholds at 30, 42, 54, 66, 78 and 90 prior reports. Each full-history comparison uses the same threshold for the preceding score and the next six decisions. These six controls are separate benchmarks. They do not simulate changing a threshold on a live stream.

Each fit produced 4,000 onsets in 40,000 quiet vessel-hours. We froze the thresholds before verification. The same original six thresholds from [Milestone 13](stability.csv) provide a separate check on both methods.

The independent verification split supplies 2,400,000 histories. Each minute provides 40,000 vessel-hours. The allowed range is 3,600 to 4,400 onsets per minute across those histories. Only ages where both new fits passed could enter the paired event comparison.

## 3. Interpret the comparison

The fitted rolling threshold was 0.584328. Full-history thresholds increased from 0.586826 at 30 reports to 0.616638 at 90 reports. All six full-history controls passed independent verification. The six original thresholds passed all 36 rolling checks. With full history they passed seven of 36 checks.

The left panel of the figure averages the original fits. Its other curves use the new thresholds. Only the new fits enter the paired comparison. The two methods met the same tolerance. Their observed quiet rates differed slightly. The experiment compares the fitted rules as a whole.

### Separate a turn from a measurement fault

The turn changed course by 12° at constant speed. The fault displaced all subsequent target positions 20 m north without a turn. The two cases used identical noise. C sees only the target. Peer participation cannot change its decision.

After 90 prior reports the rolling rule flagged 22.85% of faults. The full-history control flagged 22.76%. The difference was +0.09 percentage points with a paired interval of [−0.34, +0.54]. Five of the six fault intervals included zero. The study gives little evidence of a consistent reduction in fault alerts.

The rolling rule met the quiet budget under uninterrupted reporting. It lost 0.34 to 1.09 percentage points of turn sensitivity. We did not set a practical loss limit for this secondary comparison. These findings do not establish equivalence. The study covers one window length, one turn size and one noise model. It does not test missing reports or peer scoring.

### Reproduce the files

1. Install the environment with `uv sync --locked`.
2. Run `uv run python -m unittest test_rolling test_stability`.
3. Run `uv run rolling.py`.
4. Run `uv run rolling_events.py`.
5. Run `uv run rolling_figure.py`.

Splits 14000 and 14001 supply calibration and verification. Each uses eight random streams. The [quiet table](rolling.csv) gives hourly rates and pointwise normal 95% intervals from episode onset counts. Each history contributes several minutes. Do not treat them as independent samples.

Split 14002 supplies events. The [paired table](rolling-events.csv) gives episode counts, percentages, delays and rolling minus full differences. Added and removed count episodes where only one rule alerted. The pointwise 95% intervals use 10,000 paired bootstrap samples of episode IDs conditional on the fitted thresholds. They exclude calibration uncertainty.
