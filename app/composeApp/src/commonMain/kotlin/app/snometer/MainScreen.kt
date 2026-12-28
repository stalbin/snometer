package app.snometer

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CheckboxDefaults
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.sp

const val PAGE = 40

@Composable
fun MainScreen(langs: Langs, code: String, onLang: (String) -> Unit, loaded: Loaded?, failed: Boolean, banner: (@Composable (Lang) -> Unit)? = null) {
    val L = langs[code]
    val pal = LocalPal.current
    var filter by remember { mutableStateOf(Filter()) }
    var dateA by remember { mutableStateOf<Day?>(null) }
    var dateB by remember { mutableStateOf<Day?>(null) }
    var shown by remember { mutableIntStateOf(PAGE) }
    var welcome by remember { mutableStateOf(Platform.getPref(PREF_WELCOME) != WELCOME_VERSION) }
    // bruksanvisningen visas efter välkomstrutan, och en gång för den som redan har sett välkomstrutan
    var guide by remember { mutableStateOf(!welcome && Platform.getPref(PREF_GUIDE) != "1") }

    val today = loaded?.let { Day.parse(it.data.today) }
    val a = dateA ?: today ?: Day(2026, 1, 15)
    val b = dateB?.takeIf { it >= a }
    val sel = remember(a, b, code) { Selection(a, b, L) }
    val results = remember(loaded, sel, filter) { loaded?.let { filtered(it.spots, sel, filter, L) } ?: emptyList() }
    fun update(f: Filter) { filter = f; shown = PAGE }

    LazyColumn(contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        item { Header(langs, L, onInfo = { guide = true }, onLang = onLang) }
        if (banner != null) item { banner(L) }
        item {
            Panel(L, loaded, filter, ::update, a, dateB,
                onA = { dateA = it; shown = PAGE }, onB = { dateB = it; shown = PAGE })
        }
        when {
            loaded == null -> item { Empty(if (failed) L.s("loadErr") else L.s("loading")) }
            sel.single && sel.center == null -> item {
                Empty(F(L.s("outside"), "a" to L.fmtDay(Day(2022, 11, 1)), "b" to L.fmtDay(Day(2023, 4, 30))))
            }
            else -> {
                item {
                    // antal på en rad, noten på egen rad under
                    val searching = filter.query.isNotBlank()
                    Column(verticalArrangement = Arrangement.spacedBy(2.dp)) {
                        val hits = if (searching) F(L.s("hitsQ"), "n" to L.nf(results.size))
                            else F(L.s("hits"), "n" to L.nf(results.size), "t" to L.nf(loaded.spots.size))
                        Text(hits, color = pal.ink, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
                        Text(if (searching) L.s("searchnote") else L.s("sortnote"), color = pal.muted, fontSize = 13.sp)
                    }
                }
                if (results.isEmpty()) item {
                    Empty(if (filter.query.isNotBlank()) F(L.s("noneQ"), "q" to filter.query.trim()) else L.s("none"))
                }
                itemsIndexed(results.take(shown)) { _, (v, s) -> SpotCard(s, v, sel, filter.limit, L, loaded.data.period) }
                val rest = results.size - shown
                if (rest > 0) item {
                    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                        OutlinedButton(onClick = { shown += PAGE }, border = BorderStroke(1.dp, pal.line)) {
                            Text(F(L.s("more"), "n" to minOf(PAGE, rest)), color = pal.accent, fontWeight = FontWeight.SemiBold)
                        }
                    }
                }
                item {
                    val d = Day.parse(loaded.data.today)
                    Text(F(L.s("foot"), "p" to loaded.data.period, "d" to (d?.let { L.fmtLong(it) } ?: "")), color = pal.muted, fontSize = 12.sp)
                }
            }
        }
    }

    if (welcome) Welcome(langs, L) { welcome = false; Platform.setPref(PREF_WELCOME, WELCOME_VERSION); guide = true }
    else if (guide) Guide(L, onAbout = { guide = false; welcome = true }) { guide = false; Platform.setPref(PREF_GUIDE, "1") }
}

@Composable
private fun Empty(text: String) {
    Text(text, color = LocalPal.current.muted, modifier = Modifier.fillMaxWidth().padding(vertical = 30.dp), textAlign = androidx.compose.ui.text.style.TextAlign.Center)
}

