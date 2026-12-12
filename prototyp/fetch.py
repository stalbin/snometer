import json, urllib.request, os, sys
from concurrent.futures import ThreadPoolExecutor
D=os.path.dirname(os.path.abspath(__file__))
B="https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/8"
st=json.load(urllib.request.urlopen(B+".json"))["station"]
cut=1640995200000  # 2022-01-01: must have data into the period
st=[s for s in st if s["to"]>=cut and s["from"]<1656633600000]  # started before 2022-07
json.dump([{k:s[k] for k in("key","name","latitude","longitude","height","active")} for s in st],open(D+"/stations.json","w"),ensure_ascii=False)
def get(s):
    p=f"{D}/csv/{s['key']}.csv"
    if os.path.exists(p): return
    try:
        data=urllib.request.urlopen(f"{B}/station/{s['key']}/period/corrected-archive/data.csv",timeout=60).read()
        open(p,"wb").write(data)
    except Exception as e: print(s["key"],e,file=sys.stderr)
with ThreadPoolExecutor(6) as ex: list(ex.map(get,st))
print(len(st),"stationer")
