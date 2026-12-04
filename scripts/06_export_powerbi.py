# Write the tables for the Power BI report to powerbi/data/ (gitignored) and print the values the report must show.
# The fact table is one row per district and quarter, never per tile. It keeps sums of speed x tests, so Power BI
# can rebuild any test-weighted average (district, group or national) exactly as the SQL does.
# It also draws the district outline that sits behind the report's map.
import json
from pathlib import Path

import duckdb
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC, OUT = ROOT / "data" / "processed", ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "data" / "network.duckdb"), read_only=True)

fact = con.execute("""
    SELECT district, quarter, count(*) AS tiles, sum(tests) AS n_tests,
           sum(download_mbps * tests) AS dl_x, sum(upload_mbps * tests) AS ul_x,
           sum(latency_ms * tests) FILTER (WHERE latency_ms IS NOT NULL) AS lat_x,
           sum(tests) FILTER (WHERE latency_ms IS NOT NULL) AS lat_tests,
           sum(tests) FILTER (WHERE download_mbps < 10) AS tests_lt10
    FROM tiles GROUP BY district, quarter ORDER BY district, quarter""").df()
fact["tests_lt10"] = fact.tests_lt10.fillna(0)
assert len(fact) == 64 * 31 and fact.n_tests.sum() == con.execute("SELECT sum(tests) FROM tiles").fetchone()[0]

# quarters: the first period is 2019, the latest is the last four quarters (as in sql/03_district_rank.sql)
q = pd.DataFrame({"quarter": sorted(fact.quarter.unique())})
q["q_idx"] = range(1, len(q) + 1)
q["year"] = q.quarter.str[:4].astype(int)
q["quarter_start"] = pd.PeriodIndex(q.quarter.str.replace("-", ""), freq="Q").start_time.date
q["period"] = "Between"
q.loc[q.year == 2019, "period"] = "First"
q.loc[q.q_idx > len(q) - 4, "period"] = "Latest"
assert (q.period == "First").sum() == 4 and q[q.period == "Latest"].quarter.tolist() == ["2025-Q4", "2026-Q1", "2026-Q2", "2026-Q3"]

# districts: group, map point, rank and the bootstrap results from the notebook
d = pd.read_csv(PROC / "districts.csv").merge(con.execute("SELECT district, grp, city_corporations FROM urban").df(), on="district")
d["grp_order"] = d.grp.map({"Dhaka": 1, "Other city corporation districts": 2, "Rest of country": 3})
shapes = gpd.read_file(ROOT / "data" / "raw" / "geoBoundaries-BGD-ADM2.geojson")[["shapeName", "geometry"]]
shapes = shapes.rename(columns={"shapeName": "district"})
utm = shapes.to_crs(32646)
point = utm.centroid.where(utm.centroid.within(utm.geometry), utm.representative_point()).to_crs(4326)
d = d.merge(pd.DataFrame({"district": shapes.district, "lon": point.x.round(4), "lat": point.y.round(4)}), on="district")
rk = pd.read_csv(PROC / "sql_03_district_rank.csv")[["district", "rank_fastest_first", "tier", "tests_latest"]]
iv = pd.read_csv(PROC / "district_intervals.csv")
d = d.merge(rk, on="district").merge(iv, on="district")
d["slow_rank"] = 65 - d.rank_fastest_first
d["tier_label"] = d.tier.map({1: "1 Fastest 16", 2: "2", 3: "3", 4: "4 Slowest 16"})
d["thin"] = d.thin.map({True: "Yes", False: "No"})
d["reliably_slow"] = (d.p_tier4 >= 0.9).map({True: "Yes", False: "No"})
d["interval_95"] = d.lo.map("{:.1f}".format) + " to " + d.hi.map("{:.1f}".format)
d["rank_range"] = (65 - d.rank_hi).round().astype(int).astype(str) + " to " + (65 - d.rank_lo).round().astype(int).astype(str)
d = d.drop(columns=["lo", "hi", "rank_lo", "rank_hi"])
assert len(d) == 64 and d.lon.notna().all() and sorted(d.slow_rank) == list(range(1, 65))

fact.to_csv(OUT / "fact_district_quarter.csv", index=False)
q.to_csv(OUT / "dim_quarter.csv", index=False)
d.to_csv(OUT / "dim_district.csv", index=False)

# map background: district outlines, no margin, so the map visual's axes can be fixed to the same box
EXTENT = {"lon_min": 87.9, "lon_max": 92.8, "lat_min": 20.5, "lat_max": 26.7}
ratio = (EXTENT["lon_max"] - EXTENT["lon_min"]) * 0.916 / (EXTENT["lat_max"] - EXTENT["lat_min"])  # cos(23.7 deg)
fig = plt.figure(figsize=(6 * ratio, 6), dpi=200)
ax = fig.add_axes((0, 0, 1, 1))
shapes.plot(ax=ax, color="#E6EAF0", edgecolor="#FFFFFF", linewidth=0.8)
shapes.dissolve().boundary.plot(ax=ax, color="#B8C1CF", linewidth=0.8)
ax.set_xlim(EXTENT["lon_min"], EXTENT["lon_max"])
ax.set_ylim(EXTENT["lat_min"], EXTENT["lat_max"])
ax.set_axis_off()
fig.savefig(OUT / "map_background.png", transparent=True)
(OUT / "map_extent.json").write_text(json.dumps(EXTENT))

# values the report must show (no slicer selected)
w = lambda f: f.dl_x.sum() / f.n_tests.sum()
late, first = fact[fact.quarter.isin(q[q.period == "Latest"].quarter)], fact[fact.quarter.isin(q[q.period == "First"].quarter)]
by = late.groupby("district").apply(w, include_groups=False).sort_values()
print(f"wrote {len(fact)} district-quarters, {len(q)} quarters, {len(d)} districts to {OUT.relative_to(ROOT)}")
print(f"national download, latest four quarters: {w(late):.2f} Mbps (2019: {w(first):.2f})")
print(f"national download 2026-Q3: {w(fact[fact.quarter == '2026-Q3']):.2f} Mbps")
print("slowest three:", ", ".join(f"{k} {v:.2f}" for k, v in by.head(3).items()), f"| fastest: {by.index[-1]} {by.iloc[-1]:.2f}")
print(f"fastest / slowest: {by.iloc[-1] / by.iloc[0]:.2f}")
fy = fact.merge(d[["district", "grp"]], on="district").merge(q[["quarter", "year"]], on="quarter")
fy["city"] = fy.grp != "Rest of country"
for y in (2024, 2025, 2026):
    g = fy[fy.year == y]
    print(f"{y}: Dhaka {w(g[g.grp == 'Dhaka']):.1f}, other city {w(g[g.grp == 'Other city corporation districts']):.1f}, "
          f"rest {w(g[~g.city]):.1f}, rest / city {w(g[~g.city]) / w(g[g.city]):.2f}")
print("reliably in the slowest 16:", ", ".join(d[d.reliably_slow == "Yes"].sort_values("slow_rank").district))
