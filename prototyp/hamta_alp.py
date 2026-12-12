"""Hämtar indata för Alperna som alp_load.py läser (allt under alp/).

Steg:  python3 hamta_alp.py [steg ...] [--om]
  ch    MeteoSchweiz: stationslistor ch/meta_{smn,nime}.csv och dagsfiler via alp_fetch_ch.sh
  de    DWD: Bayerska Alperna, ids.txt och zip-filer (historical + recent)
  fr    Météo-France: dagsfiler för departementen 74, 73, 38, 05, 04, 06 (fr/*.gz)
  si    ARSO: stationslista si/si_st.json (data hämtas av alp_si.py)
  bz    Sydtyrolen: stationer it/bz_st.json och höjder it/bz_alt.json (data hämtas av alp_bz.py)
  lom   Lombardiet: it/lom_st.json och it/lom_data.json
  tn    Trentino: it/tn.json
  pie   Piemonte: aktiva snöstationer i it/pie.json (data fylls i av alp_pie.py)
GeoSphere Austria (at/), Piemontes data och ARSO-data (si/si_data.json) hämtas av alp_at.py, alp_pie.py och alp_si.py.
"""
import datetime as dt, json, os, re, subprocess, time, urllib.parse
from hamta_lib import p, get, get_json, fetch, dump, pmap, steps, have, FORCE, ROOT, TODAY, SEAS, LAST, FIRST, FIRST8

A = lambda *x: p("alp", *x)


