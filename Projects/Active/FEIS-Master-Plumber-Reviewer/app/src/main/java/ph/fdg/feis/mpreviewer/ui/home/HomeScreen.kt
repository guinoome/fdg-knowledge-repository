package ph.fdg.feis.mpreviewer.ui.home

import ph.fdg.feis.mpreviewer.BuildConfig
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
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
import androidx.compose.ui.graphics.vector.ImageVector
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
import ph.fdg.feis.mpreviewer.data.db.AttemptEntity
import ph.fdg.feis.mpreviewer.data.db.AttemptMode
import ph.fdg.feis.mpreviewer.data.db.ContentReleaseEntity
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.PreviewBanner
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.formatDuration

data class HomeUi(
    val release: ContentReleaseEntity? = null,
    val questionCount: Int = 0,
    val inProgress: List<AttemptEntity> = emptyList(),
    val needsReview: Int = 0,
    /** Name of a newer app version on the releases page, if there is one. */
    val appUpdate: String? = null,
)

class HomeViewModel(private val c: AppContainer) : ViewModel() {
    val ui: StateFlow<HomeUi> = combine(
        c.content.latestRelease, c.content.activeCount, c.attempts.inProgress, c.study.progress, c.settings.settings,
    ) { release, count, open, progress, s ->
        val newer = s.latestAppCode > BuildConfig.VERSION_CODE && s.latestAppUrl.startsWith(BuildConfig.APP_RELEASES_PAGE)
        HomeUi(release, count, open, progress.count { it.needsReview }, if (newer) s.latestAppName else null)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), HomeUi())

    fun remaining(a: AttemptEntity): Long? = c.attempts.remainingMillis(a)
    fun discard(a: AttemptEntity) = viewModelScope.launch { c.attempts.discardPractice(a.id) }
    fun expireNow() = viewModelScope.launch { c.attempts.finalizeExpired() }
}

@Composable
fun HomeScreen(
    onStudy: () -> Unit,
    onReviewMissed: () -> Unit,
    onExams: () -> Unit,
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
                ui.appUpdate?.let { version ->
                    InfoCard {
                        Text("App version $version is available.", style = MaterialTheme.typography.titleSmall)
                        TextButton(onClick = onSettings, modifier = Modifier.heightIn(min = 48.dp)) { Text("Update in Settings") }
                    }
                }
                if (release?.origin == "file") {
                    PreviewBanner("These questions were imported from a file, not from the app's update channel. Check where the file came from before relying on it.")
                }

                if (ui.inProgress.isNotEmpty()) {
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
                }

                SectionTitle("Study")
                ActionCard(Icons.AutoMirrored.Filled.List, "Study by topic", "Answer one question at a time with instant explanations and sources.", onStudy)
                ActionCard(
                    Icons.Filled.Refresh,
                    "Review missed questions",
                    if (ui.needsReview == 0) "Questions you get wrong will appear here." else "${ui.needsReview} questions need another look.",
                    onReviewMissed,
                )
                SectionTitle("Exam practice")
                ActionCard(Icons.Filled.Build, "Mock and random exams", "Timed; each answer is marked right or wrong as you go, with the explanation.", onExams)
                SectionTitle("Progress")
                ActionCard(Icons.Filled.DateRange, "History and progress", "Past scores, trends and weak topics.", onHistory)
                ActionCard(Icons.Filled.Settings, "Settings and updates", "Text size, theme, practice pass mark, question updates.", onSettings)
                ActionCard(Icons.Filled.Info, "About, sources and disclaimer", "Where every answer comes from, and what this app is not.", onAbout)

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

@Composable
private fun ActionCard(icon: ImageVector, title: String, body: String, onClick: () -> Unit) {
    Card(
        onClick = onClick,
        modifier = Modifier.fillMaxWidth().heightIn(min = 72.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    ) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, contentDescription = null, tint = MaterialTheme.colorScheme.primary, modifier = Modifier.size(28.dp))
            Spacer(Modifier.size(16.dp))
            Column(Modifier.weight(1f)) {
                Text(title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.semantics { heading() })
                Text(body, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = null, tint = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
