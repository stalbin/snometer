# Snometer – uppgifter till Google Play Console

Allt som Play Console frågar efter, i den ordning det brukar komma. Texterna per språk finns längst ned och kan klistras in rakt av; teckengränserna är kontrollerade.

## Grunduppgifter

| Fält | Värde |
|---|---|
| Paketnamn | `app.snometer` |
| Standardspråk | Engelska (Storbritannien) – en-GB |
| Appnamn (standard) | Snometer – snow depth |
| App eller spel | App |
| Gratis eller betald | **Gratis** (engångsköpet blir ett köp i appen; en gratisapp kan aldrig bli betald) |
| Kategori | Väder |
| Taggar | Väder, Resor, Sport |
| E-post (kontakt) | staffan@claraverba.com |
| Webbplats | https://stalbin.github.io/snometer/ (valfritt) |
| Integritetspolicy | https://stalbin.github.io/snometer/integritet.html |

## Appinnehåll (Policy → Appinnehåll)

**Appåtkomst:** Alla funktioner är tillgängliga utan särskild åtkomst (ingen inloggning).
*När köpet i appen finns: ange att allt är öppet under tre dagars provperiod, eller lägg in testkonton för granskarna.*

**Annonser:** Nej, appen innehåller inga annonser.

**Innehållsklassificering (IARC):**
- Kategori: Referens, nyheter eller utbildning
- Våld, sex, svordomar, droger, spel om pengar: Nej på allt
- Användare kan interagera eller dela innehåll: Nej
- Delar användarens plats: Nej
- Köp i appen: **Ja** (engångsköpet "unlock")

**Målgrupp:** 13 år och äldre (13–15, 16–17, 18+). Väljer man under 13 gäller Googles familjeregler, vilket inte behövs.

**Datasäkerhet:**
- Samlar appen in eller delar några av de obligatoriska användardatatyperna? **Nej**
- (Om frågan kommer) Krypteras data vid överföring? Ja – all hämtning går via https
- Kan användare begära att data raderas? Ej tillämpligt – ingen data samlas in

**Övriga frågor:** Myndighetsapp – Nej. Finansiella funktioner – Inga. Hälsoappar – Nej. Nyhetsapp – Nej. Covid-19 – Nej. Behörigheter för exakt plats, foton, SMS m.m. – används inte.

## Grafik

| Bild | Krav | Fil |
|---|---|---|
| Appikon | 512×512 PNG | `ikon/snometer-512.png` |
| Funktionsgrafik | 1024×500 PNG/JPG | `ikon/snometer-funktionsgrafik.png` (ritas av `ikon/funktionsgrafik.py` + `.sh`) |
| Skärmbilder telefon | minst 2, 16:9 eller 9:16, 320–3840 px | ta på HONOR:n (t.ex. kort för Åre, filterpanelen, välkomstrutan) |
| Skärmbilder surfplatta | valfritt | – |

## Version och testning

- AAB: artefakten **snometer-aab** från senaste gröna körningen av arbetsflödet *Android*.
- versionCode = körningens nummer, så varje nytt bygge kan laddas upp.
- Börja med **intern testning** (direkt) och sedan **sluten testning** (12 testare i 14 dagar för nya privatkonton) innan produktion.
- Versionsanteckningar, t.ex.: `Första versionen av Snometer.`

---

# Texter per språk

Lägg till språken under *Butiksnärvaro → Huvudsida i butiken → Hantera översättningar*.

## Svenska – `sv-SE`

**Appnamn** (18/30)

```
Snometer – snödjup
```

**Kort beskrivning** (69/80)

```
Snödjup i dag och femårssnitt för 1 400 orter och skidorter i Europa.
```

**Fullständig beskrivning** (781/4000)

```
Hur mycket snö brukar det ligga? Snometer visar snödjupet för över 1 400 orter och skidorter, så att du kan planera skidresan, vintersemestern eller långfärden till rätt plats och rätt vecka.

• Snödjup i dag – senaste mätningen från närmaste station
• Snitt för valfritt datum eller period, räknat på de fem senaste vintrarna
• Snitt för veckan och månaden, och hur många vintrar som klarat ditt snökrav
• Kurva över hela säsongen november–april
• Filtrera på minsta snödjup, område, land och typ (ort eller skidort)

Områden: Norden, Alperna, Pyrenéerna, Karpaterna, Kaukasus och Baltikum.

Uppgifterna kommer från nationella väderinstitut och snömodeller och uppdateras varje natt. Appen fungerar även utan nät med senast hämtade data. 16 språk. Ingen reklam, inget konto, ingen spårning.
```

