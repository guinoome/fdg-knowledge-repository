package ph.fdg.feis.mpreviewer.ui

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
import androidx.navigation.NavBackStackEntry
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
import ph.fdg.feis.mpreviewer.ui.exam.BoardExamScreen
import ph.fdg.feis.mpreviewer.ui.exam.ExamScreen
import ph.fdg.feis.mpreviewer.ui.exam.ExamSetupScreen
import ph.fdg.feis.mpreviewer.ui.history.HistoryScreen
import ph.fdg.feis.mpreviewer.ui.home.HomeScreen
import ph.fdg.feis.mpreviewer.ui.practice.PracticeScreen
import ph.fdg.feis.mpreviewer.ui.practice.PracticeSetupScreen
import ph.fdg.feis.mpreviewer.ui.results.ResultsScreen
import ph.fdg.feis.mpreviewer.ui.live.LiveExamScreen
import ph.fdg.feis.mpreviewer.ui.live.LiveResultsScreen
import ph.fdg.feis.mpreviewer.ui.live.LiveSetupScreen
import ph.fdg.feis.mpreviewer.ui.live.LiveTopicScreen
import ph.fdg.feis.mpreviewer.ui.live.LiveTopicsScreen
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
            if (s.autoUpdate && System.currentTimeMillis() - s.lastUpdateCheck > 24L * 60 * 60 * 1000) runCatching { c.checkForUpdates() }
        }
    }
}

object Routes {
    const val HOME = "home"
    const val PRACTICE_SETUP = "practiceSetup?filter={filter}"
    fun practiceSetup(filter: String = "ALL") = "practiceSetup?filter=$filter"
    const val PRACTICE = "practice/{id}"
    fun practice(id: Long) = "practice/$id"
    const val BOARD_EXAM = "boardExam"
    const val EXAM_SETUP = "examSetup"
    const val EXAM = "exam/{id}"
    fun exam(id: Long) = "exam/$id"
    const val RESULTS = "results/{id}"
    fun results(id: Long) = "results/$id"
    const val HISTORY = "history"
    const val LIVE_TOPICS = "live/topics"
    const val LIVE_TOPIC = "live/topic/{id}"
    const val LIVE_SETUP = "live/setup"
    const val LIVE_EXAM = "live/exam/{id}"
    fun liveExam(id: Long) = "live/exam/$id"
    const val LIVE_RESULTS = "live/results/{id}"
    fun liveResults(id: Long) = "live/results/$id"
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
    // Only the screen on top can open or close anything. While a screen slides away it still takes
    // taps, and a quick second one would otherwise open the next screen twice, or close the screen
    // below as well, even the home screen.
    fun onTop(entry: NavBackStackEntry) = nav.currentBackStackEntry?.id == entry.id
    fun back(from: NavBackStackEntry): () -> Unit = { if (onTop(from)) nav.popBackStack() }
    fun open(from: NavBackStackEntry, route: String) { if (onTop(from)) nav.navigate(route) }
    val number = navArgument("id") { type = NavType.LongType }
    NavHost(nav, startDestination = Routes.HOME) {
        composable(Routes.HOME) { entry ->
            HomeScreen(
                onStudy = { open(entry, Routes.practiceSetup()) },
                onReviewMissed = { open(entry, Routes.practiceSetup("NEEDS_REVIEW")) },
                onBoardExam = { open(entry, Routes.BOARD_EXAM) },
                onExams = { open(entry, Routes.EXAM_SETUP) },
                onLiveTopics = { open(entry, Routes.LIVE_TOPICS) },
                onLiveExam = { open(entry, Routes.LIVE_SETUP) },
                onResumeLive = { open(entry, Routes.liveExam(it)) },
                onHistory = { open(entry, Routes.HISTORY) },
                onSettings = { open(entry, Routes.SETTINGS) },
                onAbout = { open(entry, Routes.ABOUT) },
                onResume = { id, isExam -> open(entry, if (isExam) Routes.exam(id) else Routes.practice(id)) },
            )
        }
        composable(Routes.PRACTICE_SETUP, arguments = listOf(navArgument("filter") { type = NavType.StringType; defaultValue = "ALL" })) { entry ->
            PracticeSetupScreen(
                initialFilter = entry.arguments?.getString("filter") ?: "ALL",
                onBack = back(entry),
                onStarted = { id -> nav.navigate(Routes.practice(id)) { popUpTo(Routes.HOME) } },
            )
        }
        composable(Routes.PRACTICE, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            val id = entry.arguments!!.getLong("id")
            PracticeScreen(id, onBack = back(entry), onFinished = { nav.navigate(Routes.results(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.BOARD_EXAM) { entry ->
            BoardExamScreen(onBack = back(entry), onStarted = { id -> nav.navigate(Routes.exam(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.EXAM_SETUP) { entry ->
            ExamSetupScreen(onBack = back(entry), onStarted = { id -> nav.navigate(Routes.exam(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.EXAM, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            val id = entry.arguments!!.getLong("id")
            ExamScreen(id, onBack = back(entry), onFinished = { nav.navigate(Routes.results(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.RESULTS, arguments = listOf(navArgument("id") { type = NavType.LongType })) { entry ->
            ResultsScreen(
                entry.arguments!!.getLong("id"),
                onBack = back(entry),
                onHome = { nav.popBackStack(Routes.HOME, inclusive = false) },
                onPracticeStarted = { pid -> nav.navigate(Routes.practice(pid)) { popUpTo(Routes.HOME) } },
            )
        }
        composable(Routes.HISTORY) { entry ->
            HistoryScreen(
                onBack = back(entry),
                onOpen = { id -> open(entry, Routes.results(id)) },
                onReviewMissed = { open(entry, Routes.practiceSetup("NEEDS_REVIEW")) },
                onOpenLive = { open(entry, Routes.liveResults(it)) },
            )
        }
        fun startLive(id: Long) = nav.navigate(Routes.liveExam(id)) { popUpTo(Routes.HOME) }
        composable(Routes.LIVE_TOPICS) { entry -> LiveTopicsScreen(onBack = back(entry), onOpen = { open(entry, "live/topic/$it") }) }
        composable(Routes.LIVE_TOPIC) { entry -> LiveTopicScreen(entry.arguments!!.getString("id")!!, onBack = back(entry), onStarted = ::startLive) }
        composable(Routes.LIVE_SETUP) { entry -> LiveSetupScreen(onBack = back(entry), onStarted = ::startLive) }
        composable(Routes.LIVE_EXAM, arguments = listOf(number)) { entry ->
            val id = entry.arguments!!.getLong("id")
            LiveExamScreen(id, onBack = back(entry), onFinished = { if (onTop(entry)) nav.navigate(Routes.liveResults(id)) { popUpTo(Routes.HOME) } })
        }
        composable(Routes.LIVE_RESULTS, arguments = listOf(number)) { entry ->
            LiveResultsScreen(
                entry.arguments!!.getLong("id"), onBack = back(entry),
                onNew = { if (onTop(entry)) nav.navigate(Routes.LIVE_SETUP) { popUpTo(Routes.HOME) } }, onStarted = ::startLive,
            )
        }
        composable(Routes.SETTINGS) { SettingsScreen(onBack = back(it), onAbout = { open(it, Routes.ABOUT) }) }
        composable(Routes.ABOUT) { AboutScreen(onBack = back(it)) }
    }
}
