package app.snometer

/** StoreKit 2 kopplas in när iOS-appen byggs; tills dess finns inget köp på iOS (och ingen betalvägg). */
actual object Billing {
    actual fun start(onState: (Boolean, String?) -> Unit) {}
    actual fun buy(onResult: (Buy) -> Unit) { onResult(Buy.UNAVAILABLE) }
}
