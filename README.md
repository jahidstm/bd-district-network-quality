# Which districts of Bangladesh have the slowest mobile internet, and is the gap closing?

Mobile internet in Bangladesh is about four times faster than in 2019, but the national average hides a lot.
I used eight years of Ookla speed test data, about 2.7 million tests mapped to the 64 districts, to find which
districts are slowest, how sure that ranking is, and whether the rest of the country is catching up with the
big cities.

I used Python, DuckDB (SQL), Excel and Power BI.

![Power BI district map page](images/pbi_2_district_map.png)

## The question

I framed it as a request from the Head of Network Planning at a mobile operator (the same questions apply to a
mobile financial services company deciding where to push app-based services):

- Which districts have the slowest mobile internet today, and how much can we trust that order?
- Is the gap between slow districts and the rest of the country closing?
- Is the national figure a fair picture, or is it pulled up by Dhaka?
- Which districts should be first on the list for network investment?

## What I found

Speeds below are test-weighted download speeds. *Latest* means the four quarters Q4 2025 to Q3 2026, and
*2019* means the four quarters of 2019. The tests come from people who chose to run Speedtest, mostly in towns,
so a district figure describes where people test, not the whole district.

**Speeds have quadrupled since 2019, but growth is slowing and upload has stalled.** National download rose
from 9.8 Mbps in Q1 2019 to 42.5 Mbps in Q3 2026, and latency fell from 51.2 to 28.6 ms. Growth on the year
before has slowed each year since 2023: 43.5% in Q4 2023, 21.5% in Q4 2024, 15.3% in Q4 2025, and 6.6% in Q3 2026.
Upload peaked at 16.7 Mbps in Q2 2024 and was 14.8 Mbps in Q3 2026. The share of tests taken in tiles slower
than 10 Mbps fell from 51.7% in 2019 to 7.4% in the latest four quarters.

![National trend](images/01_national_trend.png)

**Since 2024, the 52 districts without a city corporation have stopped getting faster.** Their speed was 32.9
Mbps in 2024, 33.3 in 2025 and 33.5 in January to September 2026. Over the same years Dhaka went from 34.3 to
44.4 to 50.7, and the other 11 city corporation districts from 33.9 to 38.1 to 38.4. In 2024 the rest of the
country was at 0.97 of the city corporation districts' speed; in 2026 it is at 0.76, the lowest of any year.
This is not a small-sample effect: the rest of the country has at least 21,563 tests in every quarter. The
data cannot say why it stalled.

![City corporation districts against the rest](images/05_city_vs_rest.png)

**The national rise is real, but it comes mostly from Dhaka.** Dhaka district's share of all tests rose from
19.5% in 2023 to 27.7% in 2025, so I checked whether the national figure rises only because more tests come
from Dhaka. With each district's weight held fixed, national speed still rose from 36.3 to 41.3 Mbps between
Q3 2024 and Q3 2026 (36.7 to 42.5 with the normal test weights). So the rise is not just a change in who
tests, but since the other city corporation districts barely moved and the rest of the country did not move
at all, most of it is Dhaka itself getting faster.