## Norsk – `no-NO`

**Appnamn** (19/30)

```
Snometer – snødybde
```

**Kort beskrivning** (69/80)

```
Snødybde i dag og femårssnitt for 1 400 steder og skisteder i Europa.
```

**Fullständig beskrivning** (741/4000)

```
Hvor mye snø pleier det å ligge? Snometer viser snødybden for over 1 400 steder og skisteder, så du kan planlegge skituren eller vinterferien til riktig sted og riktig uke.

• Snødybde i dag – siste måling fra nærmeste stasjon
• Snitt for valgfri dato eller periode, beregnet på de fem siste vintrene
• Snitt for uken og måneden, og hvor mange vintre som klarte snøkravet ditt
• Kurve over hele sesongen november–april
• Filtrer på minste snødybde, område, land og type (sted eller skisted)

Områder: Norden, Alpene, Pyreneene, Karpatene, Kaukasus og Baltikum.

Dataene kommer fra nasjonale værinstitutter og snømodeller og oppdateres hver natt. Appen fungerer også uten nett med sist hentede data. 16 språk. Ingen reklame, ingen konto, ingen sporing.
```

## Dansk – `da-DK`

**Appnamn** (19/30)

```
Snometer – snedybde
```

**Kort beskrivning** (72/80)

```
Snedybde i dag og femårsgennemsnit for 1.400 byer og skisteder i Europa.
```

**Fullständig beskrivning** (741/4000)

```
Hvor meget sne plejer der at ligge? Snometer viser snedybden for over 1.400 byer og skisteder, så du kan planlægge skiferien til det rigtige sted og den rigtige uge.

• Snedybde i dag – seneste måling fra nærmeste station
• Gennemsnit for valgfri dato eller periode, beregnet på de fem seneste vintre
• Gennemsnit for ugen og måneden, og hvor mange vintre der klarede dit snekrav
• Kurve over hele sæsonen november–april
• Filtrér på mindste snedybde, område, land og type (by eller skisted)

Områder: Norden, Alperne, Pyrenæerne, Karpaterne, Kaukasus og Baltikum.

Data kommer fra nationale vejrinstitutter og snemodeller og opdateres hver nat. Appen virker også uden net med senest hentede data. 16 sprog. Ingen reklamer, ingen konto, ingen sporing.
```

## Suomi – `fi-FI`

**Appnamn** (22/30)

```
Snometer – lumensyvyys
```

**Kort beskrivning** (78/80)

```
Lumensyvyys tänään ja viiden vuoden keskiarvo 1 400 paikkakunnalle Euroopassa.
```

**Fullständig beskrivning** (782/4000)

```
Paljonko lunta yleensä on? Snometer näyttää lumensyvyyden yli 1 400 paikkakunnalle ja hiihtokeskukselle, joten voit suunnitella hiihtolomasi oikeaan paikkaan ja oikealle viikolle.

• Lumensyvyys tänään – uusin mittaus lähimmältä asemalta
• Keskiarvo valitulle päivälle tai jaksolle viiden viime talven ajalta
• Viikon ja kuukauden keskiarvo sekä kuinka monena talvena lumiraja täyttyi
• Koko kauden käyrä marraskuusta huhtikuuhun
• Suodata vähimmäislumen, alueen, maan ja tyypin mukaan (paikkakunta tai hiihtokeskus)

Alueet: Pohjoismaat, Alpit, Pyreneet, Karpaatit, Kaukasus ja Baltia.

Tiedot tulevat kansallisilta sääpalveluilta ja lumimalleista, ja ne päivittyvät joka yö. Sovellus toimii myös ilman verkkoa viimeksi haetuilla tiedoilla. 16 kieltä. Ei mainoksia, ei tiliä, ei seurantaa.
```

## English – `en-GB`

**Appnamn** (21/30)

```
Snometer – snow depth
```

**Kort beskrivning** (74/80)

```
Today's snow depth and five-year averages for 1,400 towns and ski resorts.
```

**Fullständig beskrivning** (769/4000)

```
How much snow is there usually? Snometer shows snow depth for more than 1,400 towns and ski resorts, so you can plan your ski trip or winter holiday for the right place and the right week.

• Snow depth today – the latest reading from the nearest station
• Average for any date or period, based on the last five winters
• Weekly and monthly averages, and how many winters met your snow limit
• A curve for the whole season, November–April
• Filter by minimum depth, region, country and type (town or ski resort)

Regions: Nordic countries, Alps, Pyrenees, Carpathians, Caucasus and the Baltics.

Data comes from national weather services and snow models and is updated every night. The app also works offline with the most recent data. 16 languages. No ads, no account, no tracking.
```

