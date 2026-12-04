-- Business question: is mobile internet outside the big cities falling behind, or catching up?
-- Districts are grouped by whether they contain a city corporation (list and source in scripts/03_load_db.py).
-- A district with a city corporation still has rural areas, so this is a rough split, not urban against rural.
-- Groups: Dhaka; Other city corporation districts (11); All city corporation districts (12);
-- Rest of country (52). "All" is Dhaka plus Other. Speeds are test-weighted. Every group has its tests,
-- and the ratio of the rest of the country to the city corporation districts is shown per quarter.
WITH g AS (
    SELECT t.quarter, u.grp, count(DISTINCT t.district) AS districts, count(*) AS tiles, sum(t.tests) AS tests,
           sum(t.download_mbps * t.tests) AS dl_x_tests, sum(t.upload_mbps * t.tests) AS ul_x_tests
    FROM tiles t
    JOIN urban u USING (district)
    GROUP BY t.quarter, u.grp
),
all_city AS (
    SELECT quarter, 'All city corporation districts' AS grp, sum(districts) AS districts, sum(tiles) AS tiles,
           sum(tests) AS tests, sum(dl_x_tests) AS dl_x_tests, sum(ul_x_tests) AS ul_x_tests
    FROM g
    WHERE grp IN ('Dhaka', 'Other city corporation districts')
    GROUP BY quarter
),
u AS (
    SELECT * FROM g
    UNION ALL
    SELECT * FROM all_city
)
SELECT quarter,
       grp,
       districts,
       tiles,
       tests,
       round(dl_x_tests / tests, 2) AS download_mbps,
       round(ul_x_tests / tests, 2) AS upload_mbps,
       round(100.0 * tests / sum(CASE WHEN grp <> 'All city corporation districts' THEN tests END)
             OVER (PARTITION BY quarter), 1) AS share_of_tests_pct,
       round((dl_x_tests / tests) / max(CASE WHEN grp = 'All city corporation districts' THEN dl_x_tests / tests END)
             OVER (PARTITION BY quarter), 3) AS ratio_to_city_corporation_districts
FROM u
ORDER BY grp, quarter;
