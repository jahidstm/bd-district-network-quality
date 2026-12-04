# Memo: where mobile internet is falling behind, and which districts to fix first

**To:** Head of Network Planning
**From:** Jahid Hasan, data analyst
**Data:** Ookla Open Data mobile speed tests, Q1 2019 to Q3 2026: 2,678,458 tests in 581,196 tiles of about
610 m, mapped to Bangladesh's 64 districts. *Latest* means Q4 2025 to Q3 2026.

## In short

National mobile download is four times what it was in 2019 (42.5 Mbps in Q3 2026), but that figure is now
carried by Dhaka. Since 2024 the 52 districts without a city corporation have not got faster at all, and they
have fallen to 0.76 of the city corporation districts' speed. Seven districts are reliably among the slowest
16, and every one of them has fallen further behind the national speed since 2019. I suggest they form the
investment shortlist.

## What the numbers show

- **Growth is slowing.** Download grew 43.5% on the year in Q4 2023, 21.5% in Q4 2024, 15.3% in Q4 2025 and
  6.6% in Q3 2026. Upload peaked at 16.7 Mbps in Q2 2024 and is now 14.8.
- **The rest of the country has stalled.** The 52 districts without a city corporation were at 32.9 Mbps in
  2024 and 33.5 in January to September 2026. Dhaka went from 34.3 to 50.7 over the same years. Each quarter
  has at least 21,563 tests from these districts, so this is not noise.
- **The national figure is not only a Dhaka mix effect,** but most of the rise is Dhaka. Dhaka's share of tests
  rose from 19.5% to 27.7% (2023 to 2025). With fixed district weights, national speed still rose from 36.3 to
  41.3 Mbps between Q3 2024 and Q3 2026.
- **Three districts are clearly the slowest:** Sunamganj (24.2 Mbps), Patuakhali (25.5) and Cox's Bazar (25.5),
  against 40.2 nationally. In 2,000 resampled draws they are in the slowest five at least 92% of the time.
- **Seven districts are reliably slow and falling behind:** Sunamganj, Patuakhali, Cox's Bazar, Panchagarh,
  Netrakona, Lalmonirhat and Pabna. Each is in the slowest 16 in at least 90% of draws, and each has a lower
  speed relative to national than in 2019 (Netrakona fell from 1.00 to 0.69). They sit in six divisions.

## What I suggest we do

1. Use the seven districts as the investment shortlist, starting with Sunamganj, Patuakhali and Cox's Bazar.
   Run a drive test in Panchagarh before committing, because it has only 837 tests.
2. Add "52 districts without a city corporation" as its own line in the quarterly report, next to the national
   figure, so a rising national average cannot hide a flat rest of the country.
3. Ask the engineering team why these districts stalled after 2024: site load, spectrum, 4G and 5G site
   share and backhaul. This data cannot answer that.
4. Track districts as a ratio to national speed, not a gap in Mbps, and review the shortlist each quarter.
   The Excel league table and the Power BI report are set up for that.

## What this cannot tell us

Speed tests are run by people who choose to test, mostly in towns, so a district figure describes where people
test, not the whole district. Tests are not users, and areas with no signal do not appear at all. There is no
operator, technology, tower or population field, so the data shows where it is slow, not why or for how many
people. Seven districts have fewer than 1,000 tests in the latest year, so their ranks are uncertain. The Ookla data
is licensed for non-commercial use only (CC BY-NC-SA 4.0), so before acting on this an operator would repeat
the analysis on its own network data or on data licensed for commercial use.
