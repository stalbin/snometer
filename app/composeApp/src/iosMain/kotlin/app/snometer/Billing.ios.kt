package app.snometer

/** Swift-sidan (StoreBridge.swift, StoreKit 2) implementerar detta och registrerar sig i IosStoreHolder vid start. */
interface IosStore {
    fun start(listener: StoreListener)
    fun buy(product: String, listener: BuyListener)
    fun restore(listener: StoreListener)
}

/** Svar från Swift: köpt, pris (eller null) och tidpunkt för gratisköpet i ms (eller -1). */
class StoreListener(private val f: (StoreState) -> Unit) {
    fun state(owned: Boolean, price: String?, trialStart: Long) = f(StoreState(owned, price, trialStart.takeIf { it >= 0 }))
}

/** Svar från Swift efter ett köpförsök: ok, pending, cancelled, unavailable eller error. */
class BuyListener(private val f: (Buy) -> Unit) {
    fun done(result: String) = f(when (result) {
        "ok" -> Buy.OK
        "pending" -> Buy.PENDING
        "cancelled" -> Buy.CANCELLED
        "unavailable" -> Buy.UNAVAILABLE
        else -> Buy.ERROR
    })
}

object IosStoreHolder {
    var store: IosStore? = null
}

actual object Billing {
    const val UNLOCK = "unlock"
    const val TRIAL = "trial3"
    actual val trialIsPurchase: Boolean = true
    private var started = false

    actual fun start(onState: (StoreState) -> Unit) {
        val s = IosStoreHolder.store ?: return
        // första gången hämtas produkter och köp; därefter ("Återställ köp") synkas köpen med App Store
        if (started) s.restore(StoreListener(onState)) else s.start(StoreListener(onState))
        started = true
    }

    actual fun buy(trial: Boolean, onResult: (Buy) -> Unit) {
        val s = IosStoreHolder.store ?: return onResult(Buy.UNAVAILABLE)
        s.buy(if (trial) TRIAL else UNLOCK, BuyListener(onResult))
    }
}