**Sunamganj, Patuakhali and Cox's Bazar are clearly the slowest districts.** Their latest speeds are 24.2,
25.5 and 25.5 Mbps, against 40.2 nationally and 51.4 in Dhaka; Dhaka is 2.12 times Sunamganj. I resampled
each district's tile-quarters 2,000 times to put an interval on its speed and rank. These three are in the slowest
five in at least 92% of the draws (Sunamganj 100%, Patuakhali 99%, Cox's Bazar 92%).

![Slowest districts with 95% intervals](images/03_slowest_districts.png)

**Seven districts are reliably in the slowest quarter, and all seven have fallen further behind since 2019.**
A district is on this list if it is among the slowest 16 in at least 90% of the 2,000 draws. Every one of them
now has a lower speed relative to the national figure than it had in 2019. They are spread over six divisions,
so this is not one region's problem.

| District | Division | Latest Mbps (95% interval) | Rank range | Speed vs national, 2019 to latest | Latest tests |
|---|---|---|---|---|---|
| Sunamganj | Sylhet | 24.2 (22.6 to 25.7) | 1 to 3 | 0.74 to 0.60 | 3,884 |
| Patuakhali | Barisal | 25.5 (23.4 to 27.6) | 1 to 5 | 0.84 to 0.63 | 2,319 |
| Cox's Bazar | Chittagong | 25.5 (22.6 to 28.9) | 1 to 7 | 0.81 to 0.64 | 10,026 |
| Panchagarh | Rangpur | 27.3 (24.9 to 30.0) | 2 to 11 | 0.78 to 0.68 | 837 (thin) |
| Netrakona | Mymensingh | 27.6 (26.2 to 28.9) | 3 to 8 | 1.00 to 0.69 | 4,116 |
| Lalmonirhat | Rangpur | 28.7 (26.1 to 31.6) | 3 to 18 | 0.77 to 0.71 | 1,171 |
| Pabna | Rajshahi | 29.6 (28.1 to 31.1) | 6 to 16 | 0.88 to 0.74 | 4,452 |

Rank 1 is the slowest of the 64. Barguna is the seventh slowest on its point value, but its rank could be
anywhere from 4 to 25, so it misses the 90% rule.

**Between districts, the gap is about where it was in 2019.** The slowest 16 districts averaged 0.705 of the
fastest 16 in 2019 and 0.692 in the latest four quarters, and moved between 0.642 and 0.722 in the years in
between. In Mbps the gap grew from 3.1 to 12.9, simply because everything got faster. 29 of the 64 districts
moved closer to the national speed. The order changes a lot, though: Brahamanbaria went from 0.77 to 1.02 of
the national speed, while Netrakona fell from 1.00 to 0.69.

![Catching up since 2019](images/04_catch_up.png)

## What I would suggest

1. Put the seven districts above on the investment shortlist, starting with Sunamganj, Patuakhali and Cox's
   Bazar, which are among the slowest in almost every draw. Confirm Panchagarh with a drive test first: it
   has only 837 tests.
2. Report the 52 districts without a city corporation as their own line next to the national figure. National
   speed rose 6.6% on the year in Q3 2026 while these districts stayed flat, so the national number alone
   would hide the problem.
3. Find out why the rest of the country stalled after 2024, using data this project does not have: site load,
   spectrum, the share of 4G and 5G sites, and backhaul in those districts.
4. Track each district's speed as a ratio to the national speed, not as a gap in Mbps. A gap in Mbps grows
   whenever the whole country gets faster, so it cannot show who is falling behind.
5. Do not act on one rank for a district with few tests. Use the rank range in the Excel workbook and the
   Power BI report; Meherpur, for example, is the second fastest on 705 tests, but its rank could be anywhere
   from 1 to 9.
6. Rerun the scripts every quarter when Ookla publishes new data, and check whether the shortlist changes.

## Data and its limits

**Speed tests:** Ookla Open Data, mobile network performance tiles,
<https://github.com/teamookla/ookla-open-data>, Parquet files on AWS S3. Licence:
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). 31 quarters, Q1 2019 to Q3 2026, read
on 4 December 2026. Each row is a tile of about 610 m with the average download, upload and latency of the
tests in it, and the number of tests.

> Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps was accessed on 4 December 2026 from
> AWS. Based on Jahid Hasan's analysis of Speedtest® by Ookla® Global Fixed and Mobile Network Performance
> Maps for Q1 2019 to Q3 2026. Ookla trademarks used under license and reprinted with permission.

