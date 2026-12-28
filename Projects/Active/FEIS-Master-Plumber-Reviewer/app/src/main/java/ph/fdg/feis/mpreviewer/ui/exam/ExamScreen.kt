package ph.fdg.feis.mpreviewer.ui.exam

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.db.AttemptItemEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptStatus
import ph.fdg.feis.mpreviewer.data.db.FinishReason
import ph.fdg.feis.mpreviewer.ui.AttemptState
import ph.fdg.feis.mpreviewer.ui.AttemptViewModel
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.BookmarkIcon
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.ExplanationPanel
import ph.fdg.feis.mpreviewer.ui.components.OptionRow
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.ReportDialog
import ph.fdg.feis.mpreviewer.ui.components.formatDuration
import ph.fdg.feis.mpreviewer.ui.components.optionMark
import ph.fdg.feis.mpreviewer.ui.components.orderedOptions
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors
import ph.fdg.feis.mpreviewer.ui.theme.TimerTextStyle

class ExamViewModel(c: AppContainer, attemptId: Long) : AttemptViewModel(c, attemptId) {
    private val _index = MutableStateFlow<Int?>(null)
    val index: StateFlow<Int?> = _index
    private val _remaining = MutableStateFlow<Long?>(null)
    /** Milliseconds left, or null for an untimed exam. Recomputed from the stored start, never counted down in memory. */
    val remaining: StateFlow<Long?> = _remaining

    init {
        viewModelScope.launch { _index.value = c.attempts.attempt(attemptId)?.currentIndex ?: 0 }
        viewModelScope.launch {
            var ticks = 0
            while (isActive) {
                if (++ticks % 15 == 0) c.attempts.checkpoint(attemptId)
                val a = c.attempts.attempt(attemptId) ?: break
                if (a.status != AttemptStatus.IN_PROGRESS) break
                val left = c.attempts.remainingMillis(a)
                _remaining.value = left
                if (left == null) break
                if (left == 0L) {
                    c.attempts.finish(attemptId, FinishReason.TIMED_OUT)
                    break
                }
                delay((left % 1000L).coerceIn(200L, 1000L))
            }
        }
    }

    fun go(i: Int) {
        _index.value = i
        viewModelScope.launch { c.attempts.setCurrentIndex(attemptId, i) }
    }

    fun select(position: Int, key: String?) = viewModelScope.launch { c.attempts.selectExamAnswer(attemptId, position, key) }
    fun check(position: Int) = viewModelScope.launch { c.attempts.checkExamAnswer(attemptId, position) }
    fun flag(position: Int, on: Boolean) = viewModelScope.launch { c.attempts.setFlag(attemptId, position, on) }
    fun submit() = viewModelScope.launch { c.attempts.finish(attemptId, FinishReason.SUBMITTED) }
}

