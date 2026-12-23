package ph.fdg.feis.mpreviewer.ui.library

import android.content.Context
import android.net.Uri
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.MoreVert
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SnackbarHostState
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
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.conflate
import kotlinx.coroutines.flow.drop
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.library.LibField
import ph.fdg.feis.mpreviewer.library.LibRegister
import ph.fdg.feis.mpreviewer.library.LibraryCalc
import ph.fdg.feis.mpreviewer.library.LibraryRecords
import ph.fdg.feis.mpreviewer.library.RegisterResult
import ph.fdg.feis.mpreviewer.library.Values
import ph.fdg.feis.mpreviewer.ui.appContainer
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.ActionCard
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import java.text.DateFormat
import java.time.LocalDate
import java.util.Date

private fun today(): Double = LocalDate.now().toEpochDay().toDouble()
private fun lower(s: String) = if (s.length > 1 && s[1].isUpperCase()) s else s.replaceFirstChar { it.lowercase() }
private fun settingValues(reg: LibRegister, raw: Map<String, String>) = reg.settings.associate { s ->
    s.id to (raw[s.id]?.takeIf { Values.problem(it, s.min, s.max) == null }?.let { Values.input(s, it) } ?: s.default)
}
fun shortDate(millis: Long): String = DateFormat.getDateInstance(DateFormat.MEDIUM).format(Date(millis))

/** All the projects, price books or other sets kept in one tracker. */
@Composable
fun BooksScreen(registerId: String, links: LibraryLinks) {
    val library = currentLibrary()
    val reg = library?.registers?.get(registerId) ?: return LibraryGap(library, links.back)
    val records = appContainer().records
    val books by remember(registerId) { records.books(registerId) }.collectAsStateWithLifecycle(initialValue = null)
    val scope = rememberCoroutineScope()
    var naming by rememberSaveable { mutableStateOf(false) }
    val word = lower(reg.book)
    AppScaffold(title = reg.title, onBack = links.back) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (reg.intro.isNotBlank()) item { RichText(reg.intro, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                item { Button(onClick = { naming = true }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("New $word") } }
                if (books?.isEmpty() == true) item { EmptyState("Nothing here yet", "Start a $word, then add each ${lower(reg.entry)} to it. Everything stays on this phone.") }
                items(books ?: emptyList(), key = { it.id }) { b -> ActionCard(b.name, "Changed ${shortDate(b.updatedAt)}", { links.book(b.id) }) }
            }
        }
    }
    if (naming) NameDialog("New $word", "Name", "", "Create", onConfirm = { name -> naming = false; scope.launch { links.book(records.addBook(registerId, name)) } }, onDismiss = { naming = false })
}

data class BookUi(val reg: LibRegister, val book: LibraryRecords.Book, val entries: List<LibraryRecords.Entry>, val result: RegisterResult)

class BookViewModel(private val c: AppContainer, private val bookId: Long) : ViewModel() {
    /** Rates and allowances as typed; saved as they change. */
    val settings = mutableStateMapOf<String, String>()
    private var saved: Map<String, String> = emptyMap()
    var gone by mutableStateOf(false)
        private set

    val ui: StateFlow<BookUi?> = combine(c.library.library, c.records.book(bookId), c.records.entries(bookId)) { library, book, entries ->
        val reg = library?.registers?.get(book?.registerId)
        if (reg == null || book == null) null
        else BookUi(reg, book, entries, LibraryCalc.register(reg, settingValues(reg, book.settings), entries.map { Values.numbers(reg, it.fields) }, library.formulas, today()))
    }.flowOn(Dispatchers.Default).stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    init {
        viewModelScope.launch {
            c.library.load()
            val book = c.records.book(bookId).first() ?: run { gone = true; return@launch }
            settings.putAll(book.settings)
            saved = book.settings
            snapshotFlow { settings.toMap() }.drop(1).conflate().collect { c.records.saveSettings(bookId, it); saved = it }
        }
    }

    override fun onCleared() {
        settings.toMap().let { last -> if (last != saved) c.scope.launch { c.records.saveSettings(bookId, last) } }
    }

    fun rename(name: String) = viewModelScope.launch { c.records.renameBook(bookId, name) }
    fun delete(then: () -> Unit) = viewModelScope.launch { c.records.deleteBook(bookId); then() }
}