**District boundaries:** geoBoundaries, Bangladesh ADM2 (`BGD-ADM2-16705992`), from the Bangladesh Bureau of
Statistics and OCHA ROAP, licence [CC BY 3.0 IGO](https://creativecommons.org/licenses/by/3.0/igo/). Divisions
from geoBoundaries ADM1 (CC0).

Because the Ookla licence is share-alike and non-commercial, every table, chart, workbook and report file in
this repository is shared under CC BY-NC-SA 4.0 too (see [LICENSE.md](LICENSE.md)). The raw files are not in
the repository: each quarterly file covers the whole world (148 to 217 MB), and I keep tile-level data out on
purpose. Only district, group and national tables are committed. The scripts download and rebuild everything.

What the data cannot tell:

- **Tests are not users, and tiles are not coverage.** A tile exists only where someone ran a test, so places
  with no signal are missing entirely, and there is no population to say how many people are affected.
- **Who tests is not random.** People choose to run a test, mostly in towns. The number of tests also changed
  a lot: 126,505 in Q3 2022, 53,114 in Q1 2025 and 86,720 in Q3 2026, with more of them in Dhaka.
- **No operator, technology (4G or 5G), tower or spectrum field.** The data shows where it is slow, not why.
- **Seven districts are thin samples,** with fewer than 1,000 tests in the latest four quarters (Meherpur,
  Khagrachhari, Bandarban, Rangamati, Joypurhat, Jhalokati, Panchagarh). They stay in every table, marked
  "thin". A district's 95% interval is 4.9 Mbps wide at the median.
- **2026 has three quarters,** so any 2026 figure covers January to September.
- **The city corporation split is rough.** It uses today's list of 13 corporations in 12 districts for every
  year, and a district with a city corporation also has rural areas.

## Cleaning

Each quarterly file is global, so the download keeps only tiles in a box around Bangladesh. That box holds
1,976,049 tile-quarters, but most of them are in India, Myanmar or the sea. I gave each tile to the district
that contains its centre, worked out from the tile's quadkey, and checked the centres against Ookla's own tile
coordinates (largest difference about 5 m). 581,196 tile-quarters with 2,678,458 tests fall inside a district;
the other 1,394,853 tile-quarters are counted and dropped. This matters: the box average jumps from 20.4 to
84.3 Mbps after Q3 2022, most likely from 5G on the Indian side, while Bangladesh shows no such jump.

The median tile has only 2 tests in a quarter, and 46.1% of tile-quarters have a single test, so every speed is
test-weighted: `SUM(speed x tests) / SUM(tests)`. A latency of 0 ms (21 tiles) is treated as missing. All
decisions, with the reason and the rows affected, are in [decision_log.md](decision_log.md).

## How it was built

| Step | Where |
|---|---|
| Download only the Bangladesh tiles from the global Parquet files on S3, profile them, map each tile to a district with a spatial join | `scripts/00_download.py`, `01_profile.py`, `02_clean.py` |
| SQL in DuckDB: national trend with `LAG` for change on the quarter and the year, district by quarter against national, district ranking and tiers with `RANK` and `NTILE`, city corporation districts against the rest, slow tiles inside districts | `sql/`, `scripts/03_load_db.py`, `04_run_queries.py` |
| Analysis: bootstrap intervals for each district's speed and rank (2,000 draws), the "reliably slow" rule, the gap between slow and fast districts by year, a fixed-weight check on the national trend | `notebooks/analysis.ipynb`, `notebooks/findings_raw.md` |
| Excel league table: ranks and tiers as formulas, a district lookup with `XLOOKUP`, a planning score with adjustable weights | `excel/District_League_Table.xlsx` |
| Power BI report: four pages, a drill-through district profile and a hover tooltip, 49 measures | `powerbi/Network.pbip` |

I compare a district with the country as a ratio (district speed divided by national speed). In Mbps every
gap grows when the whole country gets faster, so a district can fall behind in the ratio while its gap in
Mbps looks normal. Rankings use four quarters, so seasons cancel out and small districts get more tests.

The bootstrap draws the district's tile-quarters again with replacement and recomputes the test-weighted
speed. Ranking all 64 districts in every draw gives each district a rank range and the share of draws in which
it is among the slowest 16. Tiles repeat across quarters, so the intervals are probably a little too narrow.

I checked the SQL results against pandas on the tile file, the Excel workbook in Excel (1,303 formulas, no
error cells), and the Power BI model against pandas through the local engine: 13,339 of 13,339 values matched.

## Dashboard

The report has four pages and two hidden ones. Slicers filter by year and division, every chart cross-filters
the page, hovering a district shows its own trend, and right-clicking a district opens a full profile of it.

| | |
|---|---|
| ![National trend](images/pbi_1_national_trend.png) | ![District map](images/pbi_2_district_map.png) |
| ![Laggard districts](images/pbi_3_laggard_districts.png) | ![Urban vs rest](images/pbi_4_urban_vs_rest.png) |

The drill-through profile, here for Sunamganj:

![District profile](images/pbi_5_district_profile.png)

The Excel league table:

![Excel league table](images/excel_league_table.png)

## Run it yourself

Everything runs locally; DuckDB is a single file and S3 access needs no account.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

python scripts/00_download.py
python scripts/01_profile.py
python scripts/02_clean.py
python scripts/03_load_db.py
python scripts/04_run_queries.py
```

Then run `notebooks/analysis.ipynb` (it writes the bootstrap intervals the next two steps need), and:

```
python scripts/05_build_excel.py
python scripts/06_export_powerbi.py
```

The download reads 31 global files but keeps only about 30 MB. Ookla re-aggregates its data from time to
time, so a later download can give slightly different totals. To open the report, open `powerbi/Network.pbip`,
point the data paths in Transform data to your own `powerbi/data` folder and refresh. Details are in
[powerbi/layout_spec.md](powerbi/layout_spec.md).
