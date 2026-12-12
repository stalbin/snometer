import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,os,statistics as S,collections as C,datetime as dt
st={s["key"]:s for s in json.load(open("stations.json"))}
MON=[11,12,1,2,3,4]
lastdate=[]
res={}
for k,s in st.items():
    p=f"csv/{k}.csv"
    if not os.path.exists(p): continue
    rows=open(p,encoding="utf-8-sig").read().splitlines()
    i=next((j for j,l in enumerate(rows) if l.startswith("Datum;")),None)
    if i is None: continue
    vals={}
    for l in rows[i+1:]:
        f=l.split(";")
        if len(f)<3 or not f[2]: continue
        try: d=dt.date.fromisoformat(f[0]); v=float(f[2])*100
        except: continue
        vals[d]=v
    if vals: lastdate.append(max(vals))
    seas={}
    for y in SEAS:
        days=[(d,v) for d,v in vals.items() if (d.year==y and d.month in(11,12)) or (d.year==y+1 and d.month in(1,2,3,4))]
        if len(days)<0.8*181: continue
        bym=C.defaultdict(list)
        for d,v in days: bym[d.month].append(v)
        seas[y]=dict(mean=S.mean(v for _,v in days),max=max(v for _,v in days),snowdays=sum(v>=1 for _,v in days)/len(days)*181,
                     mon={m:S.mean(bym[m]) for m in MON if len(bym[m])>=20})
    if len(seas)>=4:
        res[k]=dict(name=s["name"],lat=s["latitude"],lon=s["longitude"],h=s["height"],n=len(seas),
            mean=S.mean(x["mean"] for x in seas.values()),max=S.mean(x["max"] for x in seas.values()),
            snowdays=S.mean(x["snowdays"] for x in seas.values()),
            mon={m:S.mean(x["mon"][m] for x in seas.values() if m in x["mon"]) for m in MON},
            perseason={y:round(x["mean"],1) for y,x in seas.items()})
print("senaste datum i arkivet:",max(lastdate))
print("stationer med >=4 giltiga säsonger:",len(res))
def reg(lat): return "Götaland" if lat<59 else "Svealand" if lat<61.6 else "Södra Norrland" if lat<64 else "Norra Norrland"
groups=C.defaultdict(list)
for r in res.values(): groups[reg(r["lat"])].append(r)
groups["Hela Sverige"]=list(res.values())
print(f"\n{'Region':16}{'n':>4}{'snitt nov-apr':>14}{'max/säs':>9}{'snödagar':>9}  "+" ".join(f"{m:>5}" for m in ["nov","dec","jan","feb","mar","apr"]))
for g in ["Götaland","Svealand","Södra Norrland","Norra Norrland","Hela Sverige"]:
    L=groups[g]
    print(f"{g:16}{len(L):4}{S.mean(r['mean'] for r in L):12.1f}cm{S.mean(r['max'] for r in L):7.0f}cm{S.mean(r['snowdays'] for r in L):9.0f}  "+" ".join(f"{S.mean(r['mon'][m] for r in L if m in r['mon']):5.1f}" for m in MON))
print("\nPer säsong, hela Sverige (stationer med alla 5):")
full=[r for r in res.values() if r["n"]==5]
for y in SEAS: print(f"  {y}/{str(y+1)[2:]}: {S.mean(r['perseason'][y] for r in full):.1f} cm  (n={len(full)})")
srt=sorted(res.values(),key=lambda r:-r["mean"])
print("\nTopp 10:"); [print(f"  {r['name']:32}{r['mean']:6.1f} cm  max {r['max']:4.0f}  {r['h']:.0f} m ö.h.") for r in srt[:10]]
print("Några orter:")
for n in ["Kiruna","Luleå","Umeå","Östersund","Sundsvall","Falun","Uppsala","Stockholm","Karlstad","Göteborg","Malmö","Visby","Jönköping"]:
    m=[r for r in res.values() if r["name"].startswith(n)]
    for r in m[:2]: print(f"  {r['name']:32}{r['mean']:6.1f} cm  max {r['max']:4.0f}  snödagar {r['snowdays']:3.0f}")
json.dump(res,open("result.json","w"),ensure_ascii=False,indent=1)
