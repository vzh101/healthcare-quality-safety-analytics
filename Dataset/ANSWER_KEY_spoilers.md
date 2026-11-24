# Answer Key (spoilers): what's planted in the data

Try finding these yourself during the build first. Then use this to confirm.

## The 5 unification challenges
1. **MRN collisions:** about 2,700 MRNs (and about 1,600 PAT_IDs) exist in both systems for **different** people. Fix: prefix keys with the source system (`A-`, `B-`).
2. **Same patient, two records:** about 2,200 people have records in both systems under different MRNs. Fix: enterprise patient matching on normalized last name + first name (first word only, so middle initials don't break the match) + birth date + sex.
3. **Different department masters:** numeric IDs (A) vs text codes (B). Fix: CROSSWALK_UNIT.
4. **Different category codes:** sex, disposition, event types, and date formats all differ. Fix: crosswalks + date parsing.
5. **Data not migrated yet:** System B safety events stop after **June 30, 2026** (encounters and census continue). Fix: freshness flag per source; show it on the Data Trust page. "Missing is not zero."

## Planted data quality issues (for the Data Trust page and exceptions log)
- **Unmapped unit:** System B `OBS2` (Observation 2, about 160 encounters) is **not** in CROSSWALK_UNIT.
- **Unmapped disposition:** System B `AMA` is **not** in CROSSWALK_DISPOSITION.
- **Bad timestamps:** 3 System A encounters have discharge **before** admit.
- **Duplicate rows:** 4 exact duplicate rows in System B SAFETY_EVENT.
- **Messy names:** a few System B names have extra spaces or lowercase.
- **Missing ZIP:** about 2% of System A patients.
- **Still in the hospital:** about 130 encounters have no discharge time yet (exclude from discharge-based measures).

## The 4 planted insights (approximate values from the generator's own check)
| Insight | What you should find |
|---|---|
| 1. Hidden readmissions | Unified 30-day readmission rate about **15.6%**, but each system alone sees only about **13.8% (A)** and **12.2% (B)**. About **18%** of all readmissions cross systems. |
| 2. Falls trend | Liberty **Medicine 4 West** falls with injury: about 0.6 to 1.8 per 1,000 patient days through 2026 Q1, then about **3.7** in 2026 Q2 and Q3. |
| 3. LOS vs readmissions tradeoff | Liberty **Surgery 5 North** has the lowest LOS O/E ratio (about **0.83**) and the highest readmission rate (about **21%**). |
| 4. Migration gap | Valley Regional safety events drop to **zero** after June 2026. Not a safety win: the data isn't there yet. |
