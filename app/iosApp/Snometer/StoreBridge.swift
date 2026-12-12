import Foundation
import StoreKit
import ComposeApp

/// StoreKit 2 för Kotlin-koden (IosStore i Billing.ios.kt).
/// Produkter i App Store Connect: "unlock" (icke-förbrukningsbar, 1 €) och "trial3" (icke-förbrukningsbar, gratis, namn "3-day Trial").
final class StoreBridge: NSObject, IosStore {
    static let shared = StoreBridge()
    private let unlockId = "unlock"
    private let trialId = "trial3"
    private var products: [String: Product] = [:]
    private var listener: StoreListener?
    private var updates: Task<Void, Never>?

    func register() {
        IosStoreHolder.shared.store = self
        // köp som blir klara utanför appen (t.ex. godkända av förälder) eller återbetalas
        updates = Task.detached { [weak self] in
            for await result in Transaction.updates {
                if case .verified(let t) = result { await t.finish() }
                await self?.refresh()
            }
        }
    }

    func start(listener: StoreListener) {
        self.listener = listener
        Task { await load(); await refresh() }
    }

    func restore(listener: StoreListener) {
        self.listener = listener
        Task {
            try? await AppStore.sync()
            await load()
            await refresh()
        }
    }

    func buy(product: String, listener: BuyListener) {
        Task {
            if products[product] == nil { await load() }
            guard let p = products[product] else { await done(listener, "unavailable"); return }
            do {
                switch try await p.purchase() {
                case .success(let verification):
                    if case .verified(let t) = verification {
                        await t.finish()
                        await refresh()
                        await done(listener, "ok")
                    } else {
                        await done(listener, "error")
                    }
                case .pending: await done(listener, "pending")
                case .userCancelled: await done(listener, "cancelled")
                @unknown default: await done(listener, "error")
                }
            } catch {
                await done(listener, "error")
            }
        }
    }

    private func load() async {
        guard let list = try? await Product.products(for: [unlockId, trialId]) else { return }
        for p in list { products[p.id] = p }
    }

    private func refresh() async {
        var owned = false
        var trialStart: Int64 = -1
        for await result in Transaction.currentEntitlements {
            guard case .verified(let t) = result, t.revocationDate == nil else { continue }
            if t.productID == unlockId { owned = true }
            if t.productID == trialId { trialStart = Int64(t.purchaseDate.timeIntervalSince1970 * 1000) }
        }
        let price = products[unlockId]?.displayPrice
        await MainActor.run { self.listener?.state(owned: owned, price: price, trialStart: trialStart) }
    }

    @MainActor private func done(_ l: BuyListener, _ result: String) { l.done(result: result) }
}
