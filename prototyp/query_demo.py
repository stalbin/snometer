# Exempel på appens sökning: datumintervall + gräns -> snitt och antal säsonger som klarar gränsen hela intervallet
import json,datetime as dt
from daycalc import index
F={"SE-ski":"weekly_se_ski.json","NO-ski":"weekly_no_ski.json","FI-ski":"weekly_fi_ski.json","Karpaterna":"carp/carp_resorts.json",
   "Kaukasus":"kauk/kauk_model.json","Pyrenéerna":"pyr/pyr_resorts.json","Alperna":"alp/alp_resorts.json","Otepää":"ee/otepaa.json","SE-syd":"ski_se_south.json"}
def query(D,d1,d2,limit):
    a,b=index(d1),index(d2); m=[x for x in D["mean"][a:b+1] if x is not None]
    if not m: return None
    ok=sum(all(x is not None and x>=limit for x in v[a:b+1]) for v in D["seasons"].values())
    return round(sum(m)/len(m)),ok,D["n"]
d1,d2,L=dt.date(2027,2,14),dt.date(2027,2,21),30
for g,f in F.items():
    d=json.load(open(f)); hits=[]
    for n,r in d.items():
        q=query(r["day"],d1,d2,L) if "day" in r else None
        if q and q[0]>=L: hits.append((q[0],n,q[1],q[2]))
    hits.sort(reverse=True)
    print(f"{g:11} {len(hits):3} av {len(d):3} orter ≥{L} cm 14–21 feb; t.ex.",", ".join(f"{n} {m} cm ({k}/{s})" for m,n,k,s in hits[:3]))
