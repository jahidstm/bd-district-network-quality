-- Business question: does a district's average hide slow areas inside it?
-- For each district and period (first four quarters, latest four quarters), the share of its tests that were
-- taken in 600 m tiles whose average download is below 5 Mbps and below 10 Mbps. Shares are of tests, not of
-- tiles. A tile with one test is that one test, so tile averages are noisy: the share is only a rough guide.
-- The national row (district = 'All Bangladesh') uses all tests.
WITH q AS (
    SELECT DISTINCT quarter FROM tiles
),
period AS (
    SELECT quarter,
           CASE WHEN dense_rank() OVER (ORDER BY quarter) <= 4 THEN 'first'
                WHEN dense_rank() OVER (ORDER BY quarter DESC) <= 4 THEN 'latest' END AS period
    FROM q
),
x AS (
    SELECT t.district, p.period, t.tests, t.download_mbps
    FROM tiles t
    JOIN period p USING (quarter)
    WHERE p.period IS NOT NULL
),
by_district AS (
    SELECT district, period,
           count(*) AS tile_quarters,
           sum(tests) AS tests,
           sum(CASE WHEN download_mbps < 5 THEN tests ELSE 0 END) AS tests_below_5,
           sum(CASE WHEN download_mbps < 10 THEN tests ELSE 0 END) AS tests_below_10
    FROM x
    GROUP BY district, period
),
national AS (
    SELECT 'All Bangladesh' AS district, period, sum(tile_quarters) AS tile_quarters, sum(tests) AS tests,
           sum(tests_below_5) AS tests_below_5, sum(tests_below_10) AS tests_below_10
    FROM by_district
    GROUP BY period
),
u AS (
    SELECT * FROM by_district
    UNION ALL
    SELECT * FROM national
)
SELECT district,
       period,
       tile_quarters,
       tests,
       round(100.0 * tests_below_5 / tests, 1) AS pct_tests_below_5_mbps,
       round(100.0 * tests_below_10 / tests, 1) AS pct_tests_below_10_mbps
FROM u
ORDER BY period, pct_tests_below_10_mbps DESC;
