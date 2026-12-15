#!/usr/bin/env bash
set -euo pipefail
mkdir -p output
tmp=$(mktemp output/miami_course.XXXXXX)
trap 'rm -f "$tmp"' EXIT
ogr2ogr -f CSV /vsistdout/ "${1:?Supply the path to Miami.gdb}" -dialect SQLite \
    -sql 'SELECT OBJECTID AS seq, MMSI, BaseDateTime, ST_X(Shape) AS x,
                 ST_Y(Shape) AS y, Heading AS h, Status FROM Broadcast' |
    duckdb -csv -nullvalue '' -c "$(cat miami_course.sql)" > "$tmp"
mv "$tmp" output/miami_course.csv
