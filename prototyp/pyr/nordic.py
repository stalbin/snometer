# Samma mått som calc.py för Norden: nov–apr, säsongerna 2021/22–2025/26
import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,gzip,glob,csv,datetime as dt,collections as C,statistics as S
MON=[11,12,1,2,3,4]
st=json.load(open("pyr_stations.json")); res=json.load(open("pyr_resorts.json"))
vals=C.defaultdict(dict)
fr={k[2:] for k in st if k.startswith("FR")}
for f in glob.glob("mf/*.gz"):
    for r in csv.DictReader(gzip.open(f,"rt",encoding="utf-8",errors="replace"),delimiter=";"):
        if r["NUM_POSTE"] in fr and r["NEIGETOT06"] not in("",None) and r["AAAAMMJJ"]>=FIRST8:
            d=dt.datetime.strptime(r["AAAAMMJJ"],"%Y%m%d").date(); vals["FR"+r["NUM_POSTE"]][d]=float(r["NEIGETOT06"])
for x in json.load(open("cat_daily.json")):
    if x.get("valor") not in(None,""): vals["CAT"+x["codi_estacio"]][dt.date.fromisoformat(x["data_lectura"][:10])]=float(x["valor"])
out={}
for sid,v in vals.items():
    if sid not in st: continue
    seas={}
    for y in SEAS:
        days=[(d,x) for d,x in v.items() if (d.year==y and d.month in(11,12)) or (d.year==y+1 and d.month in(1,2,3,4))]
        if len(days)<100: continue
        bym=C.defaultdict(list)
        for d,x in days: bym[d.month].append(x)
        seas[y]=dict(mean=S.mean(x for _,x in days),max=max(x for _,x in days),snowdays=sum(x>=1 for _,x in days)/len(days)*181,
                     mon={m:S.mean(bym[m]) for m in MON if len(bym[m])>=20})
    if len(seas)<3: continue
    out[sid]=dict(name=st[sid]["name"],alt=st[sid]["alt"],n=len(seas),mean=S.mean(x["mean"] for x in seas.values()),
        max=S.mean(x["max"] for x in seas.values()),snowdays=S.mean(x["snowdays"] for x in seas.values()),
        mon={m:S.mean([x["mon"][m] for x in seas.values() if m in x["mon"]] or [float("nan")]) for m in MON},
        perseason={y:round(x["mean"],1) for y,x in seas.items()})
json.dump(out,open("pyr_nordic.json","w"),ensure_ascii=False)
print(len(out),"stationer")
for n,r in sorted(res.items(),key=lambda kv:-out.get(kv[1]["station"],{"mean":-1})["mean"]):
    s=out.get(r["station"])
    if not s: print(f"{n[:30]:30} – inga data"); continue
    print(f"{n[:30]:30}|{s['name'][:22]:22}|{r['dist']:3}|{s['alt']:5.0f}|{s['mean']:6.1f}|{s['max']:5.0f}|{s['snowdays']:4.0f}|"+" ".join(f"{s['mon'][m]:5.0f}" for m in MON)+f"|{s['n']}|{'' if r['reliable'] else '⚠'}")
print("\nPer säsong (snitt alla stationer med 5 säsonger):")
full=[r for r in out.values() if r["n"]==5]
for y in SEAS: print(f"  {y}/{str(y+1)[2:]}: {S.mean(r['perseason'][y] for r in full):.1f} cm (n={len(full)})")
