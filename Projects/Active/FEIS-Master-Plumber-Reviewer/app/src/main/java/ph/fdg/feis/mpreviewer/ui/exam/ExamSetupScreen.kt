package ph.fdg.feis.mpreviewer.ui.exam

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.AppSettings
import ph.fdg.feis.mpreviewer.data.db.ContentReleaseEntity
import ph.fdg.feis.mpreviewer.data.db.QuestionSetEntity
import ph.fdg.feis.mpreviewer.data.questionIds
import ph.fdg.feis.mpreviewer.data.topicIds
import ph.fdg.feis.mpreviewer.domain.BoardExam
import ph.fdg.feis.mpreviewer.domain.ExamEngine
import ph.fdg.feis.mpreviewer.domain.Topic
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.rememberStarter

data class SetRow(val set: QuestionSetEntity, val count: Int)

data class ExamSetupUi(
    val sets: List<SetRow> = emptyList(),
    val topics: List<Topic> = emptyList(),
    val available: Int = 0,
    val settings: AppSettings = AppSettings(),
    val release: ContentReleaseEntity? = null,
)

class ExamSetupViewModel(private val c: AppContainer) : ViewModel() {
    val ui: StateFlow<ExamSetupUi> = combine(
        c.content.sets, c.content.activeCountByTopic, c.content.topics, c.settings.settings, c.content.latestRelease,
    ) { sets, byTopic, topics, settings, release ->
        val total = byTopic.values.sum()
        val rows = sets.filterNot { BoardExam.isSession(it.id) }.map { s ->
            SetRow(
                s,
                when (s.selectionMode) {
                    "explicit" -> s.questionIds().size
                    "topics" -> s.topicIds().sumOf { byTopic[it] ?: 0 }
                    else -> total
                },
            )
        }
        ExamSetupUi(rows, topics, total, settings, release)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ExamSetupUi())

    suspend fun startSet(set: QuestionSetEntity): Long? {
        val questions = c.content.questionsForSet(set)
        if (questions.isEmpty()) return null
        return c.attempts.startExam(
            title = set.title, setId = set.id, questions = questions,
            timeLimitSeconds = set.timeLimitMinutes?.let { it * 60 },
            shuffleQuestions = set.shuffleQuestions, shuffleOptions = set.shuffleOptions,
            seed = System.nanoTime(), packVersion = c.content.currentRelease()?.packVersion ?: 0,
            passMark = c.settings.current().passMarkPercent,
        )
    }

    /** A fresh exam drawn in proportion to the official subject weights, from approved content. */
    suspend fun startRandom(count: Int, minutes: Int): Long? {
        c.settings.setRandomExam(count, minutes)
        val pool = c.content.activeQuestions()
        val weights = c.content.topicsNow().associate { it.id to it.weightPercent }
        val seed = System.nanoTime()
        val picked = ExamEngine.pickRandom(pool, weights, count, seed)
        if (picked.isEmpty()) return null
        return c.attempts.startExam(
            title = "Random exam (${picked.size} items, $minutes min)", setId = null, questions = picked,
            timeLimitSeconds = minutes * 60, shuffleQuestions = true, shuffleOptions = true, seed = seed,
            packVersion = c.content.currentRelease()?.packVersion ?: 0, passMark = c.settings.current().passMarkPercent,
        )
    }
}

@Composable
fun ExamSetupScreen(onBack: () -> Unit, onStarted: (Long) -> Unit) {
    val vm = appViewModel { ExamSetupViewModel(it) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    val starter = rememberStarter()
    val snackbar = remember { SnackbarHostState() }
    var count by rememberSaveable { mutableIntStateOf(-1) }
    var minutes by rememberSaveable { mutableIntStateOf(-1) }
    LaunchedEffect(ui.available, ui.settings) {
        if (count < 0 && ui.available > 0) {
            count = ui.settings.randomExamCount.coerceAtMost(ui.available)
            minutes = ui.settings.randomExamMinutes
        }
    }
    val launch: (suspend () -> Long?) -> Unit = { block ->
        starter {
            val id = block()
            if (id != null) onStarted(id) else snackbar.showSnackbar("No questions are available for this exam yet.")
            id != null
        }
    }

    AppScaffold(title = "Mock and random exams", onBack = onBack, snackbar = snackbar) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                InfoCard {
                    Text("How exam mode works", style = MaterialTheme.typography.titleSmall)
                    Text(
                        "Check each answer as you go: you see at once if it is right or wrong, with the explanation and calculations, " +
                            "and your score so far. A checked answer is final. You can flag questions and jump between them. " +
                            "The timer keeps running while you read. A timed exam submits itself when the time runs out, even if you leave the app.",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    Text(
                        ui.release?.practiceSettingsNote?.ifBlank { null }
                            ?: "Item counts, time limits and the pass mark here are practice settings, not the official examination rules.",
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    Text("Practice pass mark: ${ui.settings.passMarkPercent}% (change it in Settings).", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }

                SectionTitle("Random exam")
                InfoCard {
                    Text("Drawn fresh each time from all available questions, weighted by the official subject weights.", style = MaterialTheme.typography.bodyMedium)
                    Stepper("Questions", count.coerceAtLeast(0), step = 5, min = 5, max = ui.available.coerceAtLeast(5)) { count = it }
                    Stepper("Minutes", minutes.coerceAtLeast(0), step = 5, min = 5, max = 600) { minutes = it }
                    Button(
                        onClick = { launch { vm.startRandom(count.coerceAtMost(ui.available), minutes) } },
                        enabled = ui.available > 0 && count > 0,
                        modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                    ) { Text("Start random exam") }
                }

                val mocks = ui.sets.filter { it.set.kind != "topic" }
                val topicSets = ui.sets.filter { it.set.kind == "topic" }
                if (mocks.isNotEmpty()) SectionTitle("Fixed exams")
                mocks.forEach { row -> SetCard(row) { launch { vm.startSet(row.set) } } }
                if (topicSets.isNotEmpty()) SectionTitle("Topic exams")
                topicSets.forEach { row -> SetCard(row) { launch { vm.startSet(row.set) } } }
            }
        }
    }
}

@Composable
private fun SetCard(row: SetRow, onStart: () -> Unit) {
    InfoCard {
        Text(row.set.title, style = MaterialTheme.typography.titleMedium)
        if (row.set.description.isNotBlank()) Text(row.set.description, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(
            "${row.count} question${if (row.count == 1) "" else "s"} \u00b7 " +
                (row.set.timeLimitMinutes?.let { "$it minutes" } ?: "untimed") +
                (if (row.set.shuffleQuestions) " \u00b7 shuffled" else ""),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        OutlinedButton(onClick = onStart, enabled = row.count > 0, modifier = Modifier.heightIn(min = 48.dp)) { Text("Start") }
    }
}

@Composable
private fun Stepper(label: String, value: Int, step: Int, min: Int, max: Int, onChange: (Int) -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text("$label: $value", style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
        OutlinedButton(
            onClick = { onChange((value - step).coerceAtLeast(min)) },
            enabled = value > min,
            modifier = Modifier.heightIn(min = 48.dp).semantics { contentDescription = "Fewer ${label.lowercase()}" },
        ) { Text("\u2212") }
        OutlinedButton(
            onClick = { onChange((value + step).coerceAtMost(max)) },
            enabled = value < max,
            modifier = Modifier.padding(start = 8.dp).heightIn(min = 48.dp).semantics { contentDescription = "More ${label.lowercase()}" },
        ) { Text("+") }
    }
}
