"""Otepää (Estland): hämtar NOAA GHCN-Daily för Võru (ee/EN000026249.csv.gz) och bygger ee/otepaa.json.
Kör sedan ee/otepaa_day.py för dagvärdena.   python3 hamta_ee.py [--om]"""
import collections as C, csv, gzip, datetime as dt
from hamta_lib import p, get, dump, SEAS, FIRST8, END
from current_status import status

STATION, NAME = "EN000026249", "Võru"
f = p("ee", f"{STATION}.csv.gz")
get(f"https://www.ncei.noaa.gov/pub/data/ghcn/daily/by_station/{STATION}.csv.gz", f, fresh=True, timeout=300)
v = {}
for r in csv.reader(gzip.open(f, "rt")):
    if r[2] == "SNWD" and r[1] >= FIRST8 and not r[5]:   # r[5] = kvalitetsflagga
        v[dt.date(int(r[1][:4]), int(r[1][4:6]), int(r[1][6:]))] = int(r[3]) / 10
win = C.defaultdict(list); wk = C.defaultdict(lambda: C.defaultdict(list))
for d, x in v.items():
    se = d.year if d.month >= 7 else d.year - 1
    if d < END:
        wk[d.isocalendar()[1]][se].append(x)
        if d.month in (11, 12, 1, 2, 3, 4):
            win[se].append(x)
good = {a: b for a, b in win.items() if len(b) >= 80}
n, tot = len(good), len(SEAS)
ld = max(v)
r = dict(name="Otepää", names={"sv": "Otepää", "fi": "Otepää"}, country="EE", lat=58.058, lon=26.495,
         source="NOAA GHCN-Daily (Estlands vädertjänst)", station=STATION, station_name=NAME, dist=39, stationalt=82,
         seasons=sorted(good), mean=round(sum(sum(b) / len(b) for b in good.values()) / max(1, n), 1),
         avg={w: round(sum(sum(x) / len(x) for x in ss.values()) / len(ss), 1) for w, ss in wk.items()},
         current=status(str(ld), round(v[ld]), NAME), reliable=False,
         note={"sv": f"Osäkert värde. Snödjupet är naturlig snö uppmätt vid väderstationen i Võru, 39 km från Otepää och lägre belägen; "
                     f"mätserien har luckor ({n} av {tot} säsonger är användbara). Spåren och backarna i Otepää bygger till stor del på konstsnö, "
                     f"så det kan gå att åka skidor även när det inte finns någon natursnö. Kolla anläggningens egen spår- och backrapport.",
               "fi": f"Epävarma arvo. Lumensyvyys on luonnonlunta, joka on mitattu Võrun sääasemalla 39 km:n päässä Otepäästä ja alempana; "
                     f"mittaussarjassa on aukkoja ({tot} kaudesta {n} on käyttökelpoisia). Otepään ladut ja rinteet perustuvat suurelta osin "
                     f"tekolumeen, joten hiihtäminen voi olla mahdollista, vaikka luonnonlunta ei olisi. Tarkista keskuksen oma latu- ja rinneraportti."})
dump({"Otepää": r}, p("ee", "otepaa.json"), indent=1)
print(f"Otepää: {n} av {tot} säsonger, snitt {r['mean']} cm, senast {ld} {v[ld]} cm")
