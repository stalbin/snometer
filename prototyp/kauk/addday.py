# Lägger till snödjup per kalenderdag i kauk_model.json (ERA5-Land via Open-Meteo, samma punkter som model.py)
import os as _os,sys as _sys,datetime as dt; _d=_os.path.dirname(_os.path.abspath(__file__)); _sys.path[:0]=[_d,_os.path.dirname(_d)]
from daycalc import TODAY,LAST,SEAS,FIRST,END,FIRST8,RECENT
import json,sys,urllib.request,datetime as dt,time
sys.path.insert(0,".."); from daycalc import day
from current_status import status
NOTE={"sv":"Modellvärde, inte en mätning. Snödjupet kommer från väderdatamodellen ERA5-Land, som räknar i rutor på cirka 10 × 10 km. Rutan här har medelhöjden {h} m, så värdet kan skilja sig mycket från snödjupet i backarna. Det finns ingen öppen mätstation vid skidorten.",
      "fi":"Malliarvo, ei mittaus. Lumensyvyys on peräisin ERA5-Land-sääaineistomallista, joka laskee noin 10 × 10 km:n ruuduissa. Tämän ruudun keskikorkeus on {h} m, joten arvo voi poiketa paljon rinteiden lumensyvyydestä. Hiihtokeskuksen lähellä ei ole avointa mittausasemaa."}
d=json.load(open("kauk_model.json"))
for n,r in d.items():
    u=f"https://archive-api.open-meteo.com/v1/archive?latitude={r['lat']}&longitude={r['lon']}&start_date={FIRST}&end_date={END-dt.timedelta(1)}&daily=snow_depth_mean"
    for t in range(4):   # Open-Meteo svarar ibland långsamt; försök igen
        try: j=json.load(urllib.request.urlopen(u,timeout=120)); break
        except Exception as e:
            if t==3: raise
            print("försöker igen:",e,file=sys.stderr); time.sleep(15*(t+1))
    time.sleep(0.5)
    r["day"]=day({t:x*100 for t,x in zip(j["daily"]["time"],j["daily"]["snow_depth_mean"]) if x is not None})
    # uppgifter som exporten behöver: namn, förbehåll och dagens status (modellen ger inget dagsvärde)
    r.update(source="ERA5-Land (modell)",reliable=False,names={"sv":n,"fi":n},current=status(),
             note={l:t.format(h=round(r["model_elev"])) for l,t in NOTE.items()})
    print(n,r["day"]["n"],"säsonger")
json.dump(d,open("kauk_model.json","w"),ensure_ascii=False)
