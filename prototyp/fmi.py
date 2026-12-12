import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import urllib.request,re,os,json,datetime as dt,collections as C,statistics as S
W="https://opendata.fmi.fi/wfs?service=WFS&version=2.0.0&request=getFeature&"
# stationsnamn per koordinat
x=open("fmi_st.xml",encoding="utf-8").read()
names={}
for blk in x.split("<ef:EnvironmentalMonitoringFacility")[1:]:
    n=re.search(r'locationcode/name">([^<]*)',blk); p=re.search(r'<gml:pos>([^<]*)',blk)
    if n and p:
        la,lo=map(float,p.group(1).split()[:2]); names[(round(la,3),round(lo,3))]=n.group(1)
vals=C.defaultdict(dict)
for y in SEAS:
    for a,b in [(f"{y}-07-01",f"{y}-12-31"),(f"{y+1}-01-01",f"{y+1}-06-30")]:
        f=f"fmi/{a}.xml"
        if not os.path.exists(f):
            urllib.request.urlretrieve(W+f"storedquery_id=fmi::observations::weather::daily::simple&bbox=19,59,32,71&parameters=snow&starttime={a}T00:00:00Z&endtime={b}T00:00:00Z",f)
        for m in re.finditer(r"<gml:pos>([^<]*)</gml:pos>.*?<BsWfs:Time>([^<]*)</BsWfs:Time>.*?<BsWfs:ParameterValue>([^<]*)<",open(f).read(),re.S):
            la,lo=map(float,m.group(1).split()); v=m.group(3)
            if v=="NaN": continue
            v=max(float(v),0.0)  # -1 = ingen snö
            vals[(round(la,3),round(lo,3))][dt.date.fromisoformat(m.group(2)[:10])]=v
out={}
for k,d in vals.items():
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list)
    for day,v in d.items():
        s=day.year if day.month>=7 else day.year-1
        wk[day.isocalendar()[1]][s].append(v)
        if day.month in(11,12,1,2,3,4): win[s].append(v)
    avg={w:round(S.mean(S.mean(v) for v in ss.values()),1) for w,ss in wk.items() if len(ss)>=3}
    good=[S.mean(v) for v in win.values() if len(v)>=145]
    if len([w for w in avg if w>=44 or w<=17])>=20 and len(good)>=4:
        out[f"{k[0]},{k[1]}"]=dict(name=names.get(k,"?"),lat=k[0],lon=k[1],avg=avg,day=daystats(d),mean=round(S.mean(good),1))
print(len(vals),"platser med data,",len(out),"med fullständiga serier;",sum(v["name"]=="?" for v in out.values()),"utan namn")
def reg(l): return "Södra Finland (<61,5)" if l<61.5 else "Mellersta (61,5–64)" if l<64 else "Norra (64–66,5)" if l<66.5 else "Lappland (>66,5)"
G=C.defaultdict(list)
for r in out.values(): G[reg(r["lat"])].append(r["mean"])
for g in ["Södra Finland (<61,5)","Mellersta (61,5–64)","Norra (64–66,5)","Lappland (>66,5)"]: print(f"{g:24}{len(G[g]):4} st  {S.mean(G[g]):5.1f} cm")
print(f"{'Hela Finland':24}{len(out):4} st  {S.mean(r['mean'] for r in out.values()):5.1f} cm")
for n in ["Helsinki Kaisaniemi","Tampere","Jyväskylä","Kuopio","Oulu","Rovaniemi","Sodankylä","Kilpisjärvi","Utsjoki","Inari"]:
    for r in out.values():
        if r["name"].startswith(n): print(f"  {r['name']:34}{r['mean']:5.1f} cm  "+" ".join(f"v{w}:{r['avg'].get(w,'-')}" for w in [50,2,8,14])); break
json.dump(out,open("weekly_fi.json","w"),ensure_ascii=False)
