# Root-Cause Analysis: Cell Swelling (Thickness > 10.35 mm)

**Event:** 60 pouch cells formed on station FORM-02 during shifts 12-38 exceeded the
10.35 mm thickness USL after formation.
**Analyst:** S. Kadi  **Date:** 2026-12-14
**Data:** `data/cells.csv` (portfolio project, simulated line data)

## 1. Problem statement
FORM-02 swelled 60 of 840 cells (7.1%) during shifts 12-38. Over the full run, FORM-01
swelled 12 of 1,800 cells (0.7%). Swollen cells cannot meet the module thickness
envelope and are rarely recoverable: 61 of the 72 swollen cells were scrapped.

## 2. 5 Whys
1. **Why did the cells swell?**
   Gas formed inside the cell during formation.
2. **Why did gas form?**
   The electrolyte decomposed during the constant-voltage step of the first charge.
3. **Why did the electrolyte decompose?**
   Cells on FORM-02 were held at about 3.70 V instead of the 3.65 V LFP charge cutoff.
4. **Why was the cell voltage above the cutoff?**
   A loose connector added contact resistance to the FORM-02 harness. The controller
   raised the output voltage to compensate, but a mis-wired sense lead meant it never
   saw the true cell voltage, so the cells were overcharged.
5. **Why was the mis-wiring not caught at qualification?**
   The FORM-02 qualification checklist was copied from FORM-01, whose harness was
   factory-assembled, and it did not include a 4-wire (Kelvin) check of the sense leads.

## 3. Fishbone summary
- **Machine:** FORM-02 harness connector and sense-lead wiring.
- **Method:** Qualification checklist missing a 4-wire sense-lead check.
- **Material:** Electrolyte lot within spec (checked against the supplier certificate).
- **Measurement:** Thickness gauge capable after the Gauge R&R fix (8.4% of tolerance),
  so the swelling is real and not a gauge artifact.
- **Manpower:** No operator deviation from the SOP.
- **Environment:** Dry-room humidity in range.

## 4. Countermeasures
| # | Action | Owner | Status |
|---|--------|-------|--------|
| 1 | Re-terminate the connector and correct the sense-lead wiring on FORM-02 | Maintenance | Done |
| 2 | Add a 4-wire sense-lead check to the station qualification checklist | Process Eng. | Done |
| 3 | Re-qualify every formation station against the revised checklist | Process Eng. | In progress |
| 4 | Track swelling % by station on the daily yield dashboard, alert above 0.5% | Quality | Done |

## 5. Verification
After the fix, FORM-02 formed 660 cells in shifts 39-60 with zero swelling.

## 6. Disposition of affected cells
All 72 swollen cells were quarantined and dispositioned through `src/disposition.py`:
11 recovered by degas and reseal, 61 scrapped.
