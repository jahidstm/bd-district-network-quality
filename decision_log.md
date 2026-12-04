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
