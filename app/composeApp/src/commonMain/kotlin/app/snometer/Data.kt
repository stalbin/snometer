package app.snometer

import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

/** data.json från snometer-data (samma format som skissen läser). */
@Serializable
data class SnowData(val today: String, val period: String, val places: List<Place>)

@Serializable
data class Place(
    val n: String,                              // namn
    val ns: Map<String, String>? = null,        // namn per språk
    val c: String,                              // landskod
    val g: String,                              // område (Norden, Alperna …)
    val t: String,                              // "skidort" eller "ort"
    val la: Double,
    val lo: Double? = null,
    val st: Station? = null,                    // historikens station
    val cur: Current? = null,                   // dagens värde
    val d: Map<String, String> = emptyMap(),    // säsong -> 181 dagsvärden, kommaseparerade
    val r: Boolean = true,                      // säkert värde
    val note: Map<String, String>? = null,
    val nk: NoteKey? = null,                    // förbehåll som mall + värden
    val q: List<String> = emptyList(),          // sökbara namn
    val m: Boolean = false,                     // modellvärde
)

@Serializable
data class Station(
    val name: String = "",
    val dist: Double? = null,
    val alt: Double? = null,
    val src: String = "",
    val names: Map<String, String>? = null,
)

@Serializable
data class Current(
    val state: String = "missing",              // fresh, delayed, missing
    val date: String? = null,
    val cm: Double? = null,
    val station: String? = null,
    val age_days: Int? = null,
    val other_station: Boolean? = null,
    val station_dist: Double? = null,
    val station_alt: Double? = null,
)

@Serializable
data class NoteKey(
    val k: String,
    val st: String? = null,
    val km: Double? = null,
    val alt: Double? = null,
    val n: Int? = null,
    val tot: Int? = null,
    val cc: String? = null,
    val low: Boolean? = null,
)

val json = Json { ignoreUnknownKeys = true; coerceInputValues = true; isLenient = true }

/** En ort med avkodade dagsserier och femårssnitt per dag. */
class Spot(val p: Place) {
    /** säsong (startår) -> 181 värden, null = ingen mätning */
    val seasons: List<Pair<String, List<Int?>>> = p.d.entries.sortedBy { it.key }.map { (y, s) ->
        y to s.split(",").map { it.toIntOrNull() }
    }
    val mean: List<Double?> = run {
        val need = maxOf(1, (seasons.size + 1) / 2)
        List(DAYS) { i ->
            val xs = seasons.mapNotNull { it.second.getOrNull(i) }
            if (xs.size >= need) xs.average() else null
        }
    }
    val search: String = fold(p.q.joinToString(" ") + " " + p.n + " " + (p.ns?.values?.joinToString(" ") ?: ""))
}

private val FOLD: Map<Char, String> = listOf(
    "àáâãäåāăą" to "a", "æ" to "ae", "çćčĉ" to "c", "ďđ" to "d", "èéêëēěęė" to "e", "ğ" to "g",
    "ìíîïīı" to "i", "ĺľłļ" to "l", "ñńňņ" to "n", "òóôõöøōő" to "o", "œ" to "oe", "ŕř" to "r",
    "śšşș" to "s", "ß" to "ss", "ťţț" to "t", "ùúûüūůű" to "u", "ýÿ" to "y", "źžż" to "z", "þ" to "th",
).flatMap { (cs, to) -> cs.map { it to to } }.toMap()

/** Gemener utan accenter, så att "roldal" hittar Røldal och "zurich" Zürich. */
fun fold(s: String): String {
    val sb = StringBuilder(s.length)
    for (c in s.lowercase()) sb.append(FOLD[c] ?: c.toString())
    return sb.toString()
}

fun parseData(text: String): Pair<SnowData, List<Spot>> {
    val d = json.decodeFromString(SnowData.serializer(), text)
    return d to d.places.map { Spot(it) }
}
