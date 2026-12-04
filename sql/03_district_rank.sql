-- Business question: which districts have the slowest mobile internet today, and is the gap to the rest of
-- the country closing?
-- Two periods of four quarters each, so seasons cancel out and every period has enough tests:
--   first  = the first four quarters in the data (2019-Q1 to 2019-Q4)
--   latest = the last four quarters in the data (2025-Q4 to 2026-Q3)
-- Rank 1 is the fastest district, tier 1 the fastest quarter of districts (NTILE(4)) and tier 4 the slowest.
-- The gap to the national figure is a ratio (district / national). If the ratio of a slow district rises, it
-- is catching up, even if the gap in Mbps grew because everything got faster.
WITH q AS (
    SELECT DISTINCT quarter FROM tiles
),
period AS (
    SELECT quarter,
           CASE WHEN dense_rank() OVER (ORDER BY quarter) <= 4 THEN 'first'
                WHEN dense_rank() OVER (ORDER BY quarter DESC) <= 4 THEN 'latest' END AS period
    FROM q
),
d AS (
    SELECT t.district,
           p.period,
           count(*) AS tile_quarters,
           count(DISTINCT t.quadkey) AS tiles,
           sum(t.tests) AS tests,
           sum(t.download_mbps * t.tests) / sum(t.tests) AS download_mbps,
           sum(t.upload_mbps * t.tests) / sum(t.tests) AS upload_mbps,
           sum(t.latency_ms * t.tests) / sum(CASE WHEN t.latency_ms IS NOT NULL THEN t.tests END) AS latency_ms
    FROM tiles t
    JOIN period p USING (quarter)
    WHERE p.period IS NOT NULL
    GROUP BY t.district, p.period
),
nat AS (
    SELECT p.period, sum(t.download_mbps * t.tests) / sum(t.tests) AS national_download_mbps
    FROM tiles t
    JOIN period p USING (quarter)
    WHERE p.period IS NOT NULL
    GROUP BY p.period
),
wide AS (
    SELECT l.district,
           l.tests AS tests_latest,
           l.tiles AS tiles_latest,
           l.download_mbps AS download_latest,
           l.upload_mbps AS upload_latest,
           l.latency_ms AS latency_latest,
           f.tests AS tests_first,
           f.download_mbps AS download_first,
           nl.national_download_mbps AS national_latest,
           nf.national_download_mbps AS national_first
    FROM d l
    JOIN d f ON f.district = l.district AND f.period = 'first'
    JOIN nat nl ON nl.period = 'latest'
    JOIN nat nf ON nf.period = 'first'
    WHERE l.period = 'latest'
)
SELECT w.district,
       dist.division,
       RANK() OVER (ORDER BY w.download_latest DESC) AS rank_fastest_first,
       NTILE(4) OVER (ORDER BY w.download_latest DESC) AS tier,
       round(w.download_latest, 2) AS download_mbps_latest,
       round(w.upload_latest, 2) AS upload_mbps_latest,
       round(w.latency_latest, 1) AS latency_ms_latest,
       w.tests_latest,
       w.tiles_latest,
       round(w.tests_latest / dist.area_km2, 2) AS tests_per_km2_latest,
       round(w.download_first, 2) AS download_mbps_first,
       w.tests_first,
       round(w.download_latest - w.download_first, 2) AS change_mbps,
       round(100 * (w.download_latest / w.download_first - 1), 1) AS change_pct,
       round(w.download_first / w.national_first, 3) AS ratio_to_national_first,
       round(w.download_latest / w.national_latest, 3) AS ratio_to_national_latest,
       round(w.download_latest - w.national_latest, 2) AS gap_mbps_latest,
       round(w.download_first - w.national_first, 2) AS gap_mbps_first,
       w.download_latest / w.national_latest > w.download_first / w.national_first AS catching_up,
       round(w.national_latest, 2) AS national_download_mbps_latest,
       round(w.national_first, 2) AS national_download_mbps_first,
       dist.area_km2
FROM wide w
JOIN districts dist USING (district)
ORDER BY rank_fastest_first;
