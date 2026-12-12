# Snometer

Visar **genomsnittligt snödjup per kalenderdag** under de fem senaste hela vintrarna och **dagens snödjup** för orter och skidorter i
- Norden: Sverige och Finland norr om Vänern, hela Norge, samt undantagen Ulricehamn, Isaberg och Otepää
- Alperna och Pyrenéerna
- Karpaterna (Slovakien märkt osäkert)
- Kaukasus, med modellvärden (inte Ryssland)

Appen finns på 16 språk: sv, fi, en, de, nl, fr, es, it, sl, cs, sk, pl, no, da, ca och hu. Engelska används när telefonens språk saknas.

Tänkt upplägg, som i `svenska-kyrkans-konserter`: Python-hämtare → JSON i ett datarepo via en nattlig GitHub Action → appar i Kotlin/Compose (Play) och SwiftUI (App Store).

## Läget (2026-12-12)

| Mapp | Innehåll |
|---|---|
| `skiss/` | Klickbar webbskiss (`index.html`, `i18n.js`, `data.json` med 1 414 orter). Publicerad privat som Claude-artefakt. |
| `prototyp/` | Prototypskripten. De återskapades ur sessionsloggen efter att den tillfälliga mappen rensades vid en omstart. |
| `data/` | Tom. Här hamnar hämtad data och cache. |

### Prototypen är inte körbar i sin helhet än
- **Skripten är återskapade:** alla har kontrollerats syntaktiskt, och senare ändringar har spelats upp: dagssnitt, rullande femårsperiod och spikfilter. De är inte körda efter återskapandet.
- **Viss indata saknar hämtare.** Den hämtades med engångskommandon och måste skrivas som skript:
  - stationslistor: FMI (`fmi_st.xml`), MeteoSchweiz (`ch/meta_*.csv`), ČHMÚ (`chmi_meta1.csv`), DWD (`de/ids.txt`), Météo-France (`mf_stations.json`), ARSO (`si_st.json`), Sydtyrolen (`it/bz_st.json`, `it/bz_alt.json`), SHMÚ-koordinater (`shmu_coords.json`)
  - data: Meteocat (`cat_*.json`), Lombardiet (`it/lom_*.json`), Trentino (`it/tn.json`), IMGW (`imgw/`), NOAA GHCN Võru (`EN000026249.csv.gz`), Karpaternas dagsvärden (`fresh.json`)
  - ortlistor: OSM och Wikidata (`osm.json`, `ski_osm*.json`, `carp_osm.json`, `kommuner.json`, `wd.json`)
- **Cachefilerna** för NVE och FMI måste bli datummedvetna eller fyllas på dag för dag.

### Datakällor (alla utan nyckel utom AEMET)
SMHI, FMI, NVE (seNorge-modellen), MeteoSchweiz OGD, GeoSphere Austria, DWD, Météo-France, ARPA Lombardia, Open Data Hub Sydtyrolen, Meteotrentino, ARPA Piemonte, ARSO, Meteocat, IMGW, ČHMÚ, SHMÚ, NOAA GHCN och ERA5-Land (via Open-Meteo, kräver betalplan vid kommersiellt bruk). AEMET ger dagens snödjup för spanska Pyrenéerna. Nyckeln ligger i `~/.config/aemet-key.env` och ska aldrig in i repot.

## Nästa steg
1. Skriv hämtarna som saknas och kör hela kedjan en gång mot färsk data.
2. Ett nattligt arbetsflöde som skriver JSON till ett datarepo (`snometer-data`).
3. Androidappen efter skissen, med release i Play via GitHub Actions (signerad .aab, som i kyrkokonserterna).
