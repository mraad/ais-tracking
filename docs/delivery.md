# When vessel reports arrive late

**Milestone 10 · Exploratory simulation**

[Results](delivery.csv) · [Simulation](../delivery.py) · [Paper](change-paper.md) · [Protocol](change-protocol.md)

## 1. Does the quiet alert budget survive a delay?

A five-second delivery delay can make the previous peer report the latest available report. That report describes motion ten seconds before the target measurement. At noise correlation 0.8, using it raised the quiet alert rate for G to 308 times the planned budget.

![Quiet alert rate for G on a logarithmic scale. The dotted line marks the budget. The two curves near one overlap.](delivery.png)

The table shows G at correlation 0.8. Each row uses the same six sets of thresholds. The budget is 0.10 new alerts per vessel-hour. The last two columns give the percentage of episodes with at least one new alert. In the last column only the peers turn.

| Delivery and rule | Rate / budget | Target turns alone | Peers turn alone |
|---|---:|---:|---:|
| Synchronized | 0.95 | 67.88% | 12.36% |
| Peers 5 s late, exact time | 1.04 | 10.21% | 0.13% |
| Peers 5 s late, reuse | 308.38 | 91.52% | 20.21% |
| Alternating loss, reuse | 103.47 | 82.09% | 10.32% |
| Peer gap, exact time | 31.07 | 34.88% | 17.18% |
| Target gap, exact time | 11.82 | 76.97% | 5.84% |

The higher detection rate with reuse comes with alerts in 42.10% of quiet minutes. The exact-time rule used the individual detector for all six decisions during the five-second delay. It supplied no peer evidence during that minute.

## 2. Separate measurement time from receipt time

Five vessels report every ten seconds. Each stream starts with 30 complete reports. Time zero is the first scheduled measurement affected by the intervention. Count decisions when the target report arrives from zero up to but excluding 60 seconds. Never wait for a peer. Never revise a decision.

Each motion filter processes received fixes in measurement order. It uses elapsed measurement time across gaps. At each target receipt, select the latest available report from each of four fixed peers. Exclude peer measurements later than the target measurement. Peer age is the target measurement time minus the peer measurement time.

The exact-time rule requires zero age for every peer. The reuse rule permits up to ten seconds. Test both rules when they select different reports. The following changes start at time zero.

| Schedule | Change | Target decisions | Fallbacks, exact / reuse |
|---|---|---:|---:|
| sync | None | 6 | 0 / 0 |
| target_delay | Target arrives 15 s late | 5 | 0 / 0 |
| peer_delay | Each peer arrives 5 s late | 6 | 6 / 0 |
| mixed_delay | Peers arrive 0, 5, 10 and 15 s late | 6 | 6 / 5 |
| alternating | Two peers miss each fix in turn | 6 | 6 / 0 |
| peer_gap | All peers miss the first three fixes | 6 | 3 / 2 |
| target_gap | Target misses the first three fixes | 3 | 0 / 0 |
| blackout | Target misses all six fixes | 0 | 0 / 0 |

C uses target errors. F takes the larger of C and the score for the target error minus the mean peer error after scaling the difference. G uses F only when the absolute sum of the last three paired target errors exceeds the absolute sum of the corresponding peer means. Otherwise G uses the C score with the G threshold.

If any peer exceeds the age limit, F and G use the C score **and the C threshold**. The relative path skips that pair. The individual path continues. A new alert requires a transition from below or at threshold to above threshold. The previous decision remains in effect across a gap or a rule switch. A switch can therefore change the onset count.

A target blackout gives no decision. It counts as a miss for a turn. A zero quiet rate during a blackout indicates lost coverage.

## 3. Interpret and reproduce the trial

The [previous trial](stagger.md) varied turn times. This trial fixes turn times and varies delivery. Each noise correlation (0, 0.2, 0.5 and 0.8) uses 16,000 paired episodes per intervention. The target turns 12° alone, all vessels turn together, only peers turn or all positions shift 20 m north. Split 10001 preserves the noise across schedules and interventions.

With synchronized reports at correlation 0.8, G flagged 5.12% of coordinated turns and 12.36% of unchanged targets when peers turned. The difference was −7.24 percentage points. The pointwise 95% interval was [−7.87, −6.61]. This repeats the negative result from Milestone 9 on fresh episodes.

Split 10000 supplies 240,000 quiet minutes per condition. Each fit therefore has 4,000 vessel-hours and a budget of 400 onsets. Divide the mean of the six onset counts by 400 to reproduce the plotted ratio. The fits share the same episodes. This check uses one tenth of the planned verification exposure.

### Why exact times can still fail

The synchronized scale assumes that the streams share part of the same error. Older observations can remove that advantage. After a peer gap, the first new peer error spans 40 seconds. The target error spans ten seconds. Equal end times do not ensure equal filter histories. The trial measures the combined effect of filtering, scaling and state retention. It cannot assign the excess to one cause.

### Reproduce the files

1. Install the environment with `uv sync --locked`.
2. Check the inputs in [matched-trial.csv](matched-trial.csv) and [target-trial.csv](target-trial.csv).
3. Run `uv run python -m unittest test_delivery`.
4. Run `uv run delivery.py`.
5. Run `uv run delivery_figure.py`.

In the CSV, receipts, fallback and stale count decisions per episode. Stale means at least one accepted peer was older. Delay includes a 60-second penalty for misses. Interpret delay only for target turns. The peers_only rows give coordinated minus peers-only alert percentages. The interval uses 10,000 paired resamples of episode IDs conditional on the six fits.

These fixed schedules omit reordering and variable network delays. They do not estimate their frequency in AIS data. Test recovery after gaps on independent quiet histories before comparing sensitivity at a common budget.
