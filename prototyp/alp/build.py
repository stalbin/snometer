import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,math,sys,collections as C
sys.path.insert(0,".."); from current_status import status
st=json.load(open("alp_stations.json")); R=json.load(open("wd_resorts.json"))
CC={"Q142":"FR","Q39":"CH","Q40":"AT","Q38":"IT","Q183":"DE","Q215":"SI","Q347":"LI"}
def alp(r):
    if r["cc"]=="Q142": return r["lat"]<46.45 and r["lon"]>5.6
    if r["cc"]=="Q38": return r["lat"]>45.4
    if r["cc"]=="Q39": return not(r["lat"]>46.9 and r["lon"]<7.3)
    return True
res={r["name"]:(CC[r["cc"]],r["lat"],r["lon"]) for r in R.values() if alp(r) and r["links"]>=2}
EXTRA={"Cortina d'Ampezzo":("IT",46.537,12.137),"Courmayeur":("IT",45.796,6.969),"Sestriere":("IT",44.958,6.879),"Bormio":("IT",46.468,10.372),
 "Livigno":("IT",46.538,10.135),"Madonna di Campiglio":("IT",46.229,10.827),"Canazei – Val di Fassa":("IT",46.477,11.770),"Passo del Tonale":("IT",46.262,10.582),
 "Aprica":("IT",46.153,10.152),"Bardonecchia":("IT",45.078,6.703),"Pila":("IT",45.700,7.310),"Obereggen":("IT",46.383,11.527),"Breuil-Cervinia":("IT",45.936,7.630),
 "Oberstdorf – Fellhorn/Kanzelwand":("DE",47.360,10.230),"Zugspitze":("DE",47.411,10.980),"Berchtesgaden – Jenner":("DE",47.578,13.022),"Oberjoch":("DE",47.517,10.405),"Spitzingsee":("DE",47.663,11.884),
 "Zermatt":("CH",46.020,7.749),"Saas-Fee":("CH",46.108,7.928),"Davos Klosters":("CH",46.802,9.836),"St. Moritz":("CH",46.498,9.839),"Wengen":("CH",46.606,7.922),
 "Grindelwald":("CH",46.624,8.041),"Mürren":("CH",46.559,7.892),"Adelboden":("CH",46.493,7.560),"Engelberg":("CH",46.820,8.407),"Laax":("CH",46.840,9.258),"Andermatt":("CH",46.636,8.594),
 "Chamonix-Mont-Blanc":("FR",45.924,6.869),"Les Arcs":("FR",45.572,6.829),"La Plagne":("FR",45.507,6.677),"Morzine":("FR",46.179,6.708),"Les Deux Alpes":("FR",45.010,6.124),"Serre Chevalier":("FR",44.946,6.556),
 "Ischgl":("AT",47.012,10.290),"Lech Zürs":("AT",47.208,10.142),"Sölden":("AT",46.966,11.007),"Obergurgl-Hochgurgl":("AT",46.870,11.027),"Mayrhofen":("AT",47.167,11.864),
 "Schladming – Planai":("AT",47.393,13.687),"Bad Gastein":("AT",47.115,13.134),"Zell am See – Schmittenhöhe":("AT",47.325,12.796),"Kitzbühel":("AT",47.446,12.392),
 "Flachau":("AT",47.344,13.392),"Obertauern":("AT",47.250,13.560),"Seefeld in Tirol":("AT",47.330,11.188),"Kaprun – Kitzsteinhorn":("AT",47.200,12.700),
 "Val Gardena – Selva":("IT",46.556,11.761),"Alta Badia – Corvara":("IT",46.550,11.874),"Garmisch-Partenkirchen":("DE",47.492,11.095)}
