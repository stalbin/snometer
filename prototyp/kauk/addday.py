# Lägger till snödjup per kalenderdag i kauk_model.json (ERA5-Land via Open-Meteo, samma punkter som model.py)
import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,sys,urllib.request,datetime as dt,time
sys.path.insert(0,".."); from daycalc import day
d=json.load(open("kauk_model.json"))
for n,r in d.items():
    u=f"https://archive-api.open-meteo.com/v1/archive?latitude={r['lat']}&longitude={r['lon']}&start_date={FIRST}&end_date={END-dt.timedelta(1)}&daily=snow_depth_mean"
    j=json.load(urllib.request.urlopen(u,timeout=120)); time.sleep(0.5)
    r["day"]=day({t:x*100 for t,x in zip(j["daily"]["time"],j["daily"]["snow_depth_mean"]) if x is not None})
    print(n,r["day"]["n"],"säsonger")
json.dump(d,open("kauk_model.json","w"),ensure_ascii=False)