@Composable
private fun Header(langs: Langs, L: Lang, onInfo: () -> Unit, onLang: (String) -> Unit) {
    val pal = LocalPal.current
    Box(Modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.Bottom) {
            Column {
                Text(langs.app, fontSize = 38.sp, fontWeight = FontWeight.Bold, color = pal.ink, lineHeight = 40.sp)
                Text("${L.s("title")} · ${L.s("sub")}", fontSize = 13.sp, color = pal.muted, fontWeight = FontWeight.Medium)
            }
        }
        // flingorna till höger om namnet, bakom knapparna
        Row(Modifier.fillMaxWidth().height(58.dp)) {
            Spacer(Modifier.width(190.dp))
            Flakes(Modifier.weight(1f).height(58.dp))
        }
        Row(Modifier.align(Alignment.TopEnd), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(
                Modifier.size(34.dp).background(pal.surface, CircleShape).border(1.dp, pal.line, CircleShape).clickable(onClick = onInfo),
                contentAlignment = Alignment.Center,
            ) { Text("i", color = pal.accent, fontWeight = FontWeight.SemiBold) }
            var open by remember { mutableStateOf(false) }
            Box {
                Surface(shape = RoundedCornerShape(50), color = pal.surface, border = BorderStroke(1.dp, pal.line), modifier = Modifier.clickable { open = true }) {
                    Text(L.name, modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp), fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = pal.ink)
                }
                DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
                    for (x in langs.all()) DropdownMenuItem(text = { Text(x.name) }, onClick = { onLang(x.code); open = false })
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class, ExperimentalMaterial3Api::class)
@Composable
private fun Panel(L: Lang, loaded: Loaded?, f: Filter, onFilter: (Filter) -> Unit, a: Day, b: Day?, onA: (Day?) -> Unit, onB: (Day?) -> Unit) {
    val pal = LocalPal.current
    Surface(shape = RoundedCornerShape(10.dp), color = pal.surface, border = BorderStroke(1.dp, pal.line)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Field(L.s("q")) {
                OutlinedTextField(
                    value = f.query, onValueChange = { onFilter(f.copy(query = it)) }, singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                    colors = OutlinedTextFieldDefaults.colors(focusedContainerColor = pal.bg, unfocusedContainerColor = pal.bg, unfocusedBorderColor = pal.line),
                )
            }
            // båda datumrutorna på samma nivå: etiketterna på en rad, rutorna nederkant mot nederkant
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.Bottom) {
                Field(L.s("d1"), Modifier.weight(1f)) { DateButton(L, a, allowClear = false, onPick = onA) }
                Field(L.s("d2"), Modifier.weight(1f)) { DateButton(L, b, allowClear = true, onPick = onB) }
            }
            Field(L.s("lim")) {
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    for (l in LIMITS) Pill(if (l == 0) L.s("all") else "$l cm", f.limit == l) { onFilter(f.copy(limit = l)) }
                }
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Field(L.s("grp")) {
                    Choice(listOf("" to L.s("allG")) + L.groups, f.group) { onFilter(f.copy(group = it, country = "")) }
                }
                Field(L.s("cty")) {
                    val ccs = loaded?.spots?.filter { f.group.isEmpty() || it.p.g == f.group }?.map { it.p.c }?.distinct()
                        ?.sortedBy { L.country(it).lowercase() } ?: emptyList()
                    Choice(listOf("" to L.s("allC")) + ccs.map { it to L.country(it) }, f.country) { onFilter(f.copy(country = it)) }
                }
                Field(L.s("typ")) {
                    Choice(listOf("" to L.s("allT"), "skidort" to L.s("ski"), "ort" to L.s("ort")), f.type) { onFilter(f.copy(type = it)) }
                }
            }
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.clickable { onFilter(f.copy(reliableOnly = !f.reliableOnly)) }) {
                Checkbox(checked = f.reliableOnly, onCheckedChange = { onFilter(f.copy(reliableOnly = it)) }, colors = CheckboxDefaults.colors(checkedColor = pal.accent))
                Text(L.s("rel"), fontSize = 14.sp, color = pal.ink)
            }
        }
    }
}

@Composable
private fun Field(label: String, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(5.dp)) {
        Text(label.uppercase(), fontSize = 11.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 0.8.sp, color = LocalPal.current.muted,
            maxLines = 1, overflow = TextOverflow.Ellipsis)
        content()
    }
}

@Composable
fun Pill(text: String, on: Boolean, onClick: () -> Unit) {
    val pal = LocalPal.current
    Surface(
        shape = RoundedCornerShape(50), color = if (on) pal.accent else pal.bg,
        border = BorderStroke(1.dp, if (on) pal.accent else pal.line), modifier = Modifier.clickable(onClick = onClick),
    ) {
        Text(text, modifier = Modifier.padding(horizontal = 12.dp, vertical = 6.dp), fontSize = 13.sp, fontWeight = FontWeight.SemiBold,
            color = if (on) pal.surface else pal.ink)
    }
}

