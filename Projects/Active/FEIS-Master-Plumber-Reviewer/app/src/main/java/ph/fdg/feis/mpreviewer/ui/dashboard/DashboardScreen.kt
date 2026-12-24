package ph.fdg.feis.mpreviewer.ui.dashboard

import androidx.annotation.DrawableRes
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
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.GraphicsLayerScope
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.heading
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
import ph.fdg.feis.mpreviewer.BuildConfig
import ph.fdg.feis.mpreviewer.R
import ph.fdg.feis.mpreviewer.ui.appViewModel
import ph.fdg.feis.mpreviewer.ui.components.ActionCard
import ph.fdg.feis.mpreviewer.ui.components.AppScaffold
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.ReadableColumn
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.live.animationsOff
import ph.fdg.feis.mpreviewer.ui.live.rememberClock
import java.text.DateFormat
import java.util.Date
import kotlin.math.sin

data class DashboardUi(
    val library: String = "",
    val questions: String = "",
    /** Practice sessions and exams, live ones too, that were started and not finished. */
    val unfinished: Int = 0,
    /** Name of a newer app version on the releases page, if there is one. */
    val appUpdate: String? = null,
    val lastCheck: String = "",
)

class DashboardViewModel(c: AppContainer) : ViewModel() {
    val ui: StateFlow<DashboardUi> = combine(
        c.library.library, c.content.latestRelease, c.content.activeCount, combine(c.attempts.inProgress, c.liveRounds.open) { a, b -> a.size + b.size }, c.settings.settings,
    ) { library, release, count, open, s ->
        val newer = s.latestAppCode > BuildConfig.VERSION_CODE && s.latestAppUrl.startsWith(BuildConfig.APP_RELEASES_PAGE)
        DashboardUi(
            library = library?.pack?.let { "${it.items.size} titles \u00b7 version ${it.packVersion}" } ?: "",
            questions = release?.let { "$count questions \u00b7 version ${it.packVersion}" } ?: "",
            unfinished = open,
            appUpdate = if (newer) s.latestAppName else null,
            lastCheck = if (s.lastUpdateCheck == 0L) "Not checked for updates yet." else
                "Last checked for updates ${DateFormat.getDateTimeInstance(DateFormat.MEDIUM, DateFormat.SHORT).format(Date(s.lastUpdateCheck))}. ${s.lastUpdateMessage}",
        )
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), DashboardUi())
}

/** The first screen: the two halves of the app, and what they share. */
@Composable
fun DashboardScreen(onLibrary: () -> Unit, onReviewer: () -> Unit, onSettings: () -> Unit, onAbout: () -> Unit) {
    val vm = appViewModel { DashboardViewModel(it) }
    val ui by vm.ui.collectAsStateWithLifecycle()
    val scheme = MaterialTheme.colorScheme
    val context = LocalContext.current
    val clock = rememberClock(remember { !animationsOff(context) })
    AppScaffold(title = "Dashboard", onBack = null) { padding ->
        ReadableColumn(Modifier.padding(padding)) {
            Column(
                Modifier.verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 8.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp),
            ) {
                ui.appUpdate?.let { version ->
                    InfoCard {
                        Text("App version $version is available.", style = MaterialTheme.typography.titleSmall)
                        TextButton(onClick = onSettings, modifier = Modifier.heightIn(min = 48.dp)) { Text("Update in Settings") }
                    }
                }
                DoorCard(R.drawable.ic_fan, scheme.secondaryContainer, scheme.onSecondaryContainer, "HVAC & MEP Library", "Design guides, calculators, project trackers and maintenance checklists.", ui.library, onLibrary) { rotationZ = clock.floatValue * 40f % 360f }
                DoorCard(
                    R.drawable.ic_drop, scheme.primaryContainer, scheme.onPrimaryContainer, "Master Plumber Reviewer", "Study by topic, practice exams and your progress.",
                    ui.questions + if (ui.unfinished > 0) "\n${ui.unfinished} to continue" else "", onReviewer,
                ) { translationY = 2.dp.toPx() * sin(clock.floatValue * 2f) }
                SectionTitle("App")
                ActionCard(Icons.Filled.Settings, "Settings and updates", "Text size, theme, and updates for the library, questions and app.", onSettings)
                ActionCard(Icons.Filled.Info, "About, sources and disclaimer", "Where the content comes from, and what this app is not.", onAbout)
                Text(ui.lastCheck, Modifier.padding(vertical = 8.dp), style = MaterialTheme.typography.bodySmall, color = scheme.onSurfaceVariant)
            }
        }
    }
}

@Composable
private fun DoorCard(@DrawableRes icon: Int, tint: Color, onTint: Color, title: String, body: String, detail: String, onClick: () -> Unit, move: GraphicsLayerScope.() -> Unit) = Card(
    onClick = onClick,
    modifier = Modifier.fillMaxWidth(),
    shape = RoundedCornerShape(20.dp),
    colors = CardDefaults.cardColors(containerColor = tint, contentColor = onTint),
) {
    Row(Modifier.padding(20.dp), verticalAlignment = Alignment.CenterVertically) {
        Box(Modifier.size(64.dp).background(onTint, RoundedCornerShape(16.dp)), contentAlignment = Alignment.Center) {
            Icon(painterResource(icon), contentDescription = null, tint = tint, modifier = Modifier.size(40.dp).graphicsLayer(move))
        }
        Spacer(Modifier.size(16.dp))
        Column(Modifier.weight(1f).heightIn(min = 112.dp), verticalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterVertically)) {
            Text(title, style = MaterialTheme.typography.titleLarge, modifier = Modifier.semantics { heading() })
            Text(body, style = MaterialTheme.typography.bodyMedium)
            if (detail.isNotBlank()) Text(detail, style = MaterialTheme.typography.labelLarge)
        }
    }
}
