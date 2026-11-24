# Data Dictionary: Two Epic Instances, One View (Synthetic Demo Data)

**All data is 100% synthetic (fake). No real patients, providers, or organizations.**
Window: July 1, 2024 to September 30, 2026 (27 months).

| Health system | Folder | Facilities |
|---|---|---|
| Liberty Health (System A) | `system_a/` | Liberty Center City Hospital, Liberty Northeast Hospital |
| Valley Regional (System B) | `system_b/` | Valley Regional Medical Center |

Both systems use the **same Clarity-style table structure** (simplified), but each Epic instance has its **own build**: its own IDs, code values, and date formats. That is the unification problem.

---

## Source tables (one set per system)

### PATIENT.csv (one row per patient registered in that system)
| Column | Description | System A format | System B format |
|---|---|---|---|
| PAT_ID | Internal patient ID | `Z185468` | `Z175137` (same number ranges as A, so collisions happen) |
| PAT_MRN_ID | Medical Record Number | `152309` | `137404` (same number ranges as A, so collisions happen) |
| PAT_NAME | `LAST,FIRST` | `KELLY,VICTOR` | `CARTER,MEI`; some include a middle initial (`LOPEZ,MARIA E`); a few have extra spaces or lowercase |
| BIRTH_DATE | Date of birth | `YYYY-MM-DD` | `MM/DD/YYYY` |
| SEX_C | Sex category code | `1` = Female, `2` = Male | `F`, `M` |
| ZIP | 5-digit ZIP code | a few blank | populated |

### PAT_ENC_HSP.csv (one row per inpatient hospital encounter)
| Column | Description | System A format | System B format |
|---|---|---|---|
| PAT_ENC_CSN_ID | Encounter ID (Contact Serial Number) | `40000026` | `70000056` |
| PAT_ID | Links to PATIENT | | |
| HOSP_ADMSN_TIME | Admission date and time | `2025-07-07 17:17:06` | `11/12/2025 1:39 AM` |
| HOSP_DISCH_TIME | Discharge date and time; **blank = still in the hospital** | same as above | same as above |
| DEPARTMENT_ID | Discharging unit; links to CLARITY_DEP | numeric (`1010047`) | text (`MED4W`) |
| DRG_CODE | Diagnosis Related Group; links to DRG_REFERENCE | `291` | `291` |
| DISCH_DISP_C | Discharge disposition; blank if still in the hospital | CMS-style codes (`01`, `06`, `03`, `62`, `02`, `07`, `20`) | text (`Home`, `Home Health`, `SNF`, `Rehab`, `Transfer`, `AMA`, `Expired`) |
| SEPSIS_ELIGIBLE_YN | Patient qualifies for the sepsis bundle measure | `Y` / `N` | `Y` / `N` |
| SEPSIS_BUNDLE_MET_YN | All bundle steps met on time (blank if not eligible) | `Y` / `N` | `Y` / `N` |

### CLARITY_DEP.csv (one row per department / unit)
`DEPARTMENT_ID`, `DEPARTMENT_NAME`, `DEPT_ABBREVIATION`, `REV_LOC_NAME` (facility name).

### SAFETY_EVENT.csv (one row per reportable patient safety event)
| Column | Description | System A values | System B values |
|---|---|---|---|
| EVENT_ID | Event ID | `AEV000001` | `BEV000001` |
| PAT_ENC_CSN_ID, PAT_ID, DEPARTMENT_ID | Links | | |
| EVENT_DATE | Date of event | `YYYY-MM-DD` | `MM/DD/YYYY` |
| EVENT_TYPE | Event category | `FALL_INJ`, `HAPI_STG2P`, `CLABSI` | `Fall w/ Injury`, `Pressure Injury Stg2+`, `CLABSI` |

Event types: **Fall with injury**; **HAPI** = Hospital-Acquired Pressure Injury, stage 2 or higher; **CLABSI** = Central Line-Associated Bloodstream Infection.

### UNIT_DAY.csv (one row per unit per day: the denominators)
| Column | Description |
|---|---|
| DEPARTMENT_ID | Unit |
| CENSUS_DATE | Date (A: `YYYY-MM-DD`, B: `MM/DD/YYYY`) |
| PATIENT_DAYS | Patients on the unit at the midnight census |
| CENTRAL_LINE_DAYS | Patients with a central line at the midnight census |

Note: census includes patients admitted before July 1, 2024 who were still in the hospital, so early days are not undercounted.

---

## Reference tables (`reference/`)

| File | Purpose |
|---|---|
| DRG_REFERENCE.csv | DRG description, service line, **GMLOS** (Geometric Mean Length of Stay, the expected LOS benchmark), and DRG weight. Values are **approximate, for demo use only**, not official CMS figures. |
| CROSSWALK_UNIT.csv | Maps each source DEPARTMENT_ID to one **enterprise unit**, facility, health system, and unit type. Maintained by "data governance." |
| CROSSWALK_DISPOSITION.csv | Maps each source disposition value to one **standard** code and label. |
| CROSSWALK_SEX.csv | Maps `1`/`2` and `F`/`M` to `Female`/`Male`. |

---

## Simplifications (say these out loud if asked)
- Each encounter is assigned to its **discharging unit** for the whole stay (real data tracks unit transfers via ADT (Admission, Discharge, Transfer) events).
- Patient days use the standard **midnight census** method.
- Sepsis compliance is a simplified Y/N flag, based on the idea of CMS SEP-1.
- Readmission logic follows the common approach: **index** discharges exclude deaths, transfers to another acute hospital, and patients who left against medical advice; a readmission is any inpatient admission within 30 days, at **either** system.
