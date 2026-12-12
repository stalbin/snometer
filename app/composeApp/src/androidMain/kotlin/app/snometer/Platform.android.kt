package app.snometer

import android.content.Context
import android.os.LocaleList
import java.io.File

actual object Platform {
    lateinit var ctx: Context
        private set
    fun init(context: Context) { ctx = context.applicationContext }

    private val prefs get() = ctx.getSharedPreferences("snometer", Context.MODE_PRIVATE)
    actual fun getPref(key: String): String? = prefs.getString(key, null)
    actual fun setPref(key: String, value: String) { prefs.edit().putString(key, value).apply() }

    private val cache get() = File(ctx.filesDir, "data.json")
    actual fun readCache(): String? = runCatching { cache.takeIf { it.exists() }?.readText() }.getOrNull()
    actual fun writeCache(text: String) {
        runCatching {
            val tmp = File(ctx.filesDir, "data.json.part")
            tmp.writeText(text)
            tmp.renameTo(cache)
        }
    }

    actual fun languages(): List<String> {
        val l = LocaleList.getDefault()
        return List(l.size()) { l[it].toLanguageTag() }
    }

    actual fun now(): Long = System.currentTimeMillis()
    actual val paywall: Boolean get() = BuildConfig.PAYWALL
}
