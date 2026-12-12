import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import sys; sys.path.insert(0,".."); from daycalc import day as daystats, despike
import json,csv,glob,gzip,zipfile,io,datetime as dt,collections as C,os
D=dt.date; S={}   # id -> dict(name,country,lat,lon,alt,src,v={date:cm})
def add(i,**k): S.setdefault(i,dict(v={},**k))
def put(i,d,x):
    if x is None: return
    if d>=FIRST: S[i]["v"][d]=max(0.0,float(x))
# Schweiz
for c,col in (("smn","htoautd0"),("nime","hto000d0")):
    for r in csv.DictReader(open(f"ch/meta_{c}.csv",encoding="latin1"),delimiter=";"):
        a=r["station_abbr"]; i="CH"+c+a
        add(i,name=r["station_name"],country="CH",lat=float(r["station_coordinates_wgs84_lat"]),lon=float(r["station_coordinates_wgs84_lon"]),alt=float(r["station_height_masl"] or 0),src="MeteoSchweiz")
        for p in ("historical","recent"):
            f=f"ch/{c}_{a.lower()}_{p}.csv"
            if not os.path.exists(f): continue
            for x in csv.DictReader(open(f,encoding="latin1"),delimiter=";"):
                if x.get(col) not in(None,""):
                    dd,mm,yy=x["reference_timestamp"][:10].split("."); put(i,D(int(yy),int(mm),int(dd)),x[col])
# Österrike
m={s["id"]:s for s in json.load(open("at/at_meta.json"))}; a=json.load(open("at/at_sh.json")); T=[D.fromisoformat(t[:10]) for t in a.pop("_t")]
for sid,v in a.items():
    s=m[int(sid)]; i="AT"+sid; add(i,name=s["name"],country="AT",lat=s["lat"],lon=s["lon"],alt=s["altitude"],src="GeoSphere Austria")
    for d,x,y in zip(T,v["sh"],v["sh_manu"]): put(i,d,x if x is not None else (y if y is not None and y>=0 else None))
# Tyskland (Bayern)
for l in open("de/ids.txt"):
    p=l.split(); i="DE"+p[0]; add(i,name=" ".join(p[4:]),country="DE",lat=float(p[2]),lon=float(p[3]),alt=float(p[1]),src="DWD")
for f in glob.glob("de/*.zip"):
    z=zipfile.ZipFile(f); n=[x for x in z.namelist() if x.startswith("produkt")][0]
    for r in csv.DictReader(io.TextIOWrapper(z.open(n),encoding="latin1"),delimiter=";"):
        r={k.strip():v.strip() for k,v in r.items()}; i="DE"+r["STATIONS_ID"].zfill(5)
        if i in S and r["SH_TAG"]!="-999": d=r["MESS_DATUM"]; put(i,D(int(d[:4]),int(d[4:6]),int(d[6:])),r["SH_TAG"])
# Frankrike
for f in glob.glob("fr/*.gz"):
    for r in csv.DictReader(gzip.open(f,"rt",encoding="utf-8",errors="replace"),delimiter=";"):
        if r["NEIGETOT06"] in("",None) or r["AAAAMMJJ"]<FIRST8: continue
        i="FR"+r["NUM_POSTE"]; add(i,name=r["NOM_USUEL"].title(),country="FR",lat=float(r["LAT"]),lon=float(r["LON"]),alt=float(r["ALTI"] or 0),src="Météo-France")
        d=r["AAAAMMJJ"]; put(i,D(int(d[:4]),int(d[4:6]),int(d[6:])),r["NEIGETOT06"])
# Lombardiet
for s in json.load(open("it/lom_st.json")):
    add("ITL"+s["idsensore"],name=s["nomestazione"],country="IT",lat=float(s["lat"]),lon=float(s["lng"]),alt=float(s["quota"]),src="ARPA Lombardia")
for r in json.load(open("it/lom_data.json")):
    if r["valore"]!="-999" and r.get("stato")!="NA": put("ITL"+r["idsensore"],D.fromisoformat(r["data"][:10]),r["valore"])
