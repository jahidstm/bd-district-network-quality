# Run the SQL files on data/network.duckdb and save each result to data/processed/sql_*.csv.
# The outputs are national, district and group tables only (no tile), and the script asserts that.
# Then a few figures are recomputed with pandas from the tile file and compared with the SQL output.
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC, SQL = ROOT / "data" / "processed", ROOT / "sql"
con = duckdb.connect(str(ROOT / "data" / "network.duckdb"), read_only=True)

out = {}
for f in sorted(SQL.glob("0[1-9]_*.sql")):
    df = con.execute(f.read_text()).df()
    assert "quadkey" not in df.columns and len(df) <= 2000, f"{f.name} looks like tile-level output"
    df.to_csv(PROC / f"sql_{f.stem}.csv", index=False)
    out[f.stem[3:]] = df
    print(f"{f.name}: {len(df)} rows -> sql_{f.stem}.csv")

t = pd.read_parquet(PROC / "tiles_bd.parquet")
t["dl_x"], t["ul_x"] = t.download_mbps * t.tests, t.upload_mbps * t.tests


def wmean(d, col="dl_x"):
    return d[col].sum() / d.tests.sum()


def same(label, got, want, tol=0.006):
    assert abs(got - want) <= tol, f"{label}: SQL {got} vs pandas {want}"
    print(f"ok  {label}: {got}")


# 1. national, first and last quarter
nt = out["national_trend"].set_index("quarter")
for q in ("2019-Q1", "2026-Q3"):
    d = t[t.quarter == q]
    same(f"national download {q}", nt.loc[q, "download_mbps"], round(wmean(d), 2))
    same(f"national upload {q}", nt.loc[q, "upload_mbps"], round(wmean(d, "ul_x"), 2))
    assert nt.loc[q, "tests"] == d.tests.sum()
d = t[t.quarter == "2026-Q3"]
lat = d.dropna(subset=["latency_ms"])
same("national latency 2026-Q3", nt.loc["2026-Q3", "latency_ms"], round((lat.latency_ms * lat.tests).sum() / lat.tests.sum(), 1), 0.06)
same("year on year 2026-Q3", nt.loc["2026-Q3", "download_yoy_pct"],
     round(100 * (wmean(d) / wmean(t[t.quarter == "2025-Q3"]) - 1), 1), 0.06)
assert nt.loc["2019-Q1", "download_yoy_pct"] != nt.loc["2019-Q1", "download_yoy_pct"], "first year should have no change"  # NaN

# 2. one district and quarter, and the sum of tests
dq = out["district_quarter"]
assert len(dq) == 64 * 31 and dq.tests.sum() == t.tests.sum()
d = t[(t.district == "Sylhet") & (t.quarter == "2024-Q2")]
r = dq[(dq.district == "Sylhet") & (dq.quarter == "2024-Q2")].iloc[0]
same("Sylhet 2024-Q2 download", r.download_mbps, round(wmean(d), 2))
same("Sylhet 2024-Q2 gap", r.gap_to_national_mbps, round(wmean(d) - wmean(t[t.quarter == "2024-Q2"]), 2), 0.011)
assert r.tests == d.tests.sum() and r.tiles == len(d)

# 3. ranking: slowest and fastest district in the latest four quarters, first-period figure, tiers
rk = out["district_rank"]
quarters = sorted(t.quarter.unique())
late, first = t[t.quarter.isin(quarters[-4:])], t[t.quarter.isin(quarters[:4])]
assert len(rk) == 64 and sorted(rk.tier.unique()) == [1, 2, 3, 4] and rk.tier.value_counts().eq(16).all()
by = late.groupby("district").apply(wmean, include_groups=False)
slow, fast = by.idxmin(), by.idxmax()
assert rk.iloc[-1].district == slow and rk.iloc[0].district == fast, "slowest or fastest district differs"
same(f"slowest district ({slow}) latest", rk.iloc[-1].download_mbps_latest, round(by.min(), 2))
same(f"fastest district ({fast}) latest", rk.iloc[0].download_mbps_latest, round(by.max(), 2))
f1 = rk[rk.district == slow].iloc[0]
same(f"{slow} first period", f1.download_mbps_first, round(wmean(first[first.district == slow]), 2))
same(f"{slow} ratio to national, latest", f1.ratio_to_national_latest, round(by[slow] / wmean(late), 3), 0.0011)
assert rk.tests_latest.sum() == late.tests.sum()

# 4. group figures: tests add up, the groups match a direct pandas grouping
ur = out["urban_rest"]
city = {"Barisal", "Bogra", "Chittagong", "Comilla", "Dhaka", "Gazipur", "Khulna", "Mymensingh", "Narayanganj", "Rajshahi", "Rangpur", "Sylhet"}
q = "2026-Q3"
d = t[t.quarter == q]
for grp, mask in (("All city corporation districts", d.district.isin(city)), ("Rest of country", ~d.district.isin(city)),
                  ("Dhaka", d.district == "Dhaka")):
    got = ur[(ur.quarter == q) & (ur.grp == grp)].iloc[0]
    same(f"{grp} download {q}", got.download_mbps, round(wmean(d[mask]), 2))
    assert got.tests == d[mask].tests.sum()
parts = ur[(ur.quarter == q) & (ur.grp != "All city corporation districts")]
assert parts.tests.sum() == d.tests.sum() and abs(parts.share_of_tests_pct.sum() - 100) < 0.2
assert set(ur[ur.quarter == q].set_index("grp").districts) and ur[(ur.quarter == q)].set_index("grp").districts.to_dict() == {
    "All city corporation districts": 12, "Dhaka": 1, "Other city corporation districts": 11, "Rest of country": 52}

# 5. tile spread: one district and the national row
sp = out["tile_spread"]
for dist, per_data in ((slow, late), ("All Bangladesh", late)):
    dd = per_data if dist == "All Bangladesh" else per_data[per_data.district == dist]
    got = sp[(sp.district == dist) & (sp.period == "latest")].iloc[0]
    same(f"{dist} share of tests below 10 Mbps", got.pct_tests_below_10_mbps, round(100 * dd[dd.download_mbps < 10].tests.sum() / dd.tests.sum(), 1), 0.06)
    same(f"{dist} share of tests below 5 Mbps", got.pct_tests_below_5_mbps, round(100 * dd[dd.download_mbps < 5].tests.sum() / dd.tests.sum(), 1), 0.06)
print("all cross-checks passed")
