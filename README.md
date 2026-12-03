# Healthcare Quality and Safety Analytics

**Unifying two Epic instances into one trusted view of readmissions, patient safety, and outcomes.**
Built in Microsoft Fabric (Lakehouse, Spark SQL notebooks, Direct Lake) and Power BI.

> All data in this project is **synthetic**. No real patients, providers, or organizations are represented. Liberty Health and Valley Regional are fictional health systems.

---

## The problem

When health systems merge, each hospital often keeps its own Epic instance. Each instance has its own patient IDs, medical record numbers, unit codes, category codes, and date formats. Every hospital can report on itself, but nobody can answer enterprise questions such as:

- How many patients are readmitted to the **other** health system, where neither one can see it?
- Which units show a rising safety signal, measured the same way across systems?
- When a source system stops sending data during a migration, how do we avoid reporting "zero events" as good news?

This project builds that unified view end to end: raw files from two systems, a medallion pipeline, a documented semantic model, and a five-page Power BI report.

---

## Key findings

| Finding | Result |
|---|---|
| **Hidden readmissions** | True 30-day readmission rate is **15.66%**. Single-system reporting shows only **13.23%**, missing **2.43 points** and **697 cross-system readmissions**. |
| **Rising safety signal** | Liberty Health's **Medicine 4 West** falls with injury rose from about 0.6 to **3.7 per 1,000 patient days** in 2026 Q2 and Q3, while all other units stayed between 0.5 and 0.8. |
| **Migration gap** | Valley Regional safety data stops after **June 2026**. The model shows those months as **blank, not zero**, so a data gap is never mistaken for a perfect quarter. |
| **Length of stay vs. readmissions** | Liberty discharges faster (LOS O/E 1.03 vs. 1.14) but has a higher readmission rate (16.07% vs. 14.99%). |
| **Sepsis bundle compliance** | Improved from **56% to 66%** over two years. |
| **Data quality** | 16 checks (8 per health system); 4 need attention. The scorecard caught 238 Valley stays coded "AMA" (left against medical advice) missing from the crosswalk, so 232 slip into the readmission index. Impact: under 0.1 point, gap unchanged. |

LOS O/E = observed length of stay divided by expected length of stay for the DRG (Diagnosis-Related Group).

---

## Architecture

```mermaid
flowchart LR
    A["System A<br/>Liberty Health<br/>(CSV extracts)"] --> B
    S["System B<br/>Valley Regional<br/>(CSV extracts)"] --> B
    R["Reference<br/>crosswalks + DRG"] --> B
    B["Bronze<br/>raw tables as-is<br/>+ audit columns"] --> SV
    SV["Silver<br/>cleaned and unified<br/>patient matching<br/>16-check DQ scorecard"] --> G
    G["Gold<br/>star schema<br/>6 dimensions, 3 facts<br/>+ DQ scorecard"] --> M
    M["Semantic model<br/>Direct Lake<br/>29 documented DAX measures"] --> P
    P["Power BI report<br/>5 pages"]
```

| Layer | Notebook | What happens |
|---|---|---|
| **Bronze** | `nb_01_bronze_load` | Loads 14 raw tables from both systems exactly as received, with source system and load time recorded. |
| **Silver** | `nb_02_silver` | Prefixes IDs by source system to prevent collisions, normalizes names, parses both date formats, maps units, dispositions, sex, and event types through crosswalks, removes duplicate events, and builds an **enterprise patient ID** by matching patients across systems. A data quality summary table (`silver.dq_summary`) runs 16 checks. |
| **Gold** | `nb_03_gold` | Builds the star schema: `dim_date`, `dim_unit`, `dim_patient`, `dim_drg`, `dim_disposition`, `dim_event_type`, `fact_encounter`, `fact_safety_event`, `fact_unit_day`. Flags index discharges and 30-day readmissions at either system, reconciles counts back to Silver, and publishes `dq_scorecard` for the Data Trust page. |
| **Semantic model** | `sm_quality_safety` | Direct Lake model on the Gold tables. 29 DAX (Data Analysis Expressions) measures, each with a plain-English description, organized into Readmissions, Patient Safety, Encounters and Outcomes, and Data Quality folders. |
| **Report** | `rpt_quality_safety` | Five pages: Readmissions, Patient Safety, Outcomes, Data Trust (data quality scorecard with owners for each issue), and About (sources, pipeline, metric definitions, known limitations). Saved as a Power BI Project (`.pbip`) so every page and visual is version controlled as text. |

