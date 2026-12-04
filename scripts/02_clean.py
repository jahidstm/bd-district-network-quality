# Assign every Ookla mobile tile to a district by its centroid and write one tidy tile table.
# Output: data/processed/tiles_bd.parquet (gitignored, tile level) and data/processed/districts.csv
# (64 districts with division and area, from geoBoundaries).
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "processed"


def centroid(qk):
    """Centre of a zoom-16 tile from its quadkey (checked against Ookla's tile_x / tile_y: within 5 m)."""
    x = y = 0
    for ch in qk:
        d = int(ch)
        x, y = 2 * x + (d & 1), 2 * y + (d >> 1)
    n = 2 ** len(qk)
    lon = (x + 0.5) / n * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y + 0.5) / n))))
    return lon, lat


assert np.allclose(centroid("0"), (-90, 66.51326), atol=1e-4)  # top-left quarter of the world map

t = duckdb.sql(f"SELECT * FROM read_parquet('{(RAW / 'ookla' / 'mobile_*.parquet').as_posix()}')").df()
raw_rows, raw_tests = len(t), int(t.tests.sum())

# ---- districts and divisions ----
dist = gpd.read_file(RAW / "geoBoundaries-BGD-ADM2.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "district"})
div = gpd.read_file(RAW / "geoBoundaries-BGD-ADM1.geojson")[["shapeName", "geometry"]].rename(columns={"shapeName": "division"})
div["division"] = div.division.replace({"Rajshani": "Rajshahi"})  # spelling error in the source file
# division = the one sharing the largest area with the district (Noakhali's inner point misses every
# division polygon, because the coastlines of the two files differ)
ov = gpd.overlay(dist.to_crs(6933), div.to_crs(6933), how="intersection", keep_geom_type=True)
ov["a"] = ov.area
dist = dist.merge(ov.loc[ov.groupby("district").a.idxmax(), ["district", "division"]], on="district", how="left")
assert dist.division.notna().all() and len(dist) == 64
# official district counts per division (BBS)
assert dist.division.value_counts().to_dict() == {"Dhaka": 13, "Chittagong": 11, "Khulna": 10, "Rajshahi": 8,
                                                  "Rangpur": 8, "Barisal": 6, "Mymensingh": 4, "Sylhet": 4}
dist["area_km2"] = dist.to_crs(6933).area / 1e6  # equal-area projection
dist[["district", "division", "area_km2"]].sort_values("district").round(1).to_csv(OUT / "districts.csv", index=False)

# ---- one spatial join per distinct tile, not per tile-quarter ----
qk = pd.DataFrame({"quadkey": t.quadkey.unique()})
qk["lon"], qk["lat"] = zip(*qk.quadkey.map(centroid))
g = gpd.GeoDataFrame(qk, geometry=gpd.points_from_xy(qk.lon, qk.lat), crs=4326)
j = gpd.sjoin(g, dist[["district", "division", "geometry"]], predicate="within", how="left")
on_edge = j.quadkey.duplicated(keep=False).sum()
j = j.drop_duplicates("quadkey")  # a centroid exactly on a shared border: keep one district
print(f"distinct tiles {len(qk):,}; centroid on a shared border {on_edge}")

t = t.merge(j[["quadkey", "lon", "lat", "district", "division"]], on="quadkey", how="left")
assert len(t) == raw_rows and int(t.tests.sum()) == raw_tests, "join lost or doubled tiles"

outside = t.district.isna()
print(f"tile-quarters outside every district (India, Myanmar, sea): {outside.sum():,} "
      f"({t[outside].tests.sum():,} tests); inside: {(~outside).sum():,} ({t[~outside].tests.sum():,} tests)")
t = t[~outside].copy()

# ---- tidy columns ----
t["download_mbps"] = t.avg_d_kbps / 1000
t["upload_mbps"] = t.avg_u_kbps / 1000
t = t.rename(columns={"avg_lat_ms": "latency_ms"})
zero_lat = int((t.latency_ms <= 0).sum())
t["latency_ms"] = t.latency_ms.where(t.latency_ms > 0)  # a latency of 0 ms is not a real measurement
print(f"latency of 0 ms set to missing: {zero_lat} tiles (download and upload kept)")
t["year"] = t.quarter.str[:4].astype(int)
cols = ["quarter", "year", "quadkey", "lon", "lat", "district", "division",
        "download_mbps", "upload_mbps", "latency_ms", "tests", "devices"]
t = t[cols].sort_values(["quarter", "quadkey"])

# checks
assert t.district.nunique() == 64, "a district has no tile at all"
assert not t.duplicated(["quarter", "quadkey"]).any()
assert (t.tests > 0).all()
t.to_parquet(OUT / "tiles_bd.parquet", index=False)

per = t.groupby("district").agg(tiles=("quadkey", "size"), tests=("tests", "sum")).sort_values("tests")
print(f"clean rows {len(t):,}, tests {t.tests.sum():,}, quarters {t.quarter.nunique()} "
      f"({t.quarter.min()} to {t.quarter.max()})")
print("fewest tests (all quarters):\n", per.head(5).to_string())
print("most tests (all quarters):\n", per.tail(5).to_string())
