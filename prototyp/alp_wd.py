import json,re,urllib.request,urllib.parse
q="""SELECT ?r ?rLabel ?c ?coord ?links ?elev WHERE {
 ?r wdt:P31/wdt:P279* wd:Q130003; wdt:P17 ?c; wdt:P625 ?coord; wikibase:sitelinks ?links.
 VALUES ?c {wd:Q142 wd:Q39 wd:Q40 wd:Q38 wd:Q183 wd:Q215 wd:Q347}
 OPTIONAL{?r wdt:P2044 ?elev}
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en,de,fr,it,sl,mul". } }"""
u="https://query.wikidata.org/sparql?"+urllib.parse.urlencode({"query":q,"format":"json"})
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"snodjup-prototyp/0.1"}),timeout=300))
R={}
for b in d["results"]["bindings"]:
    lo,la=map(float,b["coord"]["value"][6:-1].split())
    if not(43.6<la<48.1 and 5.0<lo<16.3): continue
    if b["c"]["value"].endswith("Q183") and la>47.75: continue
    k=b["r"]["value"].split("/")[-1]
    if re.fullmatch(r"Q\d+",b["rLabel"]["value"]): continue  # inget namn på något språk
    R[k]=dict(name=b["rLabel"]["value"],cc=b["c"]["value"].split("/")[-1],lat=la,lon=lo,links=int(b["links"]["value"]),elev=b.get("elev",{}).get("value"))
json.dump(R,open("wd_resorts.json","w"),ensure_ascii=False)
import collections as C
print(len(R),C.Counter(r["cc"] for r in R.values()))
for n in (2,3,5,8): print(n,sum(r["links"]>=n for r in R.values()))
