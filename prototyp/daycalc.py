"""Snödjup per kalenderdag, 1 nov–30 apr (181 dagar, 29 feb räknas in i 28 feb).
day(vals) -> {"start":"11-01","seasons":{"2021":[cm|None]*181,...},"mean":[cm|None]*181,"n":antal säsonger}
Säsong 2021 = 2021-11-01 … 2022-04-30.
Perioden rullar: alltid de fem senaste hela säsongerna. En säsong räknas som klar från 1 juli
(då hinner även källor med eftersläpning få in validerade data). Dagens datum kan sättas med
miljövariabeln SNODJUP_TODAY=ÅÅÅÅ-MM-DD för test.
Snittet per dag räknas när minst hälften av säsongerna (minst 1) har ett värde den dagen."""
import datetime as dt
import os
TODAY=dt.date.fromisoformat(os.environ["SNODJUP_TODAY"]) if os.environ.get("SNODJUP_TODAY") else dt.date.today()
LAST=TODAY.year-1 if TODAY>=dt.date(TODAY.year,7,1) else TODAY.year-2   # senaste hela säsong (startår)
SEAS=range(LAST-4,LAST+1)
FIRST=dt.date(SEAS[0],7,1)          # första dag som behövs
END=dt.date(LAST+1,7,1)             # första dag efter perioden
FIRST8=FIRST.strftime("%Y%m%d")
RECENT=str(TODAY-dt.timedelta(days=345))   # station räknas som aktiv om senaste värde är nyare än detta
CUR_START=dt.date(LAST+1,11,1) if TODAY>=dt.date(LAST+1,11,1) else dt.date(LAST+1,7,1)   # innevarande säsong
def period_label(): return f"{SEAS[0]}/{str(SEAS[0]+1)[2:]}–{SEAS[-1]}/{str(SEAS[-1]+1)[2:]}"
_REF=[dt.date(2021,11,1)+dt.timedelta(i) for i in range(181)]   # 2021/22 är inget skottår
IDX={(d.month,d.day):i for i,d in enumerate(_REF)}
def index(d):
    return IDX.get((d.month,28) if (d.month,d.day)==(2,29) else (d.month,d.day))
def season(d): return d.year if d.month>=7 else d.year-1
def day(vals,min_days=60):
    S={}
    for d,x in vals.items():
        if isinstance(d,str): d=dt.date.fromisoformat(d[:10])
        i=index(d); y=season(d)
        if i is None or y not in SEAS or x is None: continue
        S.setdefault(y,[None]*181)[i]=round(max(0.0,float(x)))
    S={y:v for y,v in S.items() if sum(x is not None for x in v)>=min_days}
    need=max(1,(len(S)+1)//2); mean=[]
    for i in range(181):
        xs=[v[i] for v in S.values() if v[i] is not None]
        mean.append(round(sum(xs)/len(xs),1) if len(xs)>=need else None)
    return {"start":"11-01","period":period_label(),"seasons":{str(y):v for y,v in sorted(S.items())},"mean":mean,"n":len(S)}
def label(i,lang="sv"):
    """Datumetikett för dagindex, t.ex. '14 feb'."""
    M={"sv":"jan feb mar apr maj jun jul aug sep okt nov dec","fi":"tammi helmi maalis huhti touko kesä heinä elo syys loka marras joulu"}[lang].split()
    d=_REF[i]; return f"{d.day} {M[d.month-1]}" if lang=="sv" else f"{d.day}. {M[d.month-1]}kuuta"
def despike(vals,jump=80):
    """Tar bort enstaka orimliga toppar: ett dygnsvärde som ligger mer än `jump` cm över både föregående
    och nästa värde (eller, för sista värdet, över de tre föregående)."""
    ks=sorted(vals); out=dict(vals)
    for i,k in enumerate(ks):
        x=vals[k]; p=[vals[j] for j in ks[max(0,i-3):i]]; n=vals[ks[i+1]] if i+1<len(ks) else None
        if p and x-max(p)>jump and (n is None or x-n>jump): del out[k]
    return out
