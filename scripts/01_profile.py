# Profile the Bangladesh box extract of the Ookla mobile tiles (all quarters) before cleaning.
# Tiles per district and tiles outside every district are counted in 02_clean.py, after the spatial join.
from pathlib import Path

import duckdb

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
SRC = (RAW / "ookla" / "mobile_*.parquet").as_posix()
con = duckdb.connect()
con.execute(f"CREATE VIEW t AS SELECT * FROM read_parquet('{SRC}')")


def section(title, sql):
    print(f"\n== {title}")
    print(con.sql(sql).df().to_string(index=False))


section("rows and tests per quarter", """
    SELECT quarter, count(*) AS tiles, sum(tests) AS tests, sum(devices) AS devices,
           round(sum(tests) / count(*), 2) AS tests_per_tile,
           round(sum(avg_d_kbps * tests) / sum(tests) / 1000, 1) AS box_download_mbps
    FROM t GROUP BY quarter ORDER BY quarter""")

section("missing values per column", """
    SELECT count(*) AS rows, count(*) - count(quadkey) AS quadkey, count(*) - count(avg_d_kbps) AS download,
           count(*) - count(avg_u_kbps) AS upload, count(*) - count(avg_lat_ms) AS latency,
           count(*) - count(tests) AS tests, count(*) - count(devices) AS devices
    FROM t""")

section("quadkey length (zoom 16 expected)", "SELECT length(quadkey) AS len, count(*) AS rows FROM t GROUP BY 1")

section("impossible or extreme values", """
    SELECT sum((avg_d_kbps <= 0)::int) AS download_zero_or_less, sum((avg_u_kbps <= 0)::int) AS upload_zero_or_less,
           sum((avg_lat_ms <= 0)::int) AS latency_zero_or_less, sum((avg_lat_ms > 1000)::int) AS latency_over_1s,
           sum((avg_d_kbps > 1000000)::int) AS download_over_1gbps, sum((tests <= 0)::int) AS tests_zero_or_less,
           sum((devices > tests)::int) AS devices_more_than_tests, max(avg_d_kbps) AS max_download_kbps,
           max(avg_lat_ms) AS max_latency_ms, max(tests) AS max_tests_in_a_tile
    FROM t""")

section("duplicate tiles within a quarter", """
    SELECT count(*) AS duplicated_quarter_tiles FROM (
        SELECT quarter, quadkey FROM t GROUP BY ALL HAVING count(*) > 1)""")

section("tests per tile, all quarters", """
    SELECT quantile_cont(tests, [0.1, 0.25, 0.5, 0.75, 0.9, 0.99]) AS tests_quantiles,
           round(avg((tests = 1)::int) * 100, 1) AS pct_tiles_with_one_test FROM t""")

section("distinct tiles over all quarters, and in how many quarters each appears", """
    SELECT n_quarters, count(*) AS tiles FROM (
        SELECT quadkey, count(DISTINCT quarter) AS n_quarters FROM t GROUP BY quadkey)
    GROUP BY n_quarters ORDER BY n_quarters""")
