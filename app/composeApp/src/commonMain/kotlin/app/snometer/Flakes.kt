package app.snometer

import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.unit.dp
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlin.random.Random

private class Flake(val x: Float, val size: Float, val dur: Float, val wobble: Float, val delay: Float)

/** Vita snöflingor som faller i rubrikraden (som i skissen). */
@Composable
fun Flakes(modifier: Modifier = Modifier) {
    val pal = LocalPal.current
    val flakes = remember {
        val r = Random(7)
        List(34) { i -> Flake((i + r.nextFloat()) / 34f, 10f + r.nextFloat() * 10f, 3.9f + r.nextFloat() * 3.1f, (r.nextFloat() * 18f - 9f), r.nextFloat() * 6f) }
    }
    val t by rememberInfiniteTransition(label = "snö").animateFloat(
        initialValue = 0f, targetValue = 600f,
        animationSpec = infiniteRepeatable(tween(600_000, easing = LinearEasing)), label = "tid",
    )
    Canvas(modifier) {
        val h = size.height
        for (f in flakes) {
            val phase = ((t + f.delay) / f.dur) % 1f
            val y = -20.dp.toPx() + phase * 76.dp.toPx()
            val x = f.x * size.width + f.wobble.dp.toPx() * sin(phase * PI).toFloat()
            // tona in upptill och ut nedtill
            val rel = y / h
            val a = when { rel < 0f -> 0f; rel < 0.22f -> rel / 0.22f; rel < 0.7f -> 1f; rel < 1f -> (1f - rel) / 0.3f; else -> 0f }
            if (a <= 0f) continue
            val r = f.size.dp.toPx() / 2f
            val rot = phase * PI.toFloat()
            for (pass in 0..1) {
                val color = if (pass == 0) pal.flakeEdge.copy(alpha = pal.flakeEdge.alpha * a * 0.6f) else pal.flake.copy(alpha = a)
                val w = if (pass == 0) r / 2.6f else r / 4.2f
                for (k in 0..2) {
                    val ang = rot + k * (PI / 3).toFloat()
                    val dx = cos(ang) * r; val dy = sin(ang) * r
                    drawLine(color, Offset(x - dx, y - dy), Offset(x + dx, y + dy), strokeWidth = w, cap = StrokeCap.Round)
                }
            }
        }
    }
}