@Composable
fun BookScreen(bookId: Long, links: LibraryLinks) {
    val vm = appViewModel(key = "book-$bookId") { BookViewModel(it, bookId) }
    val state by vm.ui.collectAsStateWithLifecycle()
    val ui = state ?: return LibraryGap(if (vm.gone) currentLibrary() else null, links.back)
    val reg = ui.reg
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val snackbar = remember { SnackbarHostState() }
    var menu by remember { mutableStateOf(false) }
    var renaming by rememberSaveable { mutableStateOf(false) }
    var deleting by rememberSaveable { mutableStateOf(false) }
    var showSettings by rememberSaveable { mutableStateOf(false) }
    val saver = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/csv")) { uri: Uri? ->
        if (uri != null) scope.launch {
            val ok = withContext(Dispatchers.IO) { save(context, uri, Values.csv(reg, ui.entries.map { it.fields }, ui.result)) }
            snackbar.showSnackbar(if (ok) "Saved. Open it with any spreadsheet app." else "The file could not be saved.")
        }
    }
    fun export() {
        val name = ui.book.name.replace(Regex("[^\\p{L}\\p{N} _-]"), "").trim().take(60).ifEmpty { reg.title } + ".csv"
        if (runCatching { saver.launch(name) }.isFailure) scope.launch { snackbar.showSnackbar("This phone has no app for choosing where to save files.") }
    }
    AppScaffold(
        title = ui.book.name, onBack = links.back, snackbar = snackbar,
        actions = {
            Box {
                IconButton(onClick = { menu = true }) { Icon(Icons.Filled.MoreVert, "More options") }
                DropdownMenu(expanded = menu, onDismissRequest = { menu = false }) {
                    DropdownMenuItem(text = { Text("Rename") }, onClick = { menu = false; renaming = true })
                    DropdownMenuItem(text = { Text("Share a summary") }, onClick = { menu = false; shareText(context, ui.book.name, summary(ui)) })
                    DropdownMenuItem(text = { Text("Save as a spreadsheet file") }, onClick = { menu = false; export() })
                    DropdownMenuItem(text = { Text("Delete") }, onClick = { menu = false; deleting = true })
                }
            }
        },
    ) { padding ->
        ReadableColumn(Modifier.padding(padding).imePadding()) {
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                val bad = reg.settings.any { s -> vm.settings[s.id]?.let { Values.problem(it, s.min, s.max) } != null }
                if (reg.totals.isNotEmpty()) item {
                    ResultsCard("Totals", reg.totals, ui.result.totals, if (bad) "A value under Rates and settings needs fixing. Its usual value is used until then." else null)
                }
                if (reg.settings.isNotEmpty()) item {
                    InfoCard {
                        Row(
                            Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(role = Role.Button) { showSettings = !showSettings }.semantics { stateDescription = if (showSettings) "open" else "closed" },
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text("Rates and settings", Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
                            Icon(if (showSettings) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown, contentDescription = null)
                        }
                        if (showSettings) reg.settings.forEach { s ->
                            val typed = vm.settings[s.id] ?: Values.plain(s.default)
                            NumberField(s.label, typed, { vm.settings[s.id] = it }, s.unit, s.help, Values.problem(typed, s.min, s.max), negative = (s.min ?: -1.0) < 0)
                        }
                    }
                }
                item { Button(onClick = { links.entry(bookId, 0) }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("Add ${lower(reg.entry)}") } }
                if (ui.entries.isEmpty()) item { EmptyState("Nothing added yet", "The totals fill in as you add each ${lower(reg.entry)}.") }
                itemsIndexed(ui.entries, key = { _, e -> e.id }) { n, e ->
                    val row = ui.result.rows[n]
                    val flags = reg.shown.filter { it.unit == "flag" && row[it.id].let { v -> v != null && !v.isNaN() && v != 0.0 } }.joinToString(" \u00b7 ") { it.label }
                    val main = reg.shown.firstOrNull { it.headline && row.getValue(it.id).isFinite() }
                    val value = main?.let { "${it.label}: ${Values.show(row.getValue(it.id), it.places, it.unit)}" }
                    ActionCard(
                        Values.field(reg.fields[0], e.fields[reg.fields[0].id]).ifBlank { "(no name)" },
                        listOfNotNull(Values.subtitle(reg, e.fields, row).ifBlank { null }, value).joinToString("\n").ifBlank { "Open" },
                        { links.entry(bookId, e.id) },
                        detail = flags,
                    )
                }
            }
        }
    }
    if (renaming) NameDialog("Rename", "Name", ui.book.name, "Save", onConfirm = { vm.rename(it); renaming = false }, onDismiss = { renaming = false })
    if (deleting) ConfirmDialog(
        "Delete ${ui.book.name}?", "This removes it and its ${ui.entries.size} saved line${if (ui.entries.size == 1) "" else "s"} from this phone. It cannot be undone.", "Delete",
        onConfirm = { deleting = false; vm.delete(links.back) }, onDismiss = { deleting = false },
    )
}

private fun summary(ui: BookUi) = buildString {
    appendLine(ui.book.name).appendLine()
    ui.entries.forEachIndexed { i, e -> appendLine(Values.fill(ui.reg.share, ui.reg, e.fields, ui.result.rows[i])).appendLine() }
    ui.reg.totals.forEach { appendLine("${it.label}: ${Values.show(ui.result.totals.getValue(it.id), it.places, it.unit)}") }
}.trim()

private fun save(context: Context, uri: Uri, text: String): Boolean = runCatching {
    context.contentResolver.openOutputStream(uri, "wt")!!.use { it.write(text.toByteArray()) }
}.isSuccess

class EntryViewModel(private val c: AppContainer, private val bookId: Long, private val entryId: Long) : ViewModel() {
    val fields = mutableStateMapOf<String, String>()
    var saved by mutableStateOf<Map<String, String>?>(null)
        private set
    var reg by mutableStateOf<LibRegister?>(null)
        private set
    private var book: LibraryRecords.Book? = null
    val changed get() = saved != null && fields.filterValues { it.isNotBlank() } != saved

