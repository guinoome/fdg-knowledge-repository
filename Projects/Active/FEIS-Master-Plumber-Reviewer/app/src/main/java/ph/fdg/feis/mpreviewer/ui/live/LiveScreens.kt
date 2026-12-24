package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.FloatState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.live.LiveExam
import ph.fdg.feis.mpreviewer.live.LiveRound
import ph.fdg.feis.mpreviewer.live.LiveTopics
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.ContentMaxWidth
import ph.fdg.feis.mpreviewer.ui.components.EmptyState
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.rememberStarter

/** A way in to something live: a small drawing beside a title. It moves with [clock], or stands still. */
@Composable
fun PreviewCard(drawing: String, ink: Ink, clock: FloatState, title: String, body: String, onClick: () -> Unit, modifier: Modifier = Modifier) = Card(
    onClick = onClick, modifier = modifier.fillMaxWidth(),
    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface), border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
) {
    Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.width(112.dp).clearAndSetSemantics { }) { LiveCanvas(waterDrawings.getValue(drawing), LiveTopics.find(drawing)!!.start, ink, clock, "") }
        Spacer(Modifier.size(12.dp))
        Column(Modifier.weight(1f)) {
            Text(title, Modifier.semantics { heading() }, style = MaterialTheme.typography.titleMedium)
            Text(body, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
fun LiveTopicsScreen(onBack: () -> Unit, onOpen: (String) -> Unit) = AppScaffold(title = "Live diagrams", onBack = onBack) { padding ->
    val ink = rememberInk(labels = false)
    LazyColumn(Modifier.padding(padding).fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally, contentPadding = PaddingValues(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            Text("Drawings that move. Change a value and see what follows.", Modifier.widthIn(max = ContentMaxWidth).fillMaxWidth(), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        items(LiveTopics.all, key = { it.id }) { topic ->
            PreviewCard(topic.id, ink, Still, topic.title, topic.summary, { onOpen(topic.id) }, Modifier.widthIn(max = ContentMaxWidth))
        }
    }
}

/** Tasks in the short exam that goes with one drawing. */
private const val TOPIC_TASKS = 5

class LiveStartViewModel(private val c: AppContainer) : ViewModel() {
    val finished = c.liveRounds.finished.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    /** The number of the new exam, or null when no tasks could be made. */
    suspend fun start(title: String, round: LiveRound): Long? = if (round.tasks.isEmpty()) null else c.liveRounds.start(title, round)
    suspend fun mixed(count: Int, secondsEach: Int): Long? = start("Live exam", LiveExam.mixed(System.nanoTime(), count, secondsEach))
    suspend fun of(title: String, templates: List<String>, count: Int, secondsEach: Int): Long? = start(title, LiveExam.of(System.nanoTime(), templates, count, secondsEach))
}

@Composable
fun LiveTopicScreen(id: String, onBack: () -> Unit, onStarted: (Long) -> Unit) {
    val topic = LiveTopics.find(id)
    AppScaffold(title = topic?.title ?: "Live diagrams", onBack = onBack) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            if (topic == null) return@ReadableColumn EmptyState("Not found", "This drawing is no longer in the app.")
            Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(topic.summary, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                TopicPlay(topic)
                val templates = LiveExam.templatesFor(topic.id)
                if (templates.isNotEmpty()) {
                    val vm = appViewModel { LiveStartViewModel(it) }
                    val starter = rememberStarter()
                    Button(
                        onClick = { starter { vm.of(topic.title, templates, TOPIC_TASKS, 0)?.let { onStarted(it); true } ?: false } },
                        modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp),
                    ) { Text("Test yourself on this") }
                }
                Spacer(Modifier.size(12.dp))
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun LiveSetupScreen(onBack: () -> Unit, onStarted: (Long) -> Unit) {
    val vm = appViewModel { LiveStartViewModel(it) }
    val finished by vm.finished.collectAsStateWithLifecycle()
    val starter = rememberStarter()
    var count by rememberSaveable { mutableIntStateOf(10) }
    var seconds by rememberSaveable { mutableIntStateOf(0) }
    AppScaffold(title = "Live exam", onBack = onBack) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("Answer on the drawing itself: set a slope, turn a needle, fill a tank, find the fault in a house.", style = MaterialTheme.typography.bodyLarge)
                InfoCard {
                    SectionTitle("Number of tasks")
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(5, 10, 15).forEach { n -> FilterChip(count == n, { count = n }, { Text("$n tasks") }, Modifier.heightIn(min = 48.dp)) }
                    }
                    SectionTitle("Clock")
                    FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        listOf(0 to "No clock", 120 to "2 minutes each", 60 to "1 minute each").forEach { (s, name) -> FilterChip(seconds == s, { seconds = s }, { Text(name) }, Modifier.heightIn(min = 48.dp)) }
                    }
                    Text(
                        if (seconds == 0) "Take your time. Each right answer gives ${LiveExam.RIGHT_POINTS} points."
                        else "Each right answer gives ${LiveExam.RIGHT_POINTS} points, and up to ${LiveExam.QUICK_POINTS} more for the time you have left. When the time is up, the answer you have set is marked.",
                        style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                Button(onClick = { starter { vm.mixed(count, seconds)?.let { onStarted(it); true } ?: false } }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp)) { Text("Start") }
                val same = finished.filter { it.total == count && it.title == "Live exam" }
                same.maxByOrNull { it.points }?.let { best ->
                    InfoCard {
                        SectionTitle("Your best with $count tasks")
                        Text("${best.points} points, ${best.correct} of ${best.total} right", style = MaterialTheme.typography.titleMedium)
                    }
                }
                Text(
                    "Every exam has new numbers. Each task is marked at once and shows its solution. Keep paper and a calculator at hand. These are practice tasks made for this app, not past board questions.",
                    Modifier.padding(bottom = 12.dp), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }
    }
}
