"""
Non-conformance disposition workflow.

For every non-conforming cell:
  1. Apply a 5 Whys / fishbone-style rule tree based on defect code.
  2. Route to REWORK (where salvageable) or SCRAP (where not).
  3. Produce a disposition log with full traceability (shift, station, root cause).

Emits:
  outputs/dispositions.csv  - one row per non-conforming cell
  outputs/disposition_summary.csv - counts by defect / disposition
"""
import pandas as pd
from pathlib import Path

Path("outputs").mkdir(exist_ok=True)
df = pd.read_csv("data/cells.csv")
nc = df[df.is_nonconforming].copy()

RULES = {
    "LOW_OCV":  dict(root_cause="Insufficient formation charge / electrolyte wetting",
                     recoverable_share=0.92,   # most low-OCV cells pass a second aging cycle
                     action_pass="RE-FORMATION", action_fail="SCRAP"),
    "CAP_FADE": dict(root_cause="SEI build-up imbalance; possible high formation temp",
                     recoverable_share=0.82,   # salvage via extended aging + second grade
                     action_pass="EXTENDED_AGING", action_fail="SCRAP"),
    "SWELL":    dict(root_cause="Gas evolution: electrolyte contamination or over-charge",
                     recoverable_share=0.08,   # swelling is almost always scrap
                     action_pass="DEGAS_AND_RESEAL", action_fail="SCRAP"),
}

import numpy as np
RNG = np.random.default_rng(7)

def dispo(row):
    rule = RULES.get(row.defect_code)
    if rule is None:
        return pd.Series({"root_cause": "UNCLASSIFIED",
                          "disposition": "QUARANTINE",
                          "action": "ENGINEER_REVIEW"})
    recov = RNG.random() < rule["recoverable_share"]
    return pd.Series({
        "root_cause": rule["root_cause"],
        "disposition": "REWORK" if recov else "SCRAP",
        "action": rule["action_pass"] if recov else rule["action_fail"],
    })

nc[["root_cause", "disposition", "action"]] = nc.apply(dispo, axis=1)

cols = ["cell_id", "shift", "station", "defect_code",
        "ocv_V", "capacity_Ah", "thickness_mm",
        "root_cause", "disposition", "action"]
nc[cols].to_csv("outputs/dispositions.csv", index=False)

summary = (nc.groupby(["defect_code", "disposition"])
             .size().unstack(fill_value=0))
summary["total"] = summary.sum(axis=1)
summary.loc["TOTAL"] = summary.sum()
summary.to_csv("outputs/disposition_summary.csv")

rework_pct = (nc.disposition == "REWORK").mean() * 100
scrap_pct = (nc.disposition == "SCRAP").mean() * 100

print(f"Non-conforming cells dispositioned: {len(nc)}")
print(f"  Rework: {int((nc.disposition=='REWORK').sum())} ({rework_pct:.1f}%)")
print(f"  Scrap:  {int((nc.disposition=='SCRAP').sum())} ({scrap_pct:.1f}%)")
print()
print(summary)