## Deutsch – `de-DE`

**Appnamn** (21/30)

```
Snometer – Schneehöhe
```

**Kort beskrivning** (68/80)

```
Schneehöhe heute und Fünfjahresmittel für 1.400 Orte und Skigebiete.
```

**Fullständig beskrivning** (845/4000)

```
Wie viel Schnee liegt normalerweise? Snometer zeigt die Schneehöhe für über 1.400 Orte und Skigebiete, damit du deinen Skiurlaub am richtigen Ort und in der richtigen Woche planen kannst.

• Schneehöhe heute – die neueste Messung der nächsten Station
• Mittel für ein beliebiges Datum oder einen Zeitraum, berechnet aus den letzten fünf Wintern
• Wochen- und Monatsmittel und in wie vielen Wintern deine Schneegrenze erreicht wurde
• Kurve über die ganze Saison November–April
• Filter nach Mindestschneehöhe, Gebiet, Land und Typ (Ort oder Skigebiet)

Gebiete: Nordische Länder, Alpen, Pyrenäen, Karpaten, Kaukasus und Baltikum.

Die Daten stammen von nationalen Wetterdiensten und Schneemodellen und werden jede Nacht aktualisiert. Die App funktioniert auch offline mit den zuletzt geladenen Daten. 16 Sprachen. Keine Werbung, kein Konto, kein Tracking.
```

## Nederlands – `nl-NL`

**Appnamn** (23/30)

```
Snometer – sneeuwhoogte
```

**Kort beskrivning** (80/80)

```
Sneeuwhoogte vandaag en vijfjarig gemiddelde voor 1.400 plaatsen en skigebieden.
```

**Fullständig beskrivning** (818/4000)

```
Hoeveel sneeuw ligt er meestal? Snometer toont de sneeuwhoogte voor meer dan 1.400 plaatsen en skigebieden, zodat je je skivakantie op de juiste plek en in de juiste week kunt plannen.

• Sneeuwhoogte vandaag – de laatste meting van het dichtstbijzijnde station
• Gemiddelde voor elke datum of periode, berekend over de laatste vijf winters
• Week- en maandgemiddelde, en hoeveel winters aan jouw sneeuwgrens voldeden
• Curve over het hele seizoen, november–april
• Filter op minimale sneeuwhoogte, gebied, land en type (plaats of skigebied)

Gebieden: Noordse landen, Alpen, Pyreneeën, Karpaten, Kaukasus en de Baltische staten.

De gegevens komen van nationale weerdiensten en sneeuwmodellen en worden elke nacht bijgewerkt. De app werkt ook offline met de laatst opgehaalde gegevens. 16 talen. Geen reclame, geen account, geen tracking.
```

## Français – `fr-FR`

**Appnamn** (27/30)

```
Snometer – hauteur de neige
```

**Kort beskrivning** (75/80)

```
Hauteur de neige du jour et moyenne sur 5 ans pour 1 400 lieux et stations.
```

**Fullständig beskrivning** (865/4000)

```
Combien de neige y a-t-il d'habitude ? Snometer affiche la hauteur de neige de plus de 1 400 localités et stations de ski, pour planifier vos vacances au bon endroit et la bonne semaine.

• Hauteur de neige aujourd'hui – la dernière mesure de la station la plus proche
• Moyenne pour n'importe quelle date ou période, calculée sur les cinq derniers hivers
• Moyennes de la semaine et du mois, et nombre d'hivers ayant atteint votre seuil
• Courbe de toute la saison, de novembre à avril
• Filtres par hauteur minimale, région, pays et type (localité ou station)

Régions : Pays nordiques, Alpes, Pyrénées, Carpates, Caucase et pays baltes.

Les données proviennent des services météorologiques nationaux et de modèles de neige, mises à jour chaque nuit. L'application fonctionne aussi hors ligne avec les dernières données. 16 langues. Sans publicité, sans compte, sans pistage.
```

## Español – `es-ES`

**Appnamn** (27/30)

```
Snometer – espesor de nieve
```

**Kort beskrivning** (75/80)

```
Espesor de nieve hoy y media de cinco años para 1.400 lugares y estaciones.
```

**Fullständig beskrivning** (822/4000)

