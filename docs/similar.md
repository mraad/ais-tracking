# Forecast from similar past tracks

[Project overview](../README.md) · [Route forecast](horizons.md) · [Order of a track](unraveled.md) · [Prepare the data](data.md)

**Exploratory study | Commercial traffic in three ports and all vessels in Miami | February 2023, tests on February 14–16 and 20–26**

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

## Test on new days, February 20–26

**Houston is confirmed, also for ships that are not in the history. Miami is not a general gain: it comes from few ships that are already in the history.**

No earlier study used these days. All settings and the February 1–10 history stayed frozen. The rule was set before the run: similar tracks are better in a port only if the 95% interval of the change is below zero.

| Mean error after 5 minutes | Starts | Ships | Route forecast, 2023 | Similar tracks | Change, 95% interval by track | By ship | Change without 5 ships |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Houston, all** | 53,518 | 199 | 114.2 m | **99.2 m** | −17.5 to −12.5 m | −17.6 to −12.5 m | −13.5 m |
| Houston, ship in the history | 11,351 | 41 | 125.0 m | 113.3 m | −17.0 to −6.5 m | −16.8 to −6.1 m | −7.4 m |
| Houston, ship not in the history | 42,167 | 158 | 111.3 m | 95.4 m | −18.9 to −13.0 m | −18.9 to −13.2 m | −14.1 m |
| **Miami, all** | 107,938 | 723 | 311.5 m | **273.7 m** | −52.8 to −23.0 m | −73.4 to −6.8 m | −1.6 m |
| Miami, ship in the history | 62,772 | 274 | 307.0 m | 237.9 m | −92.3 to −47.2 m | −123.4 to −18.0 m | −8.0 m |
| Miami, ship not in the history | 45,166 | 449 | 317.7 m | 323.5 m | −1.2 to +10.9 m | −4.0 to +11.4 m | +10.6 m |

Both ports pass the rule, and similar tracks had the lower mean on each of the seven days in both ports. The columns by ship were added after the run. The last column leaves out the five ships that contribute most to the gain. In Miami almost nothing remains without them. In Houston most of the gain remains.

The route forecast with 2023 history also stayed better than with 2020 history: 114.2 m against 122.7 m in Houston, and 311.5 m against 374.7 m in Miami. The [complete table](similar-later.csv) has each day and each minute.

One minute ahead, the route forecast is still better in Houston: 17.1 m against 18.6 m.

## Combine both

`similar or route` in the [table](similar.csv) uses the route forecast where no track is close. It was added after the first test run. It changes little: 156.1 m, 190.4 m, 100.3 m and 202.6 m in the order of the table above. A choice per port would need a new test on other days.

## Limits

- The first test has three days and the second has seven. The intervals do not include differences between days.
- The same vessel can appear in the library and in the test. The second test measures the effect: it explains the gain in Miami, but not in Houston.
- February 14–16 was already used in earlier studies. February 20–26 was not, but it is the same month.
- The second test covers only Houston and Miami.
- Avoid navigation use.

## Reproduce

With the February daily tables of [the data page](spatial.md#reproduce-the-comparison):

```bash
uv run --locked python similar.py tune          # choice of settings, about 40 s
uv run --locked python similar.py > docs/similar.csv   # about 50 s and 3.5 GB
uv run --locked python similar_figure.py
uv run --locked python -m unittest test_similar test_similar_later
```

For the second test, download the seven archives (2.1 GB), prepare the tables and run the comparison:

```bash
curl -fL 'https://coast.noaa.gov/htdata/CMSP/AISDataHandler/2023/AIS_2023_02_[20-26].zip' -o 'output/AIS_2023_02_#1.zip'
for d in 20 21 22 23 24 25 26; do uv run --locked python study_data.py february $d; done
uv run --locked python similar_later.py > docs/similar-later.csv   # about two minutes; also reads the February 1–10 archives
```

The comparison reads vessel identifiers in memory to separate the ships. It writes only counts and mean errors.
