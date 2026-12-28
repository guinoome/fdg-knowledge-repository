package ph.fdg.feis.mpreviewer.ui.exam

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.SegmentedButton
import androidx.compose.material3.SegmentedButtonDefaults
import androidx.compose.material3.SingleChoiceSegmentedButtonRow
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.stateIn
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.data.db.QuestionSetEntity
import ph.fdg.feis.mpreviewer.data.topicIds
import ph.fdg.feis.mpreviewer.domain.BoardExam
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.MeterRow
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatDuration
import ph.fdg.feis.mpreviewer.ui.components.formatPercent
import ph.fdg.feis.mpreviewer.ui.components.rememberStarter
import java.text.DateFormat
import java.util.Date
import kotlin.random.Random

/** One subject of the board exam simulation: what it holds, and how far the person is with it. */
data class Session(val set: QuestionSetEntity, val subject: String, val weight: Double, val questions: Int, val open: AttemptEntity?, val last: AttemptEntity?)

/** The sessions in the order of the content pack, which follows the PRC programme. */
fun AppContainer.boardSessions(): Flow<List<Session>> =
    combine(content.sets, content.topics, content.activeCountByTopic, attempts.inProgress, attempts.finished) { sets, topics, counts, open, finished ->
        sets.filter { BoardExam.isSession(it.id) }.map { s ->
            val ids = s.topicIds()
            Session(
                set = s,
                subject = topics.filter { it.id in ids }.joinToString(" and ") { it.title },
                weight = topics.filter { it.id in ids }.sumOf { it.weightPercent },
                questions = ids.sumOf { counts[it] ?: 0 }.coerceAtMost(BoardExam.MAX_QUESTIONS),
                open = open.firstOrNull { it.setId == s.id && it.mode == AttemptMode.EXAM },
                last = finished.firstOrNull { it.setId == s.id }, // newest first
            )
        }
    }

/** "2 of 4 subjects done", then the average with the official weights; empty before the first result. */
fun boardProgress(sessions: List<Session>): String {
    val done = sessions.count { it.last != null }
    val average = BoardExam.average(sessions.map { it.weight to it.last?.scorePercent })
    return when {
        average != null -> "Weighted average ${formatPercent(average)}"
        done > 0 -> "$done of ${sessions.size} subjects done"
        else -> ""
    }
}

class BoardExamViewModel(private val c: AppContainer) : ViewModel() {
    val sessions: StateFlow<List<Session>> = c.boardSessions().stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())
    val release = c.content.latestRelease
    val settings = c.settings.settings

    /** Starts a subject, or returns the one already running: a second clock would only cost the person time. */
    suspend fun start(setId: String, boardHours: Boolean): Long? {
        val s = c.boardSessions().first().firstOrNull { it.set.id == setId } ?: return null
        s.open?.let { return it.id }
        val seed = System.nanoTime()
        val questions = c.content.questionsForSet(s.set).shuffled(Random(seed)).take(BoardExam.MAX_QUESTIONS)
        if (questions.isEmpty()) return null
        return c.attempts.startExam(
            title = s.set.title, setId = s.set.id, questions = questions,
            timeLimitSeconds = BoardExam.seconds(s.set.timeLimitMinutes, questions.size, boardHours),
            shuffleQuestions = true, shuffleOptions = true, seed = seed,
            packVersion = c.content.currentRelease()?.packVersion ?: 0, passMark = c.settings.current().passMarkPercent,
        )
    }
}

/** 120 as "2 hours", 66 as "1 hour 6 minutes". */
internal fun hours(minutes: Int): String {
    fun n(v: Int, unit: String) = if (v == 0) null else "$v $unit${if (v == 1) "" else "s"}"
    return listOfNotNull(n(minutes / 60, "hour"), n(minutes % 60, "minute")).joinToString(" ")
}

