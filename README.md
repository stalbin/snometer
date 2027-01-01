# Snometer

Visar **genomsnittligt snödjup per kalenderdag** under de fem senaste hela vintrarna och **dagens snödjup** för orter och skidorter i
- Norden: Sverige och Finland norr om Vänern, hela Norge, samt undantagen Ulricehamn, Isaberg, Vallåsen, Yxbacken (Jursla), Billingen, Mösseberg, Brunnhem, Alebacken, Hammarbybacken och Otepää
- Alperna och Pyrenéerna
- Karpaterna (Slovakien märkt osäkert)
- Kaukasus, med modellvärden (inte Ryssland)

Appen finns på 16 språk: sv, fi, en, de, nl, fr, es, it, sl, cs, sk, pl, no, da, ca och hu. Engelska används när telefonens språk saknas.

Tänkt upplägg, som i `svenska-kyrkans-konserter`: Python-hämtare → JSON i ett datarepo via en nattlig GitHub Action → appar i Kotlin/Compose (Play) och SwiftUI (App Store).

## Läget (2026-12-12)

| Mapp | Innehåll |
|---|---|
| `skiss/` | Klickbar webbskiss (`index.html`, `i18n.js`, `data.json` med 1 414 orter). Publicerad privat som Claude-artefakt. |
| `ikon/` | Appikonen (snökäpp med sol). `rita.py` ritar SVG-filerna och `exportera.sh` gör PNG för App Store, Play och Androids adaptiva och monokroma ikon. |
| `prototyp/` | Prototypskripten. De återskapades ur sessionsloggen efter att den tillfälliga mappen rensades vid en omstart. |

### Hämtare
Indata som tidigare hämtades med engångskommandon har nu egna skript i `prototyp/`. De delar `hamta_lib.py`. Gemensamt för dem:
- **Sökvägar** räknas från `prototyp/`.
- **Datum** rullar med `daycalc` (de fem senaste hela säsongerna plus innevarande).
- **Filer som redan finns** hämtas inte igen. `--om` hämtar allt på nytt.
- **Färska filer** hämtas alltid: senaste månaden, dagens värden och "latest"-filer.
- **Enstaka steg** körs med `python3 hamta_alp.py de fr`.

| Skript | Steg |
|---|---|
| `hamta_norden.py` | `fmi_st`, `kommuner`, `wd_no`, `osm` (NO/SE/FI), `fi_kommuner`, `syd` (skidorterna söder om Vänern, efter `fetch.py` och `calc.py`) |
| `hamta_alp.py` | `ch`, `de`, `fr`, `si`, `bz`, `lom`, `tn` |
| `hamta_karp.py` | `imgw`, `chmi`, `shmu`, `osm`, `fresh` (efter `carp/stations.py` och `carp/resorts.py`) |
| `hamta_pyr.py` | `mf` (inklusive `mf_stations.json`), `cat`, `osm` |
| `hamta_ee.py` | GHCN Võru och `ee/otepaa.json` |

Övriga källor hämtas av beräkningsskripten själva: SMHI, FMI, NVE, GeoSphere, ARSO-data, Sydtyrolen-data, Piemonte, ERA5-Land, ČHMÚ i dag och AEMET.

**Hela kedjan har körts 2026-12-12** mot färsk data, med alla hämtare. Den gav 1 414 orter, varav 1 195 med dagens värde. Den körs varje natt med arbetsflödet *Nattlig data*, som publicerar `data.json` i [snometer-data](https://github.com/stalbin/snometer-data).

Hela kedjan körs med `bash prototyp/kor_kedjan.sh [norden alp karp kauk pyr ee export]`, och loggen hamnar i `prototyp/logg/`. Hämtad data hamnar bredvid skripten i `prototyp/` och versionshanteras inte (se `.gitignore`).

### Kvar att göra i prototypen
- **Cachefilerna för NVE och FMI** måste bli datummedvetna eller fyllas på dag för dag.
- **SHMÚ** har bara dagsdata för ungefär de senaste 21 månaderna, och bara 28 av 102 stationer har koordinater. Därför är Slovakien märkt osäkert.

### Datakällor (alla utan nyckel utom AEMET)
SMHI, FMI, NVE (seNorge-modellen), MeteoSchweiz OGD, GeoSphere Austria, DWD, Météo-France, ARPA Lombardia, Open Data Hub Sydtyrolen, Meteotrentino, ARPA Piemonte, ARSO, Meteocat, IMGW, ČHMÚ, SHMÚ, NOAA GHCN och ERA5-Land (via Open-Meteo, kräver betalplan vid kommersiellt bruk). AEMET ger dagens snödjup för spanska Pyrenéerna. Nyckeln ligger i `~/.config/aemet-key.env` och ska aldrig in i repot.

## Nästa steg
1. Appen i Compose Multiplatform (`app/`, paket `app.snometer`): läsa `data.json` och visa orterna som i skissen.
2. iOS-delen, med bygge i GitHub Actions på macOS och TestFlight.
3. Androidappen efter skissen, med release i Play via GitHub Actions (signerad .aab, som i kyrkokonserterna).
