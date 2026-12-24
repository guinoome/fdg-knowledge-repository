package ph.fdg.feis.mpreviewer.ui.history

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.TopicProgress
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.domain.Topic
import ph.fdg.feis.mpreviewer.live.LiveRoundEntity
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.ContentMaxWidth
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.MeterRow
import ph.fdg.feis.mpreviewer.ui.components.PassMarkKey
import ph.fdg.feis.mpreviewer.ui.components.ScoreTrend
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatPercent
import java.text.DateFormat
import java.util.Date

data class HistoryUi(
    val finished: List<AttemptEntity> = emptyList(),
    val topics: List<Topic> = emptyList(),
    val progress: Map<String, TopicProgress> = emptyMap(),
    val needsReview: Int = 0,
    val passMark: Int = 70,
)

class HistoryViewModel(c: AppContainer) : ViewModel() {
    val ui: StateFlow<HistoryUi> = combine(c.attempts.finished, c.content.topics, c.study.topicProgress, c.study.progress, c.settings.settings) { f, t, p, all, s ->
        HistoryUi(f, t, p, all.count { it.needsReview }, s.passMarkPercent)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), HistoryUi())
    val live: StateFlow<List<LiveRoundEntity>> = c.liveRounds.finished.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())
}

/** A topic counts as weak once it has enough answers to judge and is below the pass mark. */
private const val MIN_ANSWERS_TO_JUDGE = 3

@Composable
fun HistoryScreen(onBack: () -> Unit, onOpen: (Long) -> Unit, onReviewMissed: () -> Unit, onOpenLive: (Long) -> Unit) {
    val vm = appViewModel { HistoryViewModel(it) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    val live by vm.live.collectAsStateWithLifecycle()
    val exams = ui.finished.filter { it.mode == AttemptMode.EXAM }
    val trend = exams.take(10).reversed().mapNotNull { it.scorePercent }
    AppScaffold(title = "History and progress", onBack = onBack) { padding ->
        LazyColumn(
            Modifier.padding(padding).fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally,
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            item {
                Column(Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    InfoCard {
                        Text("Exam scores", style = MaterialTheme.typography.titleSmall, modifier = Modifier.semantics { heading() })
                        when {
                            exams.isEmpty() -> Text("No exams finished yet. Your scores will appear here.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            trend.size < 2 -> {
                                // One result is a number, not a trend.
                                Text(formatPercent(trend.firstOrNull() ?: 0.0), fontSize = 40.sp, fontWeight = FontWeight.SemiBold)
                                Text("Your first exam. Take another to see your trend.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                            else -> ScoreTrend(trend, ui.passMark)
                        }
                    }
                    InfoCard {
                        Text("Accuracy by topic (all study and exams)", style = MaterialTheme.typography.titleSmall, modifier = Modifier.semantics { heading() })
                        if (ui.progress.isEmpty()) {
                            Text("Answer some questions to see how each topic is going.", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        } else {
                            ui.topics.forEach { t ->
                                val p = ui.progress[t.id]
                                if (p != null) MeterRow(t.title, p.correct, p.answered, ui.passMark)
                            }
                            PassMarkKey(ui.passMark)
                            val weak = ui.topics.mapNotNull { t -> ui.progress[t.id]?.takeIf { it.answered >= MIN_ANSWERS_TO_JUDGE && it.accuracy < ui.passMark }?.let { t to it } }
                                .sortedBy { it.second.accuracy }
                            Text(
                                if (weak.isEmpty()) "No weak topics yet (a topic needs at least $MIN_ANSWERS_TO_JUDGE answers to judge)."
                                else "Focus next on: " + weak.joinToString(", ") { it.first.title },
                                style = MaterialTheme.typography.bodyMedium,
                                fontWeight = FontWeight.Medium,
                            )
                        }
                    }
                    InfoCard {
                        Text("Needs review", style = MaterialTheme.typography.titleSmall, modifier = Modifier.semantics { heading() })
                        Text(
                            if (ui.needsReview == 0) "Nothing waiting. Questions you get wrong are collected here until you answer them correctly."
                            else "${ui.needsReview} question${if (ui.needsReview == 1) "" else "s"} you last answered wrong.",
                            style = MaterialTheme.typography.bodyMedium,
                        )
                        if (ui.needsReview > 0) OutlinedButton(onClick = onReviewMissed, modifier = Modifier.heightIn(min = 48.dp)) { Text("Review them now") }
                    }
                }
            }
            if (live.isNotEmpty()) {
                item { SectionTitle("Live exams", Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth()) }
                items(live, key = { "live-${it.id}" }) { r -> LiveRow(r, onOpenLive, Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth()) }
            }
            item {
                Column(Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    SectionTitle("All finished sessions")
                    if (ui.finished.isEmpty()) EmptyState("Nothing here yet", "Finished practice sessions and exams are listed here.")
                }
            }
            items(ui.finished, key = { it.id }) { a ->
                AttemptRow(a, onOpen, Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth())
            }
        }
    }
}

@Composable
private fun LiveRow(r: LiveRoundEntity, onOpen: (Long) -> Unit, modifier: Modifier) = Card(
    onClick = { onOpen(r.id) },
    modifier = modifier.heightIn(min = 64.dp),
    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
    border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
) {
    Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(r.title, style = MaterialTheme.typography.bodyLarge, maxLines = 2)
            Text("${shortDate(r.finishedAt)} \u00b7 ${r.points} points", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Text("${r.correct} of ${r.total} right", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
    }
}

private fun shortDate(at: Long?): String = at?.let { DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(it)) } ?: ""

@Composable
private fun AttemptRow(a: AttemptEntity, onOpen: (Long) -> Unit, modifier: Modifier) {
    val date = shortDate(a.finishedAtWall)
    val score = a.scorePercent ?: 0.0
    val passed = score >= a.passMarkPercent
    Card(
        onClick = { onOpen(a.id) },
        modifier = modifier.heightIn(min = 64.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(a.title, style = MaterialTheme.typography.bodyLarge, maxLines = 2)
                Text(
                    "${if (a.mode == AttemptMode.EXAM) "Exam" else "Practice"} \u00b7 $date \u00b7 ${a.correctCount ?: 0}/${a.questionCount}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(formatPercent(score), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
                Text(if (passed) "at/above pass mark" else "below pass mark", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}
