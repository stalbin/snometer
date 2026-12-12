# Dagens status för Karpaterna (körs efter resorts.py)
import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,sys,urllib.request,urllib.error
sys.path.insert(0,".."); from current_status import status
r=json.load(open("carp_resorts.json")); st=json.load(open("carp_stations.json")); fresh=json.load(open("fresh.json"))
for sid in {x["station"] for x in r.values() if x["station"].startswith("CZ")}:
    for yy,mm in [(TODAY.year,f"{TODAY.month:02d}"),((TODAY.replace(day=1)-dt.timedelta(1)).year,f"{(TODAY.replace(day=1)-dt.timedelta(1)).month:02d}")]:
        try:
            v=json.load(urllib.request.urlopen(f"https://opendata.chmi.cz/meteorology/climate/recent/data/daily/{mm}/dly-{sid[2:]}-{yy}{mm}.json",timeout=60))["data"]["data"]["values"]
            sce=[(x[3][:10],float(x[4])) for x in v if x[1]=="SCE" and x[4] not in(None,"")]
            if sce: fresh.setdefault(sid,max(sce)); break
        except (urllib.error.HTTPError,urllib.error.URLError): pass
C={}
for x in r.values():
    d,cm=fresh.get(x["station"]) or st[x["station"]]["last"]
    x["current"]=status(d,cm,x["station_name"]); C[x["current"]["state"]]=C.get(x["current"]["state"],0)+1
json.dump(r,open("carp_resorts.json","w"),ensure_ascii=False); print(C)
