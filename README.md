# Cell Formation — Non-Conformance Disposition & Gauge R&R

An end-to-end, synthetic-but-realistic study of a lithium-iron-phosphate (LFP) pouch-cell
**formation line**. The project:

1. Generates 3,600 cell formation records across 60 shifts on 2 formation stations,
   with three injected failure modes (low OCV, capacity fade, cell swelling).
2. **Dispositions** every non-conforming cell through a 5 Whys / fishbone rule tree,
   routing cells to **REWORK** or **SCRAP** with full traceability (station, shift,
   root cause, action).
3. Runs a **Gauge R&R (ANOVA method)** on the thickness measurement station before
   and after a fixturing fix + SOP retraining.
4. Writes a Power BI-ready star schema (fact + dim CSVs, daily yield rollup, KPI tile
   values) plus a MySQL schema.
5. Includes a **5 Whys RCA** write-up for a swelling excursion on station FORM-02
   (60 of 840 cells, 7.1%, during shifts 12-38; zero after the fix).

## Headline results (installed seed)

**Non-conformance disposition**
| Metric | Value |
|---|---|
| Cells formed | 3,600 |
| Non-conforming | **312** (8.67%) |
| Routed to REWORK | **224** (71.8% of NC) |
| Routed to SCRAP  | **88**  (28.2% of NC) |
| First-pass yield | 91.33% |

**Gauge R&R, thickness station (3 operators x 10 cells x 2 trials, tolerance = 0.30 mm)**
| Study  | %GR&R vs tolerance | NDC | Verdict |
|--------|-------------------:|----:|---------|
| BEFORE | **43.5%** | 1 | Unacceptable |
| AFTER  | **8.4%**  | 9 | Capable (< 10%) |

In the simulated AFTER study, re-fixturing the probe and retraining the 3 operators on
the thickness-measurement SOP cut measurement variation about 5x.

## Repo layout
```
cell-formation-nonconformance-grr/
├── src/
│   ├── generate_cells.py    # Synthetic 3,600-cell formation log w/ injected defects
│   ├── disposition.py       # 5-Whys rule tree -> REWORK / SCRAP with traceability
│   ├── grr_study.py         # ANOVA-method Gauge R&R, BEFORE vs AFTER
│   └── dashboard_data.py    # Star-schema CSVs + KPI tile values for Power BI / Tableau
├── sql/
│   └── schema.sql           # MySQL star schema + two reporting views
├── docs/
│   └── 5whys_rca_swelling.md   # 5 Whys / fishbone RCA + countermeasures for swelling
├── data/                    # cells.csv, grr_measurements.csv (generated)
├── outputs/
│   ├── dispositions.csv
│   ├── disposition_summary.csv
│   ├── grr_summary.csv
│   └── bi/                  # fact_cell, fact_disposition, dim_* , daily_yield, kpis
├── requirements.txt
└── README.md
```

## Reproduce
```bash
python -m venv .venv && source .venv/bin/activate   # .venv\Scripts\activate on Windows
pip install -r requirements.txt

python src/generate_cells.py
python src/disposition.py
python src/grr_study.py
python src/dashboard_data.py
```

MySQL load:
```bash
mysql -u <user> -p < sql/schema.sql
# Then LOAD DATA LOCAL INFILE the generated CSVs into fact_cell / fact_disposition.
```

## Skills demonstrated
Non-conformance dispositioning · 5 Whys / fishbone root-cause analysis · CAPA write-up ·
Gauge R&R (ANOVA method, %GR&R, NDC) · MySQL star schema + reporting views ·
KPI dashboard prep (Power BI / Tableau) · Python (pandas, numpy) ·
Measurement-system analysis per AIAG MSA.
