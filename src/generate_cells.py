"""
Generate a simulated cell-formation defect log for an LFP pouch-cell line.

- 3,600 cells formed across 60 shifts on 2 formation stations.
- Defect injection (318 cells; 312 measure out of spec and are non-conforming)
  across three failure modes (low OCV, capacity fade, swelling), each with a
  realistic disposition split (rework vs scrap).
"""
import numpy as np
import pandas as pd
from pathlib import Path

Path("data").mkdir(exist_ok=True)
RNG = np.random.default_rng(2026)

N = 3600
SHIFTS = 60
cells_per_shift = N // SHIFTS

rows = []
cell_id = 0
for shift in range(1, SHIFTS + 1):
    station = "FORM-01" if shift % 2 else "FORM-02"
    for _ in range(cells_per_shift):
        cell_id += 1
        ocv = RNG.normal(3.345, 0.003)             # V, spec 3.33 - 3.36
        capacity = RNG.normal(50.2, 0.18)          # Ah, spec 49.5 - 51.0
        thickness = RNG.normal(10.20, 0.030)       # mm, spec 10.05 - 10.35
        rows.append({
            "cell_id": f"C{cell_id:06d}",
            "shift": shift,
            "station": station,
            "ocv_V": round(ocv, 4),
            "capacity_Ah": round(capacity, 3),
            "thickness_mm": round(thickness, 3),
            "defect_code": None,
        })

df = pd.DataFrame(rows)

# Inject three defect populations (deterministic to hit ~318 non-conforming)
LOW_OCV = 118       # mostly rework (recharge/aging retry)
CAP_FADE = 128      # mix
SWELL = 72          # mostly scrap

idx = RNG.choice(df.index, size=LOW_OCV, replace=False)
df.loc[idx, "ocv_V"] = RNG.normal(3.312, 0.006, LOW_OCV).round(4)
df.loc[idx, "defect_code"] = "LOW_OCV"

remaining = df.index.difference(idx)
idx2 = RNG.choice(remaining, size=CAP_FADE, replace=False)
df.loc[idx2, "capacity_Ah"] = RNG.normal(48.9, 0.35, CAP_FADE).round(3)
df.loc[idx2, "defect_code"] = "CAP_FADE"

# Swelling is a station excursion: most cases on FORM-02 during shifts 12-38
# (sense-lead fault, see docs/5whys_rca_swelling.md); a few background cases on FORM-01.
remaining = remaining.difference(idx2)
SWELL_EXCURSION = 60
free = df.index.isin(remaining)
pool_excursion = df.index[free & (df.station == "FORM-02") & df["shift"].between(12, 38)]
pool_background = df.index[free & (df.station == "FORM-01")]
idx3 = np.concatenate([
    RNG.choice(pool_excursion, size=SWELL_EXCURSION, replace=False),
    RNG.choice(pool_background, size=SWELL - SWELL_EXCURSION, replace=False),
])
df.loc[idx3, "thickness_mm"] = RNG.normal(10.48, 0.04, SWELL).round(3)
df.loc[idx3, "defect_code"] = "SWELL"

# Spec flags
df["ocv_in_spec"] = df.ocv_V.between(3.33, 3.36)
df["cap_in_spec"] = df.capacity_Ah.between(49.5, 51.0)
df["thk_in_spec"] = df.thickness_mm.between(10.05, 10.35)
df["is_nonconforming"] = ~(df.ocv_in_spec & df.cap_in_spec & df.thk_in_spec)
# An injected defect that still measures in spec is a conforming cell
df.loc[~df.is_nonconforming, "defect_code"] = None

df.to_csv("data/cells.csv", index=False)
print(f"wrote data/cells.csv: {len(df)} cells, "
      f"non-conforming = {int(df.is_nonconforming.sum())} "
      f"({df.is_nonconforming.mean()*100:.2f}%)")
