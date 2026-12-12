import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import sys; sys.path.insert(0,".."); from daycalc import day as daystats
import csv,json,glob,os,datetime as dt,collections as C,io
st={}  # id -> dict(country,name,lat,lon,alt,vals{date:cm})
# --- Polen (IMGW) ---
meteo={x["kod_stacji"]:x for x in json.load(open("imgw_meteo.json"))}
SYN={"349190600":(49.807,19.001,396),"349190625":(49.294,19.960,855),"349190650":(49.232,19.982,1991),"349190660":(49.627,20.689,292),"349190670":(49.707,21.769,327),"349190690":(49.466,22.342,420)}
for f in glob.glob("imgw/x/k_d_[0-9]*.csv")+glob.glob("imgw/x/s_d_[0-9]*.csv"):
    for r in csv.reader(io.StringIO(open(f,encoding="cp1250").read())):
        if len(r)<18: continue
        code=r[0].strip(); 
        try: d=dt.date(int(r[2]),int(r[3]),int(r[4]))
        except: continue
        v,w=r[16].strip(),r[17].strip()
        if w=="8": continue
        try: val=float(v) if v else 0.0
        except: continue
        if w=="9": val=0.0
        s=st.setdefault("PL"+code,dict(country="PL",name=r[1].strip().title(),vals={}))
        s["vals"][d]=val
for k,s in list(st.items()):
    code=k[2:]
    if code in SYN: s["lat"],s["lon"],s["alt"]=SYN[code]
    elif code in meteo: m=meteo[code]; s["lat"],s["lon"],s["alt"]=float(m["lat"]),float(m["lon"]),float(m["wysokosc_npm"] or 0)
# --- Tjeckien (ČHMÚ) ---
meta={x["WSI"]:x for x in csv.DictReader(open("chmi_meta1.csv")) if x["END_DATE"].startswith("3999")}
for f in glob.glob("chmi/*.csv"):
    w=os.path.basename(f)[:-4]; m=meta[w]
    s=st.setdefault("CZ"+w,dict(country="CZ",name=m["FULL_NAME"].replace("  "," – "),lat=float(m["GEOGR2"]),lon=float(m["GEOGR1"]),alt=float(m["ELEVATION"]),vals={}))
    for r in csv.DictReader(open(f)):
        if r["DT"]>=str(FIRST)[:7] and r["VALUE"]!="": s["vals"][dt.date.fromisoformat(r["DT"][:10])]=float(r["VALUE"])
    for g in glob.glob(f"chmi_recent/{w}-*.json"):
        try: v=json.load(open(g))["data"]["data"]["values"]
        except: continue
        for x in v:
            if x[1]=="SCE" and x[4] not in (None,""): s["vals"][dt.date.fromisoformat(x[3][:10])]=float(x[4])
# --- Slovakien (SHMÚ) ---
co=json.load(open("shmu_coords.json"))
for f in glob.glob("shmu/*.json"):
    for x in json.load(open(f))["data"]:
        k=str(x["ind_kli"])
        if k not in co: continue
        sp=x.get("sneh_pokr")
        if sp is not None and sp<0: continue          # -1 = ej mätt
        sp=0.0 if (sp is None or sp>=990) else sp      # tomt = ingen snö, 995/999 = fläckvis/spår
        n,la,lo,al=co[k]; al=float(str(al).replace("+",""))
        s=st.setdefault("SK"+k,dict(country="SK",name=n.title(),lat=la,lon=lo,alt=al,vals={}))
        s["vals"][dt.date.fromisoformat(x["datum"][:10])]=float(sp)
# filtrera till Karpaterområdet och beräkna
out={}
for k,s in st.items():
    if "lat" not in s or not(48.6<=s["lat"]<=49.95 and 17.9<=s["lon"]<=22.9): continue
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list)
    for d,v in s["vals"].items():
        if not(FIRST<=d<END) or v>900: continue
        se=d.year if d.month>=7 else d.year-1
        wk[d.isocalendar()[1]][se].append(v)
        if d.month in(11,12,1,2,3,4): win[se].append(v)
    good={se:S for se,S in win.items() if len(S)>=100}
    if not good: continue
    out[k]=dict(country=s["country"],name=s["name"],lat=s["lat"],lon=s["lon"],alt=s["alt"],seasons=sorted(good),day=daystats({d:v for d,v in s["vals"].items() if v<=900}),
        avg={w:round(sum(sum(v)/len(v) for v in ss.values())/len(ss),1) for w,ss in wk.items()},
        mean=round(sum(sum(v)/len(v) for v in good.values())/len(good),1),last=(str(max(s["vals"])),s["vals"][max(s["vals"])]))
json.dump(out,open("carp_stations.json","w"),ensure_ascii=False)
c=C.Counter(v["country"] for v in out.values()); print(dict(c))
for k in ["PL349190625","PL349190650"]: v=out.get(k); print(v and (v["name"],v["alt"],v["mean"],v["seasons"],v["last"]))
print("SK:",sorted(((v["name"],v["alt"],v["mean"],len(v["seasons"])) for v in out.values() if v["country"]=="SK"),key=lambda t:-t[2])[:12])
