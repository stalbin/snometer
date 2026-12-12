import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,urllib.request,urllib.parse,datetime as dt,time,os
from concurrent.futures import ThreadPoolExecutor
out=json.load(open("bz_data.json"))
days=[]
for y in SEAS:
    d=dt.date(y,11,1)
    while d<=dt.date(y+1,4,30): days.append(str(d)); d+=dt.timedelta(1)
d=dt.date(LAST+1,11,1)
while d<=TODAY-dt.timedelta(1): days.append(str(d)); d+=dt.timedelta(1)
def get(k):
    u=f"https://mobility.api.opendatahub.com/v2/flat,node/MeteoStation/snow-level/{k}T05:00/{k}T05:10?"+urllib.parse.urlencode({"where":"mperiod.eq.600","select":"scode,mvalue","limit":-1})
    for t in range(5):
        try: return k,{x["scode"]:x["mvalue"] for x in json.load(urllib.request.urlopen(u,timeout=60))["data"]}
        except Exception as e: time.sleep(5*(t+1))
    return k,None
with ThreadPoolExecutor(6) as ex:
    for k,v in ex.map(get,[k for k in days if k not in out]):
        if v is not None: out[k]=v
json.dump(out,open("bz_data.json","w")); print("klart",len(out),len(days))
