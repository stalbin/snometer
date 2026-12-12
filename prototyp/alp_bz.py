import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,urllib.request,urllib.parse,datetime as dt,time,sys,os
out=json.load(open("bz_data.json")) if os.path.exists("bz_data.json") else {}
days=[]
for y in SEAS:
    d=dt.date(y,11,1)
    while d<=dt.date(y+1,4,30): days.append(d); d+=dt.timedelta(1)
d=dt.date(LAST+1,11,1)
while d<=TODAY-dt.timedelta(1): days.append(d); d+=dt.timedelta(1)
for i,d in enumerate(days):
    k=str(d)
    if k in out: continue
    u=f"https://mobility.api.opendatahub.com/v2/flat,node/MeteoStation/snow-level/{k}T05:00/{k}T05:10?"+urllib.parse.urlencode({"where":"mperiod.eq.600","select":"scode,mvalue","limit":-1})
    for t in range(5):
        try: r=json.load(urllib.request.urlopen(u,timeout=60)); break
        except Exception as e: print(k,e,file=sys.stderr); time.sleep(10*(t+1))
    else: continue
    out[k]={x["scode"]:x["mvalue"] for x in r["data"]}
    if i%50==0: json.dump(out,open("bz_data.json","w")); print(i,len(days),len(out[k]),flush=True)
    time.sleep(0.3)
json.dump(out,open("bz_data.json","w")); print("klart",len(out))
