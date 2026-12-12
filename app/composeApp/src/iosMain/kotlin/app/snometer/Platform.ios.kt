package app.snometer

import kotlinx.cinterop.BetaInteropApi
import kotlinx.cinterop.ExperimentalForeignApi
import platform.Foundation.NSCachesDirectory
import platform.Foundation.NSDate
import platform.Foundation.timeIntervalSince1970
import platform.Foundation.NSLocale
import platform.Foundation.NSSearchPathForDirectoriesInDomains
import platform.Foundation.NSString
import platform.Foundation.NSUTF8StringEncoding
import platform.Foundation.NSUserDefaults
import platform.Foundation.NSUserDomainMask
import platform.Foundation.create
import platform.Foundation.preferredLanguages
import platform.Foundation.stringWithContentsOfFile
import platform.Foundation.writeToFile

@OptIn(ExperimentalForeignApi::class, BetaInteropApi::class)
actual object Platform {
    private val defaults get() = NSUserDefaults.standardUserDefaults
    actual fun getPref(key: String): String? = defaults.stringForKey(key)
    actual fun setPref(key: String, value: String) { defaults.setObject(value, forKey = key) }

    private fun cachePath(): String {
        val dirs = NSSearchPathForDirectoriesInDomains(NSCachesDirectory, NSUserDomainMask, true)
        return (dirs.first() as String) + "/data.json"
    }
    actual fun readCache(): String? = NSString.stringWithContentsOfFile(cachePath(), NSUTF8StringEncoding, null)
    actual fun writeCache(text: String) {
        NSString.create(string = text).writeToFile(cachePath(), atomically = true, encoding = NSUTF8StringEncoding, error = null)
    }

    actual fun languages(): List<String> = NSLocale.preferredLanguages.map { it as String }

    actual fun now(): Long = (NSDate().timeIntervalSince1970 * 1000).toLong()
    // TestFlight-testare köper i Apples sandlåda utan kostnad, så iOS behöver inget testbygge utan betalvägg
    actual val paywall: Boolean = true
}
