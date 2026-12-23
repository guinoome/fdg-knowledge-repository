package ph.fdg.feis.mpreviewer.ui.library

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.library.CheckMark
import ph.fdg.feis.mpreviewer.library.LibCheck
import ph.fdg.feis.mpreviewer.library.LibChecklist
import ph.fdg.feis.mpreviewer.library.LibraryRecords
import ph.fdg.feis.mpreviewer.ui.appContainer
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.ActionCard
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.pretty

private fun progress(list: LibChecklist, marks: Map<String, CheckMark>): String {
    val done = marks.values.count { it.status.isNotEmpty() }
    val fix = marks.values.count { it.status == "fix" }
    return "$done of ${list.size} checked" + if (fix > 0) " \u00b7 $fix to fix" else ""
}

/** A checklist and every time it was used. */
@Composable
fun ChecklistScreen(id: String, links: LibraryLinks) {
    val library = currentLibrary()
    val list = library?.checklists?.get(id) ?: return LibraryGap(library, links.back)
    val records = appContainer().records
    val runs by remember(id) { records.runs(id) }.collectAsStateWithLifecycle(initialValue = null)
    val scope = rememberCoroutineScope()
    var naming by rememberSaveable { mutableStateOf(false) }
    AppScaffold(title = list.title, onBack = links.back) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (list.intro.isNotBlank()) item { RichText(list.intro, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                item { Button(onClick = { naming = true }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("Start a check") } }
                if (runs?.isEmpty() == true) item { EmptyState("No checks yet", "Each check is saved on this phone with your marks and notes. You can stop and carry on later.") }
                items(runs ?: emptyList(), key = { it.id }) { r -> ActionCard(r.name, "${progress(r.checklist, r.marks)}\nChanged ${shortDate(r.updatedAt)}", { links.run(r.id) }) }
                item { SectionTitle("What it covers") }
                items(list.groups) { g ->
                    InfoCard {
                        Text(g.title, style = MaterialTheme.typography.titleMedium)
                        g.checks.forEach { RichText("\u2022 ${it.text}", style = MaterialTheme.typography.bodyMedium) }
                    }
                }
            }
        }
    }
    if (naming) NameDialog("Start a check", "Unit and place, such as AHU-1, Level 2", "", "Start", onConfirm = { name -> naming = false; scope.launch { links.run(records.startRun(list, name)) } }, onDismiss = { naming = false })
}

class RunViewModel(private val c: AppContainer, private val runId: Long) : ViewModel() {
    val marks = mutableStateMapOf<String, CheckMark>()
    private var saved: Map<String, CheckMark> = emptyMap()
    var run by mutableStateOf<LibraryRecords.Run?>(null)
        private set

    init {
        viewModelScope.launch {
            val r = c.records.run(runId).first() ?: return@launch
            marks.putAll(r.marks)
            saved = r.marks
            run = r
            snapshotFlow { marks.toMap() }.drop(1).conflate().collect { c.records.saveMarks(runId, it); saved = it }
        }
    }

    override fun onCleared() {
        if (run != null) marks.toMap().let { last -> if (last != saved) c.scope.launch { c.records.saveMarks(runId, last) } }
    }

    fun mark(check: LibCheck, change: (CheckMark) -> CheckMark) { marks[check.id] = change(marks[check.id] ?: CheckMark()) }
    fun rename(name: String) = viewModelScope.launch { c.records.renameRun(runId, name); run = run?.copy(name = name) }
    fun delete(then: () -> Unit) = viewModelScope.launch { c.records.deleteRun(runId); then() }
}

