package app.snometer

import kotlin.math.roundToInt

/** Säsongen löper 1 nov–30 apr: 181 dagindex (29 feb räknas som 28 feb). */
const val DAYS = 181

/** Enkelt datum utan tidszon. */
data class Day(val y: Int, val m: Int, val d: Int) : Comparable<Day> {
    val epoch: Long get() = toEpoch(y, m, d)
    operator fun plus(n: Int) = fromEpoch(epoch + n)
    override fun compareTo(other: Day) = epoch.compareTo(other.epoch)
    /** Veckodag 0 = måndag … 6 = söndag */
    val weekday: Int get() = (((epoch + 3) % 7 + 7) % 7).toInt()
    override fun toString() = "$y-${m.toString().padStart(2, '0')}-${d.toString().padStart(2, '0')}"

    companion object {
        fun parse(s: String?): Day? {
            if (s == null || s.length < 10) return null
            val p = s.substring(0, 10).split("-").mapNotNull { it.toIntOrNull() }
            return if (p.size == 3) Day(p[0], p[1], p[2]) else null
        }
        // Howard Hinnants algoritmer för dagar sedan 1970-01-01
        fun toEpoch(y0: Int, m: Int, d: Int): Long {
            val y = if (m <= 2) y0 - 1 else y0
            val era = (if (y >= 0) y else y - 399) / 400
            val yoe = y - era * 400
            val doy = (153 * (m + (if (m > 2) -3 else 9)) + 2) / 5 + d - 1
            val doe = yoe * 365 + yoe / 4 - yoe / 100 + doy
            return era * 146097L + doe - 719468
        }
        fun fromEpoch(z0: Long): Day {
            val z = z0 + 719468
            val era = (if (z >= 0) z else z - 146096) / 146097
            val doe = z - era * 146097
            val yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365
            val y = yoe + era * 400
            val doy = doe - (365 * yoe + yoe / 4 - yoe / 100)
            val mp = (5 * doy + 2) / 153
            val d = (doy - (153 * mp + 2) / 5 + 1).toInt()
            val m = (if (mp < 10) mp + 3 else mp - 9).toInt()
            return Day((if (m <= 2) y + 1 else y).toInt(), m, d)
        }
    }
}

/** (månad, dag) för varje dagindex, från 1 nov 2021 (inget skottår). */
val REF: List<Pair<Int, Int>> = List(DAYS) { i -> (Day(2021, 11, 1) + i).let { it.m to it.d } }
private val IDX: Map<Pair<Int, Int>, Int> = REF.withIndex().associate { it.value to it.index }

fun idxOf(day: Day): Int? = IDX[day.m to (if (day.m == 2 && day.d == 29) 28 else day.d)]

fun rangeIdx(a: Day, b: Day): List<Int> {
    val out = LinkedHashSet<Int>()
    var t = a
    while (t <= b) { idxOf(t)?.let { out += it }; t += 1 }
    return out.toList()
}

fun isoWeek(day: Day): Int {
    val thursday = day + (3 - day.weekday)
    val jan4 = Day(thursday.y, 1, 4)
    val week1Monday = jan4 + (-jan4.weekday)
    return ((thursday.epoch - week1Monday.epoch) / 7 + 1).toInt()
}

fun avgIdx(s: Spot, ids: List<Int>): Double? {
    val xs = ids.mapNotNull { s.mean[it] }
    return if (xs.isEmpty()) null else xs.average()
}

/** Antal vintrar där varje dag i urvalet har minst lim cm, och antal vintrar med data. */
fun winters(s: Spot, ids: List<Int>, lim: Int): Pair<Int, Int> {
    var n = 0; var k = 0
    for ((_, v) in s.seasons) {
        val xs = ids.map { v.getOrNull(it) }
        if (xs.all { it == null }) continue
        n++
        if (xs.all { it != null && it >= lim }) k++
    }
    return k to n
}

/** Valt datum eller period och de dagindex som hör till. */
class Selection(val a: Day, val b: Day?, val lang: Lang) {
    val single = b == null
    val ids: List<Int> = if (b == null) rangeIdx(a + -3, a + 3) else rangeIdx(a, b)
    val label: String = if (b == null) "${lang.fmtDay(a)} (${lang.s("smooth")})" else "${lang.fmtDay(a)}–${lang.fmtDay(b)}"
    private val mon = a + -a.weekday
    private val sun = mon + 6
    val wkIds = rangeIdx(mon, sun)
    val wkLabel: String = run {
        val span = "${lang.fmtDay(mon)}–${lang.fmtDay(sun)}"
        val wk = lang.s("wk")
        if (wk.isNotEmpty()) "${F(wk, "w" to isoWeek(a))} · $span" else span
    }
    val mIds: List<Int> = REF.withIndex().filter { it.value.first == a.m }.map { it.index }
    val mLabel: String = lang.monLong(a.m)
    val center: Int? = idxOf(a)
}

