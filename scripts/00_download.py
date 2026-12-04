# Download district and division boundaries (geoBoundaries) and the Bangladesh part of every quarterly
# Ookla mobile tile file. The Ookla files are global (150-215 MB each), so DuckDB reads only the columns
# needed and keeps tiles whose quadkey starts with one of the zoom-7 prefixes covering Bangladesh.
# Sources:
#   https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/ (CC BY 3.0 IGO)
#   https://github.com/teamookla/ookla-open-data (CC BY-NC-SA 4.0)
import datetime
import json
import math
import time
from pathlib import Path

import duckdb
import geopandas as gpd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
OOKLA = RAW / "ookla"
OOKLA.mkdir(parents=True, exist_ok=True)
BASE = "https://ookla-open-data.s3.amazonaws.com/parquet/performance/type=mobile"
Z = 7  # zoom of the quadkey prefixes used as a coarse box filter


def tile_xy(lat, lon, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def quadkey(x, y, z):
    return "".join(str(((x >> i) & 1) + 2 * ((y >> i) & 1)) for i in range(z - 1, -1, -1))


# self-check against the Bing Maps tile system example: tile (3, 5) at zoom 3 is quadkey "213"
assert quadkey(3, 5, 3) == "213"

# ---- boundaries ----
meta = {}
for level in ("ADM1", "ADM2"):
    api = requests.get(f"https://www.geoboundaries.org/api/current/gbOpen/BGD/{level}/", timeout=60).json()
    out = RAW / f"geoBoundaries-BGD-{level}.geojson"
    if not out.exists():
        out.write_bytes(requests.get(api["gjDownloadURL"], timeout=300).content)
    meta[level] = {k: api[k] for k in ("boundaryID", "boundaryYearRepresented", "buildDate", "admUnitCount",
                                       "boundarySource", "boundaryLicense", "gjDownloadURL")}
    print(level, meta[level]["boundaryID"], "units:", meta[level]["admUnitCount"], "build:", meta[level]["buildDate"])

districts = gpd.read_file(RAW / "geoBoundaries-BGD-ADM2.geojson")
assert len(districts) == 64 and districts.shapeName.is_unique, "expected 64 uniquely named districts"

# box around the country with a small margin; tiles outside districts are dropped later, not here
lon0, lat0, lon1, lat1 = districts.total_bounds
lon0, lat0, lon1, lat1 = lon0 - 0.05, lat0 - 0.05, lon1 + 0.05, lat1 + 0.05
x0, y0 = tile_xy(lat1, lon0, Z)
x1, y1 = tile_xy(lat0, lon1, Z)
prefixes = sorted(quadkey(x, y, Z) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1))
print(f"box lon {lon0:.2f}-{lon1:.2f}, lat {lat0:.2f}-{lat1:.2f}; zoom-{Z} prefixes: {prefixes}")

# ---- Ookla quarters, from Q1 2019 to the latest file that exists ----
con = duckdb.connect()
con.execute("LOAD httpfs")
plist = ",".join(f"'{p}'" for p in prefixes)
log = []
today = datetime.date.today()
for year in range(2019, today.year + 1):
    for q in range(1, 5):
        start = datetime.date(year, 3 * (q - 1) + 1, 1)
        if start > today:
            break
        url = f"{BASE}/year={year}/quarter={q}/{start:%Y-%m-%d}_performance_mobile_tiles.parquet"
        out = OOKLA / f"mobile_{year}_q{q}.parquet"
        if not out.exists():
            if requests.head(url, timeout=60).status_code != 200:
                print(f"{year} Q{q}: not published")
                continue
            t = time.time()
            con.execute(f"""
                COPY (SELECT '{year}-Q{q}' AS quarter, quadkey, avg_d_kbps, avg_u_kbps, avg_lat_ms, tests, devices
                      FROM read_parquet('{url}') WHERE substr(quadkey, 1, {Z}) IN ({plist}))
                TO '{out.as_posix()}' (FORMAT parquet)""")
            print(f"{year} Q{q}: read in {time.time() - t:.0f}s")
        rows, tests = con.execute(f"SELECT count(*), sum(tests) FROM '{out.as_posix()}'").fetchone()
        log.append({"quarter": f"{year}-Q{q}", "url": url, "rows": rows, "tests": int(tests)})
        print(f"{year} Q{q}: {rows:,} tiles, {tests:,} tests in the box")

(RAW / "download_log.json").write_text(json.dumps(
    {"downloaded_on": today.isoformat(), "boundaries": meta, "prefix_zoom": Z, "prefixes": prefixes,
     "quarters": log}, indent=1))
print(f"{len(log)} quarters, {log[0]['quarter']} to {log[-1]['quarter']}")
