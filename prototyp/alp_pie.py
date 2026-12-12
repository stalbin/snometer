import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,urllib.request,math,sys,time
from concurrent.futures import ThreadPoolExecutor
B="https://utility.arpa.piemonte.it/meteoidro/"
P=json.load(open("pie.json")); st=P["st"]; data=P["data"]
def J(u):
    for t in range(4):
        try: return json.load(urllib.request.urlopen(u,timeout=400))
        except Exception as e: print("fel",u[-60:],e,file=sys.stderr,flush=True); time.sleep(5)
def get(s):
    p=s["fk_id_punto_misura_nivo"].split("/")[-2]
    if len(data.get(p,{}))>300 and min(data[p])<str(FIRST+dt.timedelta(31)): return p,data[p]
    u=f"{B}dati_giornalieri_nivo/?format=json&fk_id_punto_misura_nivo={p}&limit=1000"
    c=J(u+"&page=1")
    if not c: return p,{}
    ps=len(c["results"]) or 366; n=math.ceil(c["count"]/ps); out={}
    for pg in range(max(1,n-6),n+1):
        d=J(f"{u}&page={pg}") or {"results":[]}
        for r in d["results"]:
            if r["data"]>=str(FIRST) and r["hs"] is not None: out[r["data"]]=r["hs"]
    return p,out
with ThreadPoolExecutor(3) as ex: data=dict(ex.map(get,st))
json.dump(dict(st=st,data=data),open("pie.json","w"),ensure_ascii=False)
print(sum(len(v)>300 for v in data.values()),"med data av",len(st))
