# Exporterar alla orter till en kompakt datafil för den klickbara skissen
import json,re,urllib.request,datetime as dt
from concurrent.futures import ThreadPoolExecutor
from current_status import status
from daycalc import TODAY,period_label
L=json.load
def enc(day): return {y:",".join("" if x is None else str(x) for x in v) for y,v in day["seasons"].items()}
P=[]
def add(name,names,country,group,typ,lat,lon,st,cur,day,rel=True,note=None,search=None,model=False,nk=None):
    if not day or not day["seasons"]: return
    s={name,*(names or {}).values(),*(search or [])}
    P.append(dict(n=name,ns=names or {"sv":name,"fi":name},c=country,g=group,t=typ,la=round(float(lat),4),lo=round(float(lon),4) if lon is not None else None,
        st=st,cur=cur,d=enc(day),r=bool(rel),note=note,nk=nk,q=sorted(s),m=model))
# --- SMHI: dagens värde per station
res=L(open("result.json")); smhi=L(open("weekly.json"))
need={*smhi,*[r["station"] for r in L(open("weekly_se_ski.json")).values() if "station" in r],*[r["station"] for r in L(open("ski_se_south.json")).values()]}
def latest(k):
    try:
        j=L(urllib.request.urlopen(f"https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/8/station/{k}/period/latest-day/data.json",timeout=60))
        v=j.get("value") or []
        if v: x=v[-1]; return k,(dt.datetime.fromtimestamp(x["date"]/1000).date().isoformat(),round(float(x["value"])*100))
    except Exception: pass
    return k,None
with ThreadPoolExecutor(8) as ex: smhi_now=dict(ex.map(latest,need))
def scur(k,name): t=smhi_now.get(k); return status(t[0],t[1],name) if t else status()
for k,r in smhi.items():
    m=res.get(k,{}); add(r["name"],None,"SE","Norden","ort",r["lat"],m.get("lon"),dict(name=r["name"],dist=0,alt=round(float(m.get("h",0))),src="SMHI"),scur(k,r["name"]),r["day"])
for k,r in L(open("weekly_se_ski.json")).items():
    if r["source"]=="NVE-modell": add(r["name"],None,"SE","Norden","skidort",r["lat"],r["lon"],dict(name="seNorge-modellen",dist=0,alt=r["alt"],src="NVE (modell)"),status(TODAY.isoformat(),round(r["today"]),"NVE-modellen"),r["day"])
    else: add(r["name"],None,"SE","Norden","skidort",r["lat"],r["lon"],dict(name=r["source"][5:],dist=r["dist"],alt=round(float(r["stationalt"])),src="SMHI"),scur(r["station"],r["source"][5:]),r["day"])
for k,r in L(open("ski_se_south.json")).items():
    add(r["name"],r["names"],"SE","Norden","skidort",r["lat"],r["lon"],dict(name=r["source"][5:],dist=r["dist"],alt=round(float(r["stationalt"])),src="SMHI"),scur(r["station"],r["source"][5:]),r["day"],note=r["note"],nk=dict(k="art",st=r["source"][5:],km=r["dist"]))
# --- Finland
t=urllib.request.urlopen(f"https://opendata.fmi.fi/wfs?service=WFS&version=2.0.0&request=getFeature&storedquery_id=fmi::observations::weather::daily::simple&bbox=19,59,32,71&parameters=snow&starttime={TODAY-dt.timedelta(3)}T00:00:00Z",timeout=120).read().decode()
fnow={}
for m in re.finditer(r"<gml:pos>([^<]*)</gml:pos>.*?<BsWfs:Time>([^<]*)</BsWfs:Time>.*?<BsWfs:ParameterValue>([^<]*)<",t,re.S):
    la,lo=map(float,m.group(1).split())
    if m.group(3)!="NaN": fnow[f"{round(la,3)},{round(lo,3)}"]=(m.group(2)[:10],round(max(float(m.group(3)),0)))
fi=L(open("weekly_fi.json"))
def fcur(k,nm): t=fnow.get(k); return status(t[0],t[1],nm) if t else status()
for k,r in fi.items():
    add(r["names"]["sv"],r["names"],"FI","Norden","ort",r["lat"],r["lon"],dict(name=r["names"]["sv"],names=r["names"],dist=0,alt=None,src="FMI"),fcur(k,r["names"]["sv"]),r["day"])
for k,r in L(open("weekly_fi_ski.json")).items():
    nm=r.get("names") or {"sv":r["name"],"fi":r["name"]}; sn=r.get("station_names") or {"sv":r["source"][4:],"fi":r["source"][4:]}
    add(nm["sv"],nm,"FI","Norden","skidort",r["lat"],r["lon"],dict(name=sn["sv"],names=sn,dist=r["dist"],alt=None,src="FMI"),fcur(r["station"],sn["sv"]),r["day"],search=[r["name"]])
# --- Norge (NVE-modell)
for f,typ in (("weekly_no.json","ort"),("weekly_no_ski.json","skidort")):
    for k,r in L(open(f)).items():
        add(r["name"],None,"NO","Norden",typ,r["lat"],r["lon"],dict(name="seNorge-modellen",dist=0,alt=r["alt"],src="NVE (modell)"),status(r["todaydate"],round(r["today"]),"NVE-modellen"),r["day"],search=[r.get("kommune","")])
