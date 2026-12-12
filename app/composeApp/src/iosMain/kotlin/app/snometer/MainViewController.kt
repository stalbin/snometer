package app.snometer

import androidx.compose.ui.window.ComposeUIViewController

/** Anropas från iOS-appen (Swift) för att visa det gemensamma gränssnittet. */
fun MainViewController() = ComposeUIViewController { App() }