```
¿Cuánta nieve suele haber? Snometer muestra el espesor de nieve de más de 1.400 localidades y estaciones de esquí, para planificar tus vacaciones en el lugar y la semana adecuados.

• Espesor de nieve hoy: la última medición de la estación más cercana
• Media para cualquier fecha o periodo, calculada con los cinco últimos inviernos
• Medias de la semana y del mes, y cuántos inviernos alcanzaron tu umbral
• Curva de toda la temporada, de noviembre a abril
• Filtra por espesor mínimo, zona, país y tipo (localidad o estación)

Zonas: Países nórdicos, Alpes, Pirineos, Cárpatos, Cáucaso y países bálticos.

Los datos proceden de los servicios meteorológicos nacionales y de modelos de nieve, y se actualizan cada noche. La aplicación funciona también sin conexión con los últimos datos. 16 idiomas. Sin anuncios, sin cuenta, sin rastreo.
```

## Català – `ca`

**Appnamn** (23/30)

```
Snometer – gruix de neu
```

**Kort beskrivning** (71/80)

```
Gruix de neu avui i mitjana de cinc anys per a 1.400 llocs i estacions.
```

**Fullständig beskrivning** (787/4000)

```
Quanta neu sol haver-hi? Snometer mostra el gruix de neu de més de 1.400 localitats i estacions d'esquí, per planificar les vacances al lloc i la setmana adequats.

• Gruix de neu avui: l'última mesura de l'estació més propera
• Mitjana per a qualsevol data o període, calculada amb els cinc últims hiverns
• Mitjanes de la setmana i del mes, i quants hiverns van arribar al teu llindar
• Corba de tota la temporada, de novembre a abril
• Filtra per gruix mínim, zona, país i tipus (localitat o estació)

Zones: Països nòrdics, Alps, Pirineus, Carpats, Caucas i països bàltics.

Les dades provenen dels serveis meteorològics nacionals i de models de neu, i s'actualitzen cada nit. L'aplicació també funciona sense connexió amb les últimes dades. 16 idiomes. Sense anuncis, sense compte, sense seguiment.
```

## Italiano – `it-IT`

**Appnamn** (23/30)

```
Snometer – altezza neve
```

**Kort beskrivning** (74/80)

```
Altezza neve di oggi e media di cinque anni per 1.400 località e stazioni.
```

**Fullständig beskrivning** (814/4000)

```
Quanta neve c'è di solito? Snometer mostra l'altezza della neve per oltre 1.400 località e stazioni sciistiche, per pianificare la settimana bianca nel posto e nella settimana giusti.

• Altezza neve oggi – l'ultima misura della stazione più vicina
• Media per qualsiasi data o periodo, calcolata sugli ultimi cinque inverni
• Medie della settimana e del mese, e quanti inverni hanno raggiunto la tua soglia
• Curva dell'intera stagione, da novembre ad aprile
• Filtra per altezza minima, area, paese e tipo (località o stazione)

Aree: Paesi nordici, Alpi, Pirenei, Carpazi, Caucaso e Paesi baltici.

I dati provengono dai servizi meteorologici nazionali e da modelli della neve e vengono aggiornati ogni notte. L'app funziona anche offline con gli ultimi dati. 16 lingue. Niente pubblicità, nessun account, nessun tracciamento.
```

## Slovenščina – `sl`

**Appnamn** (23/30)

```
Snometer – višina snega
```

**Kort beskrivning** (70/80)

```
Današnja višina snega in petletno povprečje za 1400 krajev in smučišč.
```

**Fullständig beskrivning** (754/4000)

```
Koliko snega je običajno? Snometer prikazuje višino snega za več kot 1400 krajev in smučišč, da lahko smučanje načrtujete na pravem mestu in v pravem tednu.

• Višina snega danes – zadnja meritev najbližje postaje
• Povprečje za poljuben datum ali obdobje, izračunano iz zadnjih petih zim
• Tedensko in mesečno povprečje ter koliko zim je doseglo vašo mejo
• Krivulja za vso sezono, od novembra do aprila
• Filtri po najmanjši višini, območju, državi in vrsti (kraj ali smučišče)

Območja: Nordijske države, Alpe, Pireneji, Karpati, Kavkaz in Baltik.

Podatki prihajajo od nacionalnih meteoroloških služb in snežnih modelov in se posodobijo vsako noč. Aplikacija deluje tudi brez povezave z zadnjimi podatki. 16 jezikov. Brez oglasov, brez računa, brez sledenja.
```

## Čeština – `cs-CZ`

**Appnamn** (22/30)

```
Snometer – výška sněhu
```

**Kort beskrivning** (75/80)

```
Dnešní výška sněhu a pětiletý průměr pro 1 400 míst a lyžařských středisek.
```

**Fullständig beskrivning** (719/4000)

