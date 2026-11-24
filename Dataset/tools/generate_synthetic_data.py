"""Synthetic two-Epic-instance Quality & Safety dataset generator (fake data only)."""
import random, csv, os, math
from datetime import date, datetime, timedelta
random.seed(20261111)
OUT = "/home/claude/gen/jefferson_demo_data"
START, END = datetime(2024,7,1), datetime(2026,9,30,23,59)
END_GEN = END + timedelta(days=60)
B_SAFETY_CUTOFF = date(2026,6,30)   # migration gap: System B safety events not yet migrated after this

FIRST_F = "Maria Linda Patricia Jennifer Susan Karen Nancy Lisa Angela Michelle Aisha Mei Priya Rosa Fatima Grace Helen Joan Diane Teresa Keisha Ana Yolanda Sofia Nguyet Hannah Emily Olivia Denise Carmen".split()
FIRST_M = "James John Robert Michael William David Richard Joseph Thomas Charles Luis Wei Raj Ahmed Andre Kevin Brian Daniel Jose Carlos Tuan Samuel Anthony Mark Paul Steven Jamal Hector Victor Edward".split()
LAST = "Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Hernandez Lopez Gonzalez Wilson Anderson Thomas Taylor Moore Jackson Martin Lee Perez Thompson White Harris Sanchez Clark Ramirez Lewis Robinson Walker Young Allen King Wright Scott Torres Nguyen Hill Flores Green Adams Nelson Baker Hall Rivera Campbell Mitchell Carter Roberts Chen Patel Kim Tran Walsh Murphy Kelly Sullivan Romano Russo".split()
MIDDLE = list("ABCDEFGHJKLMNPRSTW")

# DRG reference (approximate GMLOS and weights for demo purposes only)
DRG = {
 "291":("Heart Failure and Shock w MCC","Cardiology",3.9,1.24),
 "247":("Perc Cardiovasc Proc w Drug-Eluting Stent w/o MCC","Cardiology",1.9,1.89),
 "871":("Septicemia w/o MV >96 Hours w MCC","Medicine",4.6,1.87),
 "194":("Simple Pneumonia and Pleurisy w CC","Medicine",3.0,0.87),
 "190":("COPD w MCC","Medicine",3.3,1.07),
 "683":("Renal Failure w CC","Medicine",3.4,0.86),
 "378":("GI Hemorrhage w CC","Medicine",3.0,0.96),
 "065":("Intracranial Hemorrhage or Cerebral Infarction w CC","Neurology",3.0,1.03),
 "470":("Major Hip and Knee Joint Replacement w/o MCC","Orthopedics",2.0,1.90),
 "330":("Major Small and Large Bowel Procedures w CC","General Surgery",5.2,1.65),
 "207":("Respiratory System Dx w Ventilator Support >96 Hours","Pulmonary/Critical Care",12.0,5.60),
}
UNIT_DRGS = {
 "Medicine":   (["871","194","190","683","378","065","291"],[3,4,3,2,2,2,2]),
 "Cardiology": (["291","247"],[6,4]),
 "Surgery":    (["470","330"],[6,4]),
 "ICU":        (["871","207","291"],[4,3,2]),
 "Observation":(["194","378"],[1,1]),
}
# enterprise unit, facility, unit type, LOS factor, readmit multiplier, volume weight
A_UNITS = [  # (DEPARTMENT_ID, DEPARTMENT_NAME, DEPT_ABBREV, facility, enterprise_unit, type, losf, readm, vol)
 ("1010047","LCC MEDICINE 4 WEST","4W-MED","Liberty Center City Hospital","Medicine 4 West","Medicine",1.05,1.0,6),
 ("1010052","LCC SURGERY 5 NORTH","5N-SURG","Liberty Center City Hospital","Surgery 5 North","Surgery",0.80,1.75,4),
 ("1010061","LCC CARDIOLOGY 3 EAST","3E-CARD","Liberty Center City Hospital","Cardiology 3 East","Cardiology",1.00,1.1,4),
 ("1010075","LCC MEDICAL ICU","MICU","Liberty Center City Hospital","Medical ICU","ICU",1.10,0.9,2),
 ("2020011","LNE MEDICINE 2 SOUTH","2S-MED","Liberty Northeast Hospital","Medicine 2 South","Medicine",1.00,1.0,5),
 ("2020019","LNE SURGERY 3 NORTH","3N-SURG","Liberty Northeast Hospital","Surgery 3 North","Surgery",1.00,1.0,3),
]
B_UNITS = [
 ("MED4W","VRMC Medicine 4W","MED4W","Valley Regional Medical Center","Medicine 4 West (VR)","Medicine",1.10,1.0,6),
 ("CARD3E","VRMC Cardiology 3E","CARD3E","Valley Regional Medical Center","Cardiology 3 East (VR)","Cardiology",1.05,1.1,4),
 ("SURG6W","VRMC Surgery 6W","SURG6W","Valley Regional Medical Center","Surgery 6 West (VR)","Surgery",1.05,1.0,4),
 ("ICU1","VRMC Intensive Care","ICU1","Valley Regional Medical Center","Intensive Care Unit (VR)","ICU",1.15,0.9,2),
 ("OBS2","VRMC Observation 2","OBS2","Valley Regional Medical Center",None,"Observation",0.6,1.0,0.25),  # deliberately NOT in crosswalk
]
DISP_STD = [("01","Home / Self-care"),("06","Home Health"),("03","Skilled Nursing Facility"),("62","Inpatient Rehab"),("02","Transfer to Acute Care"),("07","Left Against Medical Advice"),("20","Expired")]
B_DISP = {"01":"Home","06":"Home Health","03":"SNF","62":"Rehab","02":"Transfer","07":"AMA","20":"Expired"}
DISP_W = [52,18,15,4,3,2]   # for alive outcomes: 01,06,03,62,02,07

