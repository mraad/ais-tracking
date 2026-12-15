-- Input is the Miami Broadcast CSV from ogr2ogr. Use the regional frame in regions.py.
WITH source AS (
    SELECT MMSI, seq, BaseDateTime, try_cast(x AS DOUBLE) AS lon,
           try_cast(y AS DOUBLE) AS lat, try_cast(h AS INTEGER) AS heading
    FROM read_csv('/dev/stdin', header=true, all_varchar=true)
    WHERE Status = '0' AND regexp_full_match(MMSI, '[0-9]{9}')
), fixes AS (
    SELECT MMSI, seq, try_cast(replace(BaseDateTime, '/', '-') AS TIMESTAMP) AS stamp,
           (lon + 80.025) * 111195 * cos(radians(25.775)) AS east_m,
           (lat - 25.775) * 111195 AS north_m,
           CASE WHEN Heading BETWEEN 0 AND 359 THEN Heading END AS heading_deg
    FROM source
    WHERE lon BETWEEN -80.30 AND -79.75 AND lat BETWEEN 25.59 AND 25.96
), ordered AS (
    SELECT * FROM fixes
    WHERE stamp >= '2009-01-01' AND stamp < '2009-02-01'
    QUALIFY row_number() OVER (PARTITION BY MMSI, stamp ORDER BY seq::BIGINT) = 1
), legs AS (
    SELECT *, epoch(stamp - lag(stamp) OVER w) AS dt_s,
           east_m - lag(east_m) OVER w AS de,
           north_m - lag(north_m) OVER w AS dn
    FROM ordered
    WINDOW w AS (PARTITION BY MMSI, stamp::DATE ORDER BY stamp)
), measured AS (
    SELECT *, sqrt(de*de + dn*dn) AS distance_m, distance_m / dt_s AS speed_mps
    FROM legs
    WHERE dt_s BETWEEN 50 AND 70
)
SELECT stamp, east_m, north_m, dt_s, distance_m, speed_mps, heading_deg,
       (degrees(atan2(de, dn)) + 360) % 360 AS course_deg
FROM measured
WHERE distance_m BETWEEN 15 AND 500 AND speed_mps BETWEEN 1 AND 20
ORDER BY stamp, MMSI;