@Composable
fun RunScreen(runId: Long, links: LibraryLinks) {
    val vm = appViewModel(key = "run-$runId") { RunViewModel(it, runId) }
    val run = vm.run ?: return LibraryGap(null, links.back)
    val list = run.checklist
    val context = LocalContext.current
    var menu by remember { mutableStateOf(false) }
    var renaming by rememberSaveable { mutableStateOf(false) }
    var deleting by rememberSaveable { mutableStateOf(false) }
    AppScaffold(
        title = run.name, onBack = links.back,
        actions = {
            Box {
                IconButton(onClick = { menu = true }) { Icon(Icons.Filled.MoreVert, "More options") }
                DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                    DropdownMenuItem(text = { Text("Rename") }, onClick = { menu = false; renaming = true })
                    DropdownMenuItem(text = { Text("Share the report") }, onClick = { menu = false; shareText(context, "${list.title}: ${run.name}", report(run, vm.marks)) })
                    DropdownMenuItem(text = { Text("Delete") }, onClick = { menu = false; deleting = true })
                }
            }
        },
    ) { padding ->
        ReadableColumn(Modifier.padding(padding).imePadding()) {
            Text("${list.title} \u00b7 ${progress(list, vm.marks)}", Modifier.padding(horizontal = 16.dp, vertical = 4.dp), style = MaterialTheme.typography.titleSmall)
            LinearProgressIndicator(progress = { vm.marks.values.count { it.status.isNotEmpty() }.toFloat() / list.size.coerceAtLeast(1) }, modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp))
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                list.groups.forEach { g ->
                    item(key = "group-" + g.title) { SectionTitle(g.title) }
                    items(g.checks, key = { it.id }) { check -> CheckCard(check, vm.marks[check.id] ?: CheckMark()) { change -> vm.mark(check, change) } }
                }
            }
        }
    }
    if (renaming) NameDialog("Rename", "Unit and place", run.name, "Save", onConfirm = { vm.rename(it); renaming = false }, onDismiss = { renaming = false })
    if (deleting) ConfirmDialog("Delete this check?", "Your marks and notes for ${run.name} will be removed from this phone. It cannot be undone.", "Delete", onConfirm = { deleting = false; vm.delete(links.back) }, onDismiss = { deleting = false })
}

private val STATUS = listOf("ok" to "OK", "fix" to "Needs work", "na" to "Not here")

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun CheckCard(check: LibCheck, mark: CheckMark, onChange: ((CheckMark) -> CheckMark) -> Unit) = InfoCard {
    var noting by rememberSaveable(check.id) { mutableStateOf(mark.note.isNotEmpty()) }
    RichText(check.text)
    if (check.detail.isNotBlank()) RichText(check.detail, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        STATUS.forEach { (id, name) ->
            FilterChip(
                selected = mark.status == id,
                // Tapping the chosen mark again clears it.
                onClick = { onChange { it.copy(status = if (it.status == id) "" else id) } },
                label = { Text(name) },
                leadingIcon = if (mark.status != id) null else ({ Icon(if (id == "fix") Icons.Filled.Warning else Icons.Filled.Check, contentDescription = null) }),
                modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = "$name: ${check.text}" },
            )
        }
    }
    if (noting || mark.status == "fix" || mark.note.isNotEmpty()) WordsField("Note", mark.note, { v -> onChange { it.copy(note = v) } }, long = true)
    else TextButton(onClick = { noting = true }, modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = "Add a note: ${check.text}" }) { Text("Add a note") }
}

private fun report(run: LibraryRecords.Run, marks: Map<String, CheckMark>) = buildString {
    appendLine("${run.checklist.title}: ${run.name}").appendLine(shortDate(System.currentTimeMillis())).appendLine(progress(run.checklist, marks))
    run.checklist.groups.forEach { g ->
        appendLine().appendLine(g.title)
        g.checks.forEach { c ->
            val m = marks[c.id] ?: CheckMark()
            appendLine("[${STATUS.firstOrNull { it.first == m.status }?.second ?: "Not checked"}] ${c.text}")
            if (m.note.isNotBlank()) appendLine("    ${m.note.trim()}")
        }
    }
}.trim().let { pretty(it).replace("**", "") }
