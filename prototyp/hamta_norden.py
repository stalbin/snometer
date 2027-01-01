"""Hämtar indata för Norden som inte hämtas av själva beräkningsskripten.

Steg (kör alla, eller ange några):  python3 hamta_norden.py [steg ...] [--om]
  fmi_st      FMI:s fullständiga stationslista (fmi_st.xml), för stationsnamn i fmi.py
  kommuner    norska kommuner från Geonorge (kommuner.json), för nve_all.py
  wd_no       norska kommuners centralorter från Wikidata (wd.json), för nve_all.py
  osm         skidorter från OpenStreetMap: ski_osm.json (NO), ski_osm_se.json, ski_osm_fi.json
  fi_kommuner finska kommuner med svenska namn från Wikidata (fi_kommuner.json), för names_fi.py
  syd         Isaberg, Ulricehamn, Vallåsen, Yxbacken, Billingen, Mösseberg, Brunnhem, Alebacken och Hammarbybacken (ski_se_south.json). Kräver result.json och csv/ från fetch.py och calc.py,
              så det steget hoppas över tills de finns.
Mapparna fmi/, nve/, csv/, nve_ski/ och nve_ski_se/ skapas, eftersom fmi.py, nve*.py, fetch.py, ski.py och ski_se.py skriver sin cache där.
"""
import datetime as dt, json, math, os
from hamta_lib import p, get, overpass, sparql, dump, fetch, steps, have, ROOT, SEAS, FIRST, END

for d in ("fmi", "nve", "csv", "nve_ski", "nve_ski_se"):
    os.makedirs(os.path.join(ROOT, d), exist_ok=True)


def fmi_st():
    # Hela listan (alla nät), inte bara networkid=121: annars får ~70 stationer inget namn.
    get("https://opendata.fmi.fi/wfs?service=WFS&version=2.0.0&request=getFeature"
        "&storedquery_id=fmi::ef::stations", p("fmi_st.xml"), timeout=180)


def kommuner():
    get("https://ws.geonorge.no/kommuneinfo/v1/kommuner", p("kommuner.json"))


def wd_no():
    sparql('SELECT ?k ?kLabel ?c ?cLabel ?coord ?nr WHERE { ?k wdt:P31 wd:Q755707; wdt:P2504 ?nr; wdt:P36 ?c. '
           '?c wdt:P625 ?coord. FILTER NOT EXISTS { ?k wdt:P576 ?end } '
           'SERVICE wikibase:label { bd:serviceParam wikibase:language "nb,nn,en,mul". } }', p("wd.json"))


def osm():
    for cc, f in (("NO", "ski_osm.json"), ("SE", "ski_osm_se.json"), ("FI", "ski_osm_fi.json")):
        overpass(f'[out:json][timeout:120];area["ISO3166-1"="{cc}"][admin_level=2]->.a;'
                 f'(nwr["landuse"="winter_sports"]["name"](area.a););out center tags;', p(f))


def fi_kommuner():
    sparql('SELECT ?k ?fi ?sv WHERE { ?k wdt:P31 wd:Q856076. ?k rdfs:label ?fi FILTER(lang(?fi)="fi") '
           'OPTIONAL { ?k rdfs:label ?sv FILTER(lang(?sv)="sv") } }', p("fi_kommuner.json"))


# Skidorterna söder om Vänern som ändå är med. Namnet i P är det som visas.
SOUTH = {"Isaberg": (57.4340, 13.6120, "Isaberg"), "Ulricehamn": (57.8210, 13.4098, "Ulricehamn Ski Center"),
         "Vallåsen": (56.3820, 13.1050, "Vallåsen"), "Yxbacken": (58.6690, 16.1370, "Yxbacken"),
         "Billingen": (58.4030, 13.8250, "Billingen"), "Mösseberg": (58.1720, 13.5240, "Mösseberg"),
         "Brunnhem": (58.2870, 13.6740, "Brunnhem"), "Alebacken": (57.9290, 12.0890, "Alebacken"),
         "Hammarbybacken": (59.3000, 18.1120, "Hammarbybacken")}
SOUTH_NOTE = {
    "sv": "Snödjupet är naturlig snö uppmätt av SMHI vid {st}, {km} km från anläggningen. Backarna här bygger till stor "
          "del på konstsnö, så det kan gå att åka skidor även när det inte finns någon natursnö. Kolla anläggningens egen backrapport.",
    "fi": "Lumensyvyys on SMHI:n mittaama luonnonlumi asemalla {st}, {km} km:n päässä keskuksesta. Rinteet perustuvat "
          "suurelta osin tekolumeen, joten laskettelu voi olla mahdollista, vaikka luonnonlunta ei olisi. Tarkista keskuksen oma rinneraportti."}


def km(a, b, c, d):
    return 6371 * math.hypot(math.radians(c - a), math.radians(d - b) * math.cos(math.radians(a)))


def weekly(sid):
    import collections as C, statistics as S
    rows = open(p("csv", f"{sid}.csv"), encoding="utf-8-sig").read().splitlines()
    i = next(j for j, l in enumerate(rows) if l.startswith("Datum;"))
    wk = C.defaultdict(lambda: C.defaultdict(list))
    for l in rows[i + 1:]:
        f = l.split(";")
        try:
            d = dt.date.fromisoformat(f[0]); v = float(f[2]) * 100
        except (ValueError, IndexError):
            continue
        if FIRST <= d < END:
            wk[d.isocalendar()[1]][d.year if d.month >= 7 else d.year - 1].append(v)
    return {w: round(S.mean(S.mean(v) for v in ss.values()), 1) for w, ss in wk.items() if len(ss) >= 3}


def syd():
    f = p("ski_se_south.json")
    if have(f):
        return
    if not os.path.exists(p("result.json")):
        print("  hoppar över: result.json saknas (kör fetch.py och calc.py först)")
        return
    res = json.load(open(p("result.json")))
    out = {}
    for k, (la, lo, n) in SOUTH.items():
        # Närmaste station som har ett aktuellt dygnsvärde (vissa stationer saknar latest-day och ger 404)
        for sid, s in sorted(res.items(), key=lambda kv: km(la, lo, kv[1]["lat"], kv[1]["lon"])):
            raw = fetch(f"https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/8/station/{sid}/period/latest-day/data.json", ok404=True)
            if raw:
                t = json.loads(raw)["value"]
                break
        dist = round(km(la, lo, s["lat"], s["lon"]))
        out[k] = dict(name=n, names={"sv": n, "fi": n}, lat=la, lon=lo, source=f"SMHI {s['name']}", station=sid, dist=dist,
                      stationalt=s["h"], mean=round(s["mean"], 1), avg=weekly(sid),
                      today=round(float(t[-1]["value"]) * 100, 1) if t else None,
                      note={l: x.format(st=s["name"], km=dist) for l, x in SOUTH_NOTE.items()})
        print(f"  {n}: SMHI {s['name']}, {dist} km")
    dump(out, f)
    print("  kör sedan south_day.py för dagvärdena")


if __name__ == "__main__":
    steps({"fmi_st": fmi_st, "kommuner": kommuner, "wd_no": wd_no, "osm": osm, "fi_kommuner": fi_kommuner, "syd": syd})