for k,r in L(open("worldcup.json")).items():
    if r["source"]=="NVE-modell": st=dict(name="seNorge-modellen",dist=0,alt=r["alt"],src="NVE (modell)"); cur=status(TODAY.isoformat(),round(r["today"]),"NVE-modellen")
    elif r["source"].startswith("SMHI"): st=dict(name=r["source"][5:],dist=r["dist"],alt=None,src="SMHI"); cur=scur(r["station"],r["source"][5:])
    else: st=dict(name=r["source"][4:],names=r.get("station_names"),dist=r["dist"],alt=None,src="FMI"); cur=fcur(r["station"],r["source"][4:])
    add(r["names"]["sv"],r["names"],r["country"],"Norden","skidort",r["lat"],r["lon"],st,cur,r["day"],search=[k])
# --- Karpaterna, Kaukasus, Pyrenéerna, Alperna, Estland
for k,r in L(open("carp/carp_resorts.json")).items():
    add(k,r["names"],r["country"],"Karpaterna",r["type"],r["lat"],r["lon"],dict(name=r["station_name"],dist=r["dist"],alt=round(r["station_alt"]),src={"PL":"IMGW","CZ":"ČHMÚ","SK":"SHMÚ"}[r["station_country"]]),r["current"],r["day"],r["reliable"],r.get("note"),nk=(dict(k="sk",st=r["station_name"],cc=r["station_country"],km=r["dist"],alt=round(r["station_alt"]),n=r["seasons"],low=r["station_alt"]<900) if r.get("note") else None))
for k,r in L(open("kauk/kauk_model.json")).items():
    add(k,r["names"],r["country"],"Kaukasus","skidort",r["lat"],r["lon"],dict(name="ERA5-Land (modell)",dist=0,alt=round(r["model_elev"]),src="ERA5-Land via Open-Meteo"),r["current"],r["day"],False,r.get("note"),model=True,nk=dict(k="model",alt=round(r["model_elev"])))
for k,r in L(open("pyr/pyr_resorts.json")).items():
    add(k,r["names"],r["country"],"Pyrenéerna","skidort",r["lat"],r["lon"],dict(name=r["station_name"],dist=r["dist"],alt=round(r["station_alt"]),src=r["source"]),r["current"],r["day"],r["reliable"],r.get("note"),nk=(None if r["reliable"] else dict(k="far" if r["dist"]>10 else "valley",st=r["station_name"],cc="FR" if r["station"].startswith("FR") else "ES",km=r["dist"],alt=round(r["station_alt"]))))
for k,r in L(open("alp/alp_resorts.json")).items():
    nm=r.get("names"); disp=k
    names={"sv":k,"fi":k,**(nm or {})}
    add(disp,names,r["country"],"Alperna","skidort",r["lat"],r["lon"],dict(name=r["station_name"],names=r.get("station_names"),dist=r["dist"],alt=round(r["station_alt"]),src=r["source"]),r["current"],r["day"],r["reliable"],r.get("note"),search=r.get("search"),nk=(None if r["reliable"] else dict(k="far" if r["dist"]>10 else "valley",st=r["station_name"],cc=r["station_country"],km=r["dist"],alt=round(r["station_alt"]))))
for k,r in L(open("ee/otepaa.json")).items():
    add(k,r["names"],"EE","Baltikum","skidort",r["lat"],r["lon"],dict(name=r["station_name"],dist=r["dist"],alt=r["stationalt"],src="NOAA GHCN-Daily"),r["current"],r["day"],False,r["note"],nk=dict(k="art_far",st=r["station_name"],km=r["dist"],n=len(r["seasons"]),tot=5))
# stationer som saknas i FMI:s stationslista (nedlagda) har inget namn – tas inte med
P=[p for p in P if p["n"]!="?" and (p.get("st") or {}).get("name")!="?"]
# AEMET: dagens snödjup vid skidorter i spanska Pyrenéerna (bara dagsvärde, ingen historik i API:t)
import math as _m,os as _os
from current_status import status as _status
AE_NAMES={"9677":"Port Ainé – L'Orri","9988B":"Cap de Vaqueira","9590D":"Cap de Rec","9839V":"Cerler – Cogulla","9195C":"Astún – La Raca","9445L":"Formigal – Sarrios","9451F":"Panticosa – Petrosos","9814I":"Torla-Ordesa – El Cebollar"}
def _km(a,b,c,d): return 6371*_m.acos(min(1,_m.sin(_m.radians(a))*_m.sin(_m.radians(c))+_m.cos(_m.radians(a))*_m.cos(_m.radians(c))*_m.cos(_m.radians(b-d))))
if _os.path.exists("aemet_now.json"):
    AE=json.load(open("aemet_now.json")); nae=0
    for p in P:
        if p["g"]!="Pyrenéerna" or p["t"]!="skidort": continue
        d,k=min((_km(p["la"],p["lo"],v["lat"],v["lon"]),k) for k,v in AE.items())
        hist=(p.get("st") or {}).get("dist") or 99
        if d>5 or (d>=hist and p["cur"].get("state")=="fresh"): continue
        v=AE[k]; c=_status(v["date"],v["cm"],AE_NAMES.get(k,v["name"])+" (AEMET)")
        if c["state"]=="missing": continue
        c.update(other_station=True,station_dist=max(1,round(d)),station_alt=v["alt"]); c.pop("text",None); p["cur"]=c; nae+=1
    print("AEMET ger dagens värde för",nae,"skidorter")
out=dict(today=TODAY.isoformat(),period=period_label(),places=P)
json.dump(out,open("../skiss/data.json","w"),ensure_ascii=False,separators=(",",":"))
import os,collections as C
print(len(P),"orter,",os.path.getsize("../skiss/data.json")//1024,"kB",C.Counter(p["g"] for p in P),C.Counter(p["cur"]["state"] for p in P))
