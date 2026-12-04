-- Business question: how has mobile internet in Bangladesh changed since 2019, and is the national figure
-- still moving up?
-- National speed per quarter, weighted by tests (a tile with 100 tests counts 100 times, not once), with
-- quarter-on-quarter and year-on-year change. The district average (each district counts once) is shown
-- next to it: test volume has shifted towards Dhaka, so the two can drift apart.
WITH nat AS (
    SELECT quarter,
           count(*) AS tiles,
           sum(tests) AS tests,
           sum(devices) AS devices,
           sum(download_mbps * tests) / sum(tests) AS download_mbps,
           sum(upload_mbps * tests) / sum(tests) AS upload_mbps,
           sum(latency_ms * tests) / sum(CASE WHEN latency_ms IS NOT NULL THEN tests END) AS latency_ms
    FROM tiles
    GROUP BY quarter
),
dq AS (
    SELECT quarter, district, sum(download_mbps * tests) / sum(tests) AS download_mbps
    FROM tiles
    GROUP BY quarter, district
),
dist_avg AS (
    SELECT quarter, avg(download_mbps) AS district_avg_download_mbps
    FROM dq
    GROUP BY quarter
)
SELECT n.quarter,
       n.tiles,
       n.tests,
       n.devices,
       round(n.download_mbps, 2) AS download_mbps,
       round(n.upload_mbps, 2) AS upload_mbps,
       round(n.latency_ms, 1) AS latency_ms,
       round(d.district_avg_download_mbps, 2) AS district_avg_download_mbps,
       round(100 * (n.download_mbps / LAG(n.download_mbps, 1) OVER w - 1), 1) AS download_qoq_pct,
       round(100 * (n.download_mbps / LAG(n.download_mbps, 4) OVER w - 1), 1) AS download_yoy_pct,
       round(100 * (n.upload_mbps / LAG(n.upload_mbps, 4) OVER w - 1), 1) AS upload_yoy_pct,
       round(n.latency_ms - LAG(n.latency_ms, 4) OVER w, 1) AS latency_yoy_change_ms
FROM nat n
JOIN dist_avg d USING (quarter)
WINDOW w AS (ORDER BY n.quarter)
ORDER BY n.quarter;
