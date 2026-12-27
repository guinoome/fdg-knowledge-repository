package ph.fdg.feis.mpreviewer.ui

import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasScrollToNodeAction
import androidx.compose.ui.test.hasSetTextAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isEnabled
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.MainActivity
import ph.fdg.feis.mpreviewer.MprApplication
import ph.fdg.feis.mpreviewer.data.HttpFetcher
import ph.fdg.feis.mpreviewer.data.TestPacks
import ph.fdg.feis.mpreviewer.library.TestLibrary
import ph.fdg.feis.mpreviewer.live.LiveExam
import ph.fdg.feis.mpreviewer.live.LiveTopics

/** The real app, with the network replaced by a fetcher that finds nothing. */
class OfflineTestApp : MprApplication() {
    override fun createContainer() = AppContainer(
        this,
        fetcher = object : HttpFetcher {
            override suspend fun get(url: String, maxBytes: Long): ByteArray? = null
        },
    )
}

/**
 * End-to-end through the real screens, databases and bundled content: the dashboard, the
 * library's guides, calculators, trackers and checklists, then study and exams.
 * One test method on purpose: the app's DataStore is a process-wide singleton.
 */
@RunWith(AndroidJUnit4::class)
@Config(application = OfflineTestApp::class, qualifiers = "w411dp-h891dp-xxhdpi")
class AppFlowTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    private fun await(matcher: SemanticsMatcher) =
        rule.waitUntil(20_000) { rule.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }

    private fun awaitText(text: String, substring: Boolean = false) = await(hasText(text, substring = substring))

    private fun tapText(text: String, substring: Boolean = false) {
        awaitText(text, substring)
        rule.onAllNodes(hasText(text, substring = substring) and hasClickAction()).onFirst().performScrollTo().performClick()
    }

    /** Brings a row of a long list on screen, then returns it. */
    private fun row(matcher: SemanticsMatcher): SemanticsNodeInteraction {
        await(hasScrollToNodeAction())
        rule.onNode(hasScrollToNodeAction()).performScrollToNode(matcher)
        return rule.onAllNodes(matcher).onFirst()
    }

    private fun back() = rule.onNodeWithContentDescription("Back").performClick()

    /** Two taps before the screen has had time to change. */
    private fun doubleTap(node: SemanticsNodeInteraction) {
        rule.mainClock.autoAdvance = false
        node.performClick()
        node.performClick()
        rule.mainClock.autoAdvance = true
    }

    @Test fun dashboardLibraryAndReviewerEndToEnd() {
        // The app opens on the dashboard once both halves are ready.
        awaitText("${TestLibrary.pack.items.size} titles", substring = true)
        awaitText("${TestPacks.bundledManifest.questionCount} questions", substring = true)
        library()
        reviewer()
    }

    /** Reads a guide, uses a calculator, keeps an RFI in a project and marks a checklist. */
    private fun library() {
        // A hasty double tap on Back closes one screen, not the dashboard with it.
        tapText("HVAC & MEP Library")
        awaitText("Search the library")
        doubleTap(rule.onNodeWithContentDescription("Back"))
        awaitText("Dashboard")

        tapText("HVAC & MEP Library")
        awaitText("Search the library")
        rule.onNodeWithText("Search the library").performTextInput("duct design")
        row(hasText("3. Duct Design and Sizing")).performClick()
        awaitText("Guide")
        row(hasText("Open all sections")).performClick()
        row(hasText("Open the source")).assertIsDisplayed()
        back()
        awaitText("Search the library")
        rule.onNodeWithContentDescription("Clear search").performClick()

        // A calculator answers at once, explains a wrong value and remembers what was typed.
        rule.onNodeWithText("Calculators").performClick()
        row(hasText("12. Duct Pressure Loss and Sizing")).performClick()
        row(hasText("Size a duct")).performClick()
        awaitText("Results")
        val airflow = hasSetTextAction() and hasText("Airflow")
        rule.onNode(airflow).performTextReplacement("1,5")
        awaitText("Enter a number, such as 12.5")
        awaitText("Fix the values marked above to see the answer.")
        rule.onNode(airflow).performTextReplacement("1000")
        awaitText("500 mm")
        // The slider and the box are the same value.
        rule.onNodeWithContentDescription("More: Slide: airflow").performScrollTo().performClick()
        await(airflow and hasText("1050"))
        rule.onNodeWithContentDescription("Less: Slide: airflow").performScrollTo().performClick()
        await(airflow and hasText("1000"))
        awaitText("500 mm")
        back()
        row(hasText("Size a duct")).performClick()
        await(hasSetTextAction() and hasText("1000"))
        rule.onNodeWithText("Start over").performScrollTo().performClick()
        await(hasSetTextAction() and hasText("500"))
        back(); row(hasText("Size a duct")); back()

        // A tracker: a project, one RFI, and the totals.
        awaitText("Templates")
        rule.onNodeWithText("Templates").performClick()
        row(hasText("20. RFI Register and Forms")).performClick()
        row(hasText("RFI register")).performClick()
        row(hasText("New project")).assertIsDisplayed()
        val rfis = TestLibrary.pack.items.flatMap { it.registers }.single { it.title == "RFI register" }
        runBlocking { records.addBook(rfis.id, "Clinic") }
        awaitText("Clinic")
        row(hasText("Clinic")).performClick()
        awaitText("Nothing added yet")
        row(hasText("Add RFI")).performClick()
        awaitText("Save")
        rule.onNodeWithText("Save").performScrollTo().performClick()
        awaitText("Fill this in")
        rule.onNode(hasSetTextAction() and hasText("Subject", substring = true)).performScrollTo().performTextInput("Beam clash at grid B")
        doubleTap(rule.onNodeWithText("Save").performScrollTo()) // saved once, and the project stays open
        await(hasText("RFIs still open") and hasText("1"))
        row(hasText("Beam clash at grid B")).assertIsDisplayed()
        back()
        row(hasText("Clinic")).assertIsDisplayed()
        back(); row(hasText("RFI register")); back()

        // A checklist: marks and notes are kept.
        awaitText("Templates")
        row(hasText("19. Maintenance Checklists")).performClick()
        row(hasText("Air handling unit")).performClick()
        row(hasText("Start a check")).assertIsDisplayed()
        val ahu = TestLibrary.pack.items.flatMap { it.checklists }.single { it.title == "Air handling unit" }
        runBlocking { records.startRun(ahu, "AHU-1") }
        awaitText("AHU-1")
        row(hasText("AHU-1")).performClick()
        awaitText("0 of 15 checked", substring = true)
        rule.onAllNodes(hasContentDescription("Needs work:", substring = true)).onFirst().performClick()
        awaitText("1 of 15 checked \u00b7 1 to fix", substring = true)
        rule.onNode(hasSetTextAction() and hasText("Note")).performTextInput("Belt worn")
        back()
        row(hasText("1 of 15 checked \u00b7 1 to fix", substring = true)).performClick()
        await(hasText("Belt worn"))
        back(); awaitText("What it covers"); back(); awaitText("Checklists", substring = true); back(); awaitText("Search the library"); back()
        awaitText("Dashboard")
    }

    /**
     * New projects and checks are made here directly, not through their name boxes: Compose never
     * goes idle in Robolectric while any dialog holds a text field, even a bare one. The emulator
     * walk (scripts/emulator_smoke.py) fills in the real boxes on real Android.
     */
    private val records get() = container.records
    private val container get() = (rule.activity.application as MprApplication).container
    private fun unfinished() = runBlocking { container.attempts.inProgress.first().size }

    /** Plays with a diagram, tests it, leaves and comes back, then finishes; starts a timed mixed exam once. */
    private fun live() {
        fun open() = runBlocking { container.liveRounds.open.first() }
        fun giveUp(task: String) {
            awaitText(task)
            rule.onNodeWithText("I don't know").performClick()
            await(hasText("Wrong.") and isEnabled())
            awaitText("Why")
        }
        tapText("Live diagrams")
        row(hasText(LiveTopics.find("slope")!!.title)).performClick()
        rule.onNodeWithContentDescription("More: Slope").performScrollTo().performClick()
        doubleTap(rule.onNodeWithText("Test yourself on this").performScrollTo())
        awaitText("Task 1 of 5")
        assertEquals("a double tap starts one live exam", 1, open().size)
        rule.onNodeWithText("Check answer").assertIsNotEnabled()
        rule.onAllNodes(hasContentDescription("More: ", substring = true) or hasContentDescription("Less: ", substring = true) and isEnabled()).onFirst().performScrollTo().performClick()
        await(hasText("Check answer") and isEnabled())
        rule.onNodeWithText("Check answer").performClick()
        awaitText("Next task")
        awaitText("Solution")
        back()
        awaitText("Continue where you left off")
        awaitText("1 of 5 tasks done", substring = true)
        rule.onNodeWithText("Resume").performScrollTo().performClick()
        awaitText("Task 2 of 5")
        for (n in 2..5) {
            giveUp("Task $n of 5")
            rule.onNodeWithText(if (n < 5) "Next task" else "See your score").performClick()
        }
        awaitText("Live exam result")
        awaitText("Your answers")
        rule.onNodeWithContentDescription("Show the solution of task 5").performScrollTo().performClick()
        awaitText("Hide the solution")
        rule.onNodeWithText("New live exam").performScrollTo().performClick()
        awaitText("Number of tasks")
        rule.onNodeWithText("5 tasks").performClick()
        rule.onNodeWithText("1 minute each").performClick()
        doubleTap(rule.onNodeWithText("Start").performScrollTo())
        awaitText("Task 1 of 5")
        assertEquals("a double tap starts one mixed exam", 1, open().size)
        await(hasContentDescription("Time left", substring = true))
        back()
        tapText("Discard")
        rule.waitUntil(20_000) { open().isEmpty() }
        // Letters in order: the button waits for the last one, and the taps are read back as they are made.
        runBlocking { container.liveRounds.start("Live exam", LiveExam.of(1, listOf("path-sink"), 1, 0)) }
        tapText("Resume")
        awaitText("Task 1 of 1")
        awaitText("Tapped: none yet")
        listOf("D", "E", "G", "H").forEach { letter ->
            rule.onNodeWithText("Check answer").assertIsNotEnabled()
            rule.onNode(hasContentDescription("Letter $letter,", substring = true)).performScrollTo().performClick()
        }
        awaitText("Tapped: D, E, G, H")
        await(hasText("Check answer") and isEnabled())
        rule.onNodeWithText("Check answer").performClick()
        awaitText("Right!", substring = true)
        back()
        tapText("History and progress")
        row(hasText("Live exams")).assertIsDisplayed()
        row(hasText("of 5 right", substring = true)).assertIsDisplayed()
        back()
        awaitText("Study by topic")
    }

    /** Studies one question, then takes an exam that marks answers as it goes. */
    private fun reviewer() {
        tapText("Master Plumber Reviewer")
        awaitText("Study by topic")
        rule.onAllNodes(hasText("Not affiliated", substring = true)).onFirst().performScrollTo().assertIsDisplayed()
        live()

        // Study mode: answer, check, see the explanation and its source.
        rule.onNodeWithText("Study by topic").performClick()
        awaitText("questions match", substring = true)
        val startButton = hasText("Start ", substring = true) and hasClickAction()
        doubleTap(rule.onNode(startButton).performScrollTo())
        awaitText("Question 1 of", substring = true)
        assertEquals("a double tap starts one practice session", 1, unfinished())
        rule.onNodeWithContentDescription("Option A.", substring = true).performClick()
        rule.onNodeWithText("Check answer").performClick()
        awaitText("Explanation")
        rule.onNodeWithText("Explanation").performScrollTo().assertIsDisplayed()
        rule.onAllNodes(hasText("Source")).onFirst().performScrollTo().assertIsDisplayed()

        // Leaving keeps the session; home offers to resume it.
        rule.onNodeWithContentDescription("Back").performClick()
        awaitText("Continue where you left off")

        // Exam mode works like study mode: choose, check, see right or wrong with the explanation.
        rule.onNodeWithText("Mock and random exams").performScrollTo().performClick()
        val startRandom = hasText("Start random exam") and isEnabled()
        await(startRandom)
        doubleTap(rule.onNode(startRandom).performScrollTo())
        await(hasContentDescription("All questions"))
        assertEquals("a double tap starts one exam, beside the practice session", 2, unfinished())
        rule.onAllNodes(hasText("Explanation")).assertCountEquals(0)
        rule.onNodeWithContentDescription("Option A.", substring = true).performClick()
        await(hasText("Check answer") and isEnabled())
        awaitText("1 not checked", substring = true)
        rule.onNodeWithText("Check answer").performClick()
        awaitText("Explanation")
        rule.onNodeWithText("Explanation").performScrollTo().assertIsDisplayed()
        val verdict = hasText("Correct. Answer:", substring = true) or hasText("Incorrect. Answer:", substring = true)
        rule.onNode(verdict).assertExists()
        rule.onNodeWithContentDescription("Option A.", substring = true).assertIsNotEnabled()
        rule.onNodeWithText("Bookmark this question").performScrollTo().performClick()
        awaitText("Remove bookmark")

        // The next question starts unanswered; the question list shows the first one's result.
        rule.onNodeWithText("Next").performClick()
        awaitText("Skip")
        rule.onAllNodes(hasText("Explanation")).assertCountEquals(0)
        rule.onNodeWithContentDescription("All questions").performClick()
        await(hasContentDescription("Question 1, correct") or hasContentDescription("Question 1, wrong"))
        rule.onNodeWithContentDescription("Question 2, not answered, current").assertExists()
        rule.onNodeWithText("Submit exam").performClick()
        awaitText("Submit your exam?")
        rule.onNodeWithText("Submit").performClick()
        awaitText("By topic")
        rule.onAllNodes(hasText("practice pass mark", substring = true)).onFirst().assertExists()
    }
}
