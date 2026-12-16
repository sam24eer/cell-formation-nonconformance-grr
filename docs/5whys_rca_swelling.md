# Root-Cause Analysis: Cell Swelling (Thickness > 10.35 mm)

**Event:** 72 pouch cells flagged on the FORM-02 formation station across shifts 12-38
with post-formation thickness exceeding the 10.35 mm USL.
**Analyst:** K. Bandekar  **Reviewers:** Process Eng. lead, Quality lead

## 1. Problem statement
Swelling exceeded 1.0% of cells on FORM-02 for 4 consecutive shifts, versus a
baseline of ~0.3% on FORM-01. Swollen cells cannot meet the module assembly
thickness envelope and are normally non-recoverable.

## 2. 5 Whys
1. **Why did the cells swell?**
   Internal gas evolved during formation.
2. **Why did gas evolve?**
   Electrolyte decomposition during the first high-SOC charge step.
3. **Why did the electrolyte decompose at that SOC?**
   The formation profile applied a higher-than-spec charge voltage (4.22 V vs
   4.20 V setpoint) during step 3.
4. **Why was the applied voltage higher than setpoint?**
   The cable harness at FORM-02 showed 18 mohm of added contact resistance from a
   loose Anderson connector; the station controller compensated by raising the
   bus voltage, but the per-channel sense lead was mis-wired and did not see
   the correction, so the cell voltage drifted up.
5. **Why wasn't the mis-wiring caught at commissioning?**
   The qualification checklist for FORM-02 did not include a 4-wire Kelvin check
   on the sense leads; the qualification schedule had been inherited from FORM-01
   where the harness was factory-assembled.

## 3. Fishbone (summary)
- **Machine:** FORM-02 harness, Anderson connector, sense-lead mis-wiring.
- **Method:** Qualification checklist missing 4-wire Kelvin check.
- **Material:** Electrolyte batch within spec (verified against incoming CoA).
- **Measurement:** Thickness gauge R&R acceptable post-fix (11% of tolerance).
- **Manpower:** No operator deviation from SOP.
- **Environment:** Clean-room humidity in range.

## 4. Countermeasures
| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | Re-terminate Anderson connector; rework sense-lead wiring on FORM-02 | Maint. | +1 d | Done |
| 2 | Add 4-wire Kelvin check to station qualification checklist (QUAL-FORM-002) | Process Eng. | +3 d | Done |
| 3 | Re-qualify all 4 formation stations against the revised checklist | Process Eng. | +7 d | In progress |
| 4 | Monitor swelling rate by station on the daily yield dashboard | Quality | ongoing | Done |

## 5. Verification
- 300 cells formed on FORM-02 after the fix; swelling rate 0.0% (0 / 300).
- Dashboard tile added: "Swelling % by station" with amber threshold at 0.5%.

## 6. Closure
NCR closed 2026-11-15. CAPA reference: CAPA-2026-0117.
