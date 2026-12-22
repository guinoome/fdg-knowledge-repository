package ph.fdg.feis.mpreviewer.ui

import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.isEnabled
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import ph.fdg.feis.mpreviewer.AppContainer
import ph.fdg.feis.mpreviewer.MainActivity
import ph.fdg.feis.mpreviewer.MprApplication
import ph.fdg.feis.mpreviewer.data.HttpFetcher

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
 * End-to-end through the real screens, database and bundled question pack:
 * study one question with instant feedback, then take a random exam that marks answers as it goes.
 * One test method on purpose: the app's DataStore is a process-wide singleton.
 */
@RunWith(AndroidJUnit4::class)
@Config(application = OfflineTestApp::class, qualifiers = "w411dp-h891dp-xxhdpi")
class AppFlowTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    private fun await(matcher: SemanticsMatcher) =
        rule.waitUntil(20_000) { rule.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }

    private fun awaitText(text: String, substring: Boolean = false) = await(hasText(text, substring = substring))

    @Test fun studyThenExamEndToEnd() {
        // Home appears once the bundled pack is imported, with the independence disclaimer.
        awaitText("Study by topic")
        rule.onAllNodes(hasText("Not affiliated", substring = true)).onFirst().performScrollTo().assertIsDisplayed()

        // Study mode: answer, check, see the explanation and its source.
        rule.onNodeWithText("Study by topic").performClick()
        awaitText("questions match", substring = true)
        val startButton = hasText("Start ", substring = true) and hasClickAction()
        rule.onNode(startButton).performScrollTo().performClick()
        awaitText("Question 1 of", substring = true)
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
        rule.onNode(startRandom).performScrollTo().performClick()
        await(hasContentDescription("All questions"))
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
