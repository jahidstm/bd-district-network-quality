# Raw findings

Every number comes from `notebooks/analysis.ipynb`. Strength: **strong** (large samples, clear pattern, holds
in the interval checks), **weak** (real but small, noisy, or easy to explain another way), **uncertain**
(depends on a choice or on something the data cannot show).

Speeds are test-weighted averages of Ookla tile averages (download unless stated). *Latest* = the four
quarters Q4 2025 to Q3 2026; *first* = the four quarters of 2019. Tests come from people who chose to run
Speedtest, mostly in towns.

## National

1. **Mobile download is about four times faster than in 2019, but growth is slowing.** (strong)
   9.8 Mbps in Q1 2019, 42.5 Mbps in Q3 2026. Year-on-year growth in the fourth quarter: 43.5% in 2023, 21.5%
   in 2024, 15.3% in 2025; Q3 2026 was 6.6% above Q3 2025. Latency fell from 51.2 to 28.6 ms.
   Chart: `images/01_national_trend.png`.

2. **Upload has stalled since 2024.** (strong)
   Upload rose from 6.7 to a high of 16.7 Mbps in Q2 2024 and was 14.8 Mbps in Q3 2026.

## Where the gap is

3. **Since 2024, the 52 districts without a city corporation have not got faster.** (strong as a pattern; the
   cause is unknown)
   Their speed was 32.9 Mbps in 2024, 33.3 in 2025 and 33.5 in January to September 2026. Over the same years
   Dhaka went from 34.3 to 44.4 to 50.7, and the other 11 city corporation districts from 33.9 to 38.1 to 38.4.
   In 2024 the rest of the country had almost caught up (0.96 of the city corporation districts' speed); in 2026
   it is at 0.76, the lowest of any year. The rest of the country has at least 21,563 tests in every quarter.
   Chart: `images/05_city_vs_rest.png`.

4. **The national rise since 2024 is not only Dhaka's growing share of tests.** (strong)
   Dhaka district's share of tests rose from 19.8% in 2023 to 27.5% in 2025. With each district's weight held
   fixed, the national speed still rose from 36.3 Mbps (Q3 2024) to 41.3 (Q3 2026), against 36.7 to 42.5 with
   test weights. The rise comes mainly from Dhaka itself getting faster (44.4 to 50.7 Mbps a year), since the
   other city corporation districts barely moved (38.1 to 38.4) and the rest of the country not at all.

5. **Three districts are clearly the slowest: Sunamganj, Patuakhali and Cox's Bazar.** (strong)
   Latest speeds 24.2 Mbps (95% interval 22.6 to 25.7), 25.5 (23.4 to 27.6) and 25.5 (22.6 to 28.9), against
   40.2 nationally and 51.4 in Dhaka. Dhaka is 2.12 times Sunamganj. In 2,000 bootstrap draws they are in the
   slowest five at least 92% of the time (Sunamganj 100%, Patuakhali 99%, Cox's Bazar 92%).
   Charts: `images/02_district_map.png`, `images/03_slowest_districts.png`.

6. **Seven districts are reliably in the slowest quarter, and all seven fell further behind since 2019.**
   (strong)
   Sunamganj, Patuakhali, Cox's Bazar, Panchagarh, Netrakona, Lalmonirhat and Pabna are in the slowest 16 in at
   least 90% of draws. Every one of them has a lower ratio to the national speed than in 2019 (for example
   Sunamganj 0.74 to 0.60, Netrakona 1.00 to 0.69). They are spread over six divisions (two in Rangpur).
   Panchagarh is a thin sample (837 tests).

## Is the gap closing?

7. **Between districts, the relative gap is about where it was in 2019.** (weak; it moves from year to year)
   The slowest 16 districts average 0.705 of the fastest 16 in 2019 and 0.692 in the latest period. In between
   it ranged from 0.642 to 0.722. In Mbps the gap grew from 3.1 to 12.9, because everything got faster.
   29 of the 64 districts moved closer to the national speed. Districts that started slow grew faster in
   percentage terms (correlation -0.49), but the order changes a lot (rank correlation 0.44 between 2019 and
   now): Brahamanbaria went from 0.77 to 1.02 of the national speed, Netrakona from 1.00 to 0.69.
   Chart: `images/04_catch_up.png`.

## Inside districts

8. **Slow pockets have shrunk, but some districts still have many.** (weak: a tile average with one or two
   tests is noisy)
   Nationally, 51.7% of tests in 2019 were in tiles below 10 Mbps, against 7.4% now. In Barguna (24.6%),
   Rangamati (24.3%, thin sample), Cox's Bazar (23.7%), Patuakhali (23.4%) and Sunamganj (21.4%) the share is
   still about a quarter or a fifth. The share goes with the district's speed (correlation -0.65), so it
   mostly tells the same story as the average. Chart: `images/06_slow_tiles.png`.

## Data limits that change how to read the results

9. **Thin samples can top a ranking.** (uncertain)
   Seven districts have fewer than 1,000 tests in the latest period: Meherpur, Khagrachhari, Bandarban,
   Rangamati, Joypurhat, Jhalokati and Panchagarh. Meherpur is the second fastest (46.4 Mbps on 705 tests),
   but its rank could be anywhere from 1 to 9. The median 95% interval of a district's speed is 4.9 Mbps wide.

10. **Fewer tests, and more of them in Dhaka.** (strong as a fact about the data)
    Tests per quarter peaked at 126,505 in Q3 2022, fell to 53,114 in Q1 2025 and were 86,720 in Q3 2026.
    Later quarters describe a smaller and more urban group of testers.

## What the data cannot answer

- Why a district is slow: there is no operator, technology (4G or 5G), tower or spectrum data.
- How many people are affected: there is no population, and tests are not users.
- Coverage: a tile exists only where someone ran a test, so places with no signal are missing entirely.
- The whole district: tests come mostly from towns, so a district figure describes where people test.
- Why the rest of the country stopped getting faster after 2024.
- The city corporation split uses today's list of 13 corporations for every year.
