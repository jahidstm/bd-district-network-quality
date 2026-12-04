# Decision log

## Sources

**Ookla Open Data, mobile network performance tiles.** https://github.com/teamookla/ookla-open-data, files on
AWS S3 (`s3://ookla-open-data/parquet/performance/type=mobile/year=YYYY/quarter=Q/`). Licence: CC BY-NC-SA 4.0.
Read on 4 December 2026. 31 quarters were available, Q1 2019 to Q3 2026 (Q4 2026 is not published yet).
The README still says the latest quarter is Q1 2026, but the files up to Q3 2026 exist.

**geoBoundaries, Bangladesh districts (ADM2).** https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/,
boundary ID `BGD-ADM2-16705992`, source Bangladesh Bureau of Statistics (BBS) and OCHA ROAP, boundary year
2020, build of 2 November 2026. Licence: CC BY 3.0 IGO. 64 districts with unique names.

**geoBoundaries, Bangladesh divisions (ADM1).** Boundary ID `BGD-ADM1-32408957`, source geoBoundaries and
Wikimedia Commons, boundary year 2015. Licence: CC0. Used only to give each district its division.

What the Ookla README says, and what it means here:
- Each row is a zoom-16 tile (about 610 m square) for one quarter, with the *average* download and upload
  speed (kbps) and latency (ms) of all tests in it, the number of tests and the number of devices.
- Tests come from the Speedtest apps on Android and iOS, with GPS-quality location, over a cellular connection.
  People choose to run a test, so tiles exist only where someone tested.
- Columns used: `quadkey`, `avg_d_kbps`, `avg_u_kbps`, `avg_lat_ms`, `tests`, `devices`. The loaded-latency
  columns (from Q4 2022, sparsely filled) and the tile centroid columns `tile_x` / `tile_y` (from Q3 2023) are
  not in the older files, so they are not used. The WKT `tile` column is not downloaded either.
- Ookla re-aggregates the data to honour data deletion requests, so a download on another day can give
  slightly different totals.
- A change log entry of 16 April 2026 says some regions were removed. Bangladesh is still present in every
  quarter up to Q3 2026 (73,304 tiles in the download box in Q3 2026).