for k,v in EXTRA.items(): res.setdefault(k,v)
from st_names import BZ,BZ_EXTRA
for k,(la,lo,i,d) in BZ_EXTRA.items(): res.setdefault(k,("IT",la,lo)); BZ[k]=(i,d)
from st_names import AO,AO_EXTRA
for k,(la,lo,i,f) in AO_EXTRA.items(): res.setdefault(k,("IT",la,lo)); AO[k]=(i,f)
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
LAND={"SI":("Slovenien","Slovenia"),"LI":("Liechtenstein","Liechtenstein"),"FR":("Frankrike","Ranska"),"CH":("Schweiz","Sveitsi"),"AT":("Österrike","Itävalta"),"DE":("Tyskland","Saksa"),"IT":("Italien","Italia")}
out={}
for n,(cc,la,lo) in res.items():
    D=sorted(((km(la,lo,s["lat"],s["lon"]),k) for k,s in st.items() if s["last"][0]>=RECENT))
    hi=[(d,k) for d,k in D if 1200<=st[k]["alt"]<=2500 and d<=15]
    D=[(d,k) for d,k in D if st[k]["alt"]<=2500 or d<=2]
    d,k=(hi or D)[0]; s=st[k]; d=round(d)
    cur=status(*([s["last"][0],round(s["last"][1]),s["name"]]))
    if cur["state"]!="fresh":   # reserv: närmaste station inom 15 km med färskt värde (helst 1200–2500 m)
        F=[(dd,kk) for dd,kk in D if dd<=15 and status(st[kk]["last"][0],0,"")["state"]=="fresh"]
        F=[x for x in F if 1200<=st[x[1]]["alt"]<=2500] or F
        if F:
            dd,kk=F[0]; t=st[kk]; cur=status(t["last"][0],round(t["last"][1]),t["name"])
            cur.update(station_alt=t["alt"],station_dist=round(dd),other_station=True)
    r=dict(country=cc,lat=la,lon=lo,station=k,station_name=s["name"],station_alt=s["alt"],station_country=s["country"],dist=d,mean=s["mean"],max=s["max"],
           snowdays=s["snowdays"],mon=s["mon"],seasons=len(s["seasons"]),avg=s["avg"],day=s["day"],source=s["src"],current=cur,reliable=d<=10 and s["alt"]>=1200)
    if not r["reliable"] and d<=10:
        r["note"]={"sv":f"Osäkert värde. Mätstationen {s['name']} ligger i dalen på {s['alt']:.0f} m ö.h., {d} km bort. Uppe i backarna är snön oftast betydligt djupare.",
                   "fi":f"Epävarma arvo. Mittausasema {s['name']} sijaitsee laaksossa {s['alt']:.0f} m merenpinnan yläpuolella, {d} km:n päässä. Rinteillä lunta on yleensä selvästi enemmän."}
    elif not r["reliable"]:
        sv,fi=LAND[s["country"]]
        r["note"]={"sv":f"Osäkert värde. Närmaste mätstation med snödjup är {s['name']} i {sv}, {d} km bort på {s['alt']:.0f} m ö.h. Snödjupet i backarna kan vara ett annat.",
                   "fi":f"Epävarma arvo. Lähin lumensyvyyttä mittaava asema on {s['name']} ({fi}), {d} km:n päässä, {s['alt']:.0f} m merenpinnan yläpuolella. Rinteiden lumensyvyys voi olla toinen."}
    if n in AO: r["names"]={"it":AO[n][0],"fr":AO[n][1]}; r["search"]=sorted({n,*AO[n]})
    if n in BZ: r["names"]={"it":BZ[n][0],"de":BZ[n][1]}; r["search"]=sorted({n,*BZ[n]})
    if " / " in s["name"]: a,b=s["name"].split(" / ",1); r["station_names"]={"it":a,"de":b}
    out[n]=r
json.dump(out,open("alp_resorts.json","w"),ensure_ascii=False)
print(len(out),"skidorter;",sum(not r["reliable"] for r in out.values()),"osäkra")
print(C.Counter(r["current"]["state"] for r in out.values()))
print("osäkra per land",C.Counter(r["country"] for r in out.values() if not r["reliable"]))
