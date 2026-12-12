package app.snometer

import kotlin.math.ceil

/** Provperiod på tre dagar, sedan ett engångsköp (produkten "unlock" i butiken) som låser upp appen för alltid. */
const val TRIAL_DAYS = 3
private const val DAY_MS = 86_400_000L
const val PREF_FIRST = "snometer-first"
const val PREF_OWNED = "snometer-owned"

/** Hur ett köpförsök gick. */
enum class Buy { OK, PENDING, CANCELLED, UNAVAILABLE, ERROR }

/** Tidpunkten för första starten; sparas en gång och provperioden räknas därifrån. */
fun trialStart(now: Long): Long {
    Platform.getPref(PREF_FIRST)?.toLongOrNull()?.let { return it }
    Platform.setPref(PREF_FIRST, now.toString())
    return now
}

/** Påbörjade dagar kvar av provperioden; 0 betyder att den är slut. */
fun trialDaysLeft(first: Long, now: Long): Int {
    val left = first + TRIAL_DAYS * DAY_MS - now
    return if (left <= 0) 0 else ceil(left / DAY_MS.toDouble()).toInt().coerceAtMost(TRIAL_DAYS)
}

const val PREF_TRIAL_STORE = "snometer-trial-store"

/** Vad butiken vet: om appen är köpt, priset, och (iOS) när gratisköpet "3-day Trial" gjordes. */
class StoreState(val owned: Boolean, val price: String?, val trialStart: Long?)

/** Butikens köp: Google Play Billing på Android, StoreKit 2 på iOS. */
expect object Billing {
    /** true på iOS: App Store kräver att en provperiod startas med ett gratisköp ("trial3", namn "3-day Trial"). */
    val trialIsPurchase: Boolean
    /** Kopplar upp mot butiken. onState anropas när svaret kommer; utan nät eller butik kan det utebli. */
    fun start(onState: (StoreState) -> Unit)
    /** Öppnar butikens köpruta för helköpet, eller för gratisköpet som startar provperioden. */
    fun buy(trial: Boolean, onResult: (Buy) -> Unit)
}
