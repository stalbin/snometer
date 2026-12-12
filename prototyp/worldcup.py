import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
from daycalc import day as daystats
import json,math,re,urllib.request,urllib.error,datetime as dt,collections as C,statistics as S
exec(open("nve.py").read().split("P={")[0])
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
def nve(la,lo):
    x,y=utm33(la,lo)
    try: d=json.load(urllib.request.urlopen(f"https://gts.nve.no/api/GridTimeSeries/{x}/{y}/{FIRST}/{TODAY}/sd.json",timeout=60))
    except urllib.error.HTTPError: return None
    s=FIRST; v={s+dt.timedelta(i):a for i,a in enumerate(d["Data"]) if a!=d["NoDataValue"]}
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list)
    for t,a in v.items():
        if t>=END: continue
        se=t.year if t.month>=7 else t.year-1; wk[t.isocalendar()[1]][se].append(a)
        if t.month in(11,12,1,2,3,4): win[se].append(a)
    return dict(source="NVE-modell",alt=d["Altitude"],day=daystats(v),avg={w:round(S.mean(S.mean(x) for x in ss.values()),1) for w,ss in wk.items()},
                mean=round(S.mean(S.mean(x) for x in win.values()),1),today=v[max(v)])
V={ # nyckel: (land, lat, lon, sv-namn, fi-namn)
 "Holmenkollen":("NO",59.9649,10.6725,"Holmenkollen (Oslo)","Holmenkollen (Oslo)"),
 "Granåsen":("NO",63.3753,10.3108,"Granåsen (Trondheim)","Granåsen (Trondheim)"),
 "Birkebeineren":("NO",61.1359,10.5069,"Birkebeineren (Lillehammer)","Birkebeineren (Lillehammer)"),
 "Östersund":("SE",63.1909,14.6591,"Östersunds skidstadion","Östersundin hiihtostadion"),
 "Falun Lugnet":("SE",60.6217,15.6570,"Lugnet (Falun)","Lugnet (Falun)"),
 "Lahti":("FI",60.9836,25.6297,"Lahtis skidstadion","Lahden hiihtostadion"),
}
res=json.load(open("result.json")); smhi=json.load(open("weekly.json")); fi=json.load(open("weekly_fi.json"))
out={}
for k,(c,la,lo,sv,fn) in V.items():
    r=None
    if c in("NO","SE"): r=nve(la,lo)
    if r is None and c=="SE":
        sid,s=min(((a,b) for a,b in res.items() if a in smhi),key=lambda kv:km(la,lo,kv[1]["lat"],kv[1]["lon"]))
        r=dict(source=f"SMHI {s['name']}",station=sid,dist=round(km(la,lo,s["lat"],s["lon"])),mean=round(s["mean"],1),avg=smhi[sid]["avg"],day=smhi[sid]["day"])
    if c=="FI":
        sid,s=min(fi.items(),key=lambda kv:km(la,lo,kv[1]["lat"],kv[1]["lon"]))
        sk=json.load(open("weekly_fi_ski.json"))
        tod=next((x["today"] for x in sk.values() if x["station"]==sid),None)
        r=dict(source=f"FMI {s['name']}",station=sid,station_names=s["names"],dist=round(km(la,lo,s["lat"],s["lon"])),mean=s["mean"],avg=s["avg"],day=s["day"],today=tod)
    out[k]=dict(country=c,lat=la,lon=lo,names={"sv":sv,"fi":fn},**r)
    a=r["avg"]; g=lambda w:a.get(w,a.get(str(w),0))
    t=r.get("today"); t=t[1] if isinstance(t,list) else t
    print(f"{sv:30}{c}  {r['source']:28}{str(r.get('dist','')):>4}  snitt {r['mean']:5.1f}  v50 {g(50):3.0f} v2 {g(2):3.0f} v8 {g(8):3.0f} v12 {g(12):3.0f}  i dag {t if t is not None else '-'}")
json.dump(out,open("worldcup.json","w"),ensure_ascii=False)
