package ph.fdg.feis.mpreviewer.ui.library

import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Clear
import androidx.compose.material.icons.filled.Create
import androidx.compose.material.icons.filled.Done
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import ph.fdg.feis.mpreviewer.library.LibItem
import ph.fdg.feis.mpreviewer.library.Library
import ph.fdg.feis.mpreviewer.ui.appContainer
import ph.fdg.feis.mpreviewer.ui.components.ActionCard
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.PreviewBanner
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.pretty

/** Where the library screens can go. */
class LibraryLinks(
    val back: () -> Unit,
    val item: (String) -> Unit,
    val tool: (String) -> Unit,
    val register: (String) -> Unit,
    val book: (Long) -> Unit,
    val entry: (Long, Long) -> Unit,
    val checklist: (String) -> Unit,
    val run: (Long) -> Unit,
)

@Composable
fun currentLibrary(): Library? = appContainer().library.library.collectAsStateWithLifecycle().value

/** Shown while the library opens, or when an update has removed what this screen was showing. */
@Composable
fun LibraryGap(library: Library?, onBack: () -> Unit) = AppScaffold(title = "HVAC & MEP Library", onBack = onBack) { padding ->
    ReadableColumn(Modifier.padding(padding)) {
        if (library == null) CircularProgressIndicator(Modifier.padding(32.dp).align(Alignment.CenterHorizontally))
        else EmptyState("Not in the library", "This is no longer in the library. Anything you saved with it is still kept on this phone.")
    }
}

private val KINDS = listOf("" to "All", "guide" to "Guides", "calculator" to "Calculators", "template" to "Templates")

private fun contents(i: LibItem): String {
    fun n(count: Int, one: String) = if (count == 0) null else "$count $one${if (count == 1) "" else "s"}"
    return listOfNotNull(
        when (i.kind) { "guide" -> "Guide"; "calculator" -> "Calculator"; else -> "Template" },
        n(if (i.kind == "guide") i.sections.size else 0, "section"), n(i.tools.size, "calculator"), n(i.registers.size, "tracker"), n(i.checklists.size, "checklist"),
    ).joinToString(" \u00b7 ")
}

@Composable
fun LibraryHomeScreen(links: LibraryLinks) {
    val library = currentLibrary() ?: return LibraryGap(null, links.back)
    var query by rememberSaveable { mutableStateOf("") }
    var kind by rememberSaveable { mutableStateOf("") }
    val hits = remember(library, query, kind) { library.search(query).filter { kind.isEmpty() || it.first.kind == kind } }
    AppScaffold(title = library.pack.title, onBack = links.back) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.padding(horizontal = 16.dp)) {
                OutlinedTextField(
                    value = query,
                    onValueChange = { query = it.take(80) },
                    label = { Text("Search the library") },
                    leadingIcon = { Icon(Icons.Filled.Search, contentDescription = null) },
                    trailingIcon = if (query.isEmpty()) null else ({ IconButton(onClick = { query = "" }) { Icon(Icons.Filled.Clear, "Clear search") } }),
                    singleLine = true,
                    modifier = Modifier.fillMaxWidth(),
                )
                Row(Modifier.horizontalScroll(rememberScrollState()).padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    KINDS.forEach { (id, name) -> FilterChip(selected = kind == id, onClick = { kind = id }, label = { Text(name) }) }
                }
            }
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                if (query.isBlank()) item { PreviewBanner(library.pack.notice) }
                if (hits.isEmpty()) item { EmptyState("Nothing found", "Try fewer or different words, such as duct, pump or refrigerant.") }
                items(hits, key = { it.first.id }) { (i, where) -> ItemCard(i, if (where.isEmpty()) contents(i) else "In: $where") { links.item(i.id) } }
            }
        }
    }
}

@Composable
private fun ItemCard(i: LibItem, detail: String, onClick: () -> Unit) = ActionCard("${i.number}. ${i.title}", i.summary, onClick, detail = pretty(detail))

