import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,re,math,urllib.request
BAD=re.compile(r"hyppyri|ski jumping|stadion|Skidskytte|Lasten|ulkoilu|^Hiihtokeskus$|Pyhätunturi - Luosto|Luoteis-Himos",re.I)
ski={}
for e in json.load(open("ski_osm_fi.json"))["elements"]:
    n=e["tags"]["name"]; c=e.get("center") or {"lat":e.get("lat"),"lon":e.get("lon")}
    if not BAD.search(n): ski[n]=dict(name=n,lat=c["lat"],lon=c["lon"])
ski["Iso-Syöte"]=dict(name="Iso-Syöte",lat=65.612,lon=27.578)
ski["Kilpisjärvi"]=dict(name="Kilpisjärvi",lat=69.045,lon=20.800)
ski["Kontiolahden ampumahiihtokeskus"]=dict(name="Kontiolahden ampumahiihtokeskus",lat=62.7201,lon=29.8150)
fi=json.load(open("weekly_fi.json"))
# dagens värde: senaste dygnsvärde per station
t=urllib.request.urlopen("https://opendata.fmi.fi/wfs?service=WFS&version=2.0.0&request=getFeature&storedquery_id=fmi::observations::weather::daily::simple&bbox=19,59,32,71&parameters=snow&starttime="+str(TODAY-dt.timedelta(2))+"T00:00:00Z").read().decode()
today={}
for m in re.finditer(r"<gml:pos>([^<]*)</gml:pos>.*?<BsWfs:Time>([^<]*)</BsWfs:Time>.*?<BsWfs:ParameterValue>([^<]*)<",t,re.S):
    la,lo=map(float,m.group(1).split())
    if m.group(3)!="NaN": today[f"{round(la,3)},{round(lo,3)}"]=(m.group(2)[:10],max(float(m.group(3)),0))
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
out={}
for k,p in ski.items():
    sid,s=min(fi.items(),key=lambda kv:km(p["lat"],p["lon"],kv[1]["lat"],kv[1]["lon"]))
    out[k]=dict(p,source=f"FMI {s['name']}",station=sid,dist=round(km(p["lat"],p["lon"],s["lat"],s["lon"])),mean=s["mean"],avg=s["avg"],day=s["day"],today=today.get(sid))
json.dump(out,open("weekly_fi_ski.json","w"),ensure_ascii=False)
print(len(out),"finska skidorter;",sum(r["dist"]<=15 for r in out.values()),"inom 15 km,",sum(r["dist"]>30 for r in out.values()),"över 30 km")
for r in sorted(out.values(),key=lambda r:-r["mean"]):
    a=r["avg"]; g=lambda w:a.get(str(w),a.get(w,0))
    print(f"  {r['name'][:34]:34} {r['source'][:30]:30}{r['dist']:3} km  snitt {r['mean']:5.1f}  v50 {g(50):3.0f} v8 {g(8):3.0f} v14 {g(14):3.0f}  i dag {r['today'][1] if r['today'] else '-'}")