def rand_dt(a,b): return a + timedelta(seconds=random.randint(0,int((b-a).total_seconds())))
def fmt_a_dt(d): return d.strftime("%Y-%m-%d %H:%M:%S")
def fmt_b_dt(d): return d.strftime("%m/%d/%Y ") + d.strftime("%I:%M %p").lstrip("0")
def fmt_a_d(d): return d.strftime("%Y-%m-%d")
def fmt_b_d(d): return d.strftime("%m/%d/%Y")

# ---------------- people ----------------
people=[]
def new_person(kind):
    sex = random.choice("FM")
    first = random.choice(FIRST_F if sex=="F" else FIRST_M)
    age = random.choices([random.randint(18,44),random.randint(45,64),random.randint(65,94)],[2,4,6])[0]
    dob = date(2025,1,1) - timedelta(days=age*365+random.randint(0,364))
    return dict(kind=kind, sex=sex, first=first, last=random.choice(LAST), mid=random.choice(MIDDLE), dob=dob,
                zip=random.choice(["19107","19104","19111","19149","19124","19154","19020","18103","18104","18017","18015","18052"]))
for _ in range(14000): people.append(new_person("A"))
for _ in range(8000): people.append(new_person("B"))
for _ in range(2200): people.append(new_person("AB"))
# de-duplicate identical (last,first,dob,sex) accidentally created across different people
seen=set(); uniq=[]
for p in people:
    k=(p["last"],p["first"],p["dob"],p["sex"])
    if k in seen: continue
    seen.add(k); uniq.append(p)
people=uniq

# IDs: both instances draw from overlapping number ranges -> MRN and PAT_ID collisions across systems
a_mrns=random.sample(range(100000,160000),30000); b_mrns=random.sample(range(100000,160000),30000)
a_pids=random.sample(range(100000,200000),30000); b_pids=random.sample(range(100000,200000),30000)
ai=bi=0
for p in people:
    if "A" in p["kind"]: p["A_MRN"]=str(a_mrns[ai]); p["A_PID"]="Z"+str(a_pids[ai]); ai+=1
    if "B" in p["kind"]: p["B_MRN"]=str(b_mrns[bi]); p["B_PID"]="Z"+str(b_pids[bi]); bi+=1
    p["frequent"] = p["kind"]=="AB" or random.random()<0.08

UNITS={"A":A_UNITS,"B":B_UNITS}
encs=[]; csn_counter={"A":40000000,"B":70000000}

def pick_unit(sys):
    u=UNITS[sys]; return random.choices(u,[x[8] for x in u])[0]

