"""Hämtar indata för Karpaterna som carp/stations.py, carp/resorts.py och carp/current.py läser (allt under carp/,
utom carp_osm.json som ligger i prototyp/).

Steg:  python3 hamta_karp.py [steg ...] [--om]
  imgw   Polen (IMGW): månads-zip för klimat- och synopstationer, uppackade i imgw/x/, samt imgw_meteo.json (koordinater)
  chmi   Tjeckien (ČHMÚ): stationslista chmi_meta1.csv, historiska snödjup chmi/*.csv och senare månader chmi_recent/
  shmu   Slovakien (SHMÚ): månadsfiler shmu/ÅÅÅÅ-MM.json och koordinater shmu_coords.json (NOAA ISD + WMO OSCAR)
  osm    skidorter från OpenStreetMap (carp_osm.json)
  fresh  dagens värden (fresh.json). Kräver carp_resorts.json och carp_stations.json, så kör det efter
         stations.py och resorts.py, och före current.py.
"""
import csv, datetime as dt, glob, json, os, re
from hamta_lib import p, get, fetch, get_json, dump, pmap, overpass, unzip_all, months, steps, ROOT, TODAY, FIRST

C = lambda *x: p("carp", *x)
PREV = TODAY.replace(day=1) - dt.timedelta(1)          # någon dag förra månaden
RECENT_MONTHS = {(TODAY.year, TODAY.month), (PREV.year, PREV.month)}   # kan fortfarande ändras


def imgw():
    B = "https://danepubliczne.imgw.pl/data/dane_pomiarowo_obserwacyjne/dane_meteorologiczne/dobowe"
    jobs = []
    for t in ("klimat", "synop"):
        for y in range(FIRST.year, TODAY.year + 1):
            try:
                names = sorted(set(re.findall(r"[0-9]{4}_[0-9]{2}_[ks]\.zip", fetch(f"{B}/{t}/{y}/").decode())))
            except Exception as e:
                print(f"  {t}/{y}: {e}"); continue
            jobs += [(f"{B}/{t}/{y}/{n}", C("imgw", n)) for n in names]
    pmap(lambda j: get(*j), jobs, 4)
    unzip_all(C("imgw"), C("imgw", "x"))
    get("https://danepubliczne.imgw.pl/api/data/meteo", C("imgw_meteo.json"), fresh=True)
    print(f"  {len(jobs)} zip-filer")


def chmi():
    get("https://opendata.chmi.cz/meteorology/climate/historical_csv/metadata/meta1.csv", C("chmi_meta1.csv"))
    r = [x for x in csv.DictReader(open(C("chmi_meta1.csv")))
         if x["END_DATE"].startswith("3999") and x["GEOGR1"] and 17.9 <= float(x["GEOGR1"]) <= 18.95 and 49.15 <= float(x["GEOGR2"]) <= 49.75]

    def one(x):
        w = x["WSI"]; f = C("chmi", f"{w}.csv")
        if not get(f"https://opendata.chmi.cz/meteorology/climate/historical_csv/data/daily/snow/dly-{w}-SCE.csv", f, ok404=True):
            return 0
        last = max((row["DT"][:10] for row in csv.DictReader(open(f))), default=str(FIRST))
        start = max(FIRST, dt.date.fromisoformat(last[:10]))
        n = 0
        for y, m in months(start, TODAY):   # månader som den historiska filen inte täcker än
            if get(f"https://opendata.chmi.cz/meteorology/climate/recent/data/daily/{m:02d}/dly-{w}-{y}{m:02d}.json",
                   C("chmi_recent", f"{w}-{y}{m:02d}.json"), fresh=(y, m) in RECENT_MONTHS, ok404=True):
                n += 1
        return n
    n = pmap(one, r, 4)
    print(f"  {len(r)} ČHMÚ-stationer, {sum(n)} senare månadsfiler")


