# Build excel/District_League_Table.xlsx from the SQL aggregates and the bootstrap table of the notebook.
# The workbook holds national and district figures only: no tile and no quadkey.
# Ookla Open Data is CC BY-NC-SA 4.0, so the Notes sheet carries the licence and Ookla's attribution text.
from pathlib import Path

import duckdb
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule, DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data" / "processed"
rank = pd.read_csv(D / "sql_03_district_rank.csv")
dq = pd.read_csv(D / "sql_02_district_quarter.csv")
nat = pd.read_csv(D / "sql_01_national_trend.csv")
spread = pd.read_csv(D / "sql_05_tile_spread.csv")
boot = pd.read_csv(D / "district_intervals.csv")
urban = duckdb.connect(str(ROOT / "data" / "network.duckdb"), read_only=True).execute("SELECT district, grp FROM urban").df()

BOLD, TITLE = Font(bold=True), Font(bold=True, size=14)
HEAD, INPUT = PatternFill("solid", fgColor="D9E1F2"), PatternFill("solid", fgColor="FFF2CC")
WRAP = Alignment(wrap_text=True, vertical="top")
WHOLE, ONE, TWO, THREE = "#,##0", "0.0", "0.00", "0.000"


def header(ws, row, labels, widths=None):
    for col, text in enumerate(labels, 1):
        cell = ws.cell(row, col, text)
        cell.font, cell.fill, cell.alignment = BOLD, HEAD, Alignment(wrap_text=True, vertical="center", horizontal="center")
        if widths:
            ws.column_dimensions[cell.column_letter].width = widths[col - 1]


# ---- one table per district, from the SQL outputs ----
t10 = spread[spread.period == "latest"].set_index("district").pct_tests_below_10_mbps
df = rank.merge(boot, on="district")
df["below10"] = df.district.map(t10)
df["city"] = df.district.map(urban.set_index("district").grp.ne("Rest of country")).map({True: "Yes", False: "No"})
assert len(df) == 64 and df.below10.notna().all() and df.download_mbps_latest.is_unique
nat_latest, nat_first = float(rank.national_download_mbps_latest.iloc[0]), float(rank.national_download_mbps_first.iloc[0])

wb = Workbook()
wb.remove(wb.active)

# ---------- League table ----------
lt = wb.create_sheet("League table")
lt["A1"], lt["A1"].font = "District league table: mobile download speed, latest four quarters", TITLE
lt["A2"] = ("Test-weighted download speed from Ookla Speedtest tiles, Q4 2025 to Q3 2026 (latest) and Q1 to Q4 2019 (first). "
            "Rank 1 is the fastest. The 95% interval comes from a bootstrap over tiles. Sort or filter with the arrows in the header.")
lt["A2"].alignment = WRAP
lt.merge_cells("A2:S2")
lt.row_dimensions[2].height = 32
lt["A3"], lt["D3"] = "National, latest 4 quarters", nat_latest
lt["A4"], lt["D4"] = "National, first 4 quarters", nat_first
lt["A5"], lt["D5"] = "Thin if fewer tests than", 1000
for r in (3, 4, 5):
    lt.cell(r, 1).font = BOLD
    lt.cell(r, 4).number_format = TWO if r < 5 else WHOLE
lt["D5"].fill, lt["D5"].font = INPUT, BOLD
HR, F, LAST = 7, 8, 8 + 63
cols = ["Rank", "District", "Division", "Tier (1 fastest)", "Download, Mbps", "95% low", "95% high", "Upload, Mbps", "Latency, ms",
        "Tests", "Sample", "Download first, Mbps", "Change, Mbps", "Change, %", "Ratio to national, first", "Ratio to national, latest",
        "Moved closer to national", "Gap to national, Mbps", "Tests below 10 Mbps, %", "Chance in slowest tier, %", "City corporation district", "Ratio drop since first (first minus latest)"]
header(lt, HR, cols, [7, 14, 12, 11, 12, 9, 9, 10, 10, 10, 9, 11, 10, 10, 11, 11, 13, 11, 12, 12, 12, 14])
lt.row_dimensions[HR].height = 48
fmt = {5: TWO, 6: TWO, 7: TWO, 8: TWO, 9: ONE, 10: WHOLE, 12: TWO, 13: TWO, 14: ONE, 15: THREE, 16: THREE, 18: TWO, 19: ONE, 20: ONE,
       22: THREE}