```
Kolik sněhu obvykle leží? Snometer ukazuje výšku sněhu pro více než 1 400 míst a lyžařských středisek, abyste mohli lyžování naplánovat na správné místo a správný týden.

• Výška sněhu dnes – poslední měření nejbližší stanice
• Průměr pro libovolné datum nebo období, z posledních pěti zim
• Týdenní a měsíční průměr a kolik zim splnilo váš limit
• Křivka celé sezóny od listopadu do dubna
• Filtry podle minimální výšky, oblasti, země a typu (místo nebo středisko)

Oblasti: Severské země, Alpy, Pyreneje, Karpaty, Kavkaz a Pobaltí.

Data pocházejí od národních meteorologických služeb a sněhových modelů a aktualizují se každou noc. Aplikace funguje i offline s posledními daty. 16 jazyků. Bez reklam, bez účtu, bez sledování.
```

## Slovenčina – `sk`

**Appnamn** (22/30)

```
Snometer – výška snehu
```

**Kort beskrivning** (77/80)

```
Dnešná výška snehu a päťročný priemer pre 1 400 miest a lyžiarskych stredísk.
```

**Fullständig beskrivning** (752/4000)

```
Koľko snehu zvyčajne leží? Snometer ukazuje výšku snehu pre viac ako 1 400 miest a lyžiarskych stredísk, aby ste si lyžovačku naplánovali na správne miesto a správny týždeň.

• Výška snehu dnes – posledné meranie najbližšej stanice
• Priemer pre ľubovoľný dátum alebo obdobie, z posledných piatich zím
• Týždenný a mesačný priemer a koľko zím splnilo váš limit
• Krivka celej sezóny od novembra do apríla
• Filtre podľa minimálnej výšky, oblasti, krajiny a typu (miesto alebo stredisko)

Oblasti: Severské krajiny, Alpy, Pyreneje, Karpaty, Kaukaz a Pobaltie.

Údaje pochádzajú od národných meteorologických služieb a snehových modelov a aktualizujú sa každú noc. Aplikácia funguje aj offline s poslednými údajmi. 16 jazykov. Bez reklám, bez účtu, bez sledovania.
```

## Polski – `pl-PL`

**Appnamn** (26/30)

```
Snometer – pokrywa śnieżna
```

**Kort beskrivning** (72/80)

```
Dzisiejsza pokrywa śnieżna i średnia z 5 lat dla 1400 miejsc i ośrodków.
```

**Fullständig beskrivning** (765/4000)

```
Ile śniegu zwykle leży? Snometer pokazuje grubość pokrywy śnieżnej dla ponad 1400 miejscowości i ośrodków narciarskich, aby zaplanować wyjazd we właściwe miejsce i na właściwy tydzień.

• Pokrywa śnieżna dziś – najnowszy pomiar z najbliższej stacji
• Średnia dla dowolnej daty lub okresu, z ostatnich pięciu zim
• Średnia tygodniowa i miesięczna oraz ile zim spełniło Twój próg
• Krzywa całego sezonu, od listopada do kwietnia
• Filtry według minimalnej grubości, obszaru, kraju i typu (miejscowość lub ośrodek)

Obszary: Kraje nordyckie, Alpy, Pireneje, Karpaty, Kaukaz i kraje bałtyckie.

Dane pochodzą z krajowych służb meteorologicznych i modeli śniegu i są aktualizowane co noc. Aplikacja działa też offline z ostatnimi danymi. 16 języków. Bez reklam, bez konta, bez śledzenia.
```

## Magyar – `hu-HU`

**Appnamn** (22/30)

```
Snometer – hóvastagság
```

**Kort beskrivning** (72/80)

```
Mai hóvastagság és ötéves átlag 1400 településre és síterepre Európában.
```

**Fullständig beskrivning** (760/4000)

```
Mennyi hó szokott lenni? A Snometer több mint 1400 település és síterep hóvastagságát mutatja, hogy a síelést a megfelelő helyre és hétre tervezhesd.

• Mai hóvastagság – a legközelebbi állomás legfrissebb mérése
• Átlag bármely napra vagy időszakra az utolsó öt tél alapján
• Heti és havi átlag, és hány télen teljesült a hóhatárod
• Az egész szezon görbéje novembertől áprilisig
• Szűrés minimális hóvastagság, terület, ország és típus (település vagy síterep) szerint

Területek: Északi országok, Alpok, Pireneusok, Kárpátok, Kaukázus és a Baltikum.

Az adatok nemzeti meteorológiai szolgálatoktól és hómodellekből származnak, és minden éjjel frissülnek. Az alkalmazás internet nélkül is működik a legutóbbi adatokkal. 16 nyelv. Nincs reklám, nincs fiók, nincs követés.
```
