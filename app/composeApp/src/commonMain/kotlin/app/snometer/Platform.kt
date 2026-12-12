package app.snometer

/** Det lilla som skiljer Android och iOS: inställningar, cachefil, telefonens språk, klockan och om köpet krävs. */
expect object Platform {
    fun getPref(key: String): String?
    fun setPref(key: String, value: String)
    fun readCache(): String?
    fun writeCache(text: String)
    fun languages(): List<String>
    /** Millisekunder sedan 1970. */
    fun now(): Long
    /** false i testbyggen utan betalvägg. */
    val paywall: Boolean
}
