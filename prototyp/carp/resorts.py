import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import sys; sys.path.insert(0,".."); from daycalc import day as daystats
import json,math
osm={}
for e in json.load(open("../carp_osm.json"))["elements"]:
    c=e.get("center")
    if c: osm.setdefault(e["tags"]["name"].strip(),(c["lat"],c["lon"]))
# OSM-namn -> (visningsnamn, land, område)
R={"Kasprowy Wierch":("Kasprowy Wierch (Zakopane)","PL","Tatra"),"Centrum Szkoleń Narciarskich NOSAL":("Nosal (Zakopane)","PL","Tatra"),
"Polana Szymoszkowa":("Polana Szymoszkowa (Zakopane)","PL","Tatra"),"Harenda":("Harenda (Zakopane)","PL","Tatra"),
"Stacja Narciarska Kotelnica Białczańska":("Kotelnica Białczańska","PL","Tatra"),"Stacja Narciarska Kaniówka":("Kaniówka (Białka Tatrzańska)","PL","Tatra"),
"Bania Ski":("Bania (Białka Tatrzańska)","PL","Tatra"),"Jurgów Ski":("Jurgów","PL","Tatra"),"Grapa SKI Czarna Góra":("Czarna Góra","PL","Tatra"),
"Witów-Ski":("Witów","PL","Tatra"),"Rusiń-Ski":("Rusiń-Ski (Bukowina Tatrzańska)","PL","Tatra"),
"Czorsztyn – Ski Kluszkowce":("Czorsztyn-Kluszkowce","PL","Pieniny"),"Arena narciarska Jaworki Homole":("Jaworki Homole","PL","Pieniny"),
"Jaworzyna Krynicka":("Jaworzyna Krynicka","PL","Beskid Sądecki"),"Słotwiny Arena":("Słotwiny (Krynica)","PL","Beskid Sądecki"),
"Dwie Doliny Muszyna-Wierchomla":("Wierchomla","PL","Beskid Sądecki"),"Szczyrk Mountain Resort":("Szczyrk Mountain Resort","PL","Beskid Śląski"),
"COS Szczyrk":("COS Szczyrk","PL","Beskid Śląski"),"Soszów":("Soszów (Wisła)","PL","Beskid Śląski"),"Czantoria":("Czantoria (Ustroń)","PL","Beskid Śląski"),
"Kompleks Pilsko-Jontek":("Pilsko (Korbielów)","PL","Beskid Żywiecki"),"Zwardoń Ski":("Zwardoń","PL","Beskid Żywiecki"),
"Arłamów":("Arłamów","PL","Bieszczady"),"Kiczera Ski":("Kiczera (Ustrzyki Dolne)","PL","Bieszczady"),
"Vysoké Tatry - Tatranská Lomnica":("Tatranská Lomnica","SK","Höga Tatra"),"Štrbské Pleso":("Štrbské Pleso","SK","Höga Tatra"),
"Greguška Ski – Pod lesom":("Starý Smokovec – Pod lesom","SK","Höga Tatra"),"Bachledova dolina":("Bachledova dolina (Ždiar)","SK","Höga Tatra"),
"Ski centrum Strachan":("Strachan (Ždiar)","SK","Höga Tatra"),"Jasna Low Tatras":("Jasná – Chopok","SK","Låga Tatra"),"Čertovica":("Čertovica","SK","Låga Tatra"),
"Ski Tále":("Tále","SK","Låga Tatra"),"Krpáčovo":("Krpáčovo","SK","Låga Tatra"),"Park snow Donovaly":("Donovaly","SK","Låga Tatra"),
"Vrátna":("Vrátna","SK","Lilla Fatra"),"Martinské Hole":("Martinské hole","SK","Lilla Fatra"),"Snowland":("Snowland Valčianska dolina","SK","Lilla Fatra"),
"Veľká Rača":("Veľká Rača (Oščadnica)","SK","Kysuce"),"Jasenská dolina":("Jasenská dolina","SK","Stora Fatra"),"Malinô Brdo":("Malinô Brdo","SK","Stora Fatra"),
"Kubínska hoľa":("Kubínska hoľa","SK","Orava"),"Roháče - Spálená":("Roháče – Spálená","SK","Orava"),"Skipark Meander Oravice":("Oravice","SK","Orava"),
"Vernár - Studničky":("Vernár – Studničky","SK","Slovakiska paradiset"),"Resort Levočská dolina":("Levočská dolina","SK","Östra Slovakien"),"SWAM Jahodná":("Jahodná (Košice)","SK","Östra Slovakien"),
"Bílá":("Bílá","CZ","Beskiderna"),"Ski Malenovice":("Malenovice","CZ","Beskiderna"),"Javorový Vrch":("Javorový vrch","CZ","Beskiderna"),
"Ski areál Řeka":("Řeka","CZ","Beskiderna"),"Ski areál Razula":("Razula (Velké Karlovice)","CZ","Beskiderna"),"Kohútka":("Kohútka","CZ","Beskiderna"),
"Ski areál Kyčerka":("Kyčerka (Velké Karlovice)","CZ","Beskiderna"),"Ski Park Grůň":("Grůň","CZ","Beskiderna")}
st=json.load(open("carp_stations.json"))
def km(a,b,c,d): return 6371*math.hypot(math.radians(c-a),math.radians(d-b)*math.cos(math.radians(a)))
out={}; miss=[]
items=[(k,osm.get(k),*v) for k,v in R.items()]+[("Zakopane",(49.2992,19.9496),"Zakopane","PL","Tatra"),("Poprad",(49.0587,20.2975),"Poprad","SK","Höga Tatra"),("Liptovský Mikuláš",(49.0830,19.6122),"Liptovský Mikuláš","SK","Låga Tatra"),("Ždiar",(49.2706,20.2625),"Ždiar","SK","Höga Tatra"),("Žilina",(49.2231,18.7394),"Žilina","SK","Lilla Fatra"),("Banská Bystrica",(48.7363,19.1462),"Banská Bystrica","SK","Låga Tatra")]
for key,c,disp,land,area in items:
    if not c: miss.append(key); continue
    la,lo=c
    ok={k:v for k,v in st.items() if v["last"][0]>=RECENT and len(v["seasons"])>=(1 if v["country"]=="SK" else 3)
        and (v["alt"]<1500 or km(la,lo,v["lat"],v["lon"])<=2)}
    sid,s=min(ok.items(),key=lambda kv:km(la,lo,kv[1]["lat"],kv[1]["lon"]))
    out[disp]=dict(names={"sv":disp,"fi":disp},country=land,area=area,lat=la,lon=lo,type="ort" if key==disp and key in ("Zakopane","Poprad","Liptovský Mikuláš","Ždiar","Žilina","Banská Bystrica") else "skidort",
        station=sid,station_name=s["name"],station_country=s["country"],station_alt=s["alt"],dist=round(km(la,lo,s["lat"],s["lon"])),
        mean=s["mean"],seasons=len(s["seasons"]),avg=s["avg"],day=s["day"],last=s["last"])