for i, rec in enumerate(df.sort_values("rank_fastest_first").itertuples(index=False)):
    r = F + i
    lt.cell(r, 1, f"=RANK(E{r},$E${F}:$E${LAST})")
    lt.cell(r, 2, rec.district).font = BOLD
    lt.cell(r, 3, rec.division)
    lt.cell(r, 4, f"=INT((A{r}-1)/16)+1")
    lt.cell(r, 5, rec.download_mbps_latest)
    lt.cell(r, 6, rec.lo)
    lt.cell(r, 7, rec.hi)
    lt.cell(r, 8, rec.upload_mbps_latest)
    lt.cell(r, 9, rec.latency_ms_latest)
    lt.cell(r, 10, rec.tests_latest)
    lt.cell(r, 11, f'=IF(J{r}<$D$5,"thin","")')
    lt.cell(r, 12, rec.download_mbps_first)
    lt.cell(r, 13, f"=E{r}-L{r}")
    lt.cell(r, 14, f"=100*(E{r}/L{r}-1)")
    lt.cell(r, 15, f"=L{r}/$D$4")
    lt.cell(r, 16, f"=E{r}/$D$3")
    lt.cell(r, 17, f'=IF(P{r}>O{r},"Yes","No")')
    lt.cell(r, 18, f"=E{r}-$D$3")
    lt.cell(r, 19, rec.below10)
    lt.cell(r, 20, round(100 * rec.p_tier4, 1))
    lt.cell(r, 21, rec.city)
    lt.cell(r, 22, f"=O{r}-P{r}")  # positive = fell behind the national speed since the first period
    for col, f_ in fmt.items():
        lt.cell(r, col).number_format = f_
    for col in (1, 4, 11, 17, 21):
        lt.cell(r, col).alignment = Alignment(horizontal="center")
lt.auto_filter.ref = f"A{HR}:V{LAST}"
lt.freeze_panes = f"C{F}"
lt.conditional_formatting.add(f"E{F}:E{LAST}", ColorScaleRule(start_type="min", start_color="F8696B", mid_type="percentile", mid_value=50,
                                                              mid_color="FFFFFF", end_type="max", end_color="2A78D6"))
