# Load the clean tile table, the 64 districts and the city corporation list into a local DuckDB file.
# DuckDB is a single file with no server and no password; it is gitignored (data/network.duckdb).
# No indexes: DuckDB scans columns, and the largest query here runs in about a second.
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
DB = ROOT / "data" / "network.duckdb"

# Districts that contain a city corporation (13 corporations, two of them in Dhaka district), from
# https://en.wikipedia.org/wiki/List_of_city_corporations_in_Bangladesh, read on 4 December 2026.
# Names follow geoBoundaries (Wikipedia says Barishal, Bogura, Chattogram, Cumilla).
CITY_CORPORATIONS = {"Barisal": 1, "Bogra": 1, "Chittagong": 1, "Comilla": 1, "Dhaka": 2, "Gazipur": 1,
                     "Khulna": 1, "Mymensingh": 1, "Narayanganj": 1, "Rajshahi": 1, "Rangpur": 1, "Sylhet": 1}
assert sum(CITY_CORPORATIONS.values()) == 13

tiles = pd.read_parquet(PROC / "tiles_bd.parquet")
districts = pd.read_csv(PROC / "districts.csv")
assert set(CITY_CORPORATIONS) <= set(districts.district), "a city corporation district is not in the boundary file"
urban = pd.DataFrame({"district": districts.district})
urban["city_corporations"] = urban.district.map(CITY_CORPORATIONS).fillna(0).astype(int)
urban["grp"] = urban.district.map(lambda d: "Dhaka" if d == "Dhaka" else "Other city corporation districts"
                                  if d in CITY_CORPORATIONS else "Rest of country")

if DB.exists():
    DB.unlink()
con = duckdb.connect(str(DB))
con.execute("CREATE TABLE tiles AS SELECT * FROM tiles")
con.execute("CREATE TABLE districts AS SELECT * FROM districts")
con.execute("CREATE TABLE urban AS SELECT * FROM urban")

# checks against the pandas tables
rows, tests, nd, nq = con.execute("SELECT count(*), sum(tests), count(DISTINCT district), count(DISTINCT quarter) FROM tiles").fetchone()
assert (rows, tests) == (len(tiles), tiles.tests.sum()), "load changed rows or tests"
assert nd == 64 and nq == tiles.quarter.nunique() == 31
assert con.execute("SELECT count(*) FROM urban WHERE grp = 'Rest of country'").fetchone()[0] == 52
assert con.execute("SELECT sum(city_corporations) FROM urban").fetchone()[0] == 13
print(f"loaded {rows:,} tile-quarters, {tests:,} tests, {nd} districts, {nq} quarters into {DB.name}")
print(urban.grp.value_counts().to_string())