/** Ersätter {x} i en mall. */
fun F(s: String, vararg v: Pair<String, Any?>): String {
    var r = s
    for ((k, x) in v) r = r.replace("{$k}", x?.toString() ?: "{$k}")
    return r
}

fun cmText(v: Double?) = if (v == null) "–" else v.roundToInt().toString()

/** Namn på valt språk; finländska orter på finska utom i svenskt gränssnitt. */
fun pick(names: Map<String, String>?, fallback: String, cc: String, lang: String): String {
    if (names == null) return fallback
    names[lang]?.let { return it }
    if (cc == "FI") names["fi"]?.let { return it }
    return fallback
}

/** Orter vars värden kommer från NVE:s snömodell seNorge (ingen mätstation). */
val Spot.isNveModel: Boolean get() = p.st?.src == "NVE (modell)"

/** Källan på valt språk; datafilen har NVE-modellen på svenska. */
fun Spot.sourceName(L: Lang): String = if (isNveModel) L.s("nveSrc").ifEmpty { p.st?.src ?: "" } else p.st?.src ?: ""

fun Spot.name(lang: Lang) = pick(p.ns, p.n, p.c, lang.code)
fun Spot.stationName(lang: Lang) = pick(p.st?.names, p.st?.name ?: "", p.c, lang.code)

fun noteText(s: Spot, L: Lang): String {
    val k = s.p.nk ?: return ""
    val v = arrayOf(
        "st" to k.st, "km" to k.km?.roundToInt(), "alt" to k.alt?.roundToInt(), "n" to k.n, "tot" to k.tot,
        "src" to s.sourceName(L), "country" to (k.cc?.let { L.country(it) } ?: ""), "seaw" to L.pw("sea", k.n ?: 0),
    )
    var t = F(L.N(k.k), *v)
    if (k.k == "sk") t += " " + (if (k.low == true) L.N("sk_low") else L.N("sk_high"))
    return t
}

/** Dagens status: (fresh|delayed|missing, text). */
fun curText(s: Spot, L: Lang): Pair<String, String> {
    val c = s.p.cur ?: Current()
    val st0 = s.p.st
    val stn = if (c.station != null && c.station == st0?.name) s.stationName(L) else (c.station ?: "")
    return when (c.state) {
        "fresh" -> {
            var t = F(L.s(if (s.isNveModel) "freshModel" else "fresh"), "cm" to cmText(c.cm), "st" to stn, "d" to (Day.parse(c.date)?.let { L.fmtDay(it) } ?: ""))
            if (c.other_station == true) t += " · " + F(L.s("other"), "km" to c.station_dist?.roundToInt(), "alt" to c.station_alt?.roundToInt())
            "fresh" to t
        }
        "delayed" -> {
            val n = c.age_days ?: 0
            "delayed" to F(L.s(if (s.isNveModel) "delayedModel" else "delayed"), "d" to (Day.parse(c.date)?.let { L.fmtLong(it) } ?: ""), "n" to n,
                "dayw" to L.pw("day", n), "st" to stn, "cm" to cmText(c.cm))
        }
        else -> "missing" to L.s("missing")
    }
}

data class Filter(
    val query: String = "",
    val limit: Int = 30,
    val group: String = "",
    val country: String = "",
    val type: String = "",
    val reliableOnly: Boolean = false,
)

private val WIKIDATA_ID = Regex("Q\\d+")

/** Orter som klarar filtret, sorterade efter snitt (störst först) och sedan namn. */
fun filtered(spots: List<Spot>, sel: Selection, f: Filter, L: Lang): List<Pair<Double?, Spot>> {
    val q = fold(f.query.trim())
    val res = ArrayList<Pair<Double?, Spot>>()
    for (s in spots) {
        val p = s.p
        if (f.group.isNotEmpty() && p.g != f.group) continue
        if (f.country.isNotEmpty() && p.c != f.country) continue
        if (f.type.isNotEmpty() && p.t != f.type) continue
        if (f.reliableOnly && !p.r) continue
        if (WIKIDATA_ID.matches(p.n)) continue          // ort utan namn (bara Wikidata-id)
        if (q.isNotEmpty() && !s.search.contains(q)) continue
        val v = avgIdx(s, sel.ids)
        if (q.isEmpty() && f.limit > 0 && (v == null || v < f.limit)) continue
        res += v to s
    }
    return res.sortedWith(compareByDescending<Pair<Double?, Spot>> { it.first ?: -1.0 }.thenBy { it.second.name(L).lowercase() })
}

val LIMITS = listOf(0, 10, 20, 30, 50, 100)
val MONTHS = listOf(Triple(11, 0, 29), Triple(12, 30, 60), Triple(1, 61, 91), Triple(2, 92, 119), Triple(3, 120, 150), Triple(4, 151, 180))
