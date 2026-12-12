import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import json,os,re,math,urllib.request,urllib.error,datetime as dt,collections as C,statistics as S
from concurrent.futures import ThreadPoolExecutor
exec(open("nve.py").read().split("P={")[0])
BAD=re.compile(r"hopp|stadion|stadium|arena|akebakke|pulka|skileik|langlauf|längd|skidskytte|skytte|skidspår|motionsspår|elljus|backhoppning|Sportcenter|slalombacke$",re.I)
ski={}
for e in json.load(open("ski_osm_se.json"))["elements"]:
    n=e["tags"]["name"]; c=e.get("center") or {"lat":e.get("lat"),"lon":e.get("lon")}
    if BAD.search(n) or c["lat"]<59.35: continue
    key=re.sub(r"\s+(skidanläggning|skidcenter|skicenter|fjällby|alpin|alpint|slalombacke|skidbacke|backe|ski).*$","",n,flags=re.I).strip()
    if key not in ski: ski[key]=dict(name=n,lat=c["lat"],lon=c["lon"])
EXTRA={"Dundret":dict(name="Dundret (Gällivare)",lat=67.115,lon=20.600)}
for k,v in EXTRA.items(): ski.setdefault(k,v)
print(len(ski),"svenska skidorter norr om 59,35")
def fn(k): return "nve_ski_se/"+re.sub(r"\W","_",k)+".json"
def get(k):
    p=ski[k]; f=fn(k)
    if os.path.exists(f): return
    x0,y0=utm33(p["lat"],p["lon"])
    try: json.dump(json.load(urllib.request.urlopen(f"https://gts.nve.no/api/GridTimeSeries/{x0}/{y0}/{FIRST}/{TODAY}/sd.json",timeout=60)),open(f,"w"))
    except urllib.error.HTTPError as e: json.dump({"err":e.code},open(f,"w"))
with ThreadPoolExecutor(4) as ex: list(ex.map(get,ski))
smhi=json.load(open("weekly.json")); res=json.load(open("result.json"))
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
start=FIRST; out={}
for k,p in ski.items():
    d=json.load(open(fn(k)))
    if "Data" in d:
        vals={start+dt.timedelta(i):v for i,v in enumerate(d["Data"]) if v!=d["NoDataValue"]}
        wk=C.defaultdict(lambda:C.defaultdict(list));win=C.defaultdict(list)
        for day,v in vals.items():
            if day>=END: continue
            s=day.year if day.month>=7 else day.year-1
            wk[day.isocalendar()[1]][s].append(v)
            if day.month in(11,12,1,2,3,4): win[s].append(v)
        out[k]=dict(p,source="NVE-modell",alt=d["Altitude"],day=daystats(vals),avg={w:round(S.mean(S.mean(v) for v in ss.values()),1) for w,ss in wk.items()},mean=round(S.mean(S.mean(v) for v in win.values()),1),today=vals[max(vals)])
    else:
        sid,r=min(((k2,r2) for k2,r2 in res.items() if k2 in smhi),key=lambda kv:km(p["lat"],p["lon"],kv[1]["lat"],kv[1]["lon"]))
        out[k]=dict(p,source=f"SMHI {r['name']}",station=sid,dist=round(km(p["lat"],p["lon"],r["lat"],r["lon"])),stationalt=r["h"],mean=round(r["mean"],1),avg=smhi[sid]["avg"],day=smhi[sid]["day"])
json.dump(out,open("weekly_se_ski.json","w"),ensure_ascii=False)
nv=[r for r in out.values() if r["source"]=="NVE-modell"]; sm=[r for r in out.values() if r["source"]!="NVE-modell"]
print(len(nv),"via NVE-modellen;",len(sm),"via närmaste SMHI-station (",sum(r['dist']<=15 for r in sm),"inom 15 km,",sum(r['dist']>30 for r in sm),"längre än 30 km )")
print("NVE:"); [print(f"  {r['name']:30}{r['alt']:5} m  snitt {r['mean']:5.1f}  v8 {r['avg'].get('8',r['avg'].get(8,0)):5.0f}  i dag {r['today']:3.0f}") for r in sorted(nv,key=lambda r:-r['mean'])]
print("SMHI:"); [print(f"  {r['name']:30} {r['source']:28}{r['dist']:3} km  snitt {r['mean']} cm ({r['stationalt']:.0f} m ö.h.)") for r in sorted(sm,key=lambda r:r['dist'])]
