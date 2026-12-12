import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import json,os,statistics as S,collections as C,datetime as dt
LAT=59.35
st={s["key"]:s for s in json.load(open("stations.json"))}
out={}
for k,s in st.items():
    if s["latitude"]<LAT or not os.path.exists(f"csv/{k}.csv"): continue
    rows=open(f"csv/{k}.csv",encoding="utf-8-sig").read().splitlines()
    i=next((j for j,l in enumerate(rows) if l.startswith("Datum;")),None)
    if i is None: continue
    wk=C.defaultdict(lambda:C.defaultdict(list)); vals={}
    for l in rows[i+1:]:
        f=l.split(";")
        try: d=dt.date.fromisoformat(f[0]); v=float(f[2])*100
        except: continue
        if FIRST<=d<END:
            vals[d]=v
            season=d.year if d.month>=7 else d.year-1
            wk[d.isocalendar()[1]][season].append(v)
    avg={w:round(S.mean(S.mean(v) for v in ss.values()),1) for w,ss in wk.items() if len(ss)>=3}
    if len([w for w in avg if w>=44 or w<=17])>=20: out[k]=dict(name=s["name"],lat=s["latitude"],avg=avg,day=daystats(vals))
print(len(out),"stationer norr om",LAT)
for n in ["Kiruna","Abisko","Gävle","Falun","Karlstad","Katterjåkk"]:
    for x in out.values():
        if x["name"].startswith(n): print(f"{x['name']:22}"+" ".join(f"v{w}:{x['avg'].get(w,'-')}" for w in [48,50,52,2,4,6,8,10,12,14,16]))
json.dump(out,open("weekly.json","w"),ensure_ascii=False)
print(os.path.getsize("weekly.json")//1024,"kB")