def shmu():
    got = 0
    for y, m in months(FIRST, TODAY):
        mo = f"{y}-{m:02d}"
        got += get(f"https://opendata.shmu.sk/meteorology/climate/recent/data/daily/{mo}/kli-inter%20-%20{mo}.json",
                   C("shmu", f"{mo}.json"), fresh=(y, m) in RECENT_MONTHS, ok404=True)
    print(f"  {got} SHMÚ-månader")
    ids = set()
    for f in glob.glob(C("shmu", "*.json")):
        ids |= {x["ind_kli"] for x in json.load(open(f))["data"]}
    # koordinater: först NOAA ISD, sedan WMO OSCAR (som vinner där båda finns)
    co = {}
    for r in csv.DictReader(fetch("https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv", timeout=300).decode("utf-8", "replace").splitlines()):
        if r["CTRY"] in ("LO", "EZ", "PL") and r["USAF"][:2] == "11" and r["LAT"] and r["END"] > str(FIRST.year):
            w = int(r["USAF"][:5])
            if w in ids:
                co[str(w)] = (r["STATION NAME"], float(r["LAT"]), float(r["LON"]), r["ELEV(M)"])
    d = get_json("https://oscar.wmo.int/surface/rest/api/search/station?territoryName=SVK", timeout=180)
    for s in d if isinstance(d, list) else d.get("stationSearchResults", []):
        for w in s.get("wigosStationIdentifiers", []):
            g = re.match(r"0-20000-0-(11\d{3})$", w["wigosStationIdentifier"])
            if g and int(g.group(1)) in ids:
                co[g.group(1)] = (s["name"], s["latitude"], s["longitude"], s["elevation"])
    dump(co, C("shmu_coords.json"))
    print(f"  koordinater för {len(co)} av {len(ids)} SHMÚ-stationer")


def osm():
    bb = "(48.6,17.9,49.95,22.9)"
    overpass(f'[out:json][timeout:180];(way["landuse"="winter_sports"]["name"]{bb};relation["landuse"="winter_sports"]["name"]{bb};'
             f'relation["site"="piste"]["name"]{bb};);out center tags;', p("carp_osm.json"))


def fresh():
    if not (os.path.exists(C("carp_resorts.json")) and os.path.exists(C("carp_stations.json"))):
        print("  hoppar över: kör carp/stations.py och carp/resorts.py först"); return
    r = json.load(open(C("carp_resorts.json"))); st = json.load(open(C("carp_stations.json")))
    out = {}
    # Tjeckien: innevarande månads dagsfil (current.py faller tillbaka på förra månaden)
    for sid in {x["station"] for x in r.values() if x["station"].startswith("CZ")}:
        try:
            v = get_json(f"https://opendata.chmi.cz/meteorology/climate/recent/data/daily/{TODAY.month:02d}/dly-{sid[2:]}-{TODAY:%Y%m}.json",
                         ok404=True, timeout=60)["data"]["data"]["values"]
        except Exception:   # 404 ger None och då TypeError
            continue
        sce = [(x[3][:10], float(x[4])) for x in v if x[1] == "SCE" and x[4] not in (None, "")]
        if sce:
            out[sid] = max(sce)
    # Slovakien: senaste automatstationsfilen (minutvärden)
    base = "https://opendata.shmu.sk/meteorology/climate/now/data/"
    day = sorted(re.findall(r'href="(\d{8})/"', fetch(base).decode()))[-1]
    f = sorted(re.findall(r'href="(aws1min[^"]+\.json)"', fetch(base + day + "/").decode()))[-1]
    ts = f"{day[:4]}-{day[4:6]}-{day[6:]}"
    for x in get_json(base + day + "/" + f)["data"]:
        k = "SK" + str(x["ind_kli"]); sp = x.get("sneh_pokr")
        if k in st and sp is not None and 0 <= sp < 990:
            out[k] = (ts, float(sp))
    dump(out, C("fresh.json"))
    print(f"  {len(out)} stationer med färska värden")


if __name__ == "__main__":
    steps({"imgw": imgw, "chmi": chmi, "shmu": shmu, "osm": osm, "fresh": fresh})
