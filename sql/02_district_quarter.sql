-- Business question: how does each of the 64 districts compare with the national figure, quarter by quarter?
-- One row per district and quarter: test-weighted speed, latency, number of tests and tiles, and the gap to
-- the national speed of the same quarter (in Mbps, and as a share of it). Tests are shown on every row so a
-- thin district-quarter can be seen; the lowest has 51 tests.
WITH dq AS (
    SELECT quarter,
           district,
           count(*) AS tiles,
           sum(tests) AS tests,
           sum(download_mbps * tests) / sum(tests) AS download_mbps,
           sum(upload_mbps * tests) / sum(tests) AS upload_mbps,
           sum(latency_ms * tests) / sum(CASE WHEN latency_ms IS NOT NULL THEN tests END) AS latency_ms
    FROM tiles
    GROUP BY quarter, district
),
nat AS (
    SELECT quarter, sum(download_mbps * tests) / sum(tests) AS national_download_mbps
    FROM tiles
    GROUP BY quarter
)
SELECT dq.quarter,
       dq.district,
       d.division,
       dq.tiles,
       dq.tests,
       round(dq.download_mbps, 2) AS download_mbps,
       round(dq.upload_mbps, 2) AS upload_mbps,
       round(dq.latency_ms, 1) AS latency_ms,
       round(nat.national_download_mbps, 2) AS national_download_mbps,
       round(dq.download_mbps - nat.national_download_mbps, 2) AS gap_to_national_mbps,
       round(dq.download_mbps / nat.national_download_mbps, 3) AS ratio_to_national
FROM dq
JOIN nat USING (quarter)
JOIN districts d USING (district)
ORDER BY dq.district, dq.quarter;
