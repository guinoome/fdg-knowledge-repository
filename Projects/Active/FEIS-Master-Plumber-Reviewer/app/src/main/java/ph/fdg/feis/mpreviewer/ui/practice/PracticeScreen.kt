package ph.fdg.feis.mpreviewer.ui.practice

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material.icons.outlined.Star as StarOutline
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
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
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.FinishOutcome
import ph.fdg.feis.mpreviewer.data.db.AttemptStatus
import ph.fdg.feis.mpreviewer.data.db.FinishReason
import ph.fdg.feis.mpreviewer.ui.AttemptState
import ph.fdg.feis.mpreviewer.ui.AttemptViewModel
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.ExplanationPanel
import ph.fdg.feis.mpreviewer.ui.components.OptionMark
import ph.fdg.feis.mpreviewer.ui.components.OptionRow
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.ReportDialog
import ph.fdg.feis.mpreviewer.ui.components.orderedOptions

class PracticeViewModel(c: AppContainer, attemptId: Long) : AttemptViewModel(c, attemptId) {
    val bookmarks = c.study.bookmarkIds
    private val _index = MutableStateFlow<Int?>(null)
    val index: StateFlow<Int?> = _index

    init {
        viewModelScope.launch { _index.value = c.attempts.attempt(attemptId)?.currentIndex ?: 0 }
    }

    fun go(i: Int) {
        _index.value = i
        viewModelScope.launch { c.attempts.setCurrentIndex(attemptId, i) }
    }

    fun check(position: Int, key: String) = viewModelScope.launch { c.attempts.checkPracticeAnswer(attemptId, position, key) }
    fun retry(position: Int) = viewModelScope.launch { c.attempts.retryPractice(attemptId, position) }
    fun bookmark(questionId: String, on: Boolean) = viewModelScope.launch { c.study.setBookmark(questionId, on) }
    fun report(questionId: String, version: Int, reason: String, note: String) = viewModelScope.launch { c.study.report(questionId, version, reason, note) }
    suspend fun finish(): Boolean = c.attempts.finish(attemptId, FinishReason.COMPLETED) !is FinishOutcome.NotFound
}

