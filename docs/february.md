# Why did Miami need such large forecast circles?

**Large errors became much more frequent in January 2009.** The increase remained visible for the same vessels and for regular reports. On separate February 2023 data, the size of the previous forecast error helped estimate how much uncertainty to allow for the next position.

<img src="february.png" width="640" alt="Miami's large-error rate rose around January 9, 2009. In February 2023, grouping by the previous error produced the smallest mean radius.">

The shaded dates mark January 9–14. The two charts use different years and different sources. The February test evaluates the forecast rules. It cannot establish what happened to the 2009 receivers.

## January 2009 investigation

[Miami diagnostic results](diagnose.txt) · [Analysis code](../diagnose.py)

The [earlier test](policy.md) needed a 394 m mean radius for moving vessels on January 12–14. The model estimated its scale from the preceding three days. A rise in large errors raises the 95th percentile used for every moving report.

Measure the raw distance between the reported position and the Kalman prediction. Divide it by the forecast standard deviation per axis. For this investigation, a value of 10 or more is a large error. The definition measures disagreement with the motion model. A large error can result from motion, timing, an incorrect fix or track association. It is not a confirmed sensor fault.

| Moving reports | Jan 1–7 | Jan 9–14 | Jan 15–31 |
|---|---:|---:|---:|
| Count | 38,402 | 34,741 | 90,723 |
| Mean position error | 33.1 m | 97.6 m | 97.7 m |
| Large errors | 1.05% | 11.09% | 10.61% |
| Large errors with two consecutive 60 s intervals | 0.47% | 7.60% | 7.44% |
| Large errors when the preceding interval exceeded 60 s | 17.87% | 37.26% | 32.96% |

January 8 was a transition day. The daily log includes it. The comparison periods were chosen after inspecting the series. The 95th percentile on January 9–14 was 17.28 before historical correction and 17.23 after it. The large errors were already present in the Kalman output.

### Vessel and location checks

Use only two consecutive 60-second intervals. Keep groups with at least ten reports in both the first and second periods. Give each retained group equal weight.

| Matched group | Groups | Jan 1–7 large errors | Jan 9–14 large errors |
|---|---:|---:|---:|
| Same vessel identifier | 90 | 0.55% | 9.36% |
| Same predicted 2 km square | 371 | 0.22% | 7.99% |
| Same vessel, square and speed band | 98 | 1.10% | 2.75% |

Matching on all three characteristics reduced the difference and selected a smaller subset. The comparisons do not isolate causal effects. Across the 69 squares with at least 100 regular reports on January 9–14, the large-error rate ranged from 0% to 16.57%. At all reporting intervals, prior speeds of at least 7 m/s had a 19.88% rate, compared with 7.28% at 3 to under 7 m/s. The [Miami metadata limitation](regions.md#can-turn-reports-corroborate-change-alerts) prevents a reliable vessel-type analysis for 2009.

### Receiver changes

On January 9–14, 94.91% of large errors had at least 90% of their length along or against the prior course. For regular 60-second reports, the receiver-type codes showed a directional difference.

| Previous → current code | Reports | Large errors | Median signed error along prior course |
|---|---:|---:|---:|
| b → r | 1,714 | 24.62% | −38.4 m |
| r → b | 1,667 | 27.29% | +55.3 m |
| Same type | 26,416 | 5.25% | −1.0 m |

Positive values place the report ahead of the prediction. The pattern is consistent with a timing offset. The archive lacks independently verified acquisition times for this comparison. Receiver type can also vary with coverage and traffic. The current report's receiver code is used only to diagnose errors after arrival. Vessel keys stay in memory.

## February 2023 evaluation

[Full results](february.txt) · [Calibration comparison](../february.py) · [Route selection](../policy.py)

We froze the original local histories. New York, Los Angeles and Houston use January 2020 commercial tracks. Miami uses January 2009 all-vessel tracks. The February inputs use the same regional boxes and vessel eligibility rules. February 1–3 supply the initial calibration and the route reliability decisions. February 4–6 supply 128,285 next-report forecasts and 66,681 eligible five-minute windows. The radius updates daily from the last three complete days. The route selections stay fixed.

### Which information helped size the circle?

The motion baseline separates slow and moving reports at 1 m/s. The alternatives use finer speeds or split each motion class by one additional characteristic. Each subgroup requires 100 earlier reports. Sparse groups use their motion class. If the motion class also has fewer than 100 reports, use the pooled scale. Each scale is the 95th percentile of the normalized corrected error. Evaluate coverage, mean radius and [quantile loss](policy.md#update-the-radius-each-day) together. Lower loss is better.

| Miami grouping | Coverage | Radius | Loss |
|---|---:|---:|---:|
| Motion | 96.02% | 165.61 m | 10.005 m |
| Speed bands at 1, 3 and 7 m/s | 95.98% | 168.69 m | 10.095 m |
| Elapsed interval above 90 s | 95.99% | 163.51 m | 9.960 m |
| Previous vessel type code by tens | 95.49% | 146.73 m | 9.139 m |
| Predicted 2 km square | 95.84% | 167.42 m | 9.434 m |
| Previous normalized Kalman error at least 2 | 95.86% | 132.70 m | 8.345 m |

The previous-error rule reduced Miami's mean radius by 32.91 m, about 20%. The first forecast in each segment uses the low-error group. Each subsequent forecast uses the last observed error. The new position never selects its own group. The interval experiment assumes the target prediction time is known. None of these rules changes the predicted center.

| Region | Motion loss → previous-error loss | Previous-error coverage |
|---|---:|---:|
| New York | 8.101 → 7.035 m | 94.92% |
| Los Angeles | 5.544 → 4.565 m | 94.88% |
| Houston | 2.699 → 2.560 m | 95.15% |
| Miami | 10.005 → 8.345 m | 95.86% |

Houston's interval grouping had a lower loss of 2.493 m. The previous-error rule improved on the motion baseline in every region. The choice among these alternatives used the February results. Keep the existing default until the selected rule has a separate test.

### Did the route decision repeat?

| Region | Windows | MPPI on all matches | Selected policy |
|---|---:|---:|---:|
| New York | 9,235 | 116.05 m | 116.05 m |
| Los Angeles | 2,108 | 111.63 m | 108.73 m |
| Houston | 22,422 | 73.62 m | 73.62 m |
| Miami | 32,916 | 186.39 m | 178.39 m |

The same reliability rule again rejected only single-segment matches in Los Angeles and Miami. It switched 205 and 4,426 matched windows respectively to straight motion. Both policies use straight motion for unmatched windows. The table gives mean path energy scores. Lower values are better. The channel penalty was off. Overlapping windows and repeat vessels limit independence.

## Reproduce

Start with the [local study preparation](policy.md#reproduce) for the 2020 CSV files and the 2009 Miami geodatabase. The January 2023 files are optional for this study. Keep the external data and all position caches private.

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Run `uv run --locked python diagnose.py "$MIAMI_GDB"`.
2. Download the six [NOAA archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_0[1-6].zip' -o 'output/AIS_2023_02_0#1.zip'`.
3. Prepare the archives with `for d in 1 2 3 4 5 6; do uv run --locked python study_data.py february "$d" || break; done`.
4. Run `uv run --locked python february.py`.
5. Run `uv run --locked python february_figure.py`.
6. Run `uv run --locked python -m unittest -q`.

The original [regional filters](regions.md#study-design) and [five-minute model](paths.md#experiment-design) remain in effect. The data preparation scripts write only to the local project. The reports contain aggregate results.
