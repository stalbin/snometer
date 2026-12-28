package app.snometer

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive

/** Ett språk ur i18n.json (genererad från skissens i18n.js med app/tools/i18n_export.js). */
class Lang(val code: String, private val o: JsonObject) {
    fun s(k: String): String = (o[k] as? JsonPrimitive)?.contentOrNull ?: ""
    private fun obj(k: String): JsonObject? = o[k] as? JsonObject
    private fun list(k: String): List<String> = (o[k] as? JsonArray)?.map { it.jsonPrimitive.content } ?: emptyList()

    val name = s("name")
    /** Områdesnamn i ordning (Norden, Alperna …) */
    val groups: List<Pair<String, String>> = obj("G")?.entries?.map { it.key to it.value.jsonPrimitive.content } ?: emptyList()
    fun group(k: String) = groups.firstOrNull { it.first == k }?.second ?: k
    fun N(k: String): String = obj("N")?.get(k)?.jsonPrimitive?.contentOrNull ?: ""
    fun W(k: String): String = obj("W")?.get(k)?.jsonPrimitive?.contentOrNull ?: ""
    fun country(cc: String): String = obj("countries")?.get(cc)?.jsonPrimitive?.contentOrNull ?: cc

    /** Bruksanvisningen (U i i18n.json). {nyckel} i texten ersätts med språkets text för nyckeln, t.ex. {q} = "Sök ort". */
    fun U(k: String): String = obj("U")?.get(k)?.jsonPrimitive?.contentOrNull ?: ""
    val guide: List<Pair<String, String>> = (obj("U")?.get("s") as? JsonArray)?.mapNotNull { e ->
        val x = e as? JsonArray ?: return@mapNotNull null
        val fill = { t: String -> Regex("\\{(\\w+)\\}").replace(t) { m -> s(m.groupValues[1]).ifEmpty { m.value } } }
        fill(x[0].jsonPrimitive.content) to fill(x[1].jsonPrimitive.content)
    } ?: emptyList()

    private val plural = list("plural")
    /** Böjt ord, t.ex. pw("day", 3) = "dagar". */
    fun pw(kind: String, n: Int): String {
        val forms = obj("pl")?.get(kind)?.jsonObject ?: return ""
        val cat = plural.getOrNull(n) ?: "other"
        return forms[cat]?.jsonPrimitive?.contentOrNull ?: forms["other"]?.jsonPrimitive?.contentOrNull ?: ""
    }

    private val monLong = list("monLong")
    private val monShort = list("monShort")
    private val dayFmt = list("dayFmt")
    private val longFmt = list("longFmt")
    private val shortFmt = list("shortFmt")
    fun monLong(m: Int) = monLong.getOrElse(m - 1) { m.toString() }
    fun monShort(m: Int) = monShort.getOrElse(m - 1) { m.toString() }
    fun fmtDay(d: Day) = dayFmt.getOrElse(d.m - 1) { "{d}.{m}." }.replace("{d}", d.d.toString())
    fun fmtShort(d: Day) = shortFmt.getOrNull(d.m - 1)?.replace("{d}", d.d.toString())?.replace("{y}", d.y.toString()) ?: fmtLong(d)
    fun fmtLong(d: Day) = longFmt.getOrElse(d.m - 1) { "{d}.{m}.{y}" }.replace("{d}", d.d.toString()).replace("{y}", d.y.toString())

    /** Heltal med språkets tusentalsavgränsare. */
    fun nf(n: Int): String {
        val sep = s("nfSep").ifEmpty { "" }
        val raw = n.toString()
        if (sep.isEmpty() || raw.length < 4 || (raw.length == 4 && s("nf4") != "1")) return raw
        return raw.reversed().chunked(3).joinToString(sep).reversed()
    }
}

class Langs(root: JsonObject) {
    val app: String = root["app"]?.jsonPrimitive?.contentOrNull ?: "Snometer"
    val order: List<String> = root["order"]?.jsonArray?.map { it.jsonPrimitive.content } ?: emptyList()
    private val all: Map<String, Lang> = root["langs"]?.jsonObject?.mapValues { Lang(it.key, it.value.jsonObject) } ?: emptyMap()
    operator fun get(code: String): Lang = all[code] ?: all["en"] ?: all.values.first()
    fun has(code: String) = code in all
    fun all() = order.mapNotNull { all[it] }

    /** Språk från inställning, annars telefonens språk (nb/nn räknas som no), annars engelska. */
    fun choose(saved: String?, system: List<String>): String {
        if (saved != null && has(saved)) return saved
        for (l in system) {
            var b = l.lowercase().split("-", "_").first()
            if (b == "nb" || b == "nn") b = "no"
            if (has(b)) return b
        }
        return "en"
    }
}
