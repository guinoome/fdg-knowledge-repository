package ph.fdg.feis.mpreviewer.ui.home

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.Build
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.BuildConfig
import ph.fdg.feis.mpreviewer.R
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.data.db.ContentReleaseEntity
import ph.fdg.feis.mpreviewer.live.LiveRoundEntity
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.ActionCard
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.PreviewBanner
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatDuration
import ph.fdg.feis.mpreviewer.ui.exam.boardProgress
import ph.fdg.feis.mpreviewer.ui.exam.boardSessions
import ph.fdg.feis.mpreviewer.ui.live.PreviewCard
import ph.fdg.feis.mpreviewer.ui.live.animationsOff
import ph.fdg.feis.mpreviewer.ui.live.rememberClock
import ph.fdg.feis.mpreviewer.ui.live.rememberInk
import java.text.DateFormat
import java.util.Date

data class HomeUi(
    val release: ContentReleaseEntity? = null,
    val questionCount: Int = 0,
    val inProgress: List<AttemptEntity> = emptyList(),
    val needsReview: Int = 0,
    val liveOpen: List<LiveRoundEntity> = emptyList(),
    /** How far the person is with the four subjects of the board exam simulation. */
    val board: String = "",
    /** Name of a newer app version on the releases page, if there is one. */
    val appUpdate: String? = null,
    val lastCheck: String = "",
)

class HomeViewModel(private val c: AppContainer) : ViewModel() {
    private val study = combine(
        c.content.latestRelease, c.content.activeCount, c.attempts.inProgress, c.study.progress, c.liveRounds.open,
    ) { release, count, open, progress, live ->
        HomeUi(release, count, open, progress.count { it.needsReview }, live)
    }
    val ui: StateFlow<HomeUi> = combine(study, c.boardSessions(), c.settings.settings) { home, sessions, s ->
        home.copy(
            board = boardProgress(sessions),
            appUpdate = s.latestAppName.takeIf { s.latestAppCode > BuildConfig.VERSION_CODE && s.latestAppUrl.startsWith(BuildConfig.APP_RELEASES_PAGE) },
            lastCheck = if (s.lastUpdateCheck == 0L) "Not checked for updates yet." else
                "Last checked for updates ${DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(s.lastUpdateCheck))}. ${s.lastUpdateMessage}",
        )
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), HomeUi())

    fun remaining(a: AttemptEntity): Long? = c.attempts.remainingMillis(a)
    fun discard(a: AttemptEntity) = viewModelScope.launch { c.attempts.discardPractice(a.id) }
    fun discardLive(id: Long) = viewModelScope.launch { c.liveRounds.discard(id) }
    fun expireNow() = viewModelScope.launch { c.attempts.finalizeExpired() }
}