def ch():
    for c in ("smn", "nime"):
        get(f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-{c}/ogd-{c}_meta_stations.csv", A("ch", f"meta_{c}.csv"))
    # alp_fetch_ch.sh hämtar historical + recent för varje station (8 parallellt) och skriver i ch/
    subprocess.run(["bash", os.path.join(ROOT, "alp_fetch_ch.sh"), "ch"], cwd=os.path.join(ROOT, "alp"), check=True)


def de():
    B = "https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily/more_precip"
    st = fetch(f"{B}/recent/RR_Tageswerte_Beschreibung_Stationen.txt").decode("latin-1")
    active = (TODAY - dt.timedelta(30)).strftime("%Y%m%d")
    ids = []
    for l in st.splitlines()[2:]:
        x = l.split()
        if len(x) < 7:
            continue
        sid, von, bis, h, lat, lon = x[0], x[1], x[2], float(x[3]), float(x[4]), float(x[5])
        if lat < 47.75 and 9.8 < lon < 13.1 and bis >= active and von <= FIRST8:
            ids.append(f"{sid} {h} {lat} {lon} {' '.join(x[6:-2])}")
    open(A("de", "ids.txt"), "w", encoding="utf-8").write("\n".join(ids) + "\n")
    hist = sorted(set(re.findall(r"tageswerte_RR_[0-9]+_[0-9_]+_hist\.zip", fetch(f"{B}/historical/").decode())))

    def one(line):
        s = line.split()[0]
        get(f"{B}/recent/tageswerte_RR_{s}_akt.zip", A("de", f"tageswerte_RR_{s}_akt.zip"), fresh=True, ok404=True)
        h = next((x for x in hist if f"_{s}_" in x), None)
        if h:
            get(f"{B}/historical/{h}", A("de", h), ok404=True)
    pmap(one, ids, 4)
    print(f"  {len(ids)} DWD-stationer")


def mf_files(deps, sub):
    """Météo-France 'autres paramètres' (snödjup NEIGETOT06). Filnamnen byter årtal vid årsskiftet,
    så vi provar innevarande och förra året."""
    B = "https://meteofrance.s3.sbg.io.cloud.ovh.net/data/synchro_ftp/BASE/QUOT"
    for d in deps:
        for kind in ("previous", "latest"):
            for Y in (TODAY.year, TODAY.year - 1):
                name = f"Q_{d}_previous-1950-{Y - 2}" if kind == "previous" else f"Q_{d}_latest-{Y - 1}-{Y}"
                f = p(*sub, f"{name}.csv.gz")
                if get(f"{B}/{name}_autres-parametres.csv.gz", f, fresh=(kind == "latest"), ok404=True, timeout=300):
                    # ta bort äldre filer av samma slag så att samma dag inte läses två gånger
                    for old in os.listdir(os.path.dirname(f)):
                        if old.startswith(f"Q_{d}_{kind}-") and old != os.path.basename(f):
                            os.remove(os.path.join(os.path.dirname(f), old))
                    break
            else:
                print(f"  saknas: Q_{d} {kind}")


def fr():
    mf_files(("74", "73", "38", "05", "04", "06"), ("alp", "fr"))


def si():
    S = {}
    for t in "1234":
        x = fetch(f"https://meteo.arso.gov.si/webmet/archive/locations.xml?d1={FIRST}&d2={TODAY}&type={t}").decode("utf-8", "replace")
        for i, n, lo, la, a in re.findall(r'_(\d+):\{ name:"([^"]*)", lon:([\d.]+), lat:([\d.]+), alt:(\d+)', x):
            S[i] = dict(name=n, lat=float(la), lon=float(lo), alt=float(a), type=t)
    dump(S, A("si", "si_st.json"))
    print(f"  {len(S)} ARSO-stationer")


def bz():
    get("https://mobility.api.opendatahub.com/v2/flat,node/MeteoStation/snow-level/latest?limit=-1"
        "&where=mperiod.eq.600&select=scode,sname,scoordinate,smetadata,mvalue,mvalidtime", A("it", "bz_st.json"), fresh=True)
    f = A("it", "bz_alt.json")
    alt = {} if not os.path.exists(f) or FORCE else json.load(open(f))
    st = [s for s in json.load(open(A("it", "bz_st.json")))["data"] if s["scode"] not in alt]
    for i in range(0, len(st), 100):   # opentopodata tar högst 100 punkter per anrop, 1 anrop/s
        part = st[i:i + 100]
        locs = "|".join(f'{s["scoordinate"]["y"]},{s["scoordinate"]["x"]}' for s in part)
        r = get_json("https://api.opentopodata.org/v1/eudem25m?locations=" + locs)
        alt.update({s["scode"]: round(x["elevation"] or 0) for s, x in zip(part, r["results"])})
        time.sleep(1.2)
    dump(alt, f)
    print(f"  {len(alt)} höjder")


def lom():
    S = "https://www.dati.lombardia.it/resource/"
    get(S + "nf78-nj6b.json?" + urllib.parse.urlencode({"tipologia": "Altezza Neve", "storico": "N", "$limit": 200}),
        A("it", "lom_st.json"))
    st = json.load(open(A("it", "lom_st.json")))
    ids = ",".join(f"'{s['idsensore']}'" for s in st)
    rows = []
    for ds in ("uqbu-tt6m", "647i-nhxk"):   # innevarande år + arkiv
        off = 0
        while True:
            q = urllib.parse.urlencode({"$where": f"date_extract_hh(data)=8 AND date_extract_mm(data)=0 AND idsensore in({ids}) AND data>='{FIRST}'",
                                        "$limit": 50000, "$offset": off, "$order": "data,idsensore"})
            r = get_json(f"{S}{ds}.json?{q}", timeout=600)
            rows += r; off += 50000
            if len(r) < 50000:
                break
    dump(rows, A("it", "lom_data.json"))
    print(f"  {len(st)} stationer, {len(rows)} rader")


def tn():
    B = "https://dati.meteotrentino.it/service.asmx/"
    st = get_json(B + "listaCampiNeveJson", timeout=60)["listacampineve"]

    def one(a):
        c, y = a
        try:
            return a, get_json(f"{B}rilieviNeveStagionaliUnaStazioneJson?stagione={y}&camponeve={c}", timeout=120)["osservazioni"]
        except Exception:
            return a, []
    out = {}
    for (c, y), obs in pmap(one, [(s["codice"], y) for s in st for y in range(SEAS[0], LAST + 2)], 6):
        for o in obs:
            h = (o.get("HSnum") or "").strip()
            if h.isdigit():
                out.setdefault(c, {})[o["DataRilievo"][:10]] = int(h)
    dump(dict(st=st, data=out), A("it", "tn.json"))
    print(f"  {len(st)} fält, {len(out)} med data")


def pie():
    st = [s for s in get_json("https://utility.arpa.piemonte.it/meteoidro/stazione_nivologica/?format=json&limit=500", timeout=180)["results"]
          if not s["data_fine"]]
    f = A("it", "pie.json")
    data = {} if not os.path.exists(f) or FORCE else json.load(open(f)).get("data", {})   # behåll redan hämtade dagar
    dump(dict(st=st, data=data), f)
    print(f"  {len(st)} aktiva stationer")


if __name__ == "__main__":
    steps({"ch": ch, "de": de, "fr": fr, "si": si, "bz": bz, "lom": lom, "tn": tn, "pie": pie})