@Composable
fun LibraryItemScreen(id: String, links: LibraryLinks) {
    val library = currentLibrary()
    val doc = library?.items?.get(id) ?: return LibraryGap(library, links.back)
    val uri = LocalUriHandler.current
    var open by rememberSaveable { mutableStateOf(setOf(0)) }
    AppScaffold(title = when (doc.kind) { "guide" -> "Guide"; "calculator" -> "Calculator"; else -> "Template" }, onBack = links.back) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            LazyColumn(contentPadding = PaddingValues(16.dp, 4.dp, 16.dp, 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                item {
                    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                        Text(doc.title, style = MaterialTheme.typography.headlineSmall, modifier = Modifier.semantics { heading() })
                        RichText(doc.summary, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                items(doc.tools, key = { "tool-" + it.id }) { t ->
                    ActionCard(t.title, t.intro.ifBlank { "Open the calculator." }, { links.tool(t.id) }, icon = { Icon(Icons.Filled.Create, null, tint = MaterialTheme.colorScheme.primary) })
                }
                items(doc.registers, key = { "register-" + it.id }) { r ->
                    ActionCard(r.title, r.intro.ifBlank { "Open the tracker." }, { links.register(r.id) }, icon = { Icon(Icons.AutoMirrored.Filled.List, null, tint = MaterialTheme.colorScheme.primary) })
                }
                items(doc.checklists, key = { "checklist-" + it.id }) { c ->
                    ActionCard(c.title, "${c.size} checks", { links.checklist(c.id) }, icon = { Icon(Icons.Filled.Done, null, tint = MaterialTheme.colorScheme.primary) })
                }
                if (doc.sections.size > 1) item {
                    val all = open.size == doc.sections.size
                    TextButton(onClick = { open = if (all) emptySet() else doc.sections.indices.toSet() }, modifier = Modifier.heightIn(min = 48.dp)) { Text(if (all) "Close all sections" else "Open all sections") }
                }
                itemsIndexed(doc.sections) { n, s ->
                    val shown = n in open
                    InfoCard {
                        Row(
                            Modifier.fillMaxWidth().heightIn(min = 48.dp).clickable(role = Role.Button) { open = if (shown) open - n else open + n }
                                .semantics { stateDescription = if (shown) "open" else "closed" },
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(pretty(s.title.ifBlank { "About" }), Modifier.weight(1f).semantics { heading() }, style = MaterialTheme.typography.titleMedium)
                            Icon(if (shown) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown, contentDescription = null)
                        }
                        if (shown) Column(verticalArrangement = Arrangement.spacedBy(12.dp)) { s.blocks.forEach { BlockView(it) } }
                    }
                }
                val related = doc.related.mapNotNull { library.items[it] }
                if (related.isNotEmpty()) item { SectionTitle("Related") }
                items(related, key = { "related-" + it.id }) { r -> ItemCard(r, contents(r)) { links.item(r.id) } }
                item { SectionTitle("Sources") }
                items(doc.sources) { ref ->
                    val s = library.sources[ref.sourceId] ?: return@items
                    InfoCard {
                        Text(s.title, style = MaterialTheme.typography.bodyLarge)
                        Text(listOf(s.issuer, s.edition).filter { it.isNotBlank() }.joinToString(" \u00b7 "), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        if (ref.locator.isNotBlank()) RichText("Used here: ${ref.locator}", style = MaterialTheme.typography.bodyMedium)
                        if (s.url?.startsWith("https://") == true) TextButton(onClick = { runCatching { uri.openUri(s.url) } }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Open the source") }
                    }
                }
                item {
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        PreviewBanner(library.pack.notice)
                        Text("${library.pack.disclaimer}\n\nItem ${doc.number}, version ${doc.version}, library v${library.pack.packVersion}.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }
        }
    }
}