lt.conditional_formatting.add(f"S{F}:S{LAST}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=30, color="EB6834"))
lt.conditional_formatting.add(f"T{F}:T{LAST}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=100, color="1F2A44"))
lt.cell(LAST + 2, 1, "A thin district has too few tests for its rank to be trusted: read its interval, not its position. "
                     "Chance in slowest tier = share of 2,000 bootstrap draws in which the district is among the slowest 16.").alignment = WRAP
lt.merge_cells(start_row=LAST + 2, start_column=1, end_row=LAST + 2, end_column=19)
lt.row_dimensions[LAST + 2].height = 32

# ---------- Trend (district by quarter) ----------
tr = wb.create_sheet("Trend")
tr["A1"], tr["A1"].font = "Download speed by district and quarter, Mbps", TITLE
tr["A2"] = ("Test-weighted download speed of each district in each quarter. Some district-quarters rest on few tests (the lowest has 51), "
            "so single cells are noisy: read the colour pattern, not one number. 2026 has three quarters.")
tr["A2"].alignment = WRAP
tr.merge_cells("A2:P2")
tr.row_dimensions[2].height = 32
quarters = sorted(dq.quarter.unique())
header(tr, 4, ["District", "Division"] + quarters, [16, 12] + [8] * len(quarters))
tr.row_dimensions[4].height = 20
piv = dq.pivot(index="district", columns="quarter", values="download_mbps")
tr.cell(5, 1, "All Bangladesh").font = BOLD
for c, q in enumerate(quarters, 3):
    tr.cell(5, c, float(nat.set_index("quarter").download_mbps[q])).number_format = ONE
    tr.cell(5, c).font = BOLD
divs = dq.drop_duplicates("district").set_index("district").division
order = df.sort_values("download_mbps_latest", ascending=False).district.tolist()
for r, d in enumerate(order, 6):
    tr.cell(r, 1, d).font = BOLD
    tr.cell(r, 2, divs[d])
    for c, q in enumerate(quarters, 3):
        tr.cell(r, c, float(piv.loc[d, q])).number_format = ONE
TR_LAST = 5 + 64
tr.conditional_formatting.add(f"C5:{L(2 + len(quarters))}{TR_LAST}", ColorScaleRule(start_type="num", start_value=5, start_color="FFFFFF",
                                                                                   end_type="num", end_value=60, end_color="2A78D6"))
tr.freeze_panes = "C5"
tr.cell(TR_LAST + 2, 1, "Districts are listed from fastest to slowest in the latest four quarters. The first row is the national figure.")

# ---------- District lookup ----------
lk = wb.create_sheet("District lookup")
lk["A1"], lk["A1"].font = "Look up a district", TITLE
lk["A3"], lk["A3"].font = "Pick a district", BOLD
lk["B3"] = "Sunamganj"
lk["B3"].fill, lk["B3"].font = INPUT, BOLD
dv = DataValidation(type="list", formula1=f"='League table'!$B${F}:$B${LAST}", allow_blank=False)
lk.add_data_validation(dv)
dv.add("B3")
LT = lambda col: f"'League table'!${col}${F}:${col}${LAST}"
items = [("Division", "C", None), ("Rank (1 = fastest of 64)", "A", "0"), ("Tier (1 fastest, 4 slowest)", "D", "0"),
         ("Download, Mbps", "E", TWO), ("95% low, Mbps", "F", TWO), ("95% high, Mbps", "G", TWO), ("Upload, Mbps", "H", TWO),
         ("Latency, ms", "I", ONE), ("Tests, latest four quarters", "J", WHOLE), ("Sample", "K", None),
         ("Download first four quarters, Mbps", "L", TWO), ("Change, %", "N", ONE), ("Ratio to national, first", "O", THREE),
         ("Ratio to national, latest", "P", THREE), ("Moved closer to national", "Q", None), ("Tests below 10 Mbps, %", "S", ONE),
         ("Chance in slowest tier, %", "T", ONE), ("City corporation district", "U", None)]
for r, (label, col, f_) in enumerate(items, 5):
    lk.cell(r, 1, label)
    cell = lk.cell(r, 2, f"=_xlfn.XLOOKUP($B$3,{LT('B')},{LT(col)})")
    cell.alignment = Alignment(horizontal="right")
    if f_:
        cell.number_format = f_
lk.column_dimensions["A"].width = 36
lk.column_dimensions["B"].width = 14
start = 5 + len(items) + 2
header(lk, start, ["Quarter", "District, Mbps", "National, Mbps"])
for i, q in enumerate(quarters):
    r = start + 1 + i
    lk.cell(r, 1, q)
    lk.cell(r, 2, f"=INDEX(Trend!$C$5:${L(2 + len(quarters))}${TR_LAST},MATCH($B$3,Trend!$A$5:$A${TR_LAST},0),MATCH($A{r},Trend!$C$4:${L(2 + len(quarters))}$4,0))").number_format = ONE
    lk.cell(r, 3, f"=INDEX(Trend!$C$5:${L(2 + len(quarters))}$5,MATCH($A{r},Trend!$C$4:${L(2 + len(quarters))}$4,0))").number_format = ONE
lc = LineChart()
lc.add_data(Reference(lk, min_col=2, max_col=3, min_row=start, max_row=start + len(quarters)), titles_from_data=True)
lc.set_categories(Reference(lk, min_col=1, min_row=start + 1, max_row=start + len(quarters)))
lc.series[0].graphicalProperties.line.solidFill = "EB6834"
lc.series[1].graphicalProperties.line.solidFill = "1F2A44"
for s in lc.series:
    s.graphicalProperties.line.width = 28000
    s.smooth = False
lc.x_axis.delete = lc.y_axis.delete = False
lc.x_axis.tickLblSkip = 4
lc.y_axis.scaling.min = 0
lc.legend.position, lc.legend.overlay = "b", False
lc.height, lc.width = 9, 18
lk["D3"], lk["D3"].font = "Download speed per quarter: the district against the national figure, Mbps", BOLD
lk.add_chart(lc, "D4")

# ---------- Priority score ----------
ps = wb.create_sheet("Priority score")
ps["A1"], ps["A1"].font = "Which districts to look at first: a planning score", TITLE
ps["A2"] = ("A planning aid, not a verdict. Each part is scaled from 0 (best district) to 100 (worst district); the score is their weighted "
            "average. The weights are my choice: change the yellow cells and the top 10 changes with them.")
ps["A2"].alignment = WRAP
ps.merge_cells("A2:L2")
ps.row_dimensions[2].height = 32
weights = [("Slow now: low download speed", 50), ("Falling behind: ratio to national speed dropped since 2019", 30),
           ("Slow areas: share of tests below 10 Mbps", 20)]
for r, (label, w) in enumerate(weights, 4):
    ps.cell(r, 1, label).font = BOLD
    ps.cell(r, 4, w).fill = INPUT
    ps.cell(r, 4).font = BOLD
wcheck = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", showErrorMessage=True,
                        error="Weights must be zero or more.")
ps.add_data_validation(wcheck)
wcheck.add("D4:D6")
ps["A7"], ps["A7"].font = "Weights add up to (must be above 0)", BOLD
ps["D7"] = "=SUM(D4:D6)"
ps.column_dimensions["A"].width = 54
ps.column_dimensions["B"].width = 12
for col, w in zip("CDEFGHIJKL", [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]):
    ps.column_dimensions[col].width = w
# full table
TOP_ROW, TF = 11, 28
header(ps, TF - 1, ["District", "Division", "Slow now", "Falling behind", "Slow areas", "Score", "Sort key (score + tie-break)", "Rank", "Sample"])
ps.row_dimensions[TF - 1].height = 48
alpha = sorted(df.district)
TL = TF + 63
for i, d in enumerate(alpha):
    r = TF + i
    ps.cell(r, 1, d).font = BOLD
    x = lambda col: f"_xlfn.XLOOKUP($A{r},{LT('B')},{LT(col)})"
    ps.cell(r, 2, f"={x('C')}")
    ps.cell(r, 3, f"=100*(MAX({LT('E')})-{x('E')})/(MAX({LT('E')})-MIN({LT('E')}))").number_format = ONE
    ps.cell(r, 4, f"=100*({x('V')}-MIN({LT('V')}))/(MAX({LT('V')})-MIN({LT('V')}))").number_format = ONE
    ps.cell(r, 5, f"=100*({x('S')}-MIN({LT('S')}))/(MAX({LT('S')})-MIN({LT('S')}))").number_format = ONE
    ps.cell(r, 6, f"=IF($D$7=0,0,($D$4*C{r}+$D$5*D{r}+$D$6*E{r})/$D$7)").number_format = ONE
    ps.cell(r, 7, f"=F{r}+ROW()/1000000000").number_format = "0.000000"  # breaks ties so every rank is used once
    ps.cell(r, 8, f"=RANK(G{r},$G${TF}:$G${TL})")
    ps.cell(r, 9, f"={x('K')}")
header(ps, TOP_ROW - 1, ["Top 10 by score", "Division", "Score", "Download, Mbps", "Tests", "Sample", "Chance in slowest tier, %"])
ps.row_dimensions[TOP_ROW - 1].height = 48
for n in range(1, 11):
    r = TOP_ROW + n - 1
    at = lambda col: f"_xlfn.XLOOKUP({n},$H${TF}:$H${TL},{col}${TF}:{col}${TL})"
    ps.cell(r, 1, f"={n}&\". \"&{at('$A')}").font = BOLD
    ps.cell(r, 2, f"={at('$B')}")
    ps.cell(r, 3, f"={at('$F')}").number_format = ONE
    name = f"_xlfn.XLOOKUP({n},$H${TF}:$H${TL},$A${TF}:$A${TL})"
    ps.cell(r, 4, f"=_xlfn.XLOOKUP({name},{LT('B')},{LT('E')})").number_format = TWO
    ps.cell(r, 5, f"=_xlfn.XLOOKUP({name},{LT('B')},{LT('J')})").number_format = WHOLE
    ps.cell(r, 6, f"={at('$I')}")
    ps.cell(r, 7, f"=_xlfn.XLOOKUP({name},{LT('B')},{LT('T')})").number_format = ONE
ps.cell(TOP_ROW + 11, 1, "The score has no population, operator or technology in it, because the data has none. "
                         "A thin sample can score high or low by chance: check the Sample column and the interval.").alignment = WRAP
ps.merge_cells(start_row=TOP_ROW + 11, start_column=1, end_row=TOP_ROW + 11, end_column=9)
ps.row_dimensions[TOP_ROW + 11].height = 32
ps.conditional_formatting.add(f"F{TF}:F{TL}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=100, color="EB6834"))
ps.cell(TF - 3, 1, "All 64 districts (alphabetical)").font = TITLE
ps.freeze_panes = None

# ---------- Notes ----------
notes = wb.create_sheet("Notes")
notes.column_dimensions["A"].width = 130
for text in [
    "Speedtest(R) by Ookla(R) Global Fixed and Mobile Network Performance Maps was accessed on 4 December 2026 from AWS "
    "(https://aws.amazon.com/marketplace/pp/prodview-breawk6ljkovm#resources). Based on Jahid Hasan's analysis of Speedtest by Ookla "
    "Global Fixed and Mobile Network Performance Maps for Q1 2019 to Q3 2026. Ookla trademarks used under license and reprinted with permission.",
    "Licence of the data and of this workbook: Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0). Non-commercial use only; "
    "anything made from this workbook must carry the same licence.",
    "Source: Ookla Open Data, mobile network performance tiles (about 610 m), https://github.com/teamookla/ookla-open-data.",
    "District boundaries: geoBoundaries, Bangladesh ADM2 (BGD-ADM2-16705992), from BBS and OCHA ROAP, CC BY 3.0 IGO, https://www.geoboundaries.org.",
    "Speed is the average of tile averages weighted by the number of tests in each tile. Latest = Q4 2025 to Q3 2026; first = the four quarters of 2019.",
    "Tests come from people who chose to run Speedtest on a phone with GPS, mostly in towns. A district figure describes where people test, not the whole district.",
    "The 95% interval and the chance of being in the slowest tier come from 2,000 bootstrap draws over the tile-quarters of each district. "
    "The same tile appears in several quarters, so the intervals are probably a little too narrow.",
    "City corporation districts: the 12 districts with one of the 13 city corporations, from https://en.wikipedia.org/wiki/List_of_city_corporations_in_Bangladesh "
    "(read 4 December 2026). Today's list is used for every year.",
    "Speeds are stored to two decimals and the columns that depend on them are formulas, so Change % can differ from the notebook by up to 0.5 percentage points "
    "(for example Khagrachhari 536.3 here, 536.8 in the notebook). Ranks, tiers and the top 10 are the same.",
    "The data has no operator, technology (4G or 5G), tower or population information. This workbook ranks districts by measured speed; it does not say why.",
    "This file holds district and national figures only: no tile level data. Cleaning and decisions: decision_log.md. Yellow cells are inputs.",
]:
    notes.append([text])
    notes.cell(notes.max_row, 1).alignment = WRAP

# order: League table, District lookup, Priority score, Trend, Notes
wb._sheets = [wb[n] for n in ["League table", "District lookup", "Priority score", "Trend", "Notes"]]
for ws in wb.worksheets:
    ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.active = 0

# nothing at tile level may sit in the committed workbook
assert max(ws.max_row for ws in wb.worksheets) < 130
assert not any("quadkey" in str(c.value).lower() for ws in wb.worksheets for row in ws.iter_rows() for c in row if c.value)
(ROOT / "excel").mkdir(exist_ok=True)
wb.save(ROOT / "excel" / "District_League_Table.xlsx")
print("saved | sheets:", ", ".join(wb.sheetnames))
print(f"national latest {nat_latest}, first {nat_first}; thin districts {int((df.tests_latest < 1000).sum())}")
