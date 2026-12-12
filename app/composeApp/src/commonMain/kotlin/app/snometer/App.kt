package app.snometer

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

const val APP = "Snometer"

private val Sky = Color(0xFF4FA3E0)
private val Ink = Color(0xFF13263A)

/** Gemensam startpunkt för Android och iOS. Än så länge bara en startskärm. */
@Composable
fun App() {
    MaterialTheme(colorScheme = lightColorScheme(primary = Sky, onBackground = Ink, background = Color(0xFFDFEBF8))) {
        Column(
            modifier = Modifier.fillMaxSize().background(MaterialTheme.colorScheme.background).padding(24.dp),
            verticalArrangement = Arrangement.Center,
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text(APP, style = MaterialTheme.typography.displaySmall, color = Ink)
            Text("Snödjup", style = MaterialTheme.typography.titleMedium, color = Ink)
        }
    }
}
