import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,math,datetime as dt,collections as C,sys
sys.path.insert(0,"..")
from current_status import status
from daycalc import day as daystats
import gzip,glob,csv
st=json.load(open("mf_stations.json"))
# Katalonien
meta={x["codi_estacio"]:x for x in json.load(open("cat_st.json"))}
vals=C.defaultdict(dict)
for x in json.load(open("cat_daily.json")):
    if x.get("valor") not in(None,""): vals[x["codi_estacio"]][dt.date.fromisoformat(x["data_lectura"][:10])]=float(x["valor"])
now={}
for x in json.load(open("cat_now.json")):
    k=x["codi_estacio"]; t=x["data_lectura"]
    if k not in now or t>now[k][0]: now[k]=(t,float(x["valor_lectura"]))
for k,v in vals.items():
    m=meta.get(k)
    if not m: continue
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list)
    for d,x in v.items():
        if d>=END: continue
        se=d.year if d.month>=7 else d.year-1; wk[d.isocalendar()[1]][se].append(x)
        if d.month in(11,12,1,2,3,4): win[se].append(x)
    good={a:b for a,b in win.items() if len(b)>=100}
    if len(good)<3: continue
    last=(now[k][0][:10],now[k][1]) if k in now else (str(max(v)),v[max(v)])
    st["CAT"+k]=dict(country="ES-CT",name=m["nom_estacio"],lat=float(m["latitud"]),lon=float(m["longitud"]),alt=float(m["altitud"]),seasons=sorted(good),
        mean=round(sum(sum(b)/len(b) for b in good.values())/len(good),1),avg={w:round(sum(sum(x)/len(x) for x in ss.values())/len(ss),1) for w,ss in wk.items()},last=last)
# dagvärden för franska stationer (Météo-France)
fr={k[2:] for k in st if k.startswith("FR")}; fv=C.defaultdict(dict)
for f in glob.glob("mf/*.gz"):
    for r in csv.DictReader(gzip.open(f,"rt",encoding="utf-8",errors="replace"),delimiter=";"):
        if r["NUM_POSTE"] in fr and r["NEIGETOT06"] not in("",None) and r["AAAAMMJJ"]>=FIRST8:
            fv["FR"+r["NUM_POSTE"]][dt.date(int(r["AAAAMMJJ"][:4]),int(r["AAAAMMJJ"][4:6]),int(r["AAAAMMJJ"][6:]))]=float(r["NEIGETOT06"])
for k in st:
    st[k]["day"]=daystats(fv[k] if k.startswith("FR") else vals[k[3:]])
json.dump(st,open("pyr_stations.json","w"),ensure_ascii=False)
print(len(st),"stationer totalt (FR+Katalonien)")
osm={}
for e in json.load(open("osm.json"))["elements"]:
    c=e["center"]; osm.setdefault(e["tags"]["name"],(c["lat"],c["lon"]))
CTRY=lambda la,lo,n: "AD" if n in("Grandvalira","Pal-Arinsal","Ordino-Arcalís") else ("ES" if any(w in n for w in("Estación","Estació","Astún","Baqueira","Port Ainé","Espot","Vallter","Tavascan")) else "FR")
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
out={}
for n,(la,lo) in osm.items():
    high={k:v for k,v in st.items() if v["alt"]>=1400}   # skidorter ligger högt: undvik dalstationer
    sid,s=min(high.items(),key=lambda kv:km(la,lo,kv[1]["lat"],kv[1]["lon"]))
    dist=round(km(la,lo,s["lat"],s["lon"]))
    r=dict(names={"sv":n,"fi":n},country=CTRY(la,lo,n),lat=la,lon=lo,station=sid,station_name=s["name"],station_alt=s["alt"],dist=dist,
           mean=s["mean"],seasons=len(s["seasons"]),avg=s["avg"],day=s["day"],source="Météo-France" if sid.startswith("FR") else "Meteocat (XEMA)")
    r["current"]=status(*s["last"],s["name"])
    out[n]=r
json.dump(out,open("pyr_resorts.json","w"),ensure_ascii=False)
g=lambda a,w:a.get(str(w),a.get(w,0))
for n,r in sorted(out.items(),key=lambda kv:kv[1]["lon"]):
    c=r["current"]; cur=f"{c['cm']:.0f} cm ({c['date']})" if c["state"]!="missing" else "saknas"
    print(f"{r['country']:2} {n[:34]:34} {r['station_name'][:24]:24}{r['dist']:3} km {r['station_alt']:5.0f} m  snitt {r['mean']:5.1f}  v52 {g(r['avg'],52):4.0f} v6 {g(r['avg'],6):4.0f} v10 {g(r['avg'],10):4.0f}  nu {cur}")
LAND={"FR":("Frankrike","Ranska"),"ES-CT":("Katalonien","Katalonia")}
for n,r in out.items():
    s=st[r["station"]]; r["reliable"]=r["dist"]<=10
    if not r["reliable"]:
        sv,fi=LAND[s["country"]]
        r["note"]={"sv":f"Osäkert värde. Närmaste mätstation med snödjup är {s['name']} i {sv}, {r['dist']} km bort på {s['alt']:.0f} m ö.h. Snödjupet i backarna kan vara ett annat.",
                   "fi":f"Epävarma arvo. Lähin lumensyvyyttä mittaava asema on {s['name']} ({fi}), {r['dist']} km:n päässä, {s['alt']:.0f} m merenpinnan yläpuolella. Rinteiden lumensyvyys voi olla toinen."}
json.dump(out,open("pyr_resorts.json","w"),ensure_ascii=False)
print(sum(not r["reliable"] for r in out.values()),"osäkra av",len(out)); print(out["Grandvalira"]["note"]["sv"])