Required attribution (Ookla's suggested text, filled in): "Speedtest® by Ookla® Global Fixed and Mobile Network
Performance Maps was accessed on 4 December 2026 from AWS. Based on Jahid Hasan's analysis of Speedtest® by
Ookla® Global Fixed and Mobile Network Performance Maps for Q1 2019 to Q3 2026. Ookla trademarks used under
license and reprinted with permission."

## Download (`scripts/00_download.py`)

Each quarterly file covers the whole world (148 to 217 MB). DuckDB reads only the six columns above, and keeps
tiles whose quadkey starts with one of six zoom-7 prefixes that cover a box around Bangladesh (longitude 87.96
to 92.73, latitude 20.54 to 26.68, the district bounds plus 0.05 degrees). One quarter takes about 8 seconds.
The 31 box extracts together are 30 MB, in `data/raw/ookla/` (gitignored). The box also holds parts of India
and Myanmar and the sea; those tiles are removed by the district join.

## Issues found in the profile (`scripts/01_profile.py`, on the download box)

1. **The box is mostly not Bangladesh.** 1,976,049 tile-quarters are in the box; 581,196 of them (29.4%) and
   2,678,458 of the 13,082,966 tests (20.5%) are inside a district.
2. **The box average jumps after Q3 2022** (20.4 Mbps in Q3 2022, 84.3 in Q4 2022, 185.3 in Q4 2023). Inside
   Bangladesh there is no such jump (17.2, 20.4 and 29.3 Mbps). The jump most likely comes from the Indian side of the box,
   where 5G started in October 2022. This is why district results must use the district join, never the box.
3. **No missing values and no duplicate tiles.** All quadkeys have 16 digits (zoom 16), and no tile appears
   twice in a quarter.
4. **Few tests per tile.** Inside Bangladesh the median tile has 2 tests in a quarter, and 46.1% of
   tile-quarters have a single test. District figures must therefore be test-weighted, and a single tile's
   value means little.
5. **Latency of 0 ms** in 21 tiles inside Bangladesh, which is not a real measurement. 285 tiles have an
   average latency above one second; this can happen on a poor connection, so they are kept.
6. **Speeds.** The highest tile average in Bangladesh is 697.7 Mbps; no tile is above 1 Gbps and no speed is
   zero or negative.
7. **The number of tests falls.** Tests inside Bangladesh peaked at 126,505 in Q3 2022 and were 53,114 in
   Q1 2025, then recovered to 86,720 in Q3 2026. Dhaka district's share of tests rose from 19.5% in 2023 to
   27.7% in 2025. Fewer and more urban tests make later quarters less representative of the whole country.
8. **Smallest district samples.** Over all 31 quarters, Bandarban has the fewest tests (6,668), then Sherpur
   (7,890) and Panchagarh (8,284); Dhaka has the most (587,658). Every district-quarter has at least 51 tests
   (Bandarban, Q1 2025).
9. **2026 has three quarters.** Any yearly figure for 2026 covers January to September only.

## Decisions (`scripts/02_clean.py`)

| # | Decision | Why | Rows affected | Alternative |
|---|---|---|---|---|
| 1 | A tile belongs to the district that contains its centroid; the centroid is worked out from the quadkey | Works the same for every quarter; checked against Ookla's own `tile_x` / `tile_y` in Q3 2026 (largest difference 0.00005 degrees, about 5 m) | 349,401 distinct tiles joined once | Ookla's `tile_x` / `tile_y` (missing before Q3 2023), or splitting tiles by area |
| 2 | Tiles whose centroid is in no district are dropped and counted | They are in India, Myanmar or the sea | 1,394,853 tile-quarters (10,404,508 tests) | keep tiles near the border |
| 3 | A district's division is the one sharing the largest area with it | The division file is from a different source, and Noakhali's inside point falls outside every division polygon | 64 districts; the division counts match BBS (Dhaka 13, Chittagong 11, Khulna 10, Rajshahi 8, Rangpur 8, Barisal 6, Mymensingh 4, Sylhet 4) | point in polygon, which leaves Noakhali without a division |
| 4 | Fix the division name "Rajshani" to "Rajshahi" | Spelling error in the source file | 1 division | none |
| 5 | Keep district names as spelled in geoBoundaries (for example Chittagong, Comilla, Jessore, Bogra) | They match the boundary file used in the map; new official spellings are noted where shown | none | rename to current spellings |
| 6 | A latency of 0 ms becomes missing; download and upload of those tiles are kept | 0 ms is not a measurement | 21 tiles | drop the tiles |
| 7 | Speeds are converted from kbps to Mbps (divided by 1,000) | Easier to read | all rows | keep kbps |
| 8 | District area is measured on an equal-area projection (EPSG:6933) | Needed for tests per km² | 64 districts, 139,852 km² in total | official area, which includes water bodies |

Checks in the script: the quadkey decoder is tested on a known tile; the join neither loses nor doubles a
tile, and tests before and after match; every one of the 64 districts has tiles; no tile appears twice in a
quarter; every tile has at least one test.
Result: `data/processed/tiles_bd.parquet` (gitignored) with 581,196 tile-quarters and 2,678,458 tests over
31 quarters, and `data/processed/districts.csv` with 64 districts, their division and area.

## Notes from the SQL step (`sql/`, `scripts/03_load_db.py`, `scripts/04_run_queries.py`)

- **DuckDB, one local file.** The clean tiles, the 64 districts and the city corporation list are loaded into
  `data/network.duckdb` (gitignored). The script checks rows (581,196), tests (2,678,458), districts (64) and
  quarters (31) against the Parquet file. There are no indexes: DuckDB scans columns and every query runs in
  about a second.
- **Speed is always test-weighted:** `SUM(speed * tests) / SUM(tests)`. Tile averages are weighted by the number
  of tests in the tile, so a tile with one test has little influence. Latency is weighted the same way over the
  tiles that have a latency.
- **Two periods of four quarters for rankings and change:** the first four quarters in the data (2019-Q1 to
  2019-Q4) and the latest four (2025-Q4 to 2026-Q3). Four quarters cancel out seasons and give every district
  more tests than one quarter does. 2026 alone would have only three quarters.
- **The gap to the national figure is a ratio (district divided by national).** In Mbps every gap grows when
  everything gets faster, so a district can fall behind in the ratio while its gap in Mbps shows nothing
  special, and the other way round. `catching_up` means the ratio rose between the two periods. 29 of the 64
  districts did, and Dhaka did not (1.296 to 1.278).
- **Tiers use `NTILE(4)` on the latest speed:** 16 districts each, tier 1 the fastest. The rank and the tier
  use all 64 districts, whatever their number of tests. The test cut-off for rankings is set in Phase 3.
- **A thin sample can win a ranking.** Meherpur is the second fastest district (46.4 Mbps) on only 705 tests in
  the latest four quarters. The districts with the fewest latest tests are Bandarban (574), Meherpur (705) and
  Panchagarh (837). Phase 3 gives the bottom of the ranking an interval and tests how it changes without them.
- **The national figure and the district average differ.** In Q3 2026 the test-weighted national speed is
  42.5 Mbps and the average of the 64 district speeds is 35.2, because 28% of the tests come from Dhaka
  district. The national trend file has both.
- **City corporation districts (`urban` table).** 13 city corporations in 12 districts (Dhaka has two): Barisal,
  Bogra, Chittagong, Comilla, Dhaka, Gazipur, Khulna, Mymensingh, Narayanganj, Rajshahi, Rangpur and Sylhet.
  Source: https://en.wikipedia.org/wiki/List_of_city_corporations_in_Bangladesh, read on 4 December 2026, which
  lists Bogura as the newest corporation. The groups are Dhaka, the other 11, and the other 52 districts. A
  district with a city corporation also has rural areas, so this is a rough split, not urban against rural.
- **Outputs.** `data/processed/sql_01...05_*.csv` hold national, district and group figures only (at most 1,984
  rows each). The script asserts that no quadkey column is in them.
- **Cross-checks against pandas on the tile file:** national download and upload for 2019-Q1 and 2026-Q3,
  latency and year-on-year change for 2026-Q3, Sylhet in 2024-Q2 (speed, gap, tests, tiles), the slowest and
  fastest district with the first-period and ratio figures for the slowest, the group speeds and tests for
  2026-Q3, and the shares of tests below 5 and 10 Mbps for one district and for the country all match. The sum
  of tests in every output equals the table total.

## Notes from the analysis (`notebooks/analysis.ipynb`)

- **Thin samples: fewer than 1,000 tests in the latest four quarters.** Seven districts (Meherpur,
  Khagrachhari, Bandarban, Rangamati, Joypurhat, Jhalokati, Panchagarh). 1,000 is about the 10th percentile of
  district test counts (955). They stay in every table and chart, marked "thin", and are not named as fastest
  or slowest on their point value alone. I chose to mark them rather than drop them, because a planner still
  needs a figure for every district, and the interval shows how far to trust it.
- **Intervals by bootstrap.** For each district, the tile-quarters of the latest period are drawn again with
  replacement 2,000 times (seed 2026) and the test-weighted speed recomputed; the 2.5th and 97.5th percentiles
  give the 95% interval, and ranking all 64 districts in each draw gives an interval for the rank. Tile-quarters
  are treated as independent, although the same tile appears in up to four quarters, so the intervals are
  probably a little too narrow.
- **Priority list rule:** a district is listed if it is in the slowest 16 (tier 4) in at least 90% of the
  draws. Seven districts meet it.
- **Gap between districts:** compared as the average of the slowest 16 districts divided by the average of the
  fastest 16, per calendar year and for the latest four quarters. The districts in each group change from year
  to year.
- **Composition check:** the national speed is also computed with each district's weight fixed at its share of
  all tests over the 31 quarters, to see whether the recent rise comes only from Dhaka's growing share of tests.

## Notes from the Excel step (`scripts/05_build_excel.py`, `excel/District_League_Table.xlsx`)

- **The notebook now also writes `data/processed/district_intervals.csv`** (64 rows: 95% interval, rank interval,
  chance of being in the slowest tier, thin flag), so the Excel file and the notebook use the same bootstrap
  numbers. Rerunning the notebook gave the same numbers and the same charts.
- **Ranks, tiers, change and ratios are formulas in the workbook,** worked out from speeds stored to two
  decimals. Because of that rounding, "Change %" can differ from the notebook by up to 0.5 points (Khagrachhari:
  536.3 in Excel, 536.8 in the notebook, because its 2019 speed is only 6.77). Ranks, tiers, the "moved closer"
  flag and the top 10 are the same.
- **Planning score:** three parts scaled from 0 (best district) to 100 (worst district): low download speed,
  a fall in the ratio to the national speed since 2019, and the share of tests in tiles below 10 Mbps. Default
  weights 50, 30 and 20 are my choice, in yellow input cells. With default weights the top 10 is Patuakhali,
  Cox's Bazar, Sunamganj, Netrakona, Barguna, Panchagarh, Lalmonirhat, Pabna, Sherpur and Pirojpur, which
  includes all seven districts from the notebook's slowest-tier list. Weights of 100/0/0 give exactly the ten
  slowest districts by speed. Panchagarh is a thin sample (837 tests).
- **Checks:** opened in Excel: 1,303 formulas, no error cell. The ranks, tiers, speeds, tests, changes,
  ratios, gaps, moved-closer flags, thin flags and chances match the SQL outputs for all 64 districts, and the 64
  scores and the top 10 match a pandas recalculation. The lookup was tried on three districts and the weights on
  four settings, and zero weights give 0 instead of an error. The workbook holds no tile data.

## Notes from the Power BI step (`scripts/06_export_powerbi.py`, `powerbi/`)

- **The model gets district-by-quarter sums, not tiles:** 1,984 rows with tests and the sums of speed x tests.
  Any test-weighted average can be rebuilt from them exactly, so the report needs no tile rows and
  `powerbi/data/` stays out of the repository.
- **The map is a scatter chart over a district outline,** not the Shape Map in the plan. Shape Map is a preview
  visual that each person has to switch on, so most people would see a blank map. Each district is a point at
  its centre; the outline image and the chart axes share the same longitude and latitude box. Details in
  `powerbi/layout_spec.md`.
- **Two numbers are worked out more exactly than in the notebook:** the 2024 rest-to-city ratio is 0.967 (the
  notebook prints 0.96 because it divides speeds already rounded to one decimal), and Dhaka's share of tests is
  the share of the year's tests (19.5% in 2023, 27.7% in 2025; the notebook averages quarterly shares and prints
  19.8% and 27.5%). The README uses the report's figures.
- **Checks:** 13,339 values read from the Power BI model through the local engine match pandas run straight on
  the tile file, including the 64 ranks against the SQL ranking.