@Composable
private fun Choice(options: List<Pair<String, String>>, value: String, onPick: (String) -> Unit) {
    val pal = LocalPal.current
    var open by remember { mutableStateOf(false) }
    Box {
        OutlinedButton(onClick = { open = true }, border = BorderStroke(1.dp, pal.line), shape = RoundedCornerShape(8.dp),
            colors = ButtonDefaults.outlinedButtonColors(containerColor = pal.bg, contentColor = pal.ink)) {
            Text((options.firstOrNull { it.first == value } ?: options.first()).second + "  ▾")
        }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            for ((k, t) in options) DropdownMenuItem(text = { Text(t) }, onClick = { onPick(k); open = false })
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DateButton(L: Lang, day: Day?, allowClear: Boolean, onPick: (Day?) -> Unit) {
    val pal = LocalPal.current
    var open by remember { mutableStateOf(false) }
    Row(verticalAlignment = Alignment.CenterVertically) {
        OutlinedButton(onClick = { open = true }, border = BorderStroke(1.dp, pal.line), shape = RoundedCornerShape(8.dp),
            colors = ButtonDefaults.outlinedButtonColors(containerColor = pal.bg, contentColor = pal.ink), modifier = Modifier.weight(1f),
            contentPadding = PaddingValues(horizontal = 10.dp, vertical = 8.dp)) {
            // kort format med år ("15 Feb 2027"), så att hela datumet får plats
            Text(day?.let { L.fmtShort(it) } ?: "–", maxLines = 1, softWrap = false, fontSize = 14.sp)
        }
        if (allowClear && day != null) TextButton(onClick = { onPick(null) }) { Text("×", color = pal.muted, fontSize = 18.sp) }
    }
    if (open) {
        val state = rememberDatePickerState(initialSelectedDateMillis = day?.let { it.epoch * 86_400_000L })
        DatePickerDialog(
            onDismissRequest = { open = false },
            confirmButton = {
                TextButton(onClick = {
                    state.selectedDateMillis?.let { onPick(Day.fromEpoch(it / 86_400_000L)) }
                    open = false
                }) { Text("OK") }
            },
        ) { DatePicker(state = state) }
    }
}

@Composable
private fun Welcome(langs: Langs, L: Lang, onClose: () -> Unit) {
    val pal = LocalPal.current
    AlertDialog(
        onDismissRequest = onClose,
        containerColor = pal.surface,
        title = { Text(L.W("h"), fontWeight = FontWeight.Bold, fontSize = 26.sp, color = pal.ink) },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text(L.W("p1"), color = pal.ink)
                Text(F(L.W("areas"), "list" to L.s("areasList")), color = pal.ink)
                val p2 = L.W("p2")
                val i = p2.indexOf("{rm}")
                Text(buildAnnotatedString {
                    if (i < 0) append(p2) else {
                        append(p2.substring(0, i))
                        withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(L.s("readmore")) }
                        append(p2.substring(i + 4))
                    }
                }, color = pal.ink)
                val ai = L.W("ai")
                if (ai.isNotEmpty()) Text(ai, color = pal.muted, fontSize = 13.sp)
            }
        },
        confirmButton = {
            Button(onClick = onClose, colors = ButtonDefaults.buttonColors(containerColor = pal.accent, contentColor = pal.surface)) { Text(L.W("ok")) }
        },
    )
}

/** Bruksanvisningen bakom (i). "Om uppgifterna" visar välkomstrutan igen. */
@Composable
private fun Guide(L: Lang, onAbout: () -> Unit, onClose: () -> Unit) {
    val pal = LocalPal.current
    AlertDialog(
        onDismissRequest = onClose,
        containerColor = pal.surface,
        title = { Text(L.U("h"), fontWeight = FontWeight.Bold, fontSize = 24.sp, color = pal.ink) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                for ((h, t) in L.guide) {
                    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
                        Text(h, fontWeight = FontWeight.SemiBold, fontSize = 16.sp, color = pal.ink)
                        Text(t, fontSize = 14.sp, color = pal.ink, lineHeight = 20.sp)
                    }
                }
                val ai = L.W("ai")
                if (ai.isNotEmpty()) Text(ai, color = pal.muted, fontSize = 13.sp)
            }
        },
        dismissButton = { TextButton(onClick = onAbout) { Text(L.W("info"), color = pal.accent) } },
        confirmButton = {
            Button(onClick = onClose, colors = ButtonDefaults.buttonColors(containerColor = pal.accent, contentColor = pal.surface)) { Text(L.U("ok")) }
        },
    )
}

/** Liten färgad etikett. */
@Composable
fun Chip(text: String, bg: Color, fg: Color) {
    Text(text, fontSize = 12.sp, fontWeight = FontWeight.SemiBold, color = fg,
        modifier = Modifier.background(bg, RoundedCornerShape(50)).padding(horizontal = 8.dp, vertical = 3.dp))
}
