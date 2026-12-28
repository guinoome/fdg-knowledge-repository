package ph.fdg.feis.mpreviewer.ui

import androidx.compose.ui.semantics.SemanticsActions
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.ComposeTimeoutException
import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasScrollToNodeAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isEnabled
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.test.performSemanticsAction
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
import ph.fdg.feis.mpreviewer.live.LiveExam
import ph.fdg.feis.mpreviewer.live.LiveTopics
import ph.fdg.feis.mpreviewer.ui.exam.hours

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
 * End-to-end through the real screens, databases and bundled content: live diagrams and exams,
 * study, a random exam and one subject of the board exam simulation.
 * One test method on purpose: the app's DataStore is a process-wide singleton.
 */
@RunWith(AndroidJUnit4::class)
@Config(application = OfflineTestApp::class, qualifiers = "w411dp-h891dp-xxhdpi")
class AppFlowTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    /** Waits for something to appear. If it does not, the failure says what was on screen instead. */
    private fun await(matcher: SemanticsMatcher) = try {
        rule.waitUntil(20_000) { rule.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }
    } catch (e: ComposeTimeoutException) {
        val seen = rule.onAllNodes(SemanticsMatcher.keyIsDefined(SemanticsProperties.Text)).fetchSemanticsNodes()
            .joinToString(" | ") { n -> n.config[SemanticsProperties.Text].joinToString(" ") }
        throw AssertionError("No ${matcher.description}. On screen: $seen", e)
    }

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

    @Test fun reviewerEndToEnd() {
        // The app opens on the reviewer itself.
        awaitText("${TestPacks.bundledManifest.questionCount} practice questions", substring = true)
        rule.onAllNodes(hasText("Not affiliated", substring = true)).onFirst().performScrollTo().assertIsDisplayed()
        // A hasty double tap on Back closes one screen, not the home screen with it.
        tapText("Study by topic")
        awaitText("questions match", substring = true)
        doubleTap(rule.onNodeWithContentDescription("Back"))
        awaitText("Board exam simulation")
        live()
        study()
        exam()
        board()
    }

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

    /** Studies one question and leaves the session open. */
    private fun study() {
        // Study mode: answer, check, see the explanation and its source.
        tapText("Study by topic")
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
    }

    /** Takes an exam that marks answers as it goes. */
    private fun exam() {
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

    /** One subject of the board exam simulation: the official hours, one clock, and its result. */
    private fun board() {
        rule.onNodeWithText("Home").performScrollTo().performClick()
        tapText("Board exam simulation")
        val arithmetic = TestPacks.count("arithmetic")
        awaitText("$arithmetic questions \u00b7 2 hours \u00b7 weight 10%")
        rule.onAllNodes(hasText("6 hours \u00b7 weight 40%", substring = true)).assertCountEquals(2)
        // Robolectric's simplified drawing takes no touches on a button rounded on one side only, so
        // the two time buttons are pressed by their action. The emulator walk uses a finger.
        rule.onNodeWithText("2 min each").performSemanticsAction(SemanticsActions.OnClick)
        awaitText("$arithmetic questions \u00b7 ${hours(arithmetic * 2)} \u00b7 weight 10%")
        rule.onNodeWithText("Board hours").performSemanticsAction(SemanticsActions.OnClick)
        awaitText("$arithmetic questions \u00b7 2 hours \u00b7 weight 10%")
        val before = unfinished()
        doubleTap(rule.onNodeWithContentDescription("Start Plumbing Arithmetic").performScrollTo())
        awaitText("0 of $arithmetic answered", substring = true)
        assertEquals("a double tap starts one subject", before + 1, unfinished())
        awaitText("Pace: ", substring = true)
        rule.onNodeWithContentDescription("Option A.", substring = true).performClick()
        await(hasText("Check answer") and isEnabled())
        rule.onNodeWithText("Check answer").performClick()
        awaitText("Explanation")
        // The clock runs on, and the same exam is offered again instead of a second one.
        back()
        awaitText("Leave")
        rule.onNodeWithText("Leave").performClick()
        tapText("Board exam simulation")
        tapText("Resume: the clock is running")
        awaitText("1 of $arithmetic answered", substring = true)
        assertEquals(before + 1, unfinished())
        rule.onNodeWithContentDescription("All questions").performClick()
        awaitText("Submit exam")
        rule.onNodeWithText("Submit exam").performClick()
        awaitText("Submit your exam?")
        rule.onNodeWithText("Submit").performClick()
        awaitText("By topic")
        rule.onNodeWithText("Home").performScrollTo().performClick()
        awaitText("1 of 4 subjects done")
        tapText("Board exam simulation")
        awaitText("Take it again")
        await(hasContentDescription("Latest result", substring = true))
    }
}
