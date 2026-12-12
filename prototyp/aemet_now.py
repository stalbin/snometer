"""Dagens snödjup från AEMET (observacion/convencional/todas, senaste dygnet).
Bara stationer med fältet nieve (cm). Nyckeln läses från miljön (AEMET_API_KEY) och skickas som header – skrivs aldrig ut."""
import os,json,urllib.request
K=os.environ["AEMET_API_KEY"]
def get(u,hdr=True):
    r=urllib.request.Request(u,headers={"api_key":K} if hdr else {})
    return urllib.request.urlopen(r,timeout=90).read()
meta=json.loads(get("https://opendata.aemet.es/opendata/api/observacion/convencional/todas"))
obs=json.loads(get(meta["datos"],hdr=False).decode("latin-1"))
out={}
for x in obs:
    if x.get("nieve") is None: continue
    k=x["idema"]; t=x["fint"]
    if k not in out or t>out[k]["time"]:
        out[k]=dict(name=x["ubi"].replace("  "," – ").title(),lat=x["lat"],lon=x["lon"],alt=round(x.get("alt") or 0),time=t,date=t[:10],cm=x["nieve"])
json.dump(out,open("aemet_now.json","w"),ensure_ascii=False,indent=1)
print(len(out),"AEMET-stationer med snödjup:",", ".join(f'{v["name"]} {v["cm"]} cm' for v in out.values()))