def make_encounter(p, sys, admit):
    unit=pick_unit(sys)
    drgs,w=UNIT_DRGS[unit[5]]; drg=random.choices(drgs,w)[0]
    gm=DRG[drg][2]
    los=max(0.6, gm*unit[6]*(1.04 if sys=="B" else 1.0)*random.lognormvariate(0,0.45)/1.106)
    if unit[5]=="Observation": los=random.uniform(0.6,1.8)
    admit=admit.replace(hour=random.choices(range(24),[1,1,1,1,1,1,2,3,4,5,5,5,5,5,5,5,6,6,6,5,4,3,2,1])[0], minute=random.randint(0,59))
    disch=admit+timedelta(days=los)
    disch=disch.replace(hour=random.choices(range(8,21),[1,2,4,5,5,6,6,5,4,3,2,1,1])[0], minute=random.randint(0,59))
    if disch<=admit+timedelta(hours=6): disch=admit+timedelta(hours=random.randint(14,30))
    pdeath = 0.012 + (0.06 if unit[5]=="ICU" else 0) + (0.01 if p["dob"]<date(1945,1,1) else 0)
    if random.random()<pdeath: disp="20"
    else: disp=random.choices(["01","06","03","62","02","07"],DISP_W)[0]
    sep_elig = drg=="871" or (drg=="194" and random.random()<0.3) or (drg=="207" and random.random()<0.5)
    t=(admit-START).days/ (END-START).days
    comp_p = 0.55 + 0.17*t - (0.05 if sys=="B" else 0)
    sep_met = sep_elig and random.random()<comp_p
    csn_counter[sys]+=random.randint(3,40)
    e=dict(sys=sys,p=p,csn=str(csn_counter[sys]),admit=admit,disch=disch,unit=unit,drg=drg,disp=disp,
           sep_elig=sep_elig,sep_met=sep_met)
    encs.append(e); return e

for p in people:
    home = "A" if p["kind"]=="A" else "B" if p["kind"]=="B" else random.choices(["A","B"],[6,4])[0]
    t = rand_dt(START - timedelta(days=365), END_GEN - timedelta(days=20))
    sys=home
    while t < END_GEN:
        e=make_encounter(p, sys, t)
        if e["disp"]=="20": break
        pr = 0.115 * e["unit"][7] * (1.7 if p["frequent"] else 1.0) * (1.25 if e["drg"] in ("291","190","683") else 1.0)
        if e["disp"] in ("02","07"): pr*=0.5
        if random.random()<pr:
            gap=random.choices(range(1,31),[30-i for i in range(30)])[0]
            t=e["disch"]+timedelta(days=gap)
            if p["kind"]=="AB" and random.random()<0.85: sys = "B" if sys=="A" else "A"
            else: sys = sys
        elif random.random()<(0.55 if p["frequent"] else 0.28):
            t=e["disch"]+timedelta(days=random.randint(45,330)); sys=home if p["kind"]!="AB" else random.choice(["A","B"])
        else: break

all_encs = [e for e in encs if e["admit"]<=END]
encs[:] = [e for e in encs if START<=e["admit"]<=END]
for e in all_encs:
    e["kept"] = e["admit"]>=START
    e["inhouse"] = e["disch"]>END
    if e["inhouse"] and e["kept"]: e["disp"]=""
# ---------------- safety events + unit-day denominators ----------------
events=[]; unitday={}  # (sys,dept,date)->[pd,cld]
def fall_rate(sys,unit,d):
    base=1.0 if unit[5]!="ICU" else 0.5
    if sys=="A" and unit[0]=="1010047":   # planted: Medicine 4 West falls rising in last two quarters
        if d>=date(2026,4,1): base=4.6 if d>=date(2026,7,1) else 3.2
    return base
for e in all_encs:
    sys,unit=e["sys"],e["unit"]
    d0=e["admit"].date(); d1=min(e["disch"].date(), END.date()+timedelta(days=1))
    days=[d0+timedelta(days=i) for i in range((d1-d0).days)]  # midnight census days
    days=[d for d in days if d>=START.date()]
    line = random.random() < (0.55 if unit[5]=="ICU" else 0.12 if unit[5]!="Observation" else 0.0)
    line_days = days[:max(1,int(len(days)*random.uniform(0.5,1.0)))] if (line and days) else []
    for d in days:
        k=(sys,unit[0],d); unitday.setdefault(k,[0,0]); unitday[k][0]+=1
    for d in line_days: unitday[(sys,unit[0],d)][1]+=1
    if not e["kept"]: continue   # patients admitted before the window count toward census only
    for d in days:
        if random.random()<fall_rate(sys,unit,d)/1000: events.append((e,d,"FALL"))
        if random.random()<(1.6 if unit[5]=="ICU" else 0.9)/1000: events.append((e,d,"HAPI"))
    for d in line_days:
        if random.random()<1.1/1000: events.append((e,d,"CLABSI"))