    init {
        viewModelScope.launch {
            val library = c.library.load()
            val b = c.records.book(bookId).first() ?: return@launch
            val r = library.registers[b.registerId] ?: return@launch
            val start = if (entryId != 0L) c.records.entry(entryId)?.fields ?: return@launch
            else r.fields.filter { it.defaultToday }.associate { it.id to Values.plain(today()) }
            fields.putAll(start)
            book = b
            reg = r
            saved = start.toMap()
        }
    }

    fun worked(r: LibRegister): Map<String, Double> {
        val f = c.library.library.value?.formulas ?: return emptyMap()
        return LibraryCalc.register(r, settingValues(r, book?.settings ?: emptyMap()), listOf(Values.numbers(r, fields)), f, today()).rows[0]
    }

    fun problem(f: LibField): String? {
        val v = fields[f.id].orEmpty()
        return when {
            v.isBlank() -> if (f.required) "Fill this in" else null
            f.type == "number" -> Values.problem(v, f.min, f.max)
            else -> null
        }
    }

    private var leaving = false

    /** Saving or deleting closes the screen, so it happens once: a double tap must not add a line twice. */
    private fun once(action: suspend () -> Unit, then: () -> Unit) {
        if (leaving) return
        leaving = true
        viewModelScope.launch { action(); then() }
    }

    fun save(then: () -> Unit) = once({ c.records.saveEntry(bookId, entryId, fields.toMap()) }, then)
    fun delete(then: () -> Unit) = once({ c.records.deleteEntry(entryId) }, then)
}

@Composable
fun EntryScreen(bookId: Long, entryId: Long, links: LibraryLinks) {
    val vm = appViewModel(key = "entry-$bookId-$entryId") { EntryViewModel(it, bookId, entryId) }
    val reg = vm.reg ?: return LibraryGap(null, links.back)
    val context = LocalContext.current
    var tried by rememberSaveable { mutableStateOf(false) }
    var leaving by rememberSaveable { mutableStateOf(false) }
    var deleting by rememberSaveable { mutableStateOf(false) }
    val leave: () -> Unit = { if (vm.changed) leaving = true else links.back() }
    BackHandler(enabled = vm.changed) { leaving = true }
    AppScaffold(title = if (entryId == 0L) "Add ${lower(reg.entry)}" else reg.entry, onBack = leave) { padding ->
        ReadableColumn(Modifier.padding(padding).imePadding()) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                reg.fields.forEach { f ->
                    val value = vm.fields[f.id].orEmpty()
                    // A missing value is pointed out only after trying to save; a wrong number at once.
                    val problem = vm.problem(f)?.takeIf { tried || value.isNotBlank() }
                    val set = { v: Double? -> vm.fields[f.id] = v?.let(Values::plain) ?: "" }
                    when (f.type) {
                        "number" -> {
                            val blank = f.default?.takeIf { it != 0.0 }?.let { "Blank counts as ${Values.tidy(it)}" }
                            NumberField(f.label, value, { vm.fields[f.id] = it }, help = listOfNotNull(f.help.ifBlank { null }, blank).joinToString(". "), problem = problem, negative = (f.min ?: -1.0) < 0)
                        }
                        "choice" -> ChoiceField(f.label, f.choices, Values.number(value), set, f.help, clearable = !f.required)
                        "date" -> DateField(f.label, Values.number(value), set, f.help)
                        else -> WordsField(if (f.required) "${f.label} (needed)" else f.label, value, { vm.fields[f.id] = it }, long = f.type == "note", help = f.help, problem = problem)
                    }
                }
                val shown = reg.shown.filter { it.unit != "flag" }
                if (shown.isNotEmpty()) {
                    val row = vm.worked(reg)
                    ResultsCard("Worked out", shown.filter { c -> row[c.id]?.isFinite() == true }, row)
                }
                val wrong = reg.fields.firstOrNull { vm.problem(it) != null }
                if (tried && wrong != null) Text("Check \u201c${wrong.label}\u201d above.", style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.error)
                Button(
                    onClick = {
                        tried = true
                        if (reg.fields.all { vm.problem(it) == null }) vm.save(links.back)
                    },
                    modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                ) { Text("Save") }
                if (entryId != 0L) Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    if (reg.share.isNotBlank()) OutlinedButton(onClick = { shareText(context, reg.entry, Values.fill(reg.share, reg, vm.fields, vm.worked(reg))) }, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) { Text("Share") }
                    TextButton(onClick = { deleting = true }, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) { Text("Delete", color = MaterialTheme.colorScheme.error) }
                }
            }
        }
    }
    if (leaving) ConfirmDialog("Leave without saving?", "What you changed here will be lost.", "Leave", onConfirm = { leaving = false; links.back() }, onDismiss = { leaving = false })
    if (deleting) ConfirmDialog("Delete this ${lower(reg.entry)}?", "It cannot be undone.", "Delete", onConfirm = { deleting = false; vm.delete(links.back) }, onDismiss = { deleting = false })
}
