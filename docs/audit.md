# AIS tracker code audit

[Tracker guide](engine.md) · [February results](engine-results.txt) · [January channel study](channels.md) · [Data sources](policy.md#january-data-sources)

## Forecast and archive audit

The revised code passed 61 tests with `uv run --locked python -m unittest -q`. The new cases cover empty and truncated CSV headers, holdout scoring without optional metadata, and a future gap that should prevent route planning.

| Reproduction command | Result before and after |
|---|---|
| `uv run --locked python holdout.py` | [February 7–9, 2023](holdout.txt) retained 135,926 forecasts. Previous-error calibration improved loss on all 12 region-days. |
| `uv run --locked python horizons.py` | [February 14–16, 2023](horizons.txt) retained 8,278 windows. Five-minute mean error stayed at 166.88 m and coverage at 94.55%. All 55 exported rows matched byte for byte. |
| `uv run --locked python spatial.py` | [February 14–16, 2023](spatial.txt) retained 35,972 moving reports. All six values per cell matched exactly across 80 New York, 51 Los Angeles and 99 Houston cells. |
| `uv run --locked python harbor.py` | [January 1, 2023](harbor-results.txt) retained nine segments and 2,378 forecasts. The offline replay was unchanged. |

### Work removed

- [Holdout calibration](../february.py) skipped speed bins, interval, type and location. Across 24 region-day tables from February 4–9, the two retained groups matched the full calculation exactly. The four omitted arrays totaled 16,909,504 bytes across runs. This measures array sizes, not peak memory.
- [Horizon scoring](../horizons.py) skipped route planning for 54 calibration and 35 test windows with gaps over 120 seconds. The terminal export still requires only two fixes.
- [Spatial scoring](../spatial.py) grouped the training cells and computed log ratios once for both estimators. Each estimator retained its original averaging order.

### Shared definitions

[Forecast tables](../forecast_data.py) now provide segment splitting and observed positions. [Tracking](../tracking.py) defines the 95% multiplier. [Harbor](../harbor.py) defines the New York bounds and both projection directions. Both ZIP readers reject empty or short headers with a format error. The regional study still requires heading and the harbor replay does not.

## Earlier tracker audit

- [x] **1. Reuse the prior forecast.** The [replay](../replay_engine.py) reads the forecast from the observation result. The [tracker](../engine.py) passes the same prior to the Kalman update. This avoids a second route search and two extra prior calculations. The public forecast method remains available.
- [x] **2. Define the MPPI controls once.** The [path module](../paths.py) defines the horizon, default seed and control scales. The engine and four studies use this definition. The sensitivity study still uses seeds 43 and 44.
- [x] **4. Share candidate trajectories.** The [channel planner](../channels.py) uses one set of samples and base costs per matched start inside the channel. It computes separate free and channel weights. The single-plan interface still accepts an optional penalty.
- [x] **7. Identify the Miami source.** The [policy module](../policy.py) names the January 2009 loader. The January policy study, the February calibration study and the diagnostic scripts use the explicit source. The old year argument remains valid for existing callers.

The changes retain the motion model, detector thresholds, calibration periods, route support rules and channel penalty.

## Verification

| Check | Result |
|---|---|
| [Sequential replay test](../test_engine.py) with 12 moving fixes | Prior calls fell from 36 to 12. Route searches fell from 24 to 12. |
| [Path tests](../test_paths.py) | All three seeds reproduced the original controls. The paired plans matched two independent plans. |
| [Source tests](../test_policy.py) and local files | All 31 January Miami tables and the first five days for each of three commercial regions matched the source arrays. |
| February 10 replay from the ZIP archive | All 7,634 fix rows, 3,880 path rows, 502 timeline rows and the example start time matched exactly. The text report also matched. |
| January 9–11 comparison from saved daily tables | All 9,208 rows and 14 columns matched the original channel scores. The text report also matched. |
| Full unit suite | 46 tests passed. The previous suite had 43 tests. |

The February replay scored 3,479 windows with a channel alternative. At 512 candidates per window, sharing the rollouts avoided 1,781,248 duplicate candidate trajectories in those windows. Each forecast still needs its final weighted path.

## Replay timing

The first separate runs took 3.53 s before the change and 4.51 s after it. A second comparison used the same fitted settings and the same in-memory February tracks for both implementations. It reconstructed the earlier duplicate calls with the current low-level math. It excluded archive reading and calibration.

After one warm-up per implementation, five paired runs alternated execution order. The median time fell from 3.573 s to 3.035 s, a reduction of 15.0%. Each run reproduced all saved arrays. This measures the local replay loop only. It does not establish the speed of archive preparation or a live feed.

## Phase one completion

- [x] **3.** Four scorers now use [one quantile loss function](../forecast_data.py). Each caller still calculates its own signed difference in the original order.
- [x] **5.** The batch comparison, standalone prediction and tracker use [one eligibility test](../policy.py). A missing match or a count of zero gives straight motion.
- [x] **6.** Three studies use the [February table loader](../study_data.py). Each study retains its own date range.
- [x] **8.** The [figure script](../engine_figure.py) skips missing timelines and labels empty groups. It leaves any previous timeline file in place and prints a warning.
- [x] **9.** The [motion module](../tracking.py) owns the rotation into course coordinates. The attribution study still exports the function. Loading the tracker no longer requires the Miami analysis.
- [x] **10.** The [experimental release rule](../policy.py) supplies a compatibility flag. The tracker returns both forecast alternatives. Only the replay selects a score with this flag.

All 48 tests at this stage passed. The February 10 replay reproduced each array and the text report exactly. The February 7–9 holdout report matched for all four regions. The timing results above refer to the earlier optimization pass.
