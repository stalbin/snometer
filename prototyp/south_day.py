# Dagvärden för skidorterna söder om 59,35 (SOUTH i hamta_norden.py) (SMHI-stationer söder om 59,35)
import json,datetime as dt
from daycalc import day
d=json.load(open("ski_se_south.json"))
for k,r in d.items():
    rows=open(f"csv/{r['station']}.csv",encoding="utf-8-sig").read().splitlines(); i=next(j for j,l in enumerate(rows) if l.startswith("Datum;"))
    v={}
    for l in rows[i+1:]:
        f=l.split(";")
        try: v[dt.date.fromisoformat(f[0])]=float(f[2])*100
        except: pass
    r["day"]=day(v); print(k,r["day"]["period"],r["day"]["n"],"säsonger")
json.dump(d,open("ski_se_south.json","w"),ensure_ascii=False)
