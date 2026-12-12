import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,urllib.request,sys,time
B="https://dataset.api.hub.geosphere.at/v1/station/historical/klima-v2-1d"
m=json.load(urllib.request.urlopen(B+"/metadata",timeout=60))
S=[s for s in m["stations"] if s["is_active"] and s["valid_from"]<str(FIRST)[:7]]
json.dump(S,open("at_meta.json","w"))
print(len(S),"aktiva stationer")
out={}
for i in range(0,len(S),40):
    ids=",".join(str(s["id"]) for s in S[i:i+40])
    u=f"{B}?parameters=sh,sh_manu&station_ids={ids}&start={FIRST}T00:00&end={TODAY}T00:00&output_format=geojson"
    for t in range(3):
        try: d=json.load(urllib.request.urlopen(u,timeout=300)); break
        except Exception as e: print("fel",e,file=sys.stderr); time.sleep(5)
    else: continue
    for f in d["features"]:
        p=f["properties"]["parameters"]; out[f["properties"]["station"]]=dict(sh=p["sh"]["data"],sh_manu=p["sh_manu"]["data"])
    out["_t"]=d["timestamps"]
    print(i,len(out),flush=True)
json.dump(out,open("at_sh.json","w"))
