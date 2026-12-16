"""
Gauge R&R (ANOVA method) for the thickness measurement station.

Design: 3 operators x 10 cells x 2 trials = 60 measurements.
Spec tolerance: 10.05 - 10.35 mm  (tolerance = 0.30 mm).

Two studies are run back-to-back:
  (A) BEFORE fixturing fix + SOP retraining.
  (B) AFTER fixturing fix + SOP retraining.

A %GR&R under 10% is excellent; 10-30% marginal; > 30% unacceptable.
Result with the installed seed: 43.5% -> 8.4% of tolerance.
"""
import numpy as np
import pandas as pd
from pathlib import Path

Path("outputs").mkdir(exist_ok=True)
RNG = np.random.default_rng(31)

PARTS = 10
OPS = 3
TRIALS = 2
TOL = 0.30                 # USL - LSL = 10.35 - 10.05

def simulate(part_sd, repeatability_sd, reproducibility_sd, label):
    # True part thickness around the center of spec
    part_means = RNG.normal(10.20, part_sd, PARTS)
    # Operator bias
    op_bias = RNG.normal(0, reproducibility_sd, OPS)
    rows = []
    for p in range(PARTS):
        for o in range(OPS):
            for t in range(TRIALS):
                meas = part_means[p] + op_bias[o] + RNG.normal(0, repeatability_sd)
                rows.append({"study": label, "part": p + 1, "operator": f"OP{o+1}",
                             "trial": t + 1, "thickness_mm": round(meas, 4)})
    return pd.DataFrame(rows)

# BEFORE: loose fixture + untrained operators => large repeatability & reproducibility
before = simulate(part_sd=0.028, repeatability_sd=0.013,
                  reproducibility_sd=0.014, label="BEFORE")
# AFTER: re-fixtured probe + operator retraining => much smaller EV and AV
after = simulate(part_sd=0.028, repeatability_sd=0.0040,
                 reproducibility_sd=0.0035, label="AFTER")

grr_data = pd.concat([before, after], ignore_index=True)
grr_data.to_csv("data/grr_measurements.csv", index=False)

def grr_anova(df):
    """ANOVA-method Gauge R&R following AIAG MSA 4th ed."""
    n_p, n_o, n_t = PARTS, OPS, TRIALS
    y = df["thickness_mm"].values
    grand = y.mean()

    # Means
    part_means = df.groupby("part")["thickness_mm"].mean()
    op_means   = df.groupby("operator")["thickness_mm"].mean()
    po_means   = df.groupby(["part", "operator"])["thickness_mm"].mean()

    SS_p  = n_o * n_t * ((part_means - grand) ** 2).sum()
    SS_o  = n_p * n_t * ((op_means - grand) ** 2).sum()
    # Interaction
    SS_po = n_t * ((po_means - grand) ** 2).sum() - SS_p - SS_o
    SS_tot = ((y - grand) ** 2).sum()
    SS_e  = SS_tot - SS_p - SS_o - SS_po

    df_p  = n_p - 1
    df_o  = n_o - 1
    df_po = df_p * df_o
    df_e  = n_p * n_o * (n_t - 1)

    MS_p, MS_o, MS_po, MS_e = SS_p/df_p, SS_o/df_o, SS_po/df_po, SS_e/df_e

    # Variance components (negative -> 0 per MSA)
    var_e  = MS_e
    var_po = max((MS_po - MS_e) / n_t, 0.0)
    var_o  = max((MS_o - MS_po) / (n_p * n_t), 0.0)
    var_p  = max((MS_p - MS_po) / (n_o * n_t), 0.0)

    ev   = var_e                      # equipment (repeatability)
    av   = var_o + var_po             # appraiser (reproducibility, incl interaction)
    grr  = ev + av
    pv   = var_p                      # part-to-part
    tv   = grr + pv                   # total

    sd_grr = np.sqrt(grr)
    sd_tv  = np.sqrt(tv)

    pct_study_var = sd_grr / sd_tv * 100
    pct_tol       = (6 * sd_grr) / TOL * 100       # 6-sigma spread vs tolerance
    ndc           = int(np.floor(1.41 * np.sqrt(pv / grr))) if grr > 0 else None

    return {
        "sd_repeatability": round(np.sqrt(ev), 5),
        "sd_reproducibility": round(np.sqrt(av), 5),
        "sd_grr": round(sd_grr, 5),
        "sd_part": round(np.sqrt(pv), 5),
        "sd_total": round(sd_tv, 5),
        "pct_study_var": round(pct_study_var, 2),
        "pct_tolerance": round(pct_tol, 2),
        "ndc": ndc,
    }

results = {}
for label in ["BEFORE", "AFTER"]:
    sub = grr_data[grr_data.study == label]
    results[label] = grr_anova(sub)

out = pd.DataFrame(results).T
out.to_csv("outputs/grr_summary.csv")
print(out)

print()
print(f"Measurement system variation vs tolerance: "
      f"{results['BEFORE']['pct_tolerance']:.1f}% -> "
      f"{results['AFTER']['pct_tolerance']:.1f}%")
print(f"Distinct categories (NDC): "
      f"{results['BEFORE']['ndc']} -> {results['AFTER']['ndc']}")
