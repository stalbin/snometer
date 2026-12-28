package app.snometer

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.roundToInt

/** Ett resultatkort, som i skissen: namn, snitt, kurva, vecka/månad/vintrar, dagens värde och "Läs mera". */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun SpotCard(s: Spot, v: Double?, sel: Selection, limit: Int, L: Lang, period: String) {
    val pal = LocalPal.current
    val p = s.p
    var open by remember(p.n, p.g) { mutableStateOf(false) }
    Surface(shape = RoundedCornerShape(10.dp), color = pal.surface, border = BorderStroke(1.dp, pal.line)) {
        Column(Modifier.padding(horizontal = 16.dp, vertical = 14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment = Alignment.Top) {
                Column(Modifier.weight(1f)) {
                    Text(s.name(L), fontSize = 23.sp, fontWeight = FontWeight.SemiBold, color = pal.ink, lineHeight = 26.sp)
                    FlowRow(Modifier.padding(top = 6.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        Chip("${L.group(p.g)} · ${L.country(p.c)}", pal.accentSoft, pal.accent)
                        Chip(if (p.t == "skidort") L.s("ski_t") else L.s("ort_t"), pal.accentSoft, pal.accent)
                        if (p.m) Chip(L.s("model"), pal.modelSoft, pal.model)
                        else if (!p.r) Chip("⚠ " + L.s("uncertain"), pal.warnSoft, pal.warn)
                    }
                }
                // stora siffran är alltid dagens snödjup, oavsett valt datum
                val cur = p.cur
                val fresh = cur?.state == "fresh"
                val late = cur?.state == "delayed" && cur?.cm != null
                Column(horizontalAlignment = Alignment.End, modifier = Modifier.padding(start = 12.dp)) {
                    Text(L.s("todayBig"), fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = pal.muted, textAlign = TextAlign.End)
                    Row(verticalAlignment = Alignment.Bottom) {
                        Text(if (fresh || late) cmText(cur?.cm) else "–", fontSize = 34.sp, fontWeight = FontWeight.Bold, color = if (late) pal.muted else pal.ink, lineHeight = 34.sp)
                        Text("cm", fontSize = 16.sp, fontWeight = FontWeight.SemiBold, color = pal.muted, modifier = Modifier.padding(start = 2.dp, bottom = 3.dp))
                    }
                    if (fresh || late) Text(Day.parse(cur?.date)?.let { L.fmtDay(it) } ?: "", fontSize = 11.sp,
                        color = if (late) pal.warn else pal.muted, fontWeight = if (late) FontWeight.SemiBold else null, textAlign = TextAlign.End)
                }
            }

            Curve(s, sel, limit, L)

            val (wk, wn) = winters(s, sel.ids, if (limit > 0) limit else 1)
            val w = avgIdx(s, sel.wkIds)
            val m = avgIdx(s, sel.mIds)
            val winTxt = if (limit > 0) F(L.s("winOK"), "k" to wk, "n" to wn, "l" to limit) else F(L.s("winAll"), "n" to wn, "winw" to L.pw("win", wn))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Stat(if (sel.single) L.s("dateLbl") else L.s("rangeLbl"), if (v == null) L.s("nodata") else "${cmText(v)} cm", sel.label, Modifier.weight(1f))
                Stat(L.s("week"), if (w == null) L.s("nodata") else "${cmText(w)} cm", sel.wkLabel, Modifier.weight(1f))
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Stat(L.s("month"), if (m == null) L.s("nodata") else "${cmText(m)} cm", sel.mLabel, Modifier.weight(1f))
                Stat(L.s("winters"), winTxt, period, Modifier.weight(1f))
            }

            // dagens värde står redan som stora siffran; raden behövs bara när det saknas eller är försenat
            val (state, text) = curText(s, L)
            if (state != "fresh") {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    val dot = if (state == "delayed") pal.warn else pal.miss
                    Box(Modifier.size(9.dp).background(dot, CircleShape))
                    Text(L.s("today"), fontWeight = FontWeight.Bold, fontSize = 14.sp, color = pal.ink)
                }
                Text(text, fontSize = 14.sp, color = pal.ink)
            }

            HorizontalDivider(color = pal.line)
            Text((if (open) "− " else "+ ") + L.s("readmore"), color = pal.accent, fontWeight = FontWeight.SemiBold, fontSize = 14.sp,
                modifier = Modifier.clickable { open = !open }.padding(vertical = 2.dp))
            if (open) More(s, sel, L, period)
        }
    }
}

@Composable
private fun Stat(label: String, value: String, sub: String, modifier: Modifier) {
    val pal = LocalPal.current
    Column(modifier.background(pal.bg, RoundedCornerShape(8.dp)).padding(horizontal = 10.dp, vertical = 8.dp)) {
        Text(label.uppercase(), fontSize = 10.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 0.7.sp, color = pal.muted)
        Text(value, fontWeight = FontWeight.SemiBold, fontSize = 14.sp, color = pal.ink, modifier = Modifier.padding(top = 2.dp))
        Text(sub, fontSize = 11.sp, color = pal.muted)
    }
}

