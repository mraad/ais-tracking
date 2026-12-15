# When does a mapped channel help a vessel forecast?

**Use the channel as a preference. Keep a forecast that allows departures.** On January 9–11, 2023, adding a channel cost improved the average path score on all three days. It increased error when vessels left the mapped area.

<img src="channels.png" width="640" alt="New York Harbor channel polygons and change in forecast score. The score improved by 0.69 m for paths that stayed inside and worsened by 3.20 m for paths that exited.">

## Five-minute forecasts

The test used 9,208 matched windows. The energy score evaluates all forecast paths and their weights. The endpoint error measures distance from the weighted mean endpoint. Lower values are better for both metrics.

| Observed group | Windows | Original energy | Channel energy | Original endpoint | Channel endpoint |
|---|---:|---:|---:|---:|---:|
| All | 9,208 | 80.11 m | 79.52 m | 136.85 m | 136.30 m |
| Stayed inside | 8,841 | 75.52 m | 74.83 m | 128.76 m | 128.09 m |
| Exited | 199 | 198.90 m | 202.09 m | 358.12 m | 362.68 m |

The 168 starts outside mapped channels retained the original forecast. Of the 9,040 starts inside, 2.20% had an interpolated position outside at a later sample. The exit label uses future observations for evaluation only. A forecast cannot use that label to decide when to apply the penalty.

The cost reduced predicted time outside the channel from 0.083 to 0.051 minutes per inside start. On observed exits, predicted time outside fell from 1.202 to 0.853 minutes. The model's preference can hide the departures we want to study. Retain the original change detector and the unconstrained path for comparison.

## How the geographic cost works

The [National Channel Framework layer](https://services7.arcgis.com/n1YM8pTrFmm7L4hs/arcgis/rest/services/National_Channel_Framework/FeatureServer/1) supplied 49 polygons and multipolygons for the harbor region. The source files identify the New Jersey and New York revisions as February and July 2026. These boundaries postdate the AIS reports. This is a retrospective map comparison. The layer includes anchorages. It does not establish water depth, clearance, safety or the limits of all navigable water.

1. Convert the polygons to the existing local coordinate system.
2. Rasterize the union at 10 m resolution.
3. Retain holes in individual polygons.
4. Check whether the last observed position lies inside the union.
5. For inside starts, sample each simulated path at 15-second intervals.
6. Add 0.25 cost units for each outside sample.
7. Recompute the MPPI control weights for each historical branch.

The [earlier experiment](paths.md) supplies the same historical paths, controls, random seed and branch frequencies to both forecasts. A minute outside costs one extra unit. The position grid uses cell centers. The exit test samples straight lines between one-minute points. It can miss short excursions. A change of channel within the union does not count as an exit.

## Can historical frequencies predict the next branch?

Use January 1–5 as the route library. Use January 6–8 to estimate a correction from 8,904 matched windows. Reserve January 9–11 for testing. Dates are separate. Windows overlap and vessels may recur, so these are not independent voyage trials.

The outcome is the observed five-minute lateral displacement relative to the initial velocity. The three classes use the same −150 m and +150 m thresholds as the historical groups. These are geometric labels. They cannot establish a vessel's intended destination or confirm a maneuver.

For each case, assign zero probability to missing historical groups. Let p be the historical frequency vector and b be the outcome proportions from calibration. Fit a single coefficient between zero and one to minimize the mean sum of squared probability errors. The resulting forecast is `0.944 p + 0.056 b`. Test this forecast separately from the MPPI path scores. The adjustment can give positive probability to a class that has no path.

| Test | Historical frequencies | Adjusted frequencies |
|---|---:|---:|
| Three-class Brier score, all windows | 0.1307 | 0.1297 |
| Brier score, 4,134 windows with multiple branches | 0.2089 | 0.2094 |
| Average confidence in top class | 92.07% | 89.49% |
| Top class accuracy | 91.75% | 91.87% |

The calibration-period proportions alone scored 0.5309. A lower Brier score is better. The adjustment improved the overall score slightly but worsened the score for multiple branches. Keep the original frequencies for the path model. A close match between aggregate confidence and accuracy cannot establish calibration at every probability level.

## Reproduce

1. Complete the [eight-day setup](paths.md#reproduce).
2. Download the next [NOAA AIS archives](https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/index.html) with `curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_01_[09-11].zip' -o 'output/AIS_2023_01_#1.zip'`.
3. Download the harbor geometry with `curl -fL 'https://services7.arcgis.com/n1YM8pTrFmm7L4hs/arcgis/rest/services/National_Channel_Framework/FeatureServer/1/query?where=1%3D1&geometry=-74.36,40.43,-73.84,40.85&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=*&outSR=4326&returnGeometry=true&f=geojson' -o output/channels.geojson`.
4. Check the source version with `shasum -a 256 output/channels.geojson`.
5. Run `uv run --locked python channels.py`.
6. Run `uv run --locked python channels_figure.py`.
7. Run `uv run --locked python -m unittest -q`.

The downloaded GeoJSON had SHA-256 `a6e9862dd3751da9090ffde35e58bd9b8864d5dcb859ff76f2793a26caf26353`. The public layer can change. A different hash means the download differs from the study input.

[Daily comparisons](channels.txt) · [Code](../channels.py) · [Tests](../test_channels.py)
