package ph.fdg.feis.mpreviewer.ui.results

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material.icons.filled.KeyboardArrowUp
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.widthIn
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.db.AttemptItemEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.data.db.AttemptStatus
import ph.fdg.feis.mpreviewer.data.db.FinishReason
import ph.fdg.feis.mpreviewer.domain.ExamEngine
import ph.fdg.feis.mpreviewer.domain.ItemOutcome
import ph.fdg.feis.mpreviewer.ui.AttemptState
import ph.fdg.feis.mpreviewer.ui.AttemptView
import ph.fdg.feis.mpreviewer.ui.AttemptViewModel
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.ContentMaxWidth
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.ExplanationPanel
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.MeterRow
import ph.fdg.feis.mpreviewer.ui.components.PassMarkKey
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatDuration
import ph.fdg.feis.mpreviewer.ui.components.formatPercent
import ph.fdg.feis.mpreviewer.ui.components.orderedOptions
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.components.rememberStarter
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors
import java.text.DateFormat
import java.util.Date

class ResultsViewModel(c: AppContainer, attemptId: Long) : AttemptViewModel(c, attemptId) {
    val topics = c.content.topics

    /** A new practice session from the questions missed here (wrong or unanswered) that are still in the bank. */
    suspend fun practiseMissed(view: AttemptView): Long? {
        val missed = view.items.filter { it.selectedKey == null || it.selectedKey != it.correctKey }.map { it.questionId }
        val questions = c.content.questions(missed).filter { it.active }
        if (questions.isEmpty()) return null
        return c.attempts.startPractice(
            "Missed from: ${view.attempt.title}", questions, shuffle = false, seed = System.nanoTime(),
            packVersion = c.content.currentRelease()?.packVersion ?: 0, passMark = view.attempt.passMarkPercent,
        )
    }
}

