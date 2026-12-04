# Power BI report: layout spec

Open `powerbi/Network.pbip` (Power BI Project format, so the report is stored as text files) and press Refresh.

The model reads the files written by `scripts/06_export_powerbi.py` into `powerbi/data/`. They are not in the
repository because they are built from the Ookla tiles (see `LICENSE.md`). Run the scripts in order to make
them: `00_download.py`, `02_clean.py`, `03_load_db.py`, `06_export_powerbi.py` (the notebook writes
`data/processed/district_intervals.csv`, which the export also needs). The data source paths in Power Query are
absolute: on another computer, change them in Transform data -> Advanced editor, then Refresh.

## Model

| Table | Rows | One row per | Key |
|---|---|---|---|
| fact_district_quarter | 1,984 | district and quarter: tiles, tests, and sums of speed x tests (download, upload, latency), tests in tiles below 10 Mbps | |
| dim_district | 64 | district: division, group (Dhaka / other city corporation districts / rest of country), map point, rank, bootstrap interval and rank range, thin flag | district |
| dim_quarter | 31 | quarter: start date, year, index, period (First = 2019, Latest = Q4 2025 to Q3 2026) | quarter |

Relationships (many to one, single direction): `fact_district_quarter` -> `dim_district` on `district`, and ->
`dim_quarter` on `quarter`. No table holds tile rows.

Every speed is rebuilt from the sums, `SUM(speed x tests) / SUM(tests)`, so a district, a group or the whole
country gets the same test-weighted average as the SQL and the notebook. The bootstrap interval, rank range and
"in slowest 16" share come from the notebook and are stored as columns; they cannot be recomputed in DAX.

49 measures; the DAX is in `measures.dax`. `dim_district[grp]` is sorted by `grp_order`.

## Formats

| Measures | Format |
|---|---|
| Speeds (Mbps) and latency (ms) | 1 decimal |
| Ratios to national, rest to city | 2 decimals; ratio change with a sign |
| Changes on a year before, change since 2019 | Percentage with a sign |
| Shares of tests | Percentage, 1 decimal |
| Tests, ranks, counts | Whole number |

## Check values (no slicer selected)

Every value below was read from the model through the local engine and matched against pandas run straight on
`data/processed/tiles_bd.parquet`: 13,339 checks (every quarter, district, district-quarter, group-quarter,
year, division and card value), all equal.

| Measure | Value |
|---|---|
| Download / upload / latency / tests, Q3 2026 | 42.5 Mbps / 14.8 Mbps / 28.6 ms / 86,720 |
| Change on Q3 2025 (download / upload / latency / tests) | +6.6% / -6.6% / -6.2% / +17.5% |
| National download, latest four quarters (2019) | 40.2 Mbps (10.2) |
| Slowest district, its download, fastest / slowest | Sunamganj, 24.2 Mbps, 2.12 |
| Reliably slow districts / of those, fell behind since 2019 / all that fell behind | 7 / 7 / 35 |
| Thin samples (< 1,000 tests in the latest four quarters) | 7 |
| Rest of country / city corporation districts, 2024 and 2026 | 0.97 and 0.76 |
| Dhaka's share of tests, 2023 and 2025 | 19.5% and 27.7% |

Two values differ from what the notebook prints, because they are worked out differently, not because of an
error. The rest-to-city ratio for 2024 is 0.967 here; the notebook divides speeds already rounded to one
decimal (32.9 / 34.1) and prints 0.96. Dhaka's share of tests is the share of the year's tests here (19.5%,
27.7%); the notebook averages the four quarterly shares (19.8%, 27.5%).

## Pages

1. **National Trend**: four cards (download, upload, latency, tests in the last quarter of the year range, each
   with its change on a year before in green or red and a small trend line), download and upload by quarter,
   download growth on a year before. Year range slider.
2. **District Map**: map of the 64 districts coloured by download against the national average (orange slower,
   blue faster), four cards, and a table of all 64 districts with data bars, slowest first. Division slicer.
3. **Laggard Districts**: four cards, a table of the slowest 16 with the 95% interval, rank range and the share
   of bootstrap draws in the slowest 16, and the change in the ratio to national since 2019. Division slicer.
4. **Urban vs Rest**: four cards (fixed years, not filtered by the slider), download by quarter and by year for
   Dhaka, the other 11 city corporation districts and the other 52 districts. Year range slider.
5. **District Profile** (drill through, hidden from the page list): one district's name, division, group and
   rank, six cards, its download against Bangladesh by quarter, how sure its rank is, and its tests per quarter.
   Right-click a district on pages 2 or 3 -> Drill through -> District Profile; the Back button returns.
6. **District Tooltip** (hidden): shows a district's speed, ratio, rank and trend when the pointer is on a
   district in the map, the district table, the laggard table or the laggard bar chart.

Every full page has the side bar used in my earlier reports (page buttons and "Clear all slicers"), a short
"Explore" guide and a "How to read this" note with the source and the Ookla licence. Colours: blue `#2A78D6`,
aqua `#00B894`, orange `#EB6834`, on a light grey page. The theme is `theme_n4.json`.

## Deviation from the plan

The plan was a Shape Map with a simplified district TopoJSON. Shape Map is still a preview visual that has to
be switched on in each person's Power BI options, so the report would open with a blank map for most people.
The map is a scatter chart instead: each district is a point at its centre (from geoBoundaries), the axes are
fixed to the same box as a district outline image drawn by `06_export_powerbi.py`, and that image is the plot
background. It works offline, cross-filters the page and carries the tooltip and drill through. The point is
the district's centre, not its whole area.

Screenshots: `images/pbi_1_national_trend.png` to `images/pbi_5_district_profile.png`, taken from the Power BI
Desktop window after a refresh. The profile screenshot shows Sunamganj.
