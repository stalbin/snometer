package app.snometer

import android.app.Activity
import android.os.Handler
import android.os.Looper
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClient.BillingResponseCode
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.ProductDetails
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams
import java.lang.ref.WeakReference

/** Google Play Billing: engångsprodukten "unlock" (skapas i Play Console under Engångsprodukter). */
actual object Billing {
    const val PRODUCT = "unlock"
    private val main = Handler(Looper.getMainLooper())
    private var client: BillingClient? = null
    private var details: ProductDetails? = null
    private var activity: WeakReference<Activity>? = null
    actual val trialIsPurchase: Boolean = false
    private var onState: ((StoreState) -> Unit)? = null
    private var onBuy: ((Buy) -> Unit)? = null

    fun attach(a: Activity) { activity = WeakReference(a) }

    private fun ui(f: () -> Unit) { main.post(f) }
    private fun price(): String? = details?.oneTimePurchaseOfferDetails?.formattedPrice
    private fun report(owned: Boolean) { val cb = onState; val p = price(); ui { cb?.invoke(StoreState(owned, p, null)) } }
    private fun answer(r: Buy) { val cb = onBuy; onBuy = null; ui { cb?.invoke(r) } }

    private val listener = PurchasesUpdatedListener { r, purchases ->
        when (r.responseCode) {
            BillingResponseCode.OK -> {
                val p = purchases.orEmpty().firstOrNull { PRODUCT in it.products }
                when (p?.purchaseState) {
                    Purchase.PurchaseState.PURCHASED -> { acknowledge(p); report(true); answer(Buy.OK) }
                    Purchase.PurchaseState.PENDING -> answer(Buy.PENDING)
                    else -> answer(Buy.ERROR)
                }
            }
            BillingResponseCode.ITEM_ALREADY_OWNED -> { report(true); answer(Buy.OK) }
            BillingResponseCode.USER_CANCELED -> answer(Buy.CANCELLED)
            else -> answer(Buy.ERROR)
        }
    }

    // ett köp som inte bekräftas inom tre dagar återbetalas automatiskt av Google
    private fun acknowledge(p: Purchase) {
        if (p.isAcknowledged) return
        client?.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.purchaseToken).build()) { }
    }

    actual fun start(onState: (StoreState) -> Unit) {
        this.onState = onState
        val c = client ?: BillingClient.newBuilder(Platform.ctx)
            .setListener(listener)
            .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
            .build().also { client = it }
        if (c.isReady) { query(c); return }
        c.startConnection(object : BillingClientStateListener {
            override fun onBillingSetupFinished(r: BillingResult) { if (r.responseCode == BillingResponseCode.OK) query(c) }
            override fun onBillingServiceDisconnected() {}
        })
    }

    private fun query(c: BillingClient) {
        val product = QueryProductDetailsParams.Product.newBuilder()
            .setProductId(PRODUCT).setProductType(BillingClient.ProductType.INAPP).build()
        c.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(listOf(product)).build()) { _, res ->
            details = res.productDetailsList.firstOrNull()
            c.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build()) { r, ps ->
                if (r.responseCode != BillingResponseCode.OK) return@queryPurchasesAsync
                val p = ps.firstOrNull { PRODUCT in it.products && it.purchaseState == Purchase.PurchaseState.PURCHASED }
                p?.let(::acknowledge)
                report(p != null)
            }
        }
    }

    // provperioden på Android räknas i appen, så trial används inte här
    actual fun buy(trial: Boolean, onResult: (Buy) -> Unit) {
        val c = client; val d = details; val a = activity?.get()
        if (c == null || !c.isReady || d == null || a == null) {
            onResult(Buy.UNAVAILABLE)
            onState?.let { start(it) }   // försök koppla upp igen till nästa gång
            return
        }
        onBuy = onResult
        val params = BillingFlowParams.newBuilder().setProductDetailsParamsList(listOf(
            BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(d).build())).build()
        val r = c.launchBillingFlow(a, params)
        if (r.responseCode == BillingResponseCode.ITEM_ALREADY_OWNED) { report(true); answer(Buy.OK) }
        else if (r.responseCode != BillingResponseCode.OK) answer(Buy.ERROR)
    }
}