A_EVT={"FALL":"FALL_INJ","HAPI":"HAPI_STG2P","CLABSI":"CLABSI"}
B_EVT={"FALL":"Fall w/ Injury","HAPI":"Pressure Injury Stg2+","CLABSI":"CLABSI"}

# ---------------- write files ----------------
def w(path, header, rows):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    with open(path,"w",newline="",encoding="utf-8") as f:
        cw=csv.writer(f); cw.writerow(header); cw.writerows(rows)

for sys in "AB":
    base=f"{OUT}/system_{sys.lower()}"
    fa = sys=="A"
    pts=[p for p in people if sys in p["kind"]]
    rows=[]
    for p in pts:
        first=p["first"]
        if not fa and p["kind"]=="AB" and random.random()<0.12: first=f"{first} {p['mid']}"   # middle initial variation in System B
        name=f"{p['last'].upper()},{first.upper()}"
        if not fa and random.random()<0.03: name=" "+name.lower()+"  "                      # messy formatting in B
        sexv = ("1" if p["sex"]=="F" else "2") if fa else p["sex"]
        zipc = "" if (fa and random.random()<0.02) else p["zip"]
        rows.append([p[sys+"_PID"],p[sys+"_MRN"],name,fmt_a_d(p["dob"]) if fa else fmt_b_d(p["dob"]),sexv,zipc])
    w(f"{base}/PATIENT.csv",["PAT_ID","PAT_MRN_ID","PAT_NAME","BIRTH_DATE","SEX_C","ZIP"],rows)
    w(f"{base}/CLARITY_DEP.csv",["DEPARTMENT_ID","DEPARTMENT_NAME","DEPT_ABBREVIATION","REV_LOC_NAME"],
      [[u[0],u[1],u[2],u[3]] for u in UNITS[sys]])
    se=[e for e in encs if e["sys"]==sys]
    rows=[]
    for e in se:
        rows.append([e["csn"],e["p"][sys+"_PID"],
            fmt_a_dt(e["admit"]) if fa else fmt_b_dt(e["admit"]),
            "" if e["inhouse"] else (fmt_a_dt(e["disch"]) if fa else fmt_b_dt(e["disch"])),
            e["unit"][0],e["drg"], ("" if e["inhouse"] else (e["disp"] if fa else B_DISP[e["disp"]])),
            "Y" if e["sep_elig"] else "N", ("Y" if e["sep_met"] else "N") if e["sep_elig"] else ""])
    # planted data-quality issues in System A: 3 encounters with discharge before admit
    if fa:
        for r in random.sample([r for r in rows if r[3]],3): r[2],r[3]=r[3],r[2]
    w(f"{base}/PAT_ENC_HSP.csv",["PAT_ENC_CSN_ID","PAT_ID","HOSP_ADMSN_TIME","HOSP_DISCH_TIME","DEPARTMENT_ID","DRG_CODE","DISCH_DISP_C","SEPSIS_ELIGIBLE_YN","SEPSIS_BUNDLE_MET_YN"],rows)
    rows=[]; n=1
    for e,d,t in events:
        if e["sys"]!=sys: continue
        if not fa and d>B_SAFETY_CUTOFF: continue
        rows.append([f"{sys}EV{n:06d}",e["csn"],e["p"][sys+"_PID"],e["unit"][0],fmt_a_d(d) if fa else fmt_b_d(d),(A_EVT if fa else B_EVT)[t]]); n+=1
    if not fa:   # planted: exact duplicate rows in B safety events
        rows += [list(r) for r in random.sample(rows,4)]
    w(f"{base}/SAFETY_EVENT.csv",["EVENT_ID","PAT_ENC_CSN_ID","PAT_ID","DEPARTMENT_ID","EVENT_DATE","EVENT_TYPE"],rows)
    rows=[[k[1],fmt_a_d(k[2]) if fa else fmt_b_d(k[2]),v[0],v[1]] for k,v in sorted(unitday.items(),key=lambda kv:(kv[0][1],kv[0][2])) if k[0]==sys]
    w(f"{base}/UNIT_DAY.csv",["DEPARTMENT_ID","CENSUS_DATE","PATIENT_DAYS","CENTRAL_LINE_DAYS"],rows)

ref=f"{OUT}/reference"
w(f"{ref}/DRG_REFERENCE.csv",["DRG_CODE","DRG_DESCRIPTION","SERVICE_LINE","GMLOS","DRG_WEIGHT"],[[k,*v] for k,v in DRG.items()])
w(f"{ref}/CROSSWALK_UNIT.csv",["SOURCE_SYSTEM","SOURCE_DEPARTMENT_ID","ENTERPRISE_UNIT","FACILITY_NAME","HEALTH_SYSTEM","UNIT_TYPE"],
  [["A",u[0],u[4],u[3],"Liberty Health",u[5]] for u in A_UNITS]+[["B",u[0],u[4],u[3],"Valley Regional",u[5]] for u in B_UNITS if u[4]])