@Composable
fun ExamScreen(attemptId: Long, onBack: () -> Unit, onFinished: () -> Unit) {
    val vm = appViewModel(key = "exam-$attemptId") { ExamViewModel(it, attemptId) }
    val state by vm.state.collectAsStateWithLifecycle()
    val indexOrNull by vm.index.collectAsStateWithLifecycle()
    val remaining by vm.remaining.collectAsStateWithLifecycle()
    val bookmarks by vm.bookmarks.collectAsStateWithLifecycle(initialValue = emptySet())
    val snackbar = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    var showNavigator by rememberSaveable { mutableStateOf(false) }
    var confirmSubmit by rememberSaveable { mutableStateOf(false) }
    var confirmLeave by rememberSaveable { mutableStateOf(false) }
    var showReport by rememberSaveable { mutableStateOf(false) }
    var warned5 by rememberSaveable { mutableStateOf(false) }
    var warned1 by rememberSaveable { mutableStateOf(false) }

    val view = (state as? AttemptState.Ready)?.view
    if (view != null && view.attempt.status == AttemptStatus.FINISHED) {
        LaunchedEffect(Unit) { onFinished() }
        return
    }
    BackHandler(enabled = view != null) { confirmLeave = true }

    val left = remaining
    LaunchedEffect(left == null || left > 300_000L, left == null || left > 60_000L) {
        if (left != null && left in 1..300_000L && !warned5 && left > 60_000L) {
            warned5 = true
            scope.launch { snackbar.showSnackbar("5 minutes left.") }
        }
        if (left != null && left in 1..60_000L && !warned1) {
            warned1 = true
            scope.launch { snackbar.showSnackbar("1 minute left. The exam submits itself at 00:00.") }
        }
    }

    val index = (indexOrNull ?: 0).coerceIn(0, ((view?.items?.size ?: 1) - 1).coerceAtLeast(0))
    val item = view?.items?.getOrNull(index)
    val question = item?.let { view.question(it) }

    AppScaffold(
        title = if (view == null) "Exam" else "${index + 1} / ${view.items.size}",
        onBack = { confirmLeave = true },
        snackbar = snackbar,
        actions = {
            if (left != null) {
                val low = left <= 300_000L
                Text(
                    formatDuration(left),
                    style = TimerTextStyle,
                    color = if (low) LocalStatusColors.current.incorrect else MaterialTheme.colorScheme.onSurface,
                    modifier = Modifier.padding(horizontal = 8.dp).semantics { contentDescription = "Time left ${formatDuration(left)}" },
                )
            }
            IconButton(onClick = { showNavigator = true }) { Icon(Icons.AutoMirrored.Filled.List, contentDescription = "All questions") }
        },
        bottomBar = {
            if (view != null && item != null) {
                Surface(tonalElevation = 3.dp) {
                    Row(Modifier.fillMaxWidth().navigationBarsPadding().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(onClick = { vm.go(index - 1) }, enabled = index > 0, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Previous") }
                        val main = Modifier.weight(1.4f).heightIn(min = 52.dp)
                        when {
                            item.selectedKey != null && item.isCorrect == null -> Button(onClick = { vm.check(item.position) }, modifier = main) { Text("Check answer") }
                            index < view.items.size - 1 -> Button(onClick = { vm.go(index + 1) }, modifier = main) { Text(if (item.selectedKey == null) "Skip" else "Next") }
                            else -> Button(onClick = { confirmSubmit = true }, modifier = main) { Text("Review and submit") }
                        }
                    }
                }
            }
        },
    ) { padding ->
        when {
            state is AttemptState.Loading -> Unit
            view == null -> EmptyState("This exam no longer exists", "Start a new exam from the home screen.", Modifier.padding(padding))
            item == null || question == null -> EmptyState("This question is not available", "It may have been removed in a content update.", Modifier.padding(padding))
            else -> ReadableColumn(Modifier.padding(padding).fillMaxSize()) {
                LinearProgressIndicator(
                    progress = { view.items.count { it.selectedKey != null }.toFloat() / view.items.size },
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                )
                val scroll = key(index) { rememberScrollState() } // every question starts at its top
                Column(Modifier.verticalScroll(scroll).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text(progressLine(view.items), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            paceLine(left, view.items.count { it.selectedKey == null })?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                        }
                        FilterChip(
                            selected = item.flagged,
                            onClick = { vm.flag(item.position, !item.flagged) },
                            label = { Text(if (item.flagged) "Flagged" else "Flag for review") },
                            modifier = Modifier.heightIn(min = 48.dp),
                        )
                    }
                    Text(pretty(question.text), style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                    val checked = item.isCorrect != null
                    orderedOptions(question, item.optionOrder).forEach { (label, option) ->
                        val mark = optionMark(option.key, item.selectedKey, item.correctKey, checked)
                        OptionRow(
                            label, option.text, mark, enabled = !checked,
                            onClick = { vm.select(item.position, if (item.selectedKey == option.key) null else option.key) },
                        )
                    }
                    if (checked) {
                        ExplanationPanel(question, item.selectedKey, item.optionOrder, correctKey = item.correctKey, currentVersion = view.currentVersions[item.questionId])
                        val bookmarked = question.id in bookmarks
                        TextButton(onClick = { vm.bookmark(question.id, !bookmarked) }, modifier = Modifier.heightIn(min = 48.dp)) {
                            BookmarkIcon(bookmarked, contentDescription = null)
                            Text(if (bookmarked) "Remove bookmark" else "Bookmark this question", modifier = Modifier.padding(start = 8.dp))
                        }
                        TextButton(onClick = { showReport = true }, modifier = Modifier.heightIn(min = 48.dp)) {
                            Icon(Icons.Filled.Warning, contentDescription = null)
                            Text("Report a problem with this question", modifier = Modifier.padding(start = 8.dp))
                        }
                    } else {
                        Text(
                            if (item.selectedKey == null) "Choose an answer, then tap Check answer to see right away if it is correct, with the explanation and calculations."
                            else "Tap Check answer to see if this is correct. Until then you can change it, or tap it again to clear it.",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                }
            }
        }
    }

    if (showNavigator && view != null) {
        AlertDialog(
            onDismissRequest = { showNavigator = false },
            title = { Text("Questions") },
            text = { Navigator(view.items, index) { vm.go(it); showNavigator = false } },
            confirmButton = { TextButton(onClick = { showNavigator = false; confirmSubmit = true }) { Text("Submit exam") } },
            dismissButton = { TextButton(onClick = { showNavigator = false }) { Text("Close") } },
        )
    }
    if (confirmSubmit && view != null) {
        val open = view.items.count { it.selectedKey == null }
        val flagged = view.items.count { it.flagged }
        AlertDialog(
            onDismissRequest = { confirmSubmit = false },
            title = { Text("Submit your exam?") },
            text = {
                Text(
                    buildString {
                        append(if (open == 0) "All ${view.items.size} questions are answered." else "$open question${if (open == 1) " is" else "s are"} not answered and will be marked wrong.")
                        val unchecked = view.items.count { it.selectedKey != null && it.isCorrect == null }
                        if (unchecked > 0) append(" $unchecked answered but not checked yet; ${if (unchecked == 1) "it is" else "they are"} scored when you submit.")
                        if (flagged > 0) append(" $flagged flagged for review.")
                        append(" You cannot change answers after submitting.")
                    },
                )
            },
            confirmButton = { TextButton(onClick = { confirmSubmit = false; vm.submit() }) { Text("Submit") } },
            dismissButton = { TextButton(onClick = { confirmSubmit = false }) { Text("Keep working") } },
        )
    }
    if (showReport && question != null) {
        ReportDialog(question.id, onDismiss = { showReport = false }) { reason, note ->
            vm.report(question.id, question.contentVersion, reason, note)
            showReport = false
            scope.launch { snackbar.showSnackbar("Report saved on this phone.") }
        }
    }
    if (confirmLeave) {
        AlertDialog(
            onDismissRequest = { confirmLeave = false },
            title = { Text("Leave the exam?") },
            text = { Text(if (left != null) "The timer keeps running while you are away. Resume from the home screen before it runs out." else "Your answers are saved. Resume from the home screen.") },
            confirmButton = { TextButton(onClick = { confirmLeave = false; onBack() }) { Text("Leave") } },
            dismissButton = { TextButton(onClick = { confirmLeave = false }) { Text("Stay") } },
        )
    }
}

/** Grid of question numbers. State is shown with a symbol and in words as well as color. */
@Composable
private fun Navigator(items: List<AttemptItemEntity>, current: Int, onPick: (Int) -> Unit) {
    val scheme = MaterialTheme.colorScheme
    val status = LocalStatusColors.current
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text(progressLine(items), style = MaterialTheme.typography.bodyMedium)
        Text("Check mark = correct \u00b7 cross = wrong \u00b7 \u25cf not checked yet \u00b7 F flagged \u00b7 blank = not answered", style = MaterialTheme.typography.bodySmall, color = scheme.onSurfaceVariant)
        LazyVerticalGrid(columns = GridCells.Adaptive(56.dp), modifier = Modifier.heightIn(max = 360.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            itemsIndexed(items) { i, it ->
                val (container, content, words) = when {
                    it.isCorrect == true -> Triple(status.correctContainer, status.onCorrectContainer, "correct")
                    it.isCorrect == false -> Triple(status.incorrectContainer, status.onIncorrectContainer, "wrong")
                    it.selectedKey != null -> Triple(scheme.primaryContainer, scheme.onPrimaryContainer, "answered, not checked yet")
                    else -> Triple(scheme.surface, scheme.onSurface, "not answered")
                }
                Surface(
                    onClick = { onPick(i) },
                    shape = RoundedCornerShape(8.dp),
                    color = container,
                    contentColor = content,
                    border = BorderStroke(if (i == current) 2.dp else 1.dp, if (i == current) scheme.primary else scheme.outline),
                    modifier = Modifier.size(56.dp).semantics {
                        contentDescription = "Question ${i + 1}, $words" + (if (it.flagged) ", flagged" else "") + (if (i == current) ", current" else "")
                    },
                ) {
                    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
                        Text("${i + 1}", fontWeight = if (i == current) FontWeight.Bold else FontWeight.Normal, style = MaterialTheme.typography.labelLarge)
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            if (it.isCorrect != null) {
                                Icon(if (it.isCorrect) Icons.Filled.Check else Icons.Filled.Close, contentDescription = null, modifier = Modifier.size(16.dp))
                            } else if (it.selectedKey != null) {
                                Text("\u25cf", style = MaterialTheme.typography.labelSmall)
                            }
                            if (it.flagged) Text(" F", style = MaterialTheme.typography.labelMedium)
                        }
                    }
                }
            }
        }
    }
}

/** The running score, for example "5 of 20 answered, 3 correct, 1 wrong, 1 not checked". */
internal fun progressLine(items: List<AttemptItemEntity>): String {
    val answered = items.count { it.selectedKey != null }
    val correct = items.count { it.isCorrect == true }
    val wrong = items.count { it.isCorrect == false }
    val open = answered - correct - wrong
    return "$answered of ${items.size} answered \u00b7 $correct correct \u00b7 $wrong wrong" + (if (open > 0) " \u00b7 $open not checked" else "")
}

/** The time left shared out over the open questions, or null when there is no clock or nothing is open. */
internal fun paceLine(leftMillis: Long?, open: Int): String? =
    if (leftMillis == null || open == 0) null else "Pace: ${formatDuration(leftMillis / open)} for each open question"
