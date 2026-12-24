package ph.fdg.feis.mpreviewer.ui.library

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.library.LibTool
import ph.fdg.feis.mpreviewer.library.LibraryCalc
import ph.fdg.feis.mpreviewer.library.ToolState
import ph.fdg.feis.mpreviewer.library.Values
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.live.ToolGraphic
import ph.fdg.feis.mpreviewer.ui.live.ToolPicture
import ph.fdg.feis.mpreviewer.ui.live.ToolPictures

/** Keeps what was typed (saved as it changes) and works the answer out away from the screen's thread. */
class ToolViewModel(private val c: AppContainer, private val toolId: String) : ViewModel() {
    val raw = mutableStateMapOf<String, String>()
    var state by mutableStateOf<ToolState?>(null)
        private set

    /** The picture of the last values that could be worked out. */
    var picture by mutableStateOf<ToolPicture?>(null)
        private set

    init {
        viewModelScope.launch {
            val library = c.library.load()
            val tool = library.tools[toolId] ?: return@launch
            raw.putAll(c.records.toolInputs(toolId))
            launch { snapshotFlow { raw.toMap() }.drop(1).conflate().collect { c.records.saveToolInputs(toolId, it) } }
            snapshotFlow { raw.toMap() }.conflate().collect { typed ->
                val (next, drawn) = withContext(Dispatchers.Default) {
                    val s = LibraryCalc.evaluate(tool, typed, library.formulas)
                    s to s.result?.let { ToolPictures.of(tool, it.all, library.formulas) }
                }
                if (next.result != null) picture = drawn
                state = next
            }
        }
    }

    override fun onCleared() {
        if (state != null) raw.toMap().let { last -> c.scope.launch { c.records.saveToolInputs(toolId, last) } }
    }
}

@Composable
fun ToolScreen(id: String, links: LibraryLinks) {
    val library = currentLibrary()
    val tool = library?.tools?.get(id) ?: return LibraryGap(library, links.back)
    val vm = appViewModel(key = "tool-$id") { ToolViewModel(it, id) }
    val state = vm.state ?: return LibraryGap(null, links.back)
    val context = LocalContext.current
    AppScaffold(title = tool.title, onBack = links.back) { padding ->
        ReadableColumn(Modifier.padding(padding).imePadding()) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (tool.intro.isNotBlank()) RichText(tool.intro, color = MaterialTheme.colorScheme.onSurfaceVariant)
                ToolGraphic(
                    tool, vm.picture, state.result != null, value = { id -> tool.inputs.first { it.id == id }.let { Values.input(it, vm.raw[id]) } },
                    visible = state.visible, set = { id, v -> vm.raw[id] = Values.plain(v) },
                )
                tool.inputs.filter { it.id in state.visible }.forEach { i ->
                    val typed = vm.raw[i.id]
                    if (i.choices.isNotEmpty()) ChoiceField(i.label, i.choices, Values.input(i, typed), { v -> v?.let { vm.raw[i.id] = Values.plain(it) } }, i.help)
                    else NumberField(i.label, typed ?: Values.plain(i.default), { vm.raw[i.id] = it }, i.unit, i.help, state.problems[i.id], negative = (i.min ?: -1.0) < 0)
                }
                val result = state.result
                if (result == null) {
                    InfoCard { Text(if (state.problems.isEmpty()) "These values cannot be worked out. Check them." else "Fix the values marked above to see the answer.", style = MaterialTheme.typography.bodyLarge) }
                } else {
                    result.alerts.forEach { AlertView(it) }
                    ResultsCard("Results", tool.outputs, result.values)
                }
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = { vm.raw.clear() }, enabled = vm.raw.isNotEmpty(), modifier = Modifier.weight(1f).heightIn(min = 48.dp)) { Text("Start over") }
                    OutlinedButton(onClick = { shareText(context, tool.title, summary(tool, vm.raw, state)) }, enabled = result != null, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) { Text("Share") }
                }
                if (tool.method.isNotEmpty()) Notes("How it is worked out", tool.method)
                if (tool.assumptions.isNotEmpty()) Notes("What it assumes", tool.assumptions)
                Text("Your values are saved on this phone. ${library.pack.notice}", Modifier.padding(vertical = 12.dp), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
private fun Notes(title: String, lines: List<String>) = Column(Modifier.fillMaxWidth()) {
    SectionTitle(title)
    InfoCard { lines.forEach { RichText("\u2022 $it", style = MaterialTheme.typography.bodyMedium) } }
}

private fun summary(tool: LibTool, raw: Map<String, String>, state: ToolState): String = buildString {
    val result = state.result ?: return@buildString
    appendLine(tool.title).appendLine().appendLine("Values used")
    tool.inputs.filter { it.id in state.visible }.forEach { i ->
        val v = Values.input(i, raw[i.id])
        appendLine("- ${i.label}: " + (i.choices.firstOrNull { it.value == v }?.label ?: listOf(Values.tidy(v), i.unit).filter { it.isNotBlank() }.joinToString(" ")))
    }
    appendLine().appendLine("Results")
    tool.outputs.sortedByDescending { it.headline }.forEach { appendLine("- ${it.label}: ${Values.show(result.values.getValue(it.id), it.places, it.unit)}") }
    if (result.alerts.isNotEmpty()) {
        appendLine().appendLine("Check")
        result.alerts.forEach { appendLine("- ${it.text}") }
    }
    appendLine().append("First estimate only, not reviewed by a licensed engineer. Check it before use.")
}.let { pretty(it).replace("**", "") }
