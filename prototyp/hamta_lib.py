"""Gemensamma hjälpfunktioner för hämtarna (hamta_*.py).

- Alla sökvägar räknas från prototyp/ (ROOT), oavsett var skriptet startas.
- Filer som redan finns hämtas inte igen. Undantag: med --om hämtas allt igen,
  och färskvaror (märkta fresh=True) hämtas alltid.
- Skrivning sker först till .part och byts sedan in, så att ett avbrott inte lämnar halva filer.
"""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from daycalc import TODAY, LAST, SEAS, FIRST, END, FIRST8  # noqa: E402,F401

UA = "snometer-prototyp/0.1"
FORCE = "--om" in sys.argv
OVERPASS = ["https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.private.coffee/api/interpreter"]


def p(*parts):
    """Absolut sökväg under prototyp/; skapar mappen."""
    f = os.path.join(ROOT, *parts)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    return f


def have(f, fresh=False):
    return os.path.exists(f) and os.path.getsize(f) > 0 and not FORCE and not fresh


def fetch(url, data=None, headers=None, timeout=120, tries=3, ok404=False):
    """Hämtar url och returnerar bytes. Vid 404 returneras None om ok404, annars fel."""
    h = {"User-Agent": UA}
    h.update(headers or {})
    if isinstance(data, dict):
        data = urllib.parse.urlencode(data).encode()
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and ok404:
                return None
            if e.code in (400, 401, 403, 404) or t == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if t == tries - 1:
                raise
        time.sleep(5 * (t + 1))


def save(f, b):
    tmp = f + ".part"
    with open(tmp, "wb") as fh:
        fh.write(b)
    os.replace(tmp, f)


def get(url, f, fresh=False, ok404=False, **kw):
    """Hämtar url till filen f (absolut). Returnerar True om filen finns efteråt."""
    if have(f, fresh):
        return True
    b = fetch(url, ok404=ok404, **kw)
    if b is None:
        return False
    save(f, b)
    return True


def get_json(url, **kw):
    return json.loads(fetch(url, **kw))


def dump(obj, f, indent=None):
    tmp = f + ".part"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=indent)
    os.replace(tmp, f)


def overpass(query, f):
    """Kör en Overpass-fråga mot flera speglar tills en ger JSON."""
    if have(f):
        return
    last = None
    for u in OVERPASS:
        try:
            b = fetch(u, data={"data": query}, timeout=200, tries=2)
            if b[:1] == b"{":
                save(f, b)
                print(f"  {os.path.relpath(f, ROOT)}: {len(json.loads(b)['elements'])} objekt")
                return
            last = b[:200]
        except Exception as e:  # prova nästa spegel
            last = e
        time.sleep(2)
    raise RuntimeError(f"Overpass misslyckades för {f}: {last}")


def sparql(query, f):
    if have(f):
        return
    b = fetch("https://query.wikidata.org/sparql", data={"query": query}, timeout=200,
              headers={"Accept": "application/sparql-results+json"})
    save(f, b)
    print(f"  {os.path.relpath(f, ROOT)}: {len(json.loads(b)['results']['bindings'])} rader")


def pmap(fn, items, n=4):
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(fn, items))


def unzip_all(src_dir, dst_dir):
    os.makedirs(dst_dir, exist_ok=True)
    for z in sorted(os.listdir(src_dir)):
        if z.endswith(".zip"):
            try:
                with zipfile.ZipFile(os.path.join(src_dir, z)) as zf:
                    for m in zf.namelist():   # bara platta filnamn, inga sökvägar ut ur mappen
                        if "/" not in m and "\\" not in m and ".." not in m:
                            with zf.open(m) as s:
                                save(os.path.join(dst_dir, m), s.read())
            except zipfile.BadZipFile:
                print("  trasig zip:", z)


def months(a, b):
    """Månader (år, mån) från datum a till och med datum b."""
    y, m = a.year, a.month
    while (y, m) <= (b.year, b.month):
        yield y, m
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)


def steps(table):
    """Kör de steg som anges på kommandoraden (alla om inga anges)."""
    want = [a for a in sys.argv[1:] if not a.startswith("--")] or list(table)
    bad = [w for w in want if w not in table]
    if bad:
        sys.exit(f"Okänt steg: {bad}. Finns: {list(table)}")
    for name in want:
        print(f"[{name}]", flush=True)
        try:
            table[name]()
        except Exception as e:
            print(f"  FEL i {name}: {e}", file=sys.stderr)
