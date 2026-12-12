package app.snometer

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color

/** Samma färger som skissen (ljust och mörkt läge). */
data class Palette(
    val bg: Color, val surface: Color, val ink: Color, val muted: Color, val line: Color,
    val accent: Color, val accentSoft: Color, val snow: Color, val warn: Color, val warnSoft: Color,
    val ok: Color, val okSoft: Color, val miss: Color, val model: Color, val modelSoft: Color,
    val flake: Color, val flakeEdge: Color,
)

val LightPal = Palette(
    bg = Color(0xFFDFEBF8), surface = Color.White, ink = Color(0xFF13263A), muted = Color(0xFF536B84), line = Color(0xFFCDDCEC),
    accent = Color(0xFF1F6FB2), accentSoft = Color(0xFFDCEBF7), snow = Color(0xFF8FC1E6), warn = Color(0xFFB26A00), warnSoft = Color(0xFFFBEED8),
    ok = Color(0xFF2C7A4B), okSoft = Color(0xFFDFF1E6), miss = Color(0xFF8A6A6A), model = Color(0xFF6A4FB2), modelSoft = Color(0xFFECE6FA),
    flake = Color.White, flakeEdge = Color(0xBF1F5A96),
)

val DarkPal = Palette(
    bg = Color(0xFF0A1726), surface = Color(0xFF132235), ink = Color(0xFFE4EDF5), muted = Color(0xFF93A6B8), line = Color(0xFF26384A),
    accent = Color(0xFF6DB3EA), accentSoft = Color(0xFF1B3348), snow = Color(0xFF3D6D92), warn = Color(0xFFF0A845), warnSoft = Color(0xFF3A2A12),
    ok = Color(0xFF6CC690), okSoft = Color(0xFF173326), miss = Color(0xFFC4A3A3), model = Color(0xFFB9A3F0), modelSoft = Color(0xFF2A2244),
    flake = Color.White, flakeEdge = Color(0x59A0CDF5),
)

val LocalPal = staticCompositionLocalOf { LightPal }

@Composable
fun SnometerTheme(content: @Composable () -> Unit) {
    val dark = isSystemInDarkTheme()
    val p = if (dark) DarkPal else LightPal
    val scheme = if (dark) darkColorScheme(primary = p.accent, background = p.bg, surface = p.surface, onBackground = p.ink, onSurface = p.ink)
    else lightColorScheme(primary = p.accent, background = p.bg, surface = p.surface, onBackground = p.ink, onSurface = p.ink)
    CompositionLocalProvider(LocalPal provides p) {
        MaterialTheme(colorScheme = scheme, content = content)
    }
}
