package ph.fdg.feis.mpreviewer.ui.practice

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.data.StudyRepository
import ph.fdg.feis.mpreviewer.domain.PracticeFilter
import ph.fdg.feis.mpreviewer.domain.Question
import ph.fdg.feis.mpreviewer.domain.Topic
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle

data class PracticeChoice(
    val topicId: String? = null,
    val filter: PracticeFilter = PracticeFilter.ALL,
    val randomCount: Int = 10,
    val shuffle: Boolean = false,
)

data class PracticeSetupUi(
    val topics: List<Topic> = emptyList(),
    val choice: PracticeChoice = PracticeChoice(),
    val matching: List<Question> = emptyList(),
    val loaded: Boolean = false,
)

class PracticeSetupViewModel(private val c: AppContainer, initialFilter: PracticeFilter) : ViewModel() {
    private val pool = MutableStateFlow<List<Question>?>(null)
    private val choice = MutableStateFlow(PracticeChoice(filter = initialFilter))
    private val seed = System.nanoTime()

    val ui: StateFlow<PracticeSetupUi> = combine(c.content.topics, pool, choice, c.study.progress, c.study.bookmarkIds) { topics, all, ch, progress, bookmarks ->
        val inTopic = (all ?: emptyList()).filter { ch.topicId == null || it.topicId == ch.topicId }
        val matching = StudyRepository.applyFilter(inTopic, ch.filter, progress.associateBy { it.questionId }, bookmarks, ch.randomCount, seed)
        PracticeSetupUi(topics, ch, matching, all != null)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), PracticeSetupUi())

    init {
        viewModelScope.launch { pool.value = c.content.activeQuestions() }
    }

    fun update(f: (PracticeChoice) -> PracticeChoice) = choice.update(f)

    suspend fun start(): Long? {
        val u = ui.value
        if (u.matching.isEmpty()) return null
        val topicTitle = u.topics.firstOrNull { it.id == u.choice.topicId }?.title ?: "All topics"
        val title = "Practice \u00b7 $topicTitle \u00b7 ${filterLabel(u.choice.filter)}"
        val release = c.content.currentRelease()
        val s = c.settings.current()
        return c.attempts.startPractice(title, u.matching, u.choice.shuffle, System.nanoTime(), release?.packVersion ?: 0, s.passMarkPercent)
    }
}

fun filterLabel(f: PracticeFilter): String = when (f) {
    PracticeFilter.ALL -> "All questions"
    PracticeFilter.UNANSWERED -> "Not yet answered"
    PracticeFilter.INCORRECT -> "Last answered wrong"
    PracticeFilter.NEEDS_REVIEW -> "Needs review"
    PracticeFilter.BOOKMARKED -> "Bookmarked"
    PracticeFilter.RANDOM -> "Random"
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun PracticeSetupScreen(initialFilter: String, onBack: () -> Unit, onStarted: (Long) -> Unit) {
    val filter = runCatching { PracticeFilter.valueOf(initialFilter) }.getOrDefault(PracticeFilter.ALL)
    val vm = appViewModel(key = "practiceSetup-$filter") { PracticeSetupViewModel(it, filter) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    val scope = rememberCoroutineScope()
    AppScaffold(title = "Study by topic", onBack = onBack) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                SectionTitle("Topic")
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    FilterChip(selected = ui.choice.topicId == null, onClick = { vm.update { it.copy(topicId = null) } }, label = { Text("All topics") }, modifier = Modifier.heightIn(min = 48.dp))
                    ui.topics.forEach { t ->
                        FilterChip(
                            selected = ui.choice.topicId == t.id,
                            onClick = { vm.update { it.copy(topicId = t.id) } },
                            label = { Text(t.title) },
                            modifier = Modifier.heightIn(min = 48.dp),
                        )
                    }
                }
                SectionTitle("Which questions")
                FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    PracticeFilter.entries.forEach { f ->
                        FilterChip(selected = ui.choice.filter == f, onClick = { vm.update { it.copy(filter = f) } }, label = { Text(filterLabel(f)) }, modifier = Modifier.heightIn(min = 48.dp))
                    }
                }
                if (ui.choice.filter == PracticeFilter.RANDOM) {
                    Text("Number of random questions: ${ui.choice.randomCount}", style = MaterialTheme.typography.bodyLarge)
                    Slider(
                        value = ui.choice.randomCount.toFloat(),
                        onValueChange = { v -> vm.update { it.copy(randomCount = v.toInt()) } },
                        valueRange = 5f..50f,
                        steps = 8,
                        modifier = Modifier.semantics { stateDescription = "${ui.choice.randomCount} questions" },
                    )
                }
                Row(Modifier.fillMaxWidth().heightIn(min = 48.dp), verticalAlignment = Alignment.CenterVertically) {
                    Text("Shuffle question order", style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
                    Switch(checked = ui.choice.shuffle, onCheckedChange = { v -> vm.update { it.copy(shuffle = v) } })
                }
                InfoCard {
                    val n = ui.matching.size
                    Text(
                        when {
                            !ui.loaded -> "Loading questions\u2026"
                            n == 0 -> emptyMessage(ui.choice.filter)
                            else -> "$n question${if (n == 1) "" else "s"} match. Each answer is checked as soon as you submit it, with the explanation and source."
                        },
                        style = MaterialTheme.typography.bodyLarge,
                    )
                }
                Button(
                    onClick = { scope.launch(Dispatchers.Main.immediate) { vm.start()?.let(onStarted) } },
                    enabled = ui.matching.isNotEmpty(),
                    modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                ) { Text(if (ui.matching.isEmpty()) "Nothing to practise" else "Start ${ui.matching.size} question${if (ui.matching.size == 1) "" else "s"}") }
            }
        }
    }
}

private fun emptyMessage(f: PracticeFilter): String = when (f) {
    PracticeFilter.UNANSWERED -> "You have answered every question here. Try \u201cAll questions\u201d or another topic."
    PracticeFilter.INCORRECT, PracticeFilter.NEEDS_REVIEW -> "Nothing to review here yet. Questions you miss will collect here."
    PracticeFilter.BOOKMARKED -> "No bookmarks here yet. Tap the bookmark icon on any question to save it."
    else -> "No questions in this topic yet. New questions arrive with content updates."
}
