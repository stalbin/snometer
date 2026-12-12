import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import json,os,re,urllib.request,urllib.error,datetime as dt,collections as C,statistics as S
from concurrent.futures import ThreadPoolExecutor
exec(open("nve.py").read().split("P={")[0])
BAD=re.compile(r"hopp|stadion|stadium|arena|akebakke|aking|skileik|sommerski|langrenn|nasjonalanlegg|SNØ Oslo|Riksgränsen|Skiklubb|bakken$|bakkene|kollen hopp|Ski- og Skiskytter|skiskytter|Sportcenter|Alphapark|Gråkallparken",re.I)
ski={}
for e in json.load(open("ski_osm.json"))["elements"]:
    n=e["tags"]["name"]
    if BAD.search(n): continue
    c=e.get("center") or {"lat":e.get("lat"),"lon":e.get("lon")}
    key=re.sub(r"\s+(skisenter|alpinsenter|skitrekk|alpinbakke|alpin|ski resort|skiheiser|fjellheisar|resort).*","",n,flags=re.I).strip()
    if key not in ski: ski[key]=dict(name=n,lat=c["lat"],lon=c["lon"])
print(len(ski),"skidorter efter filtrering")
def get(k):
    p=ski[k]; f="nve_ski/"+re.sub(r"\W","_",k)+".json"
    if os.path.exists(f): return
    x0,y0=utm33(p["lat"],p["lon"])
    for dx,dy in [(0,0),(1000,0),(-1000,0),(0,1000),(0,-1000)]:
        try: json.dump(json.load(urllib.request.urlopen(f"https://gts.nve.no/api/GridTimeSeries/{x0+dx}/{y0+dy}/{FIRST}/{TODAY}/sd.json",timeout=60)),open(f,"w")); return
        except urllib.error.HTTPError as e:
            if e.code!=400: print(k,e.code); return
with ThreadPoolExecutor(4) as ex: list(ex.map(get,ski))
start=FIRST; out={}
for k,p in ski.items():
    f="nve_ski/"+re.sub(r"\W","_",k)+".json"
    if not os.path.exists(f): continue
    d=json.load(open(f)); vals={start+dt.timedelta(i):v for i,v in enumerate(d["Data"]) if v!=d["NoDataValue"]}
    wk=C.defaultdict(lambda:C.defaultdict(list));win=C.defaultdict(list)
    for day,v in vals.items():
        if day>=END: continue
        s=day.year if day.month>=7 else day.year-1
        wk[day.isocalendar()[1]][s].append(v)
        if day.month in(11,12,1,2,3,4): win[s].append(v)
    out[k]=dict(p,type="skidort",alt=d["Altitude"],day=daystats(vals),avg={w:round(S.mean(S.mean(v) for v in ss.values()),1) for w,ss in wk.items()},
        mean=round(S.mean(S.mean(v) for v in win.values()),1),today=vals[max(vals)],todaydate=str(max(vals)))
json.dump(out,open("weekly_no_ski.json","w"),ensure_ascii=False)
print(len(out),"med data;",sum(r["lat"]<59.35 for r in out.values()),"söder om 59,35")
srt=sorted(out.values(),key=lambda r:-r["mean"])
for r in srt[:12]: print(f"  {r['name']:36}{r['alt']:5} m  snitt {r['mean']:5.1f}  v8 {r['avg'].get(8,0):5.0f}  i dag {r['today']:3.0f}")
print("  ...")
for n in ["Trysil","Hemsedal skisenter","Ski Geilo","Beitostølen Skisenter","Hafjell","Kvitfjell","Oppdal Skisenter","Voss Resort Fjellheisar","Sirdal Skisenter","Hovden Alpinsenter","Norefjell","Narvikfjellet Ski Resort","Tromsø Alpinpark","Myrkdalen"]:
    for r in out.values():
        if r["name"]==n: print(f"  {r['name']:36}{r['alt']:5} m  snitt {r['mean']:5.1f}  v8 {r['avg'].get(8,0):5.0f}  i dag {r['today']:3.0f}")
print("Lägst:",[(r["name"],r["mean"]) for r in srt[-5:]])