/** Femårssnittet per dag nov–apr, med urvalet markerat och gränsen streckad. */
@Composable
private fun Curve(s: Spot, sel: Selection, limit: Int, L: Lang) {
    val pal = LocalPal.current
    Column {
        Canvas(Modifier.fillMaxWidth().height(70.dp)) {
            val W = size.width; val H = size.height; val P = 4.dp.toPx()
            val maxV = (listOf(limit.toDouble(), 10.0) + s.mean.filterNotNull()).max() * 1.08
            fun x(i: Int) = P + i * (W - 2 * P) / (DAYS - 1)
            fun y(v: Double) = (H - P - (v / maxV) * (H - 2 * P)).toFloat()
            if (sel.ids.isNotEmpty()) {
                val lo = x(sel.ids.min()); val hi = x(sel.ids.max())
                drawRect(pal.accentSoft, topLeft = Offset(lo, 0f), size = Size(maxOf(2f, hi - lo), H))
            }
            val line = Path(); val area = Path()
            var open = false; var last = 0
            s.mean.forEachIndexed { i, v ->
                if (v == null) {
                    if (open) { area.lineTo(x(last), H - P); area.close(); open = false }
                } else {
                    if (!open) { line.moveTo(x(i), y(v)); area.moveTo(x(i), H - P); area.lineTo(x(i), y(v)); open = true }
                    else { line.lineTo(x(i), y(v)); area.lineTo(x(i), y(v)) }
                    last = i
                }
            }
            if (open) { area.lineTo(x(last), H - P); area.close() }
            drawPath(area, pal.snow.copy(alpha = 0.55f))
            drawPath(line, pal.accent, style = Stroke(width = 1.6.dp.toPx()))
            if (limit > 0) {
                val ly = y(limit.toDouble())
                drawLine(pal.warn, Offset(P, ly), Offset(W - P, ly), strokeWidth = 1.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f, 10f)))
            }
        }
        // månadsnamn under kurvan, bredd efter antal dagar
        Row(Modifier.fillMaxWidth()) {
            for ((mm, a, b) in MONTHS) Text(L.monShort(mm), fontSize = 11.sp, color = pal.muted, modifier = Modifier.weight((b - a + 1).toFloat()).padding(start = 2.dp))
        }
    }
}

@Composable
private fun More(s: Spot, sel: Selection, L: Lang, period: String) {
    val pal = LocalPal.current
    val p = s.p
    val st = p.st
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        val note = noteText(s, L)
        if (note.isNotEmpty()) {
            Text(note, fontSize = 14.sp, color = pal.ink,
                modifier = Modifier.fillMaxWidth().background(if (p.m) pal.modelSoft else pal.warnSoft, RoundedCornerShape(8.dp)).padding(horizontal = 12.dp, vertical = 10.dp))
        }
        Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
            curText(s, L).let { (state, text) -> if (state == "fresh") Info(L.s("today"), text) }
            Info(L.s("station"), if (s.isNveModel) L.s("nveSt") else s.stationName(L))
            if (!s.isNveModel) Info(L.s("dist"), st?.dist?.takeIf { it > 0 }?.let { "${it.roundToInt()} km" } ?: L.s("same"))
            st?.alt?.let { Info(L.s("alt"), "${it.roundToInt()} m") }
            Info(L.s("src"), s.sourceName(L))
            Info(L.s("period"), "$period (${s.seasons.size})")
            Info(L.s("names"), p.q.filter { it.isNotBlank() }.distinct().joinToString(" · "))
        }
        Column {
            Text("${L.s("perSeason")} (${sel.label})".uppercase(), fontSize = 11.sp, fontWeight = FontWeight.SemiBold, color = pal.muted)
            for ((y, arr) in s.seasons) {
                val xs = sel.ids.mapNotNull { arr.getOrNull(it) }
                val yy = y.toIntOrNull()
                Row(Modifier.fillMaxWidth().padding(vertical = 4.dp)) {
                    Text(if (yy != null) "$y/${(yy + 1).toString().takeLast(2)}" else y, fontSize = 13.sp, color = pal.ink, modifier = Modifier.weight(1f))
                    Text(if (xs.isEmpty()) L.s("nodata") else "${xs.average().roundToInt()} cm", fontSize = 13.sp, color = pal.ink)
                }
                HorizontalDivider(color = pal.line)
            }
        }
        Column {
            Text(L.s("monthTbl").uppercase(), fontSize = 11.sp, fontWeight = FontWeight.SemiBold, color = pal.muted)
            Row(Modifier.horizontalScroll(rememberScrollState()).padding(top = 4.dp)) {
                for ((mm, a, b) in MONTHS) {
                    val x = avgIdx(s, (a..b).toList())
                    Column(Modifier.width(56.dp), horizontalAlignment = Alignment.End) {
                        Text(L.monShort(mm), fontSize = 12.sp, color = pal.muted, fontWeight = FontWeight.SemiBold)
                        Text(if (x == null) "–" else x.roundToInt().toString(), fontSize = 13.sp, color = pal.ink)
                    }
                }
            }
        }
    }
}

@Composable
private fun Info(label: String, value: String) {
    val pal = LocalPal.current
    Row {
        Text(label, fontSize = 14.sp, color = pal.muted, modifier = Modifier.width(120.dp))
        Text(value, fontSize = 14.sp, color = pal.ink, modifier = Modifier.weight(1f))
    }
}
