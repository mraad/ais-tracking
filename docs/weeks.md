# Did a week of traffic change?

[Project overview](../README.md) · [Order of a track](unraveled.md) · [Prepare the data](data.md)

**Exploratory study | Commercial traffic in three ports and all vessels in Miami | February 1–14, 2023**

## Result

**No port shows a clear change between February 1–7 and February 8–14.** The lowest of the 16 p values is 0.010, for Houston. With 16 comparisons, one value that low is not convincing (0.16 after a Bonferroni correction).

**Counts in a grid found planted changes better than sliced transport.** Treating each unraveled track as one point let sliced transport see a change of direction, which positions alone cannot show. A grid that also counts courses saw it much sooner.

![Share of planted changes found, averaged over four ports. The grid with course finds 94% of the largest reversals, against 29% for sliced transport on unraveled tracks. Only the grids find tracks moved to starboard. All methods are close for lost traffic.](weeks.png)

| Planted change, mean of four ports | Sliced, positions | Sliced, unraveled tracks | Grid | Grid and course |
|---|---:|---:|---:|---:|
| None (should be near 5%) | 5% | 6% | 5% | 5% |
| 20% of northbound tracks reversed | 5% | 9% | 5% | **33%** |
| 40% of northbound tracks reversed | 5% | 29% | 5% | **94%** |
| All tracks 100 m to starboard | 5% | 6% | 61% | **69%** |
| All tracks 200 m to starboard | 5% | 5% | 87% | **99%** |
| 20% of tracks lost in the north | 34% | 33% | **35%** | 10% |
| 40% of tracks lost in the north | 48% | 48% | **57%** | 49% |

Results differ between ports. For example, 20% of tracks lost in the north was found almost always in Houston and in 11% to 13% of cases in Miami with sliced transport or the grid.

Sliced transport measures how far the traffic must move. Daily traffic already moves by kilometers from one day to the next, which hides a shift of 200 m. Opposite courses also shift to opposite sides, so the shifts partly cancel. The grid compares each place with itself.

## The two weeks

| Port | Tracks, week 1 / 2 | Sliced, positions | Sliced, unraveled | Grid | Grid and course |
|---|---:|---:|---:|---:|---:|
| New York | 260 / 236 | 0.214 | 0.264 | 0.428 | 0.922 |
| Los Angeles | 110 / 181 | 0.341 | 0.323 | 0.088 | 0.199 |
| Houston | 425 / 414 | 0.010 | 0.011 | 0.133 | 0.722 |
| Miami | 987 / 1,088 | 0.674 | 0.650 | 0.586 | 0.498 |

The last four columns are p values. In Houston, the center of the traffic was about 0.8 km farther east and 0.8 km farther south in the second week. A third week would show whether that is more than chance.

The methods compare where and how vessels sail, not how many. Los Angeles had 65% more tracks in the second week. This study does not test that difference.

## Method

1. Cut the tracks into windows of 36 positions, one minute apart, as in the [study of track order](unraveled.md).
2. Describe each day. **Sliced, positions** uses all positions as one cloud. **Sliced, unraveled tracks** uses one point per window, whose 72 coordinates are its positions in order. **Grid** uses the share of positions in each 1 km cell. **Grid and course** also divides each cell into eight courses.
3. Calculate the distance between all pairs of days.
4. Compare the split into two weeks with all 3,432 ways to divide the 14 days in halves. The p value is the share that separates the days at least as well. Both weeks contain each weekday once.

For the planted changes, 400 random halves of the days received the change. A change counts as found if the p value is at most 0.05.

- **Northbound reversed:** a share of the vessel tracks that end farther north sail the same positions in the opposite order.
- **Moved to starboard:** all windows move to the right of their course.
- **Lost in the north:** a share of the vessel tracks disappears from the northern half of the traffic. This change was added after a first run, to include a change over a wide area.

## Limits

- Planted changes are simplified. Real changes can be easier or harder to find.
- Each planted change was drawn once per port. The percentages show how detection depends on the days, not on the draw.
- The test treats days as interchangeable. Traffic on consecutive days can be related, which makes low p values less reliable.
- The cell size, the eight courses and the number of directions were set once and not tuned. A sliced distance on other scales or features may do better.
- Windows of one track overlap, but the test compares days, so this does not inflate the evidence.

## Reproduce

1. Prepare the tables for February 1–14 with the [data guide](data.md).
2. Run `uv run --with sliced-transport python weeks.py > docs/weeks.csv`. It takes about 50 s and 3.5 GB.
3. Run `uv run weeks_figure.py`.
4. Run the tests with `uv run --with sliced-transport python -m unittest test_weeks`. The full suite skips them without PST.
