import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,urllib.request,datetime as dt,collections as C,statistics as S,time
R={"Gudauri":("GE",42.4758,44.4786,"Wikidata"),"Bakuriani":("GE",41.750,43.530,"manuell"),"Hatsvali (Mestia)":("GE",43.030,42.700,"manuell"),
"Tetnuldi (Mestia)":("GE",43.020,42.800,"manuell"),"Goderdzi":("GE",41.635,42.510,"manuell"),
"Shahdag":("AZ",41.3218,48.1479,"Wikidata"),"Tufandag":("AZ",41.0083,47.8833,"Wikidata"),
"Tsaghkadzor":("AM",40.5295,44.7043,"Wikidata"),"Jermuk":("AM",39.840,45.670,"manuell")}
out={}
for n,(c,la,lo,src) in R.items():
    u=f"https://archive-api.open-meteo.com/v1/archive?latitude={la}&longitude={lo}&start_date={FIRST}&end_date={TODAY-dt.timedelta(2)}&daily=snow_depth_mean"
    d=json.load(urllib.request.urlopen(u)); time.sleep(0.3)
    v=[(dt.date.fromisoformat(t),x*100) for t,x in zip(d["daily"]["time"],d["daily"]["snow_depth_mean"]) if x is not None]
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list)
    for t,a in v:
        if t>=END: continue
        se=t.year if t.month>=7 else t.year-1; wk[t.isocalendar()[1]][se].append(a)
        if t.month in(11,12,1,2,3,4): win[se].append(a)
    avg={w:round(S.mean(S.mean(x) for x in ss.values()),1) for w,ss in wk.items()}
    out[n]=dict(country=c,lat=la,lon=lo,coordsrc=src,model_elev=d["elevation"],mean=round(S.mean(S.mean(x) for x in win.values()),1),avg=avg,last=(str(v[-1][0]),round(v[-1][1],1)))
    g=lambda w:avg.get(w,0)
    print(f"{c} {n:20} modellhöjd {d['elevation']:5.0f} m  snitt {out[n]['mean']:5.1f}  v52 {g(52):4.0f} v6 {g(6):4.0f} v10 {g(10):4.0f} v14 {g(14):4.0f}  senast {v[-1][0]} {v[-1][1]:.0f}")
json.dump(out,open("kauk_model.json","w"),ensure_ascii=False)
