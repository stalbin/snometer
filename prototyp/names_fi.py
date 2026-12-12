import json
kom={x['fi']['value']:x.get('sv',{}).get('value') or x['fi']['value'] for x in json.load(open('fi_kommuner.json'))['results']['bindings']}
kom.update({"Helsinki-Vantaa":"Helsingfors-Vanda"})
GEN={"lentoasema":"flygplats","lentokenttä":"flygfält","kirkonkylä":"kyrkby","kylä":"by","satama":"hamn","majakka":"fyr","matkailukeskus":"turistcenter","asema":"station","rautatieasema":"järnvägsstation","kyläkeskus":"bycentrum"}
# granskade lokala svenska namn (Wikidata-träffar som är rätt plats)
LOC={"Artukainen":"Artukais","Kaisaniemi":"Kajsaniemi","Kemiö":"Kimito","Klemettilä":"Klemetsö","Kumpula":"Gumtäkt","Lammi":"Lampis","Nuuksio":"Noux",
     "Rankki":"Rankö","Riimala":"Rimal","Santahaka":"Sandhagen","Tapiola":"Hagalund","Ylimarkku":"Övermark","Hyvinkäänkylä":"Hyvingeby","Kaaresuvanto":"Karesuvanto"}
def station_sv(name):
    w=name.split()
    for n in range(len(w),0,-1):
        if " ".join(w[:n]) in kom: head=[kom[" ".join(w[:n])]]; rest=w[n:]; break
    else: head=[w[0]]; rest=w[1:]
    return " ".join(head+[GEN.get(x,LOC.get(x,x)) for x in rest])
# skidorter: OSM-namn -> (finska, svenska)
SKI={"Aavasaksanrinteet":("Aavasaksa","Aavasaksa"),"Germundö Alpin":("Germundö","Germundö"),"Haukkavuoren laskettelurinne":("Haukkavuori","Haukkavuori"),
"Hetta Hiihtomaa":("Hetta","Hetta"),"Hiihtokeskus Himosvuori":("Himos","Himos"),"Hiihtokeskus Luosto-Ski":("Luosto","Luosto"),"Hiihtokeskus Ukkohalla":("Ukkohalla","Ukkohalla"),
"Hirvensalon Hiihtokeskus":("Hirvensalo (Turku)","Hirvensalo (Åbo)"),"Kalpalinna":("Kalpalinna","Kalpalinna"),"Kiririnteet":("Kiri","Kiri"),"Kommatti":("Kommatti","Kommatti"),
"Lakis":("Lakis","Lakis"),"Laskettelukeskus Mustavaara":("Mustavaara","Mustavaara"),"Levin hiihtokeskus":("Levi","Levi"),"Maarianvaaran hiihtokeskus":("Maarianvaara","Maarianvaara"),
"Messilän Lumikeskus":("Messilä (Lahti)","Messilä (Lahtis)"),"Mielakan Rinnekeskus":("Mielakka","Mielakka"),"Mäenpään hiihtokeskus":("Mäenpää","Mäenpää"),"Olos Ski Resort":("Olos","Olos"),
"Ounasvaaran päärinteet":("Ounasvaara (Rovaniemi)","Ounasvaara (Rovaniemi)"),"Paljakan matkailu- ja hiihtokeskus":("Paljakka","Paljakka"),"Pallas Ski Resort":("Pallas","Pallas"),
"Peuranmäki":("Peuranmäki","Peuranmäki"),"Porvoo Ski":("Porvoo Ski","Porvoo Ski (Borgå)"),"Pyhä Ski Resort":("Pyhä","Pyhä"),"Pääskyvuori":("Pääskyvuori","Pääskyvuori"),
"Riihivuori Resort":("Riihivuori","Riihivuori"),"Ritavalkean laskettelurinne":("Ritavalkea","Ritavalkea"),"Rukatunturi":("Ruka","Ruka"),"Ruunarinteet":("Ruunarinteet (Savonlinna)","Ruunarinteet (Nyslott)"),
"Salla Ski Resort":("Salla","Salla"),"Sappee":("Sappee","Sappee"),"Saukkovaaran laskettelukeskus":("Saukkovaara","Saukkovaara"),"Serena Ski":("Serena (Espoo)","Serena (Esbo)"),
"Ski Saariselkä":("Saariselkä","Saariselkä"),"Solvalla Swinghill":("Solvalla (Espoo)","Solvalla (Esbo)"),"Sotkanrinteet":("Sotkanrinteet","Sotkanrinteet"),"Suomutunturi":("Suomu","Suomu"),
"Sveitsin Hiihtokeskus":("Sveitsi (Hyvinkää)","Sveitsi (Hyvinge)"),"Tahko":("Tahko","Tahko"),"Taivalvaaran Hiihtokeskus":("Taivalvaara","Taivalvaara"),"Tornimäen laskettelukeskus":("Tornimäki","Tornimäki"),
"Tottorakka":("Tottorakka (Rovaniemi)","Tottorakka (Rovaniemi)"),"Ukko-Kolin hiihtokeskus":("Koli","Koli"),"Uuperinrinteet":("Uuperi","Uuperi"),"Vihti Ski Center":("Vihti Ski Center","Vihti Ski Center (Vichtis)"),
"Vimpelinvaaran laskettelurinne":("Vimpelinvaara","Vimpelinvaara"),"Vuokatinrinteet":("Vuokatti","Vuokatti"),"Ylläs Ski Resort, Ylläsjärvi":("Ylläs (Ylläsjärvi)","Ylläs (Ylläsjärvi)"),
"Ylläs Ski Resort, Äkäslompolo":("Ylläs (Äkäslompolo)","Ylläs (Äkäslompolo)"),"Öjberget":("Öjberget","Öjberget"),"Iso-Syöte":("Iso-Syöte","Iso-Syöte"),"Kilpisjärvi":("Kilpisjärvi","Kilpisjärvi"),"Kontiolahden ampumahiihtokeskus":("Kontiolahti ampumahiihtostadion","Kontiolax skidskyttestadion")}
fi=json.load(open("weekly_fi.json"))
for s in fi.values(): s["names"]={"fi":s["name"],"sv":station_sv(s["name"])}
json.dump(fi,open("weekly_fi.json","w"),ensure_ascii=False)
ski=json.load(open("weekly_fi_ski.json")); miss=[]
for k,r in ski.items():
    if k in SKI: r["names"]={"fi":SKI[k][0],"sv":SKI[k][1]}
    else: miss.append(k)
    st=fi[r["station"]]["names"]; r["station_names"]=st
json.dump(ski,open("weekly_fi_ski.json","w"),ensure_ascii=False)
print("skidorter utan namnpar:",miss)
ch=[(s["names"]["fi"],s["names"]["sv"]) for s in fi.values() if s["names"]["fi"]!=s["names"]["sv"]]
print(len(fi),"stationer,",len(ch),"får annat namn på svenska. Exempel:")
for a,b in sorted(ch)[:200]: print(f"  {a:36} -> {b}")
