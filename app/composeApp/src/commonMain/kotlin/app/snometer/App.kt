package app.snometer

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import app.snometer.res.Res
import io.ktor.client.HttpClient
import io.ktor.client.request.get
import io.ktor.client.statement.bodyAsText
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.jsonObject
import org.jetbrains.compose.resources.ExperimentalResourceApi

/** Datan skrivs varje natt av arbetsflödet "Nattlig data" i stalbin/snometer. */
const val DATA_URL = "https://raw.githubusercontent.com/stalbin/snometer-data/main/data.json"
const val PREF_LANG = "snodjup-lang"
const val PREF_WELCOME = "snodjup-welcome"
const val WELCOME_VERSION = "6"
const val PREF_GUIDE = "snodjup-guide"

@OptIn(ExperimentalResourceApi::class)
private suspend fun loadLangs(): Langs =
    Langs(json.parseToJsonElement(Res.readBytes("files/i18n.json").decodeToString()).jsonObject)

private suspend fun fetchData(): String = HttpClient().use { it.get(DATA_URL).bodyAsText() }

class Loaded(val data: SnowData, val spots: List<Spot>)

/** Gemensam startpunkt för Android och iOS. */
@Composable
fun App() {
    var langs by remember { mutableStateOf<Langs?>(null) }
    var code by remember { mutableStateOf("en") }
    var loaded by remember { mutableStateOf<Loaded?>(null) }
    var failed by remember { mutableStateOf(false) }
    // provperiod och köp
    var owned by remember { mutableStateOf(Platform.getPref(PREF_OWNED) == "1") }
    var price by remember { mutableStateOf<String?>(null) }
    var result by remember { mutableStateOf<Buy?>(null) }
    var now by remember { mutableStateOf(Platform.now()) }
    // Android: provperioden räknas från första starten. iOS: från gratisköpet "3-day Trial".
    val localFirst = remember { if (Billing.trialIsPurchase) null else trialStart(Platform.now()) }
    var storeFirst by remember { mutableStateOf(Platform.getPref(PREF_TRIAL_STORE)?.toLongOrNull()) }
    val first = localFirst ?: storeFirst
    val onState: (StoreState) -> Unit = { st ->
        owned = st.owned
        if (st.price != null) price = st.price
        Platform.setPref(PREF_OWNED, if (st.owned) "1" else "0")
        st.trialStart?.let { storeFirst = it; Platform.setPref(PREF_TRIAL_STORE, it.toString()) }
    }
    val buy: () -> Unit = { result = null; Billing.buy(false) { result = it } }
    val startTrial: () -> Unit = { result = null; Billing.buy(true) { if (it != Buy.OK) result = it } }
    LaunchedEffect(Unit) {
        if (!Platform.paywall) return@LaunchedEffect
        Billing.start(onState)
        while (true) { delay(60_000); now = Platform.now() }   // provperioden kan ta slut medan appen är öppen
    }

    LaunchedEffect(Unit) {
        val l = withContext(Dispatchers.Default) { loadLangs() }
        code = l.choose(Platform.getPref(PREF_LANG), Platform.languages())
        langs = l
        // först det som sparades förra gången, sedan färsk data från nätet
        withContext(Dispatchers.Default) {
            Platform.readCache()?.let { t -> runCatching { parseData(t) }.getOrNull() }
        }?.let { (d, s) -> loaded = Loaded(d, s) }
        try {
            val text = withContext(Dispatchers.Default) { fetchData() }
            val (d, s) = withContext(Dispatchers.Default) { parseData(text) }
            loaded = Loaded(d, s)
            withContext(Dispatchers.Default) { Platform.writeCache(text) }
        } catch (e: Exception) {
            if (loaded == null) failed = true
        }
    }

    SnometerTheme {
        val pal = LocalPal.current
        Box(Modifier.fillMaxSize().background(pal.bg).windowInsetsPadding(WindowInsets.safeDrawing)) {
            val l = langs
            if (l != null) {
                val left = first?.let { trialDaysLeft(it, now) }
                if (Platform.paywall && !owned && (left == null || left == 0)) {
                    Paywall(l[code], l.app, price, result, trialOffer = first == null, onTrial = startTrial, onBuy = buy,
                        onRestore = { result = null; Billing.start(onState) })
                } else {
                    MainScreen(
                        langs = l, code = code,
                        onLang = { code = it; Platform.setPref(PREF_LANG, it) },
                        loaded = loaded, failed = failed,
                        banner = if (Platform.paywall && !owned && left != null) { L -> TrialBanner(L, left, price, result, buy) } else null,
                    )
                }
            }
        }
    }
}