w(f"{ref}/CROSSWALK_DISPOSITION.csv",["SOURCE_SYSTEM","SOURCE_CODE","STANDARD_CODE","STANDARD_DISPOSITION"],
  [["A",c,c,n] for c,n in DISP_STD]+[["B",B_DISP[c],c,n] for c,n in DISP_STD if c!="07"])   # B 'AMA' deliberately unmapped
w(f"{ref}/CROSSWALK_SEX.csv",["SOURCE_SYSTEM","SOURCE_CODE","STANDARD_SEX"],[["A","1","Female"],["A","2","Male"],["B","F","Female"],["B","M","Male"]])

# ---------------- verification of planted patterns ----------------
import collections
E=sorted(encs,key=lambda e:(id(e["p"]),e["admit"]))
by_p=collections.defaultdict(list)
for e in encs:
    if not e["inhouse"]: by_p[id(e["p"])].append(e)
def readmits(scope_sys=None):
    idx=re_n=cross=0
    for lst in by_p.values():
        lst=sorted(lst,key=lambda e:e["admit"])
        if scope_sys: lst=[e for e in lst if e["sys"]==scope_sys]
        for i,e in enumerate(lst):
            if e["disp"] in ("20","02","07") or e["unit"][5]=="Observation": continue
            if e["disch"]>END-timedelta(days=30): continue
            idx+=1
            nxt=[x for x in lst[i+1:] if x["admit"]>e["disch"] and x["admit"]<=e["disch"]+timedelta(days=30) and x["unit"][5]!="Observation"]
            if nxt:
                re_n+=1
                if nxt[0]["sys"]!=e["sys"]: cross+=1
    return idx,re_n,cross
i,r,c=readmits(); print(f"Encounters A={sum(e['sys']=='A' for e in encs)} B={sum(e['sys']=='B' for e in encs)}  events={len(events)}")
print(f"UNIFIED readmit rate {r/i:.1%}  cross-system share {c/r:.1%}")
for s in "AB":
    i2,r2,_=readmits(s); print(f"  System {s} siloed readmit rate {r2/i2:.1%}")
# unit LOS O/E and readmits
for u in A_UNITS+B_UNITS:
    ue=[e for e in encs if e["unit"][0]==u[0] and not e["inhouse"]]
    if not ue: continue
    obs=sum((e["disch"]-e["admit"]).total_seconds()/86400 for e in ue); exp=sum(DRG[e["drg"]][2] for e in ue)
    ri=rr=0
    for lst in by_p.values():
        lst=sorted(lst,key=lambda e:e["admit"])
        for k,e in enumerate(lst):
            if e["unit"][0]!=u[0] or e["disp"] in ("20","02","07") or e["disch"]>END-timedelta(days=30): continue
            ri+=1
            if any(x["admit"]>e["disch"] and x["admit"]<=e["disch"]+timedelta(days=30) and x["unit"][5]!="Observation" for x in lst[k+1:]): rr+=1
    print(f"  {u[0]:8s} {u[4] or 'UNMAPPED':28s} n={len(ue):5d} LOS O/E={obs/exp:.2f} readmit={rr/max(ri,1):.1%}")
q=collections.Counter(); pdq=collections.Counter()
for e,d,t in events:
    if e["sys"]=="A" and e["unit"][0]=="1010047" and t=="FALL": q[(d.year,(d.month-1)//3+1)]+=1
for k,v in unitday.items():
    if k[0]=="A" and k[1]=="1010047": pdq[(k[2].year,(k[2].month-1)//3+1)]+=v[0]
print("Med 4 West falls per 1,000 patient days by quarter:", {f"{k[0]}Q{k[1]}":round(q[k]/pdq[k]*1000,2) for k in sorted(pdq)})
mo=collections.Counter((e["admit"].year,e["admit"].month) for e in encs); print("monthly volume min/max:",min(mo.values()),max(mo.values()))
print("in-house (no discharge yet):",sum(e["inhouse"] for e in encs))
print("B safety events after cutoff:", sum(1 for e,d,t in events if e["sys"]=="B" and d>B_SAFETY_CUTOFF),"(withheld from file)")
