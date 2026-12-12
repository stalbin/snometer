import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,re,urllib.request,datetime as dt
from concurrent.futures import ThreadPoolExecutor
S=json.load(open("si_st.json")); B=dt.datetime(1800,1,1)
def get(i,group,d1,d2,typ):
    u=f"https://meteo.arso.gov.si/webmet/archive/data.xml?lang=si&vars=88&group={group}&type={typ}&id={i}&d1={d1}&d2={d2}"
    for t in range(3):
        try: x=urllib.request.urlopen(u,timeout=120).read().decode(); break
        except Exception: x=""
    return {str(B+dt.timedelta(minutes=int(k))):float(v) for k,v in re.findall(r'_(\d+):\{p0:"([\d.]+)"',x)}
with ThreadPoolExecutor(6) as ex:
    daily=dict(zip(S,ex.map(lambda i:get(i,"dailyData0",str(FIRST),str(TODAY-dt.timedelta(1)),"daily"),S)))
    auto=[i for i in S if S[i]["type"]=="4"]
    now=dict(zip(auto,ex.map(lambda i:get(i,"halfhourlyData0",str(TODAY-dt.timedelta(4)),str(TODAY),"halfhourly"),auto)))
json.dump(dict(daily=daily,now=now),open("si_data.json","w"))
print(sum(len(v)>0 for v in daily.values()),"med dagsdata;",sum(len(v)>0 for v in now.values()),"med aktuella av",len(auto))
