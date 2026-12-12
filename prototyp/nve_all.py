import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import json,os,re,urllib.request,urllib.error,datetime as dt,collections as C,statistics as S
from concurrent.futures import ThreadPoolExecutor
exec(open("nve.py").read().split("P={")[0])   # utm33
cur={k["kommunenummer"]:k["kommunenavnNorsk"] for k in json.load(open("kommuner.json"))}
places={}
for x in json.load(open("wd.json"))["results"]["bindings"]:
    nr=x["nr"]["value"]
    if nr in cur and nr not in places:
        lo,la=map(float,re.findall(r"[-\d.]+",x["coord"]["value"]))
        c=x["cLabel"]["value"]; places[nr]=dict(name=c if not re.match(r"Q\d+$",c) else cur[nr],kommune=cur[nr],lat=la,lon=lo)
print(len(cur),"kommuner,",len(places),"med centralort")
def get(nr):
    p=places[nr]; f=f"nve/{nr}.json"
    if os.path.exists(f): return
    x0,y0=utm33(p["lat"],p["lon"])
    for dx,dy in [(0,0),(1000,0),(-1000,0),(0,1000),(0,-1000),(1000,1000),(-1000,-1000),(1000,-1000),(-1000,1000),(2000,0),(-2000,0),(0,2000),(0,-2000)]:
        try:
            d=json.load(urllib.request.urlopen(f"https://gts.nve.no/api/GridTimeSeries/{x0+dx}/{y0+dy}/{FIRST}/{TODAY}/sd.json",timeout=60))
            json.dump(d,open(f,"w")); return
        except urllib.error.HTTPError as e:
            if e.code!=400: print(nr,e.code); return
    print(nr,p["name"],"ingen landruta")
with ThreadPoolExecutor(4) as ex: list(ex.map(get,places))
start=FIRST; out={}
for nr,p in places.items():
    if not os.path.exists(f"nve/{nr}.json"): continue
    d=json.load(open(f"nve/{nr}.json"))
    vals={start+dt.timedelta(i):v for i,v in enumerate(d["Data"]) if v!=d["NoDataValue"]}
    wk=C.defaultdict(lambda:C.defaultdict(list));win=C.defaultdict(list)
    for day,v in vals.items():
        if day>=END: continue
        s=day.year if day.month>=7 else day.year-1
        wk[day.isocalendar()[1]][s].append(v)
        if day.month in(11,12,1,2,3,4): win[s].append(v)
    out[nr]=dict(p,alt=d["Altitude"],day=daystats(vals),avg={w:round(S.mean(S.mean(v) for v in ss.values()),1) for w,ss in wk.items()},
                 mean=round(S.mean(S.mean(v) for v in win.values()),1),today=vals[max(vals)],todaydate=str(max(vals)))
json.dump(out,open("weekly_no.json","w"),ensure_ascii=False)
def reg(l): return "Sør (<59,35)" if l<59.35 else "Østlandet/Vestlandet (59,35–62)" if l<62 else "Midt-Norge (62–65)" if l<65 else "Nord-Norge (>65)"
G=C.defaultdict(list)
for r in out.values(): G[reg(r["lat"])].append(r)
for g in ["Sør (<59,35)","Østlandet/Vestlandet (59,35–62)","Midt-Norge (62–65)","Nord-Norge (>65)"]:
    L=G[g]; print(f"{g:32}{len(L):4} orter  snitt {S.mean(r['mean'] for r in L):5.1f} cm  i dag {S.mean(r['today'] for r in L):5.1f} cm")
print(f"{'Hela Norge':32}{len(out):4} orter  snitt {S.mean(r['mean'] for r in out.values()):5.1f} cm")
srt=sorted(out.values(),key=lambda r:-r["mean"])
print("Mest snö:"); [print(f"  {r['name']} ({r['kommune']}) {r['alt']} m: {r['mean']} cm, i dag {r['today']:.0f}") for r in srt[:8]]
print("Minst:"); [print(f"  {r['name']} ({r['kommune']}): {r['mean']} cm") for r in srt[-4:]]
print(os.path.getsize("weekly_no.json")//1024,"kB")