# Sydtyrolen
if os.path.exists("it/bz_alt.json"):
    alt=json.load(open("it/bz_alt.json"))
    for s in json.load(open("it/bz_st.json"))["data"]:
        md=s["smetadata"]; add("ITB"+s["scode"],name=f'{md.get("name_it")} / {md.get("name_de")}',country="IT",lat=s["scoordinate"]["y"],lon=s["scoordinate"]["x"],alt=alt.get(s["scode"],0),src="Provincia autonoma di Bolzano (Open Data Hub)")
    for d,vals in json.load(open("it/bz_data.json")).items():
        for k,x in vals.items():
            if "ITB"+k in S and x is not None and x>-20: put("ITB"+k,D.fromisoformat(d),x)
# Trentino
T=json.load(open("it/tn.json"))
for x in T["st"]:
    add("ITT"+x["codice"],name=x["nome"].title(),country="IT",lat=x["lat"],lon=x["lon"],alt=float(x["quota"]),src="Meteotrentino")
for k,v in T["data"].items():
    for d,x in v.items(): put("ITT"+k,D.fromisoformat(d),x)
# Piemonte
P=json.load(open("it/pie.json"))
for x in P["st"]:
    p=x["fk_id_punto_misura_nivo"].split("/")[-2]
    add("ITP"+p,name=x["denominazione"].title(),country="IT",lat=x["latitudine_n_wgs84_d"],lon=x["longitudine_e_wgs84_d"],alt=float(x["quota_stazione"]),src="ARPA Piemonte")
for k,v in P["data"].items():
    for d,x in v.items(): put("ITP"+k,D.fromisoformat(d),x)
# Slovenien
if os.path.exists("si/si_data.json"):
    Z=json.load(open("si/si_st.json")); SD=json.load(open("si/si_data.json"))
    for k,x in Z.items(): add("SI"+k,name=x["name"],country="SI",lat=x["lat"],lon=x["lon"],alt=x["alt"],src="ARSO")
    for part in ("daily","now"):
        for k,v in SD[part].items():
            for t,x in sorted(v.items()): put("SI"+k,D.fromisoformat(t[:10]),x)
# Statistik som för Norden/Pyrenéerna
out={}
for i,s in S.items():
    v=despike(s.pop("v"))
    if not v or not(43.5<s["lat"]<48.2 and 5.0<s["lon"]<16.5): continue
    wk=C.defaultdict(lambda:C.defaultdict(list)); win=C.defaultdict(list); mon=C.defaultdict(lambda:C.defaultdict(list)); mx=C.defaultdict(float)
    for d,x in v.items():
        if d>=END: continue
        se=d.year if d.month>=7 else d.year-1; wk[d.isocalendar()[1]][se].append(x)
        if d.month in(11,12,1,2,3,4): win[se].append(x); mon[se][d.month].append(x); mx[se]=max(mx[se],x)
    good={a:b for a,b in win.items() if len(b)>=100}
    if len(good)<3: continue
    ld=max(v)
    s.update(seasons=sorted(good),mean=round(sum(sum(b)/len(b) for b in good.values())/len(good),1),
        max=round(sum(mx[a] for a in good)/len(good)),snowdays=round(sum(sum(x>=1 for x in b)/len(b)*181 for b in good.values())/len(good)),
        mon={m:round(sum(sum(mon[a][m])/len(mon[a][m]) for a in good if len(mon[a][m])>=20)/max(1,sum(len(mon[a][m])>=20 for a in good)),1) for m in (11,12,1,2,3,4)},
        avg={w:round(sum(sum(x)/len(x) for x in ss.values())/len(ss),1) for w,ss in wk.items()},day=daystats(v),last=(str(ld),v[ld]))
    out[i]=s
json.dump(out,open("alp_stations.json","w"),ensure_ascii=False)
print(len(out),"stationer",C.Counter(s["country"] for s in out.values()))
