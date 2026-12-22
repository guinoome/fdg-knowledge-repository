package ph.fdg.feis.mpreviewer.ui

import ph.fdg.feis.mpreviewer.data.AppUpdateResult
import ph.fdg.feis.mpreviewer.BuildConfig
import ph.fdg.feis.mpreviewer.data.UpdateResult
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.MprApplication
import ph.fdg.feis.mpreviewer.data.ImportOutcome
import ph.fdg.feis.mpreviewer.data.message
import ph.fdg.feis.mpreviewer.ui.exam.ExamScreen
import ph.fdg.feis.mpreviewer.ui.exam.ExamSetupScreen
import ph.fdg.feis.mpreviewer.ui.history.HistoryScreen
import ph.fdg.feis.mpreviewer.ui.home.HomeScreen
import ph.fdg.feis.mpreviewer.ui.practice.PracticeScreen
import ph.fdg.feis.mpreviewer.ui.practice.PracticeSetupScreen
import ph.fdg.feis.mpreviewer.ui.results.ResultsScreen
import ph.fdg.feis.mpreviewer.ui.settings.AboutScreen
import ph.fdg.feis.mpreviewer.ui.settings.SettingsScreen

@Composable
fun appContainer(): AppContainer = (LocalContext.current.applicationContext as MprApplication).container

@Composable
inline fun <reified VM : ViewModel> appViewModel(key: String? = null, crossinline create: (AppContainer) -> VM): VM {
    val container = appContainer()
    return viewModel(key = key, factory = viewModelFactory { initializer { create(container) } })
}

sealed interface StartupState {
    data object Loading : StartupState
    data object Ready : StartupState
    data class Failed(val reason: String) : StartupState
}

/** First-run content import, expiry of timed-out exams, and the daily update check. */
class StartupViewModel(private val c: AppContainer) : ViewModel() {
    private val _state = MutableStateFlow<StartupState>(StartupState.Loading)
    val state: StateFlow<StartupState> = _state

    init { start() }

    fun start() {
        _state.value = StartupState.Loading
        viewModelScope.launch {
            val outcome = try {
                withContext(Dispatchers.IO) { c.content.ensureBundled(c.bundled) }
            } catch (e: Exception) {
                ImportOutcome.Rejected(listOf("Could not install the bundled questions: ${e.message ?: "storage error"}"))
            }
            val hasContent = runCatching { c.content.currentRelease() != null }.getOrDefault(false)
            if (outcome is ImportOutcome.Rejected && !hasContent) {
                _state.value = StartupState.Failed(outcome.errors.joinToString("\n").take(600))
                return@launch
            }
            runCatching { c.attempts.finalizeExpired() }
            _state.value = StartupState.Ready
            val s = c.settings.current()
            val now = System.currentTimeMillis()
            if (s.autoUpdate && now - s.lastUpdateCheck > 24L * 60 * 60 * 1000) {
                val result = runCatching { c.updates.check(s.channel) }.getOrElse { UpdateResult.Failed(it.message ?: "unexpected error") }
                runCatching { c.settings.recordUpdateCheck(now, result.message()) }
                val app = runCatching { c.appUpdates.check() }.getOrElse { AppUpdateResult.Failed(it.message ?: "unexpected error") }
                runCatching { c.settings.recordAppCheck(app, BuildConfig.VERSION_NAME) }
            }
        }
    }
}

object Routes {
    const val HOME = "home"
    const val PRACTICE_SETUP = "practiceSetup?filter={filter}"
    fun practiceSetup(filter: String = "ALL") = "practiceSetup?filter=$filter"
    const val PRACTICE = "practice/{id}"
    fun practice(id: Long) = "practice/$id"
    const val EXAM_SETUP = "examSetup"
    const val EXAM = "exam/{id}"
    fun exam(id: Long) = "exam/$id"
    const val RESULTS = "results/{id}"
    fun results(id: Long) = "results/$id"
    const val HISTORY = "history"
    const val SETTINGS = "settings"
    const val ABOUT = "about"
}

@Composable
fun AppRoot() {
    val startup = appViewModel { StartupViewModel(it) }
    val state by startup.state.collectAsStateWithLifecycle()
    when (val s = state) {
        StartupState.Loading -> Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(Modifier.fillMaxSize(), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
                CircularProgressIndicator()
                Text("Preparing questions\u2026", modifier = Modifier.padding(top = 16.dp))
            }
        }
        is StartupState.Failed -> Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp, Alignment.CenterVertically)) {
                Text("The question bank could not be loaded.", style = MaterialTheme.typography.titleMedium)
                Text(s.reason, style = MaterialTheme.typography.bodySmall)
                Button(onClick = startup::start) { Text("Try again") }
            }
        }
        StartupState.Ready -> AppNavHost()
    }
}

@Composable
fun AppNavHost() {
    val nav = rememberNavController()
    val back: () -> Unit = { nav.popBackStack() }
    NavHost(nav, startDestination = Routes.HOME) {
        composable(Routes.HOME) {
            HomeScreen(
                onStudy = { nav.navigate(Routes.practiceSetup()) },
                onReviewMissed = { nav.navigate(Routes.practiceSetup("NEEDS_REVIEW")) },
                onExams = { nav.navigate(Routes.EXAM_SETUP) },
                onHistory = { nav.navigate(Routes.HISTORY) },
                onSettings = { nav.navigate(Routes.SETTINGS) },
                onAbout = { nav.navigate(Routes.ABOUT) },
                onResume = { id, isExam -> nav.navigate(if (isExam) Routes.exam(id) else Routes.practice(id)) },
            )
        }
        composable(Routes.PRACTICE_SETUP, arguments = listOf(navArgument("filter") { type = NavType.StringType; defaultValue = "ALL" })) { entry ->
            PracticeSetupScreen(
                initialFilter = entry.arguments?.getString("filter") ?: "ALL",
                onBack = back,
                onStarted = { id -> nav.navigate(Routes.practice(id)) { popUpTo(Routes.HOME) } },
            )
        }
        composable(Routes.PRACTICE, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            val id = entry.arguments!!.getLong("id")
            PracticeScreen(id, onBack = back, onFinished = { nav.navigate(Routes.results(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.EXAM_SETUP) {
            ExamSetupScreen(onBack = back, onStarted = { id -> nav.navigate(Routes.exam(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.EXAM, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            val id = entry.arguments!!.getLong("id")
            ExamScreen(id, onBack = back, onFinished = { nav.navigate(Routes.results(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.RESULTS, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            ResultsScreen(
                entry.arguments!!.getLong("id"),
                onBack = back,
                onHome = { nav.popBackStack(Routes.HOME, inclusive = false) },
                onPracticeStarted = { pid -> nav.navigate(Routes.practice(pid)) { popUpTo(Routes.HOME) } },
            )
        }
        composable(Routes.HISTORY) {
            HistoryScreen(
                onBack = back,
                onOpen = { id -> nav.navigate(Routes.results(id)) },
                onReviewMissed = { nav.navigate(Routes.practiceSetup("NEEDS_REVIEW")) },
            )
        }
        composable(Routes.SETTINGS) { SettingsScreen(onBack = back, onAbout = { nav.navigate(Routes.ABOUT) }) }
        composable(Routes.ABOUT) { AboutScreen(onBack = back) }
    }
}
