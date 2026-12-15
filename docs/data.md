# Prepare AIS data

[Project overview](../README.md) · [Tracker guide](engine.md) · [Forecast export](horizons.md)

Use this guide to select input files and check derived tables. The [simulation](../README.md#run-the-simulated-trial) and the [offline replay](harbor.html) need no source files.

## Select the source files

| Study | Required input | Preparation |
|---|---|---|
| Nine-port validation | January 1–7, 2020 CSV files with Heading, COG and VesselType | [Nine-port procedure](nine-ports.md#reproduce-the-study) |
| January harbor replay | January 1, 2023 AIS archive and county outlines | [Harbor procedure](../README.md#rebuild-the-historical-experiment) |
| January route studies | January 1–11, 2023 AIS archives for the full sequence | [Field](field.md#reproduce-the-comparison), [route correction](mppi.md#reproduce), [paths](paths.md#reproduce) and [channels](channels.md#reproduce) |
| Regional comparison | January 1–7, 2020 CSV files, January 2009 Miami geodatabase and selected January 2023 archives | [Regional procedure](regions.md#reproduce-locally) |
| Four-region calibration | Regional history and January 9–14, 2023 archives | [Calibration procedure](policy.md#reproduce) |
| February validation | Regional history and February 1–9, 2023 archives | [First six days](february.md#reproduce) and [next three days](attribution.md#reproduce) |
| New York tracker | January 2020 history, February 7–10, 2023 archives and channel polygons | [Tracker procedure](engine.md#reproduce-the-archive-replay) |
| Channel exits | New York tracker inputs and February 11–13, 2023 archives | [Exit study](departures.md) |
| Spatial comparison | January 2020 history and February 1–16, 2023 tables | [Spatial procedure](spatial.md#reproduce-the-comparison) |
| Fixed-time export | January 2020 history, channel polygons and February 7–9 and 11–16, 2023 tables | [Export procedure](horizons.md#run-the-archive-example) |

The January 2020 preparation program reads all seven CSV files. Some studies use only the first two or five tables. The Miami history covers all vessel types. The other three regions use cargo and tanker reports.

## Set the source paths

Run the commands from the repository root. The examples use Bash or Zsh. Replace the example paths with local paths. Set only the variables for the selected study. The shell expands these variables before it starts Python.

1. Install the Python dependencies with `uv sync --locked`.
2. Create the working directory with `mkdir -p output`.

### January 2020 commercial reports

The [regional reader](../regions.py) uses the DuckDB command-line program. Each CSV file must contain the fields `MMSI`, `BaseDateTime`, `LAT`, `LON` and `VesselType`.

1. Check the DuckDB installation with `duckdb --version`.
2. Set the directory with `export AIS_CSV="/path/to/january-2020"`.
3. List the seven files with `ls "$AIS_CSV"/AIS_2020_01_0[1-7].csv`.

### January 2009 Miami reports

The [Miami reader](../miami.py) uses the GDAL program `ogr2ogr`. It reads the `Broadcast` layer in date and object order. The query uses `MMSI`, `BaseDateTime`, `Shape`, `ROT`, `Heading`, `ReceiverType` and `OBJECTID`. The reader requires 31 consecutive dates.

1. Check the GDAL installation with `ogr2ogr --version`.
2. Set the geodatabase path with `export MIAMI_GDB="/path/to/Miami.gdb"`.
3. Inspect the layer with `ogrinfo -so "$MIAMI_GDB" Broadcast`.

### January and February 2023 archives

Keep the ZIP files in `output/`. Retain the original names. For example, `output/AIS_2023_02_07.zip` must contain `AIS_2023_02_07.csv` at the archive root. The programs read the CSV directly from the ZIP file.

| CSV column, starting at 1 | Header | Use |
|---|---|---|
| 1 | `MMSI` | Group reports by the nine-digit vessel identifier. |
| 2 | `BaseDateTime` | Check the date and determine the second of the day. |
| 3 | `LAT` | Latitude in degrees. |
| 4 | `LON` | Longitude in degrees. West longitudes are negative. |
| 7 | `Heading` | Heading in degrees for the regional studies. The harbor replay does not require this header. |
| 11 | `VesselType` | Select commercial types 70 through 89 outside Miami. |

Both readers reject empty headers and headers with fewer than 11 columns. They skip short data rows. The regional reader rejects a valid vessel record with an unexpected date. The harbor reader skips records from other dates.

## Prepare Miami heading tables

The [Miami reader](../miami.py) returns rate of turn first and heading second. The preparation command selects the second field for column 10. The [timing study](../timed.py) uses the reported heading. It excludes values outside 0–359°.

1. Set the [Miami source path](#january-2009-miami-reports).
2. Run `uv run --locked python study_data.py miami "$MIAMI_GDB"`.

This command replaces the 31 Miami tables. Rebuild any tables prepared with the earlier command that copied rate of turn into column 10.

## Calculate course from Miami positions

The [DuckDB query](../miami_course.sql) adapts the filters from `028_AIS_Density_1.ipynb`. It uses local east and north coordinates in meters to match [the regional study](../regions.py). The notebook uses Web Mercator. The distance filters can therefore select different pairs near the limits.

1. Set the [Miami source path](#january-2009-miami-reports).
2. Check the DuckDB installation with `duckdb --version`.
3. Run `bash miami_course.sh "$MIAMI_GDB"`.
4. Inspect the first records with `head output/miami_course.csv`.

The [script](../miami_course.sh) streams the Broadcast layer from GDAL to DuckDB. It replaces the local CSV after both programs finish successfully. It does not change the forecast tables.

| Filter | Rule |
|---|---|
| Input | January 2009, Miami study area, nine-digit MMSI and status 0 |
| Duplicate time | Keep the eligible record with the lowest object ID for each vessel and time. |
| Pair | Use the preceding eligible fix for the same vessel on the same UTC day. |
| Elapsed time | 50–70 s |
| Distance | 15–500 m |
| Speed | 1–20 m/s |

Each row ends at `stamp`. The coordinates `east_m` and `north_m` give the end position. The fields `dt_s`, `distance_m` and `speed_mps` describe the interval. The CSV omits vessel identifiers. Adjacent output rows can belong to different vessels.

**Course** describes the direction of displacement over the interval. **Heading** describes the direction the bow points at the end of the interval. The calculation uses `atan2(change in east, change in north)`. It converts the angle to degrees clockwise from north. East is 90°. The calculation uses no later fix.

The January run retained 112,652 intervals across 31 days. Each interval lasted 60 s. Of these intervals, 90,211 had a valid `heading_deg`. The other 22,441 had a blank heading and a calculated `course_deg`. For valid pairs, the median absolute angular difference was 3.81°. The 90th percentile was 21.22°. These differences include the effect of turns during the interval. They do not measure sensor accuracy.

Use the shorter arc to compare the two angles. For example, 359° and 1° differ by 2°. This query reproduces the comparison from the repository root.

```sql
SELECT count(*) AS intervals, count(heading_deg) AS reported,
       median(delta) AS median_deg, quantile_cont(delta, 0.9) AS p90_deg
FROM (
    SELECT heading_deg, abs((course_deg - heading_deg + 540) % 360 - 180) AS delta
    FROM 'output/miami_course.csv'
);
```

## Identify the output files

The preparation commands replace the corresponding local tables. Keep the source files separate from the derived tables. Position and time can identify a track even when a table omits the vessel identifier.

| Command or program | Local file | Contents |
|---|---|---|
| `uv run --locked python study_data.py csv "$AIS_CSV"` | `output/study_2020_1.npz` through `study_2020_7.npz` | Three regional arrays per day |
| [Miami heading procedure](#prepare-miami-heading-tables) | `output/study_miami_1.npy` through `study_miami_31.npy` | One Miami array per day |
| `uv run --locked python study_data.py archive 9` | `output/study_2023_9.npz` | Three January 9 arrays |
| `uv run --locked python study_data.py february 7` | `output/feb_7.npz` | Four February 7 arrays |
| [January forecast reader](../forecast_data.py) | `output/AIS_2023_01_01.npy` for January 1 | New York forecast cache |
| [Tracker replay](../replay_engine.py) | `output/engine.npz` | [Replay arrays](engine.md#reproduce-the-archive-replay) |
| [Fixed-time forecast](../horizons.py) | `output/ais-forecasts.csv` | Five rows per eligible terminal forecast |

The January forecast reader compares the cache time with the ZIP file and the forecast, harbor and tracking modules. It rebuilds an older cache. The regional programs read the prepared tables directly. Repeat the applicable preparation command after a change to a source file or the processing rules.

## Read a forecast table

The [forecast calculation](../forecast_data.py) uses the first two fixes to initialize the filter. A segment with 30 fixes supplies 28 forecast rows. Each row describes a forecast and the report that followed it. Column numbers below start at zero. A Python slice excludes its upper limit.

| Column | Quantity | Unit | Available before the position arrives |
|---|---|---|---|
| 0 | Requested report time | Seconds after midnight UTC | The replay supplies the time. |
| 1 | Segment number within the table | Integer index | The archive assigns this number. |
| 2–3 | Raw forecast, east and north | m | Yes |
| 4–5 | Velocity from the two preceding fixes, east and north | m/s | Yes |
| 6 | Forecast standard deviation per axis | m | Yes |
| 7–8 | Signed error divided by column 6, east and north | Dimensionless | No |
| 9 | Distance error for straight motion | m | No |
| 10 | Reported heading in the Miami reference tables and 2023 tables | Degrees | No |
| 11 | Vessel type from the preceding report, February only | Code | Yes |
| 12 | Time since the preceding report, February only | s | The replay supplies the time. |

The 2020 tables end at column 9. The February tables contain all 13 columns. The January 2023 tables and the Miami reference tables contain 11 columns.

### Check a February table

Run this example after preparing February 7. It checks the table shape and the order of time within each segment. It also reconstructs the first observed position for evaluation.

```python
import numpy as np

from forecast_data import observed_positions, split_segments
from study_data import load_february

data = load_february("New York", 7)
assert data.ndim == 2 and data.shape[1] == 13 and len(data) > 0
assert np.isfinite(data[:, :10]).all()
assert (data[:, 6] > 0).all()
segments = split_segments(data)
assert all((np.diff(segment[:, 0]) > 0).all() for segment in segments)
print(len(data), len(segments))
print(observed_positions(data)[0])
```

The reference table contains 7,277 forecasts in 37 segments. The first observed position is 6,709.0538 m east and 5,568.6456 m south of the origin.

The calculation is `observed = raw forecast + standard deviation × signed standardized error`. Use the reconstructed position only after the report arrives. A forecast that uses its own observed position will give an invalid score.

## Check a failed run

| Symptom | First check | Corrective action |
|---|---|---|
| Missing daily table | Compare the file name with the output table above. | Run the preparation command for the required day. |
| Unexpected AIS columns | Inspect the CSV header inside the ZIP file. | Select the archive with the required field order. |
| Unexpected date | Compare the report date with the file name. | Replace the mismatched input file. |
| No eligible harbor tracks | Check the date, vessel types and [segment limits](../README.md#data-and-processing). | Use the specified study archive. |
| No complete moving windows | Check the speed, report gaps and remaining segment duration. | Use a segment with five minutes of valid reference data. |
| Different channel results | Compare the source hash with the [recorded hash](engine.md#reproduce-the-archive-replay). | Record the map version with the new result. |
