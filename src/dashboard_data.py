"""
Prep the fact + dim tables a Power BI (or Tableau) yield dashboard would hit.
Writes star-schema CSVs plus a compact KPI summary.
"""
import pandas as pd
from pathlib import Path

Path("outputs/bi").mkdir(parents=True, exist_ok=True)
cells = pd.read_csv("data/cells.csv")
dispo = pd.read_csv("outputs/dispositions.csv")

# ---- Dim tables ----
dim_station = pd.DataFrame({
    "station": ["FORM-01", "FORM-02"],
    "line": ["Line A", "Line A"],
    "commissioned": ["2025-04-12", "2025-04-12"],
})

dim_defect = pd.DataFrame([
    {"defect_code": "LOW_OCV",  "defect_group": "Electrical",
     "description": "Open-circuit voltage below spec after formation"},
    {"defect_code": "CAP_FADE", "defect_group": "Electrical",
     "description": "Capacity below spec on first discharge"},
    {"defect_code": "SWELL",    "defect_group": "Mechanical",
     "description": "Cell thickness above spec (gas evolution)"},
])

# ---- Fact tables ----
fact_cell = cells[[
    "cell_id", "shift", "station",
    "ocv_V", "capacity_Ah", "thickness_mm",
    "defect_code", "is_nonconforming"
]].rename(columns={"is_nonconforming": "is_nc"})

fact_dispo = dispo[[
    "cell_id", "shift", "station", "defect_code",
    "root_cause", "disposition", "action"
]]

# ---- Daily yield rollup ----
daily = (cells.assign(day=((cells["shift"] - 1) // 3) + 1)   # 3 shifts/day
               .groupby("day")
               .agg(cells=("cell_id", "count"),
                    nc=("is_nonconforming", "sum"))
               .assign(nc_rate=lambda d: (d["nc"] / d["cells"]).round(4))
               .reset_index())

# ---- KPIs ----
kpis = {
    "total_cells": int(len(cells)),
    "nonconforming_cells": int(cells.is_nonconforming.sum()),
    "nc_rate_pct": round(cells.is_nonconforming.mean() * 100, 2),
    "rework_cells": int((dispo.disposition == "REWORK").sum()),
    "scrap_cells":  int((dispo.disposition == "SCRAP").sum()),
    "rework_pct_of_nc": round((dispo.disposition == "REWORK").mean() * 100, 1),
    "scrap_pct_of_nc":  round((dispo.disposition == "SCRAP").mean()  * 100, 1),
    "first_pass_yield_pct": round((1 - cells.is_nonconforming.mean()) * 100, 2),
}

fact_cell.to_csv("outputs/bi/fact_cell.csv", index=False)
fact_dispo.to_csv("outputs/bi/fact_disposition.csv", index=False)
dim_station.to_csv("outputs/bi/dim_station.csv", index=False)
dim_defect.to_csv("outputs/bi/dim_defect.csv", index=False)
daily.to_csv("outputs/bi/daily_yield.csv", index=False)
pd.Series(kpis).to_csv("outputs/bi/kpis.csv")
print(pd.Series(kpis))