@Composable
fun PracticeScreen(attemptId: Long, onBack: () -> Unit, onFinished: () -> Unit) {
    val vm = appViewModel(key = "practice-$attemptId") { PracticeViewModel(it, attemptId) }
    val state by vm.state.collectAsStateWithLifecycle()
    val indexOrNull by vm.index.collectAsStateWithLifecycle()
    val bookmarks by vm.bookmarks.collectAsStateWithLifecycle(initialValue = emptySet())
    val scope = rememberCoroutineScope()
    val snackbar = remember { SnackbarHostState() }
    var pending by rememberSaveable(indexOrNull) { mutableStateOf<String?>(null) }
    var showReport by rememberSaveable { mutableStateOf(false) }
    var confirmFinish by rememberSaveable { mutableStateOf(false) }

    val ready = state as? AttemptState.Ready
    val view = ready?.view
    if (view != null && view.attempt.status == AttemptStatus.FINISHED) {
        LaunchedEffect(Unit) { onFinished() }
        return
    }
    val index = (indexOrNull ?: 0).coerceIn(0, ((view?.items?.size ?: 1) - 1).coerceAtLeast(0))
    val item = view?.items?.getOrNull(index)
    val question = item?.let { view.question(it) }
    val bookmarked = question != null && question.id in bookmarks

    AppScaffold(
        title = if (view == null) "Practice" else "Question ${index + 1} of ${view.items.size}",
        onBack = onBack,
        snackbar = snackbar,
        actions = {
            if (question != null) {
                IconButton(onClick = { vm.bookmark(question.id, !bookmarked) }) {
                    Icon(if (bookmarked) Icons.Filled.Star else Icons.Outlined.StarOutline, contentDescription = if (bookmarked) "Remove bookmark" else "Bookmark this question")
                }
                IconButton(onClick = { showReport = true }) { Icon(Icons.Filled.Warning, contentDescription = "Report a problem with this question") }
            }
        },
        bottomBar = {
            if (view != null && item != null) {
                Surface(tonalElevation = 3.dp) {
                    Row(Modifier.fillMaxWidth().navigationBarsPadding().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        OutlinedButton(onClick = { vm.go(index - 1) }, enabled = index > 0, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Previous") }
                        val last = index == view.items.size - 1
                        when {
                            item.selectedKey == null && pending != null -> Button(
                                onClick = { pending?.let { vm.check(item.position, it) } },
                                modifier = Modifier.weight(1.4f).heightIn(min = 52.dp),
                            ) { Text("Check answer") }
                            !last -> Button(onClick = { vm.go(index + 1) }, modifier = Modifier.weight(1.4f).heightIn(min = 52.dp)) {
                                Text(if (item.selectedKey == null) "Skip" else "Next")
                            }
                            else -> Button(onClick = { confirmFinish = true }, modifier = Modifier.weight(1.4f).heightIn(min = 52.dp)) { Text("Finish") }
                        }
                    }
                }
            }
        },
    ) { padding ->
        when {
            state is AttemptState.Loading -> Unit
            state is AttemptState.Missing || view == null -> EmptyState("This session no longer exists", "Start a new practice session from the home screen.", Modifier.padding(padding))
            item == null || question == null -> EmptyState("This question is not available", "It may have been removed in a content update.", Modifier.padding(padding))
            else -> ReadableColumn(Modifier.padding(padding).fillMaxSize()) {
                val answered = view.items.count { it.selectedKey != null }
                LinearProgressIndicator(
                    progress = { answered.toFloat() / view.items.size },
                    modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp),
                )
                Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Text(
                        "$answered of ${view.items.size} answered \u00b7 ${question.subtopic.replace('_', ' ')} \u00b7 ${question.difficulty}",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text(question.text, style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                    val checked = item.selectedKey
                    orderedOptions(question, item.optionOrder).forEach { (label, option) ->
                        val mark = when {
                            checked == null -> if (pending == option.key) OptionMark.SELECTED else OptionMark.NONE
                            option.key == item.correctKey && option.key == checked -> OptionMark.CORRECT
                            option.key == checked -> OptionMark.INCORRECT
                            option.key == item.correctKey -> OptionMark.CORRECT_NOT_CHOSEN
                            else -> OptionMark.NONE
                        }
                        OptionRow(label, option.text, mark, enabled = checked == null, onClick = { pending = option.key })
                    }
                    if (checked != null) {
                        ExplanationPanel(question, checked, item.optionOrder, correctKey = item.correctKey, currentVersion = view.currentVersions[item.questionId])
                        TextButton(onClick = { pending = null; vm.retry(item.position) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Try this question again") }
                    }
                }
            }
        }
    }

    if (showReport && question != null) {
        ReportDialog(question.id, onDismiss = { showReport = false }) { reason, note ->
            vm.report(question.id, question.contentVersion, reason, note)
            showReport = false
            scope.launch { snackbar.showSnackbar("Report saved on this phone.") }
        }
    }
    if (confirmFinish && view != null) {
        val open = view.items.count { it.selectedKey == null }
        AlertDialog(
            onDismissRequest = { confirmFinish = false },
            title = { Text("Finish this session?") },
            text = { Text(if (open == 0) "You answered every question. Your results and missed questions will be saved." else "$open question${if (open == 1) " is" else "s are"} not answered yet and will be counted as missed.") },
            confirmButton = { TextButton(onClick = { confirmFinish = false; scope.launch(Dispatchers.Main.immediate) { vm.finish() } }) { Text("Finish") } },
            dismissButton = { TextButton(onClick = { confirmFinish = false }) { Text("Keep studying") } },
        )
    }
}