@Composable
fun BoardExamScreen(onBack: () -> Unit, onStarted: (Long) -> Unit) {
    val vm = appViewModel { BoardExamViewModel(it) }
    val sessions by vm.sessions.collectAsStateWithLifecycle()
    val release by vm.release.collectAsStateWithLifecycle(initialValue = null)
    val settings by vm.settings.collectAsStateWithLifecycle(initialValue = null)
    val starter = rememberStarter()
    val snackbar = remember { SnackbarHostState() }
    var boardHours by rememberSaveable { mutableStateOf(true) }
    val quiet = MaterialTheme.colorScheme.onSurfaceVariant

    AppScaffold(title = "Board exam simulation", onBack = onBack, snackbar = snackbar) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("The four subjects of the licensure exam, in the order and hours of the PRC programme.", style = MaterialTheme.typography.bodyLarge)
                BoardExam.average(sessions.map { it.weight to it.last?.scorePercent })?.let { average ->
                    InfoCard {
                        Text("Your weighted average: ${formatPercent(average)}", style = MaterialTheme.typography.titleLarge)
                        Text("From your latest result in each subject, with the official weights. A practice figure, not an official rating.", style = MaterialTheme.typography.bodySmall, color = quiet)
                    }
                }
                SectionTitle("Time")
                SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                    listOf(true to "Board hours", false to "2 min each").forEachIndexed { i, (value, label) ->
                        SegmentedButton(selected = boardHours == value, onClick = { boardHours = value }, shape = SegmentedButtonDefaults.itemShape(i, 2), modifier = Modifier.heightIn(min = 48.dp)) { Text(label) }
                    }
                }
                Text("The clock keeps running when you leave the app, as it would in the room. Each answer is marked as soon as you check it.", style = MaterialTheme.typography.bodyMedium, color = quiet)

                sessions.forEach { s ->
                    SessionCard(s, boardHours, settings?.passMarkPercent) {
                        starter {
                            val id = vm.start(s.set.id, boardHours)
                            if (id != null) onStarted(id) else snackbar.showSnackbar("There are no questions for this subject yet.")
                            id != null
                        }
                    }
                }
                Text(
                    "The programme does not say how many questions there are. The app uses all it has for the subject, up to ${BoardExam.MAX_QUESTIONS}, and gets more with updates.",
                    style = MaterialTheme.typography.bodySmall, color = quiet,
                )
                release?.practiceSettingsNote?.takeIf { it.isNotBlank() }?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = quiet) }
            }
        }
    }
}

@Composable
private fun SessionCard(s: Session, boardHours: Boolean, passMark: Int?, onStart: () -> Unit) = InfoCard {
    Text(s.subject, style = MaterialTheme.typography.titleMedium)
    if (s.set.description.isNotBlank()) Text(s.set.description, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
    val time = hours(BoardExam.seconds(s.set.timeLimitMinutes, s.questions, boardHours) / 60)
    Text("${s.questions} question${if (s.questions == 1) "" else "s"} \u00b7 $time \u00b7 weight ${formatPercent(s.weight)}", style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.Medium)
    s.last?.let { a ->
        MeterRow("Latest result", a.correctCount ?: 0, a.questionCount, passMark)
        Text(
            "${a.finishedAtWall?.let { DateFormat.getDateInstance(DateFormat.MEDIUM).format(Date(it)) } ?: ""} \u00b7 time used ${formatDuration((a.elapsedSeconds ?: 0) * 1000L)}",
            style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
    }
    // The card names the subject for the eye; a screen reader hears it on the button too.
    fun spoken(words: String) = Modifier.heightIn(min = 48.dp).semantics { contentDescription = words }
    when {
        s.open != null -> Button(onClick = onStart, modifier = spoken("Resume ${s.subject}: the clock is running")) { Text("Resume: the clock is running") }
        else -> OutlinedButton(onClick = onStart, enabled = s.questions > 0, modifier = spoken(if (s.last == null) "Start ${s.subject}" else "Take ${s.subject} again")) {
            Text(if (s.last == null) "Start" else "Take it again")
        }
    }
}
