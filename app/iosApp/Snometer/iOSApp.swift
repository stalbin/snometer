import SwiftUI
import ComposeApp

/// Startpunkt för iOS: registrerar StoreKit-bryggan och visar det gemensamma Compose-gränssnittet.
@main
struct iOSApp: App {
    init() { StoreBridge.shared.register() }

    var body: some Scene {
        WindowGroup {
            ComposeView().ignoresSafeArea(.all)
        }
    }
}

struct ComposeView: UIViewControllerRepresentable {
    func makeUIViewController(context: Context) -> UIViewController { MainViewControllerKt.MainViewController() }
    func updateUIViewController(_ uiViewController: UIViewController, context: Context) {}
}
