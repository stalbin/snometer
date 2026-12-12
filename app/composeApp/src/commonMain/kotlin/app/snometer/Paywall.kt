package app.snometer

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Text för hur köpet gick, eller tom sträng. */
fun buyText(r: Buy?, L: Lang): String = when (r) {
    Buy.OK -> L.s("payThanks")
    Buy.PENDING -> L.s("payPending")
    Buy.UNAVAILABLE -> L.s("payNA")
    Buy.ERROR -> L.s("payErr")
    Buy.CANCELLED, null -> ""
}

private fun buyLabel(price: String?, L: Lang) = if (price != null) F(L.s("buyP"), "p" to price) else L.s("buy")

/** Visas i stället för listan när provperioden är slut och köpet inte är gjort,
 *  eller (iOS) innan provperioden har startats med gratisköpet. */
@Composable
fun Paywall(L: Lang, app: String, price: String?, result: Buy?, trialOffer: Boolean, onTrial: () -> Unit, onBuy: () -> Unit, onRestore: () -> Unit) {
    val pal = LocalPal.current
    Box(Modifier.fillMaxSize().padding(16.dp), contentAlignment = Alignment.Center) {
        Surface(shape = RoundedCornerShape(12.dp), color = pal.surface, border = BorderStroke(1.dp, pal.line), modifier = Modifier.widthIn(max = 460.dp)) {
            Column(Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Flakes(Modifier.fillMaxWidth().height(56.dp))
                Text(app, fontSize = 30.sp, fontWeight = FontWeight.Bold, color = pal.ink)
                Text(L.s(if (trialOffer) "trialTitle" else "payTitle"), fontSize = 20.sp, fontWeight = FontWeight.SemiBold, color = pal.ink, textAlign = TextAlign.Center)
                if (trialOffer) Text(L.s("trialText"), fontSize = 15.sp, color = pal.ink, textAlign = TextAlign.Center)
                Text(L.s("payText"), fontSize = 15.sp, color = pal.ink, textAlign = TextAlign.Center)
                val primary = ButtonDefaults.buttonColors(containerColor = pal.accent, contentColor = pal.surface)
                if (trialOffer) {
                    Button(onClick = onTrial, colors = primary, modifier = Modifier.fillMaxWidth()) {
                        Text(L.s("trialBtn"), fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                    }
                    OutlinedButton(onClick = onBuy, border = BorderStroke(1.dp, pal.accent), modifier = Modifier.fillMaxWidth()) {
                        Text(buyLabel(price, L), fontSize = 16.sp, fontWeight = FontWeight.SemiBold, color = pal.accent)
                    }
                } else {
                    Button(onClick = onBuy, colors = primary, modifier = Modifier.fillMaxWidth()) {
                        Text(buyLabel(price, L), fontSize = 16.sp, fontWeight = FontWeight.SemiBold)
                    }
                }
                TextButton(onClick = onRestore) { Text(L.s("restore"), color = pal.accent) }
                val msg = buyText(result, L)
                if (msg.isNotEmpty()) Text(msg, fontSize = 14.sp, color = pal.muted, textAlign = TextAlign.Center)
            }
        }
    }
}

/** Rad överst i listan under provperioden: dagar kvar och en köpknapp. */
@Composable
fun TrialBanner(L: Lang, daysLeft: Int, price: String?, result: Buy?, onBuy: () -> Unit) {
    val pal = LocalPal.current
    Surface(shape = RoundedCornerShape(10.dp), color = pal.accentSoft) {
        Column(Modifier.padding(horizontal = 14.dp, vertical = 8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(F(L.s("trialLeft"), "n" to daysLeft, "dlw" to L.pw("dl", daysLeft)), fontSize = 14.sp, color = pal.ink,
                    fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(1f))
                TextButton(onClick = onBuy) { Text(buyLabel(price, L), color = pal.accent, fontWeight = FontWeight.SemiBold) }
            }
            val msg = buyText(result, L)
            if (msg.isNotEmpty()) Text(msg, fontSize = 13.sp, color = pal.muted)
        }
    }
}
