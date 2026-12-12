package app.snometer

/** Det lilla som skiljer Android och iOS: inställningar, cachefil och telefonens språk. */
expect object Platform {
    fun getPref(key: String): String?
    fun setPref(key: String, value: String)
    fun readCache(): String?
    fun writeCache(text: String)
    fun languages(): List<String>
}