@Composable
fun HomeScreen(
    onStudy: () -> Unit,
    onReviewMissed: () -> Unit,
    onBoardExam: () -> Unit,
    onExams: () -> Unit,
    onLiveTopics: () -> Unit,
    onLiveExam: () -> Unit,
    onResumeLive: (Long) -> Unit,
    onHistory: () -> Unit,
    onSettings: () -> Unit,
    onAbout: () -> Unit,
    onResume: (Long, Boolean) -> Unit,
) {
    val vm = appViewModel { HomeViewModel(it) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    var tick by remember { mutableLongStateOf(0L) }
    LaunchedEffect(ui.inProgress) {
        vm.expireNow()
        while (ui.inProgress.any { it.timeLimitSeconds != null }) { delay(1_000); tick++ }
    }
    AppScaffold(title = "Master Plumber Reviewer", onBack = null) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(
                Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                val release = ui.release
                Text(
                    if (release == null) "No questions loaded" else "${ui.questionCount} practice questions \u00b7 pack v${release.packVersion} (${release.channel})",
                    style = MaterialTheme.typography.bodyMedium,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
                if (release?.channel == "preview") PreviewBanner(release.previewNotice)
                if (release?.origin == "file") {
                    PreviewBanner("These questions were imported from a file, not from the app's update channel. Check where the file came from before relying on it.")
                }

                ui.appUpdate?.let { version ->
                    InfoCard {
                        Text("App version $version is available.", style = MaterialTheme.typography.titleSmall)
                        TextButton(onClick = onSettings, modifier = Modifier.heightIn(min = 48.dp)) { Text("Update in Settings") }
                    }
                }

                if (ui.inProgress.isNotEmpty() || ui.liveOpen.isNotEmpty()) {
                    SectionTitle("Continue where you left off")
                    ui.inProgress.forEach { a ->
                        val isExam = a.mode == AttemptMode.EXAM
                        val left = if (tick >= 0) vm.remaining(a) else null
                        InfoCard {
                            Text(a.title, style = MaterialTheme.typography.titleMedium)
                            Text(
                                buildString {
                                    append(if (isExam) "Exam" else "Practice")
                                    append(" \u00b7 question ${a.currentIndex + 1} of ${a.questionCount}")
                                    if (left != null) append(" \u00b7 ${formatDuration(left)} left")
                                },
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                OutlinedButton(onClick = { onResume(a.id, isExam) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Resume") }
                                if (!isExam) TextButton(onClick = { vm.discard(a) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Discard") }
                            }
                        }
                    }
                    ui.liveOpen.forEach { r ->
                        InfoCard {
                            Text(r.title, style = MaterialTheme.typography.titleMedium)
                            Text("Live exam \u00b7 ${r.answered} of ${r.total} tasks done \u00b7 ${r.points} points", style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                OutlinedButton(onClick = { onResumeLive(r.id) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Resume") }
                                TextButton(onClick = { vm.discardLive(r.id) }, modifier = Modifier.heightIn(min = 48.dp)) { Text("Discard") }
                            }
                        }
                    }
                }

                val context = LocalContext.current
                val ink = rememberInk(labels = false)
                val clock = rememberClock(remember { !animationsOff(context) })
                SectionTitle("Exam simulation")
                BoardCard(ui.board, onBoardExam)
                ActionCard(Icons.Filled.Build, "Mock and random exams", "Short mock exams, one subject, or any length and time you set.", onExams)
                PreviewCard("pressure", ink, clock, "Live exam", "Answer on the drawing: set the slope, turn the needle, find the fault.", onLiveExam)
                SectionTitle("Practice problems")
                ActionCard(Icons.AutoMirrored.Filled.List, "Study by topic", "One problem at a time, with the solution and source as soon as you answer.", onStudy)
                ActionCard(
                    Icons.Filled.Refresh,
                    "Review missed questions",
                    if (ui.needsReview == 0) "Questions you get wrong will appear here." else "${ui.needsReview} questions need another look.",
                    onReviewMissed,
                )
                PreviewCard("house", ink, clock, "Live diagrams", "Drag, slide and tap moving drawings of tanks, drains, pumps and a whole house.", onLiveTopics)
                SectionTitle("Progress and app")
                ActionCard(Icons.Filled.DateRange, "History and progress", "Past scores, trends and weak topics.", onHistory)
                ActionCard(Icons.Filled.Settings, "Settings and updates", "Text size, theme, practice pass mark, question updates.", onSettings)
                ActionCard(Icons.Filled.Info, "About, sources and disclaimer", "Where every answer comes from, and what this app is not.", onAbout)

                Text(ui.lastCheck, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text(
                    release?.disclaimer ?: "Independent study aid. Not affiliated with or endorsed by the PRC.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(vertical = 12.dp),
                )
            }
        }
    }
}

/** The way into the full simulation: the largest card on the screen, with how far the person is. */
@Composable
private fun BoardCard(progress: String, onClick: () -> Unit) {
    val scheme = MaterialTheme.colorScheme
    Card(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(20.dp),
        colors = CardDefaults.cardColors(containerColor = scheme.primaryContainer, contentColor = scheme.onPrimaryContainer),
    ) {
        Row(Modifier.padding(20.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(64.dp).background(scheme.onPrimaryContainer, RoundedCornerShape(16.dp)), contentAlignment = Alignment.Center) {
                Icon(painterResource(R.drawable.ic_clock), contentDescription = null, tint = scheme.primaryContainer, modifier = Modifier.size(40.dp))
            }
            Spacer(Modifier.size(16.dp))
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("Board exam simulation", style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() })
                Text("Four subjects in the real order and hours, each answer marked at once.", style = MaterialTheme.typography.bodyMedium)
                if (progress.isNotBlank()) Text(progress, style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}
