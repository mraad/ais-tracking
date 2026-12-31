# Forecast from similar past tracks

[Project overview](../README.md) · [Route forecast](horizons.md) · [Order of a track](unraveled.md) · [Prepare the data](data.md)

**Exploratory study | Commercial traffic in three ports and all vessels in Miami | February 2023, test on February 14–16**

## Result

**Similar past tracks beat the route forecast in Houston and Miami, but not in New York or Los Angeles.** Five minutes ahead, with the same 2023 history, mean error fell by 11% in Houston and 18% in Miami.

**Newer history also helps the route forecast.** February 2023 history instead of January 2020 cut its error by 8% in New York, 6% in Houston and 22% in Miami. Los Angeles shows no clear change. The new library has ten days and the old one five, so this mixes recency with quantity.

![Mean error after five minutes in four ports. Similar tracks have the lowest error in Houston and Miami. The route forecast with 2023 history has the lowest error in New York and Los Angeles.](similar.png)

| Mean error after 5 minutes | New York | Los Angeles | Houston | Miami |
|---|---:|---:|---:|---:|
| Straight ahead | 255.3 m | 233.6 m | 223.8 m | 332.2 m |
| Route forecast, January 2020 history | 166.9 m | 186.5 m | 120.8 m | 320.0 m |
| Route forecast, February 2023 history | **153.7 m** | **183.0 m** | 113.7 m | 248.1 m |
| Similar tracks, February 2023 history | 162.3 m | 188.6 m | **101.2 m** | **203.0 m** |
| Similar minus route 2023, 95% interval | +3.4 to +13.8 m | −1.8 to +12.6 m | −16.3 to −8.7 m | −65.6 to −26.0 m |
| Starts with a close past track | 88% | 66% | 95% | 49% |
| Test starts | 8,278 | 4,057 | 22,249 | 30,525 |

One minute ahead, similar tracks were worse than the route forecast in New York, Los Angeles and Houston, for example 29.7 m against 22.2 m in New York. The mean of past movements ignores the current velocity.

## Method

1. Take the last five minutes of the vessel, one position per minute.
2. Compare them, position by position, with all five-minute tracks of February 1–10.
3. Keep up to ten tracks within 100 m (root mean square distance), at most one per past track segment.
4. Move the vessel by the mean of what those vessels did next.

If no track is within 100 m, the method predicts straight motion. If the vessel has less than five minutes of track, it uses the route forecast. Sliced transport is not used: [position by position was as good](unraveled.md).

The five minutes, ten tracks and 100 m were chosen on February 7–9 with a library of February 1–6. The first range of settings put the best limit at its edge, so a second range of smaller limits was run before the test.

All methods use the same starts and the same scoring as [the route forecast](horizons.md). The New York scores of the February 2023 version match that page, which used January 2020 history before this study. The route forecast uses the last two fixes. Similar tracks use five minutes, so the comparison is between complete methods, not between equal inputs.

## Combine both

`similar or route` in the [table](similar.csv) uses the route forecast where no track is close. It was added after the first test run. It changes little: 156.1 m, 190.4 m, 100.3 m and 202.6 m in the order of the table above. A choice per port would need a new test on other days.

## Limits

- The test has three days. The intervals resample track segments and do not include differences between days.
- The same vessel can appear in the library and in the test. This can favor regular services. The daily tables have no vessel identity, so the study cannot measure it.
- February 14–16 was already used in earlier studies.
- Avoid navigation use.

## Reproduce

With the February daily tables of [the data page](spatial.md#reproduce-the-comparison):

```bash
uv run --locked python similar.py tune          # choice of settings, about 40 s
uv run --locked python similar.py > docs/similar.csv   # about 50 s and 3.5 GB
uv run --locked python similar_figure.py
uv run --locked python -m unittest test_similar
```
