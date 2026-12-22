package ph.fdg.feis.mpreviewer.ui.exam

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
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
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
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
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.OptionMark
import ph.fdg.feis.mpreviewer.ui.components.OptionRow
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.formatDuration
import ph.fdg.feis.mpreviewer.ui.components.orderedOptions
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
    fun flag(position: Int, on: Boolean) = viewModelScope.launch { c.attempts.setFlag(attemptId, position, on) }
    fun submit() = viewModelScope.launch { c.attempts.finish(attemptId, FinishReason.SUBMITTED) }
}

@Composable
fun ExamScreen(attemptId: Long, onBack: () -> Unit, onFinished: () -> Unit) {
    val vm = appViewModel(key = "exam-$attemptId") { ExamViewModel(it, attemptId) }
    val state by vm.state.collectAsStateWithLifecycle()
    val indexOrNull by vm.index.collectAsStateWithLifecycle()
    val remaining by vm.remaining.collectAsStateWithLifecycle()
    val snackbar = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    var showNavigator by rememberSaveable { mutableStateOf(false) }
    var confirmSubmit by rememberSaveable { mutableStateOf(false) }
    var confirmLeave by rememberSaveable { mutableStateOf(false) }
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
                        if (index < view.items.size - 1) {
                            Button(onClick = { vm.go(index + 1) }, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Next") }
                        } else {
                            Button(onClick = { confirmSubmit = true }, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Review and submit") }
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
                Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        val answered = view.items.count { it.selectedKey != null }
                        Text("$answered of ${view.items.size} answered", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.weight(1f))
                        FilterChip(
                            selected = item.flagged,
                            onClick = { vm.flag(item.position, !item.flagged) },
                            label = { Text(if (item.flagged) "Flagged" else "Flag for review") },
                            modifier = Modifier.heightIn(min = 48.dp),
                        )
                    }
                    Text(question.text, style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                    orderedOptions(question, item.optionOrder).forEach { (label, option) ->
                        val selected = item.selectedKey == option.key
                        OptionRow(
                            label, option.text, if (selected) OptionMark.SELECTED else OptionMark.NONE, enabled = true,
                            onClick = { vm.select(item.position, if (selected) null else option.key) },
                        )
                    }
                    Text(
                        "Tap a selected answer again to clear it. Answers are checked only after you submit.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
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
                        if (flagged > 0) append(" $flagged flagged for review.")
                        append(" You cannot change answers after submitting.")
                    },
                )
            },
            confirmButton = { TextButton(onClick = { confirmSubmit = false; vm.submit() }) { Text("Submit") } },
            dismissButton = { TextButton(onClick = { confirmSubmit = false }) { Text("Keep working") } },
        )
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

/** Grid of question numbers. State is shown with text as well as color: a dot for answered, F for flagged. */
@Composable
private fun Navigator(items: List<AttemptItemEntity>, current: Int, onPick: (Int) -> Unit) {
    val scheme = MaterialTheme.colorScheme
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("\u25cf answered \u00b7 F flagged \u00b7 blank = not answered", style = MaterialTheme.typography.bodySmall, color = scheme.onSurfaceVariant)
        LazyVerticalGrid(columns = GridCells.Adaptive(56.dp), modifier = Modifier.heightIn(max = 360.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            itemsIndexed(items) { i, it ->
                val answered = it.selectedKey != null
                Surface(
                    onClick = { onPick(i) },
                    shape = RoundedCornerShape(8.dp),
                    color = if (answered) scheme.primaryContainer else scheme.surface,
                    contentColor = if (answered) scheme.onPrimaryContainer else scheme.onSurface,
                    border = BorderStroke(if (i == current) 2.dp else 1.dp, if (i == current) scheme.primary else scheme.outline),
                    modifier = Modifier.size(56.dp).semantics {
                        contentDescription = "Question ${i + 1}, " + (if (answered) "answered" else "not answered") + (if (it.flagged) ", flagged" else "") + (if (i == current) ", current" else "")
                    },
                ) {
                    Box(contentAlignment = Alignment.Center) {
                        Text("${i + 1}" + (if (answered) " \u25cf" else "") + (if (it.flagged) " F" else ""), fontWeight = if (i == current) FontWeight.Bold else FontWeight.Normal, style = MaterialTheme.typography.labelLarge)
                    }
                }
            }
        }
    }
}
