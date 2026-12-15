# Does the harbor forecast transfer?

**Local route history helped in three commercial vessel samples. Miami favored simpler forecasts.** Check a regional model against straight motion and the Kalman filter before relying on its route library.

<img src="regions.png" width="640" alt="The correction reduces error for New York, Los Angeles and Houston. The original Kalman filter and straight motion perform best in Miami.">

[Regional results](regions.txt) · [Miami results](miami.txt) · [Regional code](../regions.py) · [Miami code](../miami.py)

## What changed by region?

The next-report test measures mean distance to the reported position. The 95% circle uses separate scales for moving and slow reports. The filter keeps its original forecast when no route matches.

| Region | Next reports | Kalman | Corrected | Coverage |
|---|---:|---:|---:|---:|
| New York | 8,677 | 25.01 m | 20.74 m | 93.14% |
| Los Angeles and Long Beach | 4,155 | 21.51 m | 20.55 m | 93.43% |
| Houston and Galveston | 17,722 | 30.95 m | 20.85 m | 94.63% |
| Miami, exploratory | 17,169 | 20.69 m | 21.60 m | 95.79% |

The five-minute test compares all three methods on the same matched starts in each region. A lower [energy score](paths.md#evaluation) means the set of forecast paths better describes the observed path.

| Region | Matched / eligible | Straight | Historical branches | MPPI |
|---|---:|---:|---:|---:|
| New York | 2,982 / 3,184 | 153.03 m | 86.91 m | 83.26 m |
| Los Angeles and Long Beach | 951 / 1,155 | 140.90 m | 110.02 m | 103.37 m |
| Houston and Galveston | 8,851 / 8,906 | 141.84 m | 71.34 m | 68.80 m |
| Miami, exploratory | 3,168 / 8,052 | 147.50 m | 176.03 m | 158.95 m |

Houston showed the largest next-report improvement, 10.10 m. Miami matched only 39% of eligible starts. Even within those matches, a straight path scored better than MPPI. The Miami data differ in year, vessel mix and reporting patterns. This comparison cannot isolate which difference matters.

## What changed over time?

The New York test kept the local route library and uncertainty scales fixed across years.

| Fit → test | Reports | Kalman → corrected | Overall coverage | Moving | Slow |
|---|---:|---:|---:|---:|---:|
| 2020 → January 9–11, 2023 | 19,232 | 18.71 → 16.05 m | 89.07% | 96.03% | 81.73% |
| 2023 → January 1–7, 2020 | 28,598 | 22.13 → 18.32 m | 96.69% | 96.23% | 97.06% |

**The forward coverage shortfall was concentrated in slow reports.** The slow radius multiplier was 0.5467 in 2020 and 0.9258 in 2023. Moving reports retained about 96% coverage in both directions. Monitor the classes separately. The reverse test measures transfer to an earlier period. The 2023 test dates were already used in the [channel study](channels.md).

## Can turn reports corroborate change alerts?

The Miami geodatabase has 1,365,578 broadcasts from 802 distinct identifiers, including a few records at the month boundaries. Only 31 distinct identifiers appear in nonempty MMSI fields in the Vessel table. Ten link to a cargo or tanker type. Those linked broadcasts contain only seven nonzero values in the candidate numeric turn range before screening. The Miami study therefore includes all vessel types with nine-digit identifiers. The second copy of the geodatabase has matching counts and dates. It contributes no additional observations here.

The position-only detector uses the [variance-preserving path model](../model.py) on each signed Kalman error. An alert starts when either recent-change probability reaches 50% from below. We omit later reports in that alert run. The comparison uses all below-threshold updates. Both groups require a prior speed of at least 1 m/s and two consecutive reporting intervals of at most 120 seconds.

### Miami, January 6–31, 2009

| Corroborating observation | Alert onset | Below threshold |
|---|---:|---:|
| Absolute heading change at least 5° | 1,427 / 7,232 (19.73%) | 7,048 / 63,891 (11.03%) |
| Estimated absolute turn rate at least 5°/min | 381 / 6,231 (6.11%) | 2,473 / 55,686 (4.44%) |

Of 9,510 eligible alert onsets and 82,243 below-threshold reports, each comparison uses only available values. We wrap heading differences across north. We exclude headings outside 0–359°. The heading and turn rate comparisons use different units and time spans.

The database labels turn rate in degrees per minute, but the stored integers span 0–255. The [US Coast Guard message specification](https://navcen.uscg.gov/ais-class-a-reports) describes a signed byte. We tested that interpretation by subtracting 256 from values above 127, excluding −128 and ±127, then computing `sign(code) × (code / 4.733)²`. Of 797 paired changes above both thresholds, 711 agreed in direction. This supports the sign interpretation. It cannot verify the units or the original export process.

**The relationship reversed for longer intervals.** A follow-up check grouped heading comparisons by the interval ending at the scored report.

| Interval | Heading change ≥ 5° at onset | Heading change ≥ 5° below threshold |
|---|---:|---:|
| Up to 60 seconds | 1,234 / 5,326 (23.17%) | 6,695 / 62,170 (10.77%) |
| 61–120 seconds | 193 / 1,906 (10.13%) | 353 / 1,721 (20.51%) |

The Kalman filter uses elapsed seconds. The detector counts received reports. A gap changes the physical duration of the three-update window. The comparison also uses an absolute angle, which allows more time for a change over a longer interval. These are possible explanations. A fixed-duration comparison on fresh data could test them.

Most onsets lacked a large observed heading change. These observations come from the same AIS stream. They cannot establish independent maneuver detection accuracy. Vessel identity, missing fields, elapsed time and speed may affect the comparison.

## Study design

- The seven 2020 CSV files contain 48,734,843 reports. The three boxes select 64,986, 121,892 and 224,911 records respectively for cargo and tanker codes 70–89 before track screening.
- The [regional definitions](../regions.py) give longitude and latitude bounds. New York retains the original projection. The other regions use local east and north meters with longitude scaled by the cosine of the center latitude.
- Each day starts fresh. The first report per vessel and second wins. The [shared screen](../harbor.py) splits gaps over 300 seconds and speeds over 20 m/s. Retain at least 30 positions and 1 km displacement from the first point.
- Within each region, January 1–2 supply next-report corrections. January 3–5 calibrate uncertainty. January 1–5 supply five-minute routes. January 6–7 test both forecasts. Miami uses 2009. The three commercial samples use 2020.
- The regional tests use the [five-minute MPPI settings](paths.md) with seed 42. No channel penalty is applied. The models use local histories. The results test a common method trained separately in each location.
- The complete track and follow-up requirements make this a retrospective study. Windows overlap. The same vessel may appear on multiple days. The counts describe observations. They cannot establish how many voyages are independent.

## Reproduce locally

The study uses the existing uv project, the DuckDB command line and GDAL with OpenFileGDB support. Use the seven local CSV files and one copy of Miami.gdb.

Set the [source paths](data.md#set-the-source-paths) for this study in the current terminal.

1. Create the working directory with `mkdir -p output`.
2. Place the January 2023 NOAA daily archives for days 01–05 and 09–11 in `output/` using the [archive naming convention](../README.md#rebuild-the-historical-experiment).
3. Run `uv run --locked python regions.py "$AIS_CSV"`.
4. Run `uv run --locked python miami.py "$MIAMI_GDB"`.
5. Run `uv run --locked python regions_figure.py`.
6. Run `uv run --locked python -m unittest -q`.

The scripts read the external archives without changing them. The 2023 forecast cache stays under the ignored output folder. The reports contain aggregate metrics. The regional comparison supersedes the preliminary local adapter. It reads each source date directly.
