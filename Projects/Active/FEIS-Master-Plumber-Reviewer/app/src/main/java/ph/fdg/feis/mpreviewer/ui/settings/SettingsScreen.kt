package ph.fdg.feis.mpreviewer.ui.settings

import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.platform.LocalUriHandler
import ph.fdg.feis.mpreviewer.BuildConfig
import android.content.Intent
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.Slider
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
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
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.AppSettings
import ph.fdg.feis.mpreviewer.data.ImportOutcome
import ph.fdg.feis.mpreviewer.data.ThemeMode
import ph.fdg.feis.mpreviewer.data.db.ContentReleaseEntity
import ph.fdg.feis.mpreviewer.data.db.QuestionReportEntity
import ph.fdg.feis.mpreviewer.data.pack.PackValidator
import ph.fdg.feis.mpreviewer.library.Library
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.ReportReasons
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import java.text.DateFormat
import java.util.Date

data class SettingsUi(
    val settings: AppSettings = AppSettings(),
    val release: ContentReleaseEntity? = null,
    val reports: List<QuestionReportEntity> = emptyList(),
    val library: Library? = null,
)

class SettingsViewModel(private val c: AppContainer) : ViewModel() {
    val ui: StateFlow<SettingsUi> = combine(c.settings.settings, c.content.latestRelease, c.study.reports, c.library.library) { s, r, reports, l -> SettingsUi(s, r, reports, l) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), SettingsUi())

    fun setTheme(v: ThemeMode) = viewModelScope.launch { c.settings.setTheme(v) }
    fun setTextScale(v: Float) = viewModelScope.launch { c.settings.setTextScale(v) }
    fun setPassMark(v: Int) = viewModelScope.launch { c.settings.setPassMark(v) }
    fun setAutoUpdate(v: Boolean) = viewModelScope.launch { c.settings.setAutoUpdate(v) }

    suspend fun setChannelAndCheck(channel: String): String {
        c.settings.setChannel(channel)
        return checkNow()
    }

    suspend fun checkNow(): String = c.checkForUpdates()

    suspend fun importFile(bytes: ByteArray): String = when (val r = c.content.importPack(bytes, null, null, origin = "file", allowChannelSwitch = true)) {
        is ImportOutcome.Imported -> {
            val switched = c.settings.current().channel != r.channel
            c.settings.setChannel(r.channel)
            val name = if (r.channel == "release") "reviewed-only" else "preview"
            "Imported $name pack v${r.packVersion} (${r.questionCount} questions). Your history is kept." +
                if (switched) " Updates now follow the $name channel." else ""
        }
        is ImportOutcome.AlreadyCurrent -> "This pack is not newer than the one installed (v${r.packVersion})."
        is ImportOutcome.Rejected -> "Not imported: ${r.errors.first()}" + if (r.errors.size > 1) " (and ${r.errors.size - 1} more problems)" else ""
    }
}