---

## Data engineering challenges solved

| Challenge | How it was handled |
|---|---|
| The same MRN and patient ID exist in both systems for **different people** | All keys are prefixed with the source system before joining |
| The **same person** has records in both systems under different MRNs | Enterprise patient matching on normalized name, birth date, and sex |
| Different unit masters (numeric IDs vs. text codes) | Unit crosswalk to one enterprise unit list |
| Different codes for sex, disposition, and event types; different date formats | Crosswalk tables and format-aware date parsing |
| A unit code missing from the crosswalk | Kept and labeled "Unmapped" so totals reconcile and the gap is visible |
| Duplicate safety events, discharge before admit, patients still in the hospital | Removed, excluded, or flagged in Silver, and counted in the DQ scorecard |
| Safety data stops for one system during migration | Denominators are blanked where safety data is unavailable, so rates show blank instead of zero |
| Readmissions need 30 days of follow-up | Discharges without a full 30-day window are not counted as index discharges, so the latest month is never artificially low |

---

## Measure design highlights

- **Rates use the right denominator:** falls and pressure injuries per 1,000 patient days; CLABSI (Central Line-Associated Bloodstream Infection) per 1,000 central line days, because only patients with a line are at risk.
- **Blank is not zero:** a month with no data returns blank; a month with data and no events returns 0.
- **Case-mix adjustment:** length of stay is reported as O/E against the DRG benchmark, not just raw averages.
- **One source of truth:** every card, chart, and table uses the same model measures, so totals match across pages.
- **Validation:** measures were checked against Gold tables with DAX queries. This caught and fixed two bugs before any report was built (a filter on the wrong column and a sum of the wrong column).

---

## Repository structure

```
healthcare-quality-safety-analytics/
├── Dataset/
│   ├── system_a/              Liberty Health extracts (Clarity-style CSVs)
│   ├── system_b/              Valley Regional extracts
│   ├── reference/             Crosswalks and DRG reference
│   ├── tools/
│   │   └── generate_synthetic_data.py
│   ├── DATA_DICTIONARY.md
│   └── ANSWER_KEY_spoilers.md Generator's list of planted issues, used to confirm results
├── notebooks/
│   ├── nb_01_bronze_load.ipynb
│   ├── nb_02_silver.ipynb
│   └── nb_03_gold.ipynb
├── rpt_quality_safety.pbip    Power BI Project (open this in Power BI Desktop)
├── rpt_quality_safety.Report/ Report definition (pages and visuals as JSON)
├── Template/                  Theme JSON and background design
└── README.md
```

---

## About the data

The synthetic dataset was generated with AI-assisted Python (`Dataset/tools/generate_synthetic_data.py`), designed to mimic two Epic instances with realistic data quality problems built in. About 28,000 inpatient encounters, July 2024 to September 2026.

Everything from the raw files onward, the Bronze, Silver, and Gold pipeline, the semantic model, and the report, was built and validated by hand. The source files were treated like any vendor extract: profiled, not trusted, and checked with data quality rules.

---

## How to rebuild it

1. Create a Microsoft Fabric workspace and a Lakehouse named `lh_quality_safety`.
2. Upload the `Dataset/system_a`, `Dataset/system_b`, and `Dataset/reference` folders to the Lakehouse **Files** area.
3. Import the three notebooks, attach them to the Lakehouse, and run them in order: Bronze, Silver, Gold.
4. Create a Direct Lake semantic model on the Gold tables named `sm_quality_safety` and add the measures (definitions are on the report's About page).
5. Open `rpt_quality_safety.pbip` in Power BI Desktop, point it to the new semantic model, and publish.

---

## Known limitations

- Each encounter is assigned to its discharging unit for the whole stay (real data would use ADT (Admission, Discharge, Transfer) events).
- LOS O/E adjusts for DRG only. Mortality is not risk adjusted.
- Cross-system readmissions depend on patient matching; missed matches would understate the gap.
- Valley's "AMA" discharge code is not yet in the disposition crosswalk, so 232 Valley stays are counted as index discharges (impact under 0.1 point on readmission rates). The fix is one crosswalk row.
- DRG benchmarks are approximate and for demonstration only.

---

## Deploying this in a team

In production, the Fabric workspace would use **Git integration**: the workspace connects directly to this repository, changes go through commits and review, and the workspace syncs from the main branch. That avoids two people editing the same model at once and gives every change a history.

---

**Author:** David Lu, Senior BI Engineer