NOTE={"sv":"Opålitligt värde. Slovakiens meteorologiska institut (SHMÚ) publicerar öppna snödata bara från januari 2025, och positionen är känd för endast ett fåtal av deras stationer. Värdet kommer därför från {st} ({land}), {km} km bort på {alt} m ö.h., och bygger på {n_sv}. {alt_sv}",
"fi":"Epäluotettava arvo. Slovakian ilmatieteen laitos (SHMÚ) julkaisee avointa lumidataa vasta tammikuusta 2025 alkaen, ja sijainti tunnetaan vain harvoille asemille. Arvo tulee siksi asemalta {st} ({land_fi}), {km} km:n päässä, {alt} m merenpinnan yläpuolella, ja perustuu {n} kauden tietoihin. {alt_fi}"}
LAND={"SK":("Slovakien","Slovakia"),"PL":("Polen","Puola"),"CZ":("Tjeckien","Tšekki")}
for d,r in out.items():
    if r["country"]=="SK":
        a=dict(st=r["station_name"],km=r["dist"],alt=round(r["station_alt"]),n=r["seasons"],land=LAND[r["station_country"]][0],land_fi=LAND[r["station_country"]][1],
            n_sv=f"{r['seasons']} säsong"+("er" if r['seasons']>1 else ""),
            alt_sv="Stationen ligger lågt och visar troligen mindre snö än i backarna." if r['station_alt']<900 else "Stationen ligger på en annan höjd än backarna och kan visa ett annat snödjup.",
            alt_fi="Asema on matalalla ja näyttää todennäköisesti vähemmän lunta kuin rinteillä." if r['station_alt']<900 else "Asema on eri korkeudella kuin rinteet, joten lumensyvyys voi poiketa.")
        r["reliable"]=False; r["note"]={l:t.format(**a) for l,t in NOTE.items()}
    else: r["reliable"]=True
print("saknas i OSM:",miss)
json.dump(out,open("carp_resorts.json","w"),ensure_ascii=False)
g=lambda a,w:a.get(str(w),a.get(w,0))
for d,r in sorted(out.items(),key=lambda kv:(kv[1]["country"],kv[1]["area"],kv[0])):
    a=r["avg"]; print(f"{r['country']} {r['area'][:14]:14} {d[:32]:32} {r['station_name'][:22]:22}{r['station_country']} {r['dist']:3}km {r['station_alt']:5.0f}m  snitt {r['mean']:5.1f} ({r['seasons']}s)  v52 {g(a,52):4.0f} v6 {g(a,6):4.0f} v10 {g(a,10):4.0f}  senast {r['last'][0]} {r['last'][1]:.0f}")