@Composable
fun SettingsScreen(onBack: () -> Unit, onAbout: () -> Unit) {
    val vm = appViewModel { SettingsViewModel(it) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    val s = ui.settings
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val snackbar = remember { SnackbarHostState() }
    val uri = LocalUriHandler.current
    var busy by remember { mutableStateOf(false) }
    var textScale by remember(s.textScale) { mutableFloatStateOf(s.textScale) }
    var passMark by remember(s.passMarkPercent) { mutableFloatStateOf(s.passMarkPercent.toFloat()) }

    fun run(block: suspend () -> String) {
        if (busy) return
        busy = true
        scope.launch(Dispatchers.Main.immediate) {
            val msg = try { block() } catch (e: Exception) { "Something went wrong: ${e.message ?: "unknown error"}" }
            busy = false
            snackbar.showSnackbar(msg)
        }
    }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) run {
            val bytes = withContext(Dispatchers.IO) { readCapped(context, uri, PackValidator.MAX_PACK_BYTES) }
            if (bytes == null) "The file is too large or could not be read." else vm.importFile(bytes)
        }
    }

    AppScaffold(title = "Settings", onBack = onBack, snackbar = snackbar) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                SectionTitle("Reading")
                InfoCard {
                    Text("Theme", style = MaterialTheme.typography.bodyLarge)
                    SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                        ThemeMode.entries.forEachIndexed { i, mode ->
                            SegmentedButton(
                                selected = s.theme == mode,
                                onClick = { vm.setTheme(mode) },
                                shape = SegmentedButtonDefaults.itemShape(i, ThemeMode.entries.size),
                            ) { Text(mode.name.lowercase().replaceFirstChar { it.uppercase() }) }
                        }
                    }
                    Text("Text size: ${(textScale * 100).toInt()}%", style = MaterialTheme.typography.bodyLarge)
                    Slider(
                        value = textScale,
                        onValueChange = { textScale = it },
                        onValueChangeFinished = { vm.setTextScale(textScale) },
                        valueRange = 0.85f..1.6f,
                        steps = 14,
                        modifier = Modifier.semantics { stateDescription = "${(textScale * 100).toInt()} percent" },
                    )
                    Text("This adds to your phone's own font size setting.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }

                SectionTitle("Practice settings")
                InfoCard {
                    Text("Practice pass mark: ${passMark.toInt()}%", style = MaterialTheme.typography.bodyLarge)
                    Slider(
                        value = passMark,
                        onValueChange = { passMark = it },
                        onValueChangeFinished = { vm.setPassMark(passMark.toInt()) },
                        valueRange = 50f..90f,
                        steps = 7,
                        modifier = Modifier.semantics { stateDescription = "${passMark.toInt()} percent" },
                    )
                    Text(
                        "Used only to mark your practice results. The official passing rule is set by the PRC; check the current rules before relying on any number here.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }

                SectionTitle("Library and question updates")
                InfoCard {
                    val r = ui.release
                    Text(
                        if (r == null) "No question pack installed."
                        else "Questions: v${r.packVersion}, ${r.questionCount} questions, ${r.channel} channel, " +
                            (if (r.origin == "file") "imported from a file" else if (r.origin == "update") "downloaded update" else "built into the app") +
                            ", released ${r.releasedAt}.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    ui.library?.let { l ->
                        Text(
                            "Library: v${l.pack.packVersion}, ${l.pack.items.size} titles, ${if (l.downloaded) "downloaded update" else "built into the app"}, released ${l.pack.releasedAt}.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                    }
                    Row(Modifier.fillMaxWidth().heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("Check for updates daily", style = MaterialTheme.typography.bodyLarge)
                            Text("Downloads new library content and questions, and looks for a newer app version. Nothing about you is sent.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                        Switch(checked = s.autoUpdate, onCheckedChange = { vm.setAutoUpdate(it) })
                    }
                    Text("Which questions to use", style = MaterialTheme.typography.bodyLarge)
                    Column(Modifier.selectableGroup()) {
                        ChannelOption("preview", "Preview", "AI-checked against the cited source; not yet reviewed by a licensed Master Plumber. More questions, sooner.", s.channel) { run { vm.setChannelAndCheck("preview") } }
                        ChannelOption("release", "Reviewed only", "Only questions a qualified human reviewer has approved. Fewer questions until reviews are done.", s.channel) { run { vm.setChannelAndCheck("release") } }
                    }
                    Button(onClick = { run { vm.checkNow() } }, enabled = !busy, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text(if (busy) "Working\u2026" else "Check for updates now") }
                    if (s.lastUpdateCheck > 0) {
                        Text(
                            "Last check ${DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(s.lastUpdateCheck))}: ${s.lastUpdateMessage}",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    OutlinedButton(onClick = { picker.launch(arrayOf("application/json", "application/octet-stream", "text/plain")) }, enabled = !busy, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                        Text("Import a question pack file")
                    }
                    Text(
                        "For offline sharing. The file is checked in full before anything changes; a bad file changes nothing. Your answers and history are always kept.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }

                SectionTitle("App version")
                InfoCard {
                    Text("Installed: ${BuildConfig.VERSION_NAME} (build ${BuildConfig.VERSION_CODE})", style = MaterialTheme.typography.bodyMedium)
                    if (s.latestAppCode > BuildConfig.VERSION_CODE && s.latestAppUrl.startsWith(BuildConfig.APP_RELEASES_PAGE)) {
                        Text("Version ${s.latestAppName} is available.", style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
                        Text(
                            "Open the download page on this phone, download the .apk file and open it. Android installs it over this version and keeps your history and saved records.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                        Button(
                            onClick = { if (runCatching { uri.openUri(s.latestAppUrl) }.isFailure) scope.launch { snackbar.showSnackbar("No browser is available to open the download page.") } },
                            modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                        ) { Text("Open the download page") }
                    } else if (s.appCheckMessage.isNotBlank()) {
                        Text(s.appCheckMessage, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }

                SectionTitle("Your reports")
                InfoCard {
                    Text(
                        if (ui.reports.isEmpty()) "You have not reported any question." else "${ui.reports.size} report${if (ui.reports.size == 1) "" else "s"} saved on this phone.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    if (ui.reports.isNotEmpty()) {
                        OutlinedButton(onClick = { shareReports(context, ui.reports, ui.release) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Share reports\u2026") }
                        Text("Opens your share menu so you choose where they go. Nothing is sent automatically.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                TextButton(onClick = onAbout, modifier = Modifier.heightIn(min = 48.dp)) { Text("About, sources, privacy and licences") }
            }
        }
    }
}

@Composable
private fun ChannelOption(value: String, title: String, body: String, current: String, onSelect: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 56.dp).selectable(selected = current == value, onClick = { if (current != value) onSelect() }, role = Role.RadioButton),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        RadioButton(selected = current == value, onClick = null)
        Column(Modifier.padding(start = 8.dp)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(body, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}

/** Reads at most [max] bytes; returns null if the file is larger or unreadable. */
private fun readCapped(context: android.content.Context, uri: Uri, max: Long): ByteArray? = runCatching {
    context.contentResolver.openInputStream(uri)?.use { input ->
        val out = java.io.ByteArrayOutputStream()
        val buf = ByteArray(16 * 1024)
        var total = 0L
        while (true) {
            val n = input.read(buf)
            if (n < 0) break
            total += n
            if (total > max) return@runCatching null
            out.write(buf, 0, n)
        }
        out.toByteArray()
    }
}.getOrNull()

private fun shareReports(context: android.content.Context, reports: List<QuestionReportEntity>, release: ContentReleaseEntity?) {
    val reasons = ReportReasons.toMap()
    val text = buildString {
        appendLine("Master Plumber Reviewer \u2013 question reports")
        appendLine("Pack v${release?.packVersion ?: "?"} (${release?.channel ?: "?"})")
        appendLine()
        reports.forEach { r ->
            appendLine("${r.questionId} v${r.contentVersion} \u2013 ${reasons[r.reason] ?: r.reason}")
            if (r.note.isNotBlank()) appendLine("  ${r.note}")
        }
    }
    val send = Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_SUBJECT, "Master Plumber Reviewer question reports")
        putExtra(Intent.EXTRA_TEXT, text)
    }
    context.startActivity(Intent.createChooser(send, "Share reports"))
}