private enum class ReviewFilter(val label: String) { ALL("All"), WRONG("Wrong"), UNANSWERED("Not answered"), FLAGGED("Flagged") }

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ResultsScreen(attemptId: Long, onBack: () -> Unit, onHome: () -> Unit, onPracticeStarted: (Long) -> Unit) {
    val vm = appViewModel(key = "results-$attemptId") { ResultsViewModel(it, attemptId) }
    val state by vm.state.collectAsStateWithLifecycle()
    val topics by vm.topics.collectAsStateWithLifecycle(initialValue = emptyList())
    val starter = rememberStarter()
    val snackbar = remember { SnackbarHostState() }
    var filter by rememberSaveable { mutableStateOf(ReviewFilter.ALL) }
    var expanded by rememberSaveable { mutableStateOf(setOf<Int>()) }

    AppScaffold(title = "Results", onBack = onBack, snackbar = snackbar) { padding ->
        val view = (state as? AttemptState.Ready)?.view
        when {
            state is AttemptState.Loading -> Unit
            view == null -> EmptyState("Result not found", "It may have been removed.", Modifier.padding(padding))
            view.attempt.status != AttemptStatus.FINISHED -> EmptyState("This attempt is still open", "Resume it from the home screen to finish it.", Modifier.padding(padding))
            else -> {
                val a = view.attempt
                val score = ExamEngine.score(view.items.map { ItemOutcome(it.topicId, it.selectedKey, it.correctKey) })
                val passed = score.passed(a.passMarkPercent)
                val shown = view.items.filter {
                    when (filter) {
                        ReviewFilter.ALL -> true
                        ReviewFilter.WRONG -> it.selectedKey != null && it.selectedKey != it.correctKey
                        ReviewFilter.UNANSWERED -> it.selectedKey == null
                        ReviewFilter.FLAGGED -> it.flagged
                    }
                }
                LazyColumn(
                    Modifier.padding(padding).fillMaxWidth(),
                    horizontalAlignment = Alignment.CenterHorizontally,
                    contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    item {
                        Column(Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            SummaryCard(view, score.correct, score.total, score.percent, passed)
                            InfoCard {
                                Text("By topic", style = MaterialTheme.typography.titleSmall, modifier = Modifier.semantics { heading() })
                                score.byTopic.forEach { t ->
                                    MeterRow(topics.firstOrNull { it.id == t.topicId }?.title ?: t.topicId, t.correct, t.total, a.passMarkPercent)
                                }
                                PassMarkKey(a.passMarkPercent)
                            }
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                val missed = view.items.count { it.selectedKey == null || it.selectedKey != it.correctKey }
                                Button(
                                    onClick = {
                                        starter {
                                            val id = vm.practiseMissed(view)
                                            if (id != null) onPracticeStarted(id) else snackbar.showSnackbar("These questions are no longer in the question bank.")
                                            id != null
                                        }
                                    },
                                    enabled = missed > 0,
                                    modifier = Modifier.weight(1f).heightIn(min = 52.dp),
                                ) { Text(if (missed > 0) "Practise $missed missed" else "Nothing missed") }
                                OutlinedButton(onClick = onHome, modifier = Modifier.weight(1f).heightIn(min = 52.dp)) { Text("Home") }
                            }
                            SectionTitle("Review every question")
                            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                ReviewFilter.entries.forEach { f ->
                                    FilterChip(selected = filter == f, onClick = { filter = f }, label = { Text(f.label) }, modifier = Modifier.heightIn(min = 48.dp))
                                }
                            }
                            if (shown.isEmpty()) Text("No questions in this group.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                    items(shown, key = { it.position }) { item ->
                        ReviewItem(
                            view, item, expanded = item.position in expanded,
                            onToggle = { expanded = if (item.position in expanded) expanded - item.position else expanded + item.position },
                            modifier = Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(),
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SummaryCard(view: AttemptView, correct: Int, total: Int, percent: Double, passed: Boolean) {
    val a = view.attempt
    val status = LocalStatusColors.current
    InfoCard {
        Text(a.title, style = MaterialTheme.typography.titleMedium)
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(formatPercent(percent), fontSize = 44.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(end = 16.dp))
            Column {
                Text("$correct of $total correct", style = MaterialTheme.typography.bodyLarge)
                Surface(
                    color = if (passed) status.correctContainer else status.incorrectContainer,
                    contentColor = if (passed) status.onCorrectContainer else status.onIncorrectContainer,
                    shape = MaterialTheme.shapes.small,
                ) {
                    Row(Modifier.padding(horizontal = 8.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(if (passed) Icons.Filled.Check else Icons.Filled.Close, contentDescription = null, modifier = Modifier.size(16.dp))
                        Spacer(Modifier.size(4.dp))
                        Text(
                            (if (passed) "At or above" else "Below") + " the ${a.passMarkPercent}% practice pass mark",
                            style = MaterialTheme.typography.labelMedium,
                        )
                    }
                }
            }
        }
        val details = buildList {
            add(if (a.mode == AttemptMode.EXAM) "Exam" else "Practice")
            a.elapsedSeconds?.let { add("time used ${formatDuration(it * 1000L)}") }
            when (a.finishReason) {
                FinishReason.TIMED_OUT -> add("submitted automatically when time ran out")
                FinishReason.SUBMITTED -> add("submitted")
                FinishReason.COMPLETED -> add("completed")
            }
            a.finishedAtWall?.let { add(DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(it))) }
            add("pack v${a.packVersion}")
        }
        Text(details.joinToString(" \u00b7 "), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(
            "This is a practice score. It does not predict or represent an official examination result.",
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
}

@Composable
private fun ReviewItem(view: AttemptView, item: AttemptItemEntity, expanded: Boolean, onToggle: () -> Unit, modifier: Modifier) {
    val q = view.question(item)
    val status = LocalStatusColors.current
    val correct = item.selectedKey != null && item.selectedKey == item.correctKey
    Card(
        onClick = onToggle,
        modifier = modifier,
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.Top) {
                Icon(
                    if (correct) Icons.Filled.Check else Icons.Filled.Close,
                    contentDescription = null,
                    tint = if (correct) status.correct else status.incorrect,
                    modifier = Modifier.padding(end = 8.dp, top = 2.dp).size(20.dp),
                )
                Column(Modifier.weight(1f)) {
                    Text(
                        "${item.position + 1}. " + (if (correct) "Correct" else if (item.selectedKey == null) "Not answered" else "Wrong") + (if (item.flagged) " \u00b7 flagged" else ""),
                        style = MaterialTheme.typography.labelLarge,
                    )
                    Text(q?.let { pretty(it.text) } ?: "This question is no longer available (${item.questionId}).", style = MaterialTheme.typography.bodyLarge, maxLines = if (expanded) Int.MAX_VALUE else 3)
                }
                Icon(if (expanded) Icons.Filled.KeyboardArrowUp else Icons.Filled.KeyboardArrowDown, contentDescription = if (expanded) "Hide explanation" else "Show explanation")
            }
            if (expanded && q != null) {
                val labels = orderedOptions(q, item.optionOrder)
                val yours = labels.firstOrNull { it.second.key == item.selectedKey }
                Text("Your answer: " + (yours?.let { "${it.first}. ${pretty(it.second.text)}" } ?: "none"), style = MaterialTheme.typography.bodyMedium)
                ExplanationPanel(q, item.selectedKey, item.optionOrder, correctKey = item.correctKey, currentVersion = view.currentVersions[item.questionId])
            }
        }
    }
}
