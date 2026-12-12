"""Hämtar indata för Pyrenéerna som pyr/build.py och pyr/nordic.py läser (allt under pyr/).

Steg:  python3 hamta_pyr.py [steg ...] [--om]
  mf    Météo-France: dagsfiler för departementen 64, 65, 31, 09, 11, 66 (mf/*.gz) och
        stationssammanställningen mf_stations.json (stationer med minst 3 användbara säsonger)
  cat   Meteocat (Katalonien): dagliga snödjup cat_daily.json, stationer cat_st.json och dagens värden cat_now.json
  osm   skidorter från OpenStreetMap (osm.json)
AEMET (spanska Pyrenéerna, dagens värde) hämtas av aemet_now.py.
"""
import collections as C, csv, datetime as dt, glob, gzip, urllib.parse
from hamta_lib import p, get, dump, overpass, steps, TODAY, FIRST, FIRST8, END
from hamta_alp import mf_files

P = lambda *x: p("pyr", *x)


def mf():
    mf_files(("64", "65", "31", "09", "11", "66"), ("pyr", "mf"))
    st = {}
    for f in glob.glob(P("mf", "*.gz")):
        with gzip.open(f, "rt", encoding="utf-8", errors="replace") as fh:
            r = csv.reader(fh, delimiter=";"); ix = {k: i for i, k in enumerate(next(r))}
            for row in r:
                d = row[ix["AAAAMMJJ"]]
                if d < FIRST8:
                    continue
                v = row[ix["NEIGETOT06"]].strip()
                if v == "":
                    continue
                s = st.setdefault(row[0], dict(name=row[1].title(), lat=float(row[2]), lon=float(row[3]), alt=float(row[4] or 0), vals={}))
                s["vals"][d] = float(v)
    out = {}
    for k, s in st.items():
        v = {dt.date(int(d[:4]), int(d[4:6]), int(d[6:])): x for d, x in s["vals"].items()}
        wk = C.defaultdict(lambda: C.defaultdict(list)); win = C.defaultdict(list)
        for d, x in v.items():
            if d >= END:
                continue
            se = d.year if d.month >= 7 else d.year - 1
            wk[d.isocalendar()[1]][se].append(x)
            if d.month in (11, 12, 1, 2, 3, 4):
                win[se].append(x)
        good = {a: b for a, b in win.items() if len(b) >= 100}
        if len(good) < 3:
            continue
        out["FR" + k] = dict(country="FR", name=s["name"], lat=s["lat"], lon=s["lon"], alt=s["alt"], seasons=sorted(good),
                             mean=round(sum(sum(b) / len(b) for b in good.values()) / len(good), 1),
                             avg={w: round(sum(sum(x) / len(x) for x in ss.values()) / len(ss), 1) for w, ss in wk.items()},
                             last=(str(max(v)), v[max(v)]))
    dump(out, P("mf_stations.json"))
    print(f"  {len(out)} franska stationer med snödjup (minst 3 säsonger)")


def cat():
    S = "https://analisi.transparenciacatalunya.cat/resource/"
    q = lambda d: "?" + urllib.parse.urlencode(d)
    get(S + "7bvh-jvq2.json" + q({"$where": f'codi_variable="1600" AND data_lectura>="{FIRST}"', "$limit": 200000}),
        P("cat_daily.json"), fresh=True, timeout=600)
    get(S + "yqwd-vj5e.json" + q({"$limit": 2000}), P("cat_st.json"))
    get(S + "nzvn-apee.json" + q({"codi_variable": "38", "$where": f'data_lectura>="{TODAY - dt.timedelta(1)}"', "$limit": 50000}),
        P("cat_now.json"), fresh=True)


def osm():
    bb = "(42.2,-2.0,43.2,3.2)"
    overpass(f'[out:json][timeout:120];(way["landuse"="winter_sports"]["name"]{bb};relation["landuse"="winter_sports"]["name"]{bb};);'
             f'out center tags;', P("osm.json"))


if __name__ == "__main__":
    steps({"mf": mf, "cat": cat, "osm": osm})
