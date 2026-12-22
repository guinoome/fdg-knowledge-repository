package ph.fdg.feis.mpreviewer.data

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.runBlocking
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import kotlinx.serialization.json.JsonPrimitive
import ph.fdg.feis.mpreviewer.data.TestPacks.with
import ph.fdg.feis.mpreviewer.data.db.AppDatabase
import ph.fdg.feis.mpreviewer.data.db.AttemptStatus
import ph.fdg.feis.mpreviewer.data.db.FinishReason
import ph.fdg.feis.mpreviewer.data.pack.PackValidator
import ph.fdg.feis.mpreviewer.domain.PracticeFilter
import ph.fdg.feis.mpreviewer.domain.ClockReading
import ph.fdg.feis.mpreviewer.domain.TimeSource

/** A clock the test moves by hand: wall time, monotonic time and boot count independently. */
class FakeTime(var wall: Long = 1_700_000_000_000, var elapsed: Long = 10_000, var boot: Int = 5) : TimeSource {
    override fun now() = ClockReading(wall, elapsed, boot)
    fun advance(ms: Long) { wall += ms; elapsed += ms }
}

@RunWith(AndroidJUnit4::class)
class RepositoryTest {
    private lateinit var db: AppDatabase
    private lateinit var content: ContentRepository
    private lateinit var attempts: AttemptRepository
    private lateinit var study: StudyRepository
    private val time = FakeTime()

    @Before fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java).build()
        content = ContentRepository(db, appVersionCode = 1) { time.wall }
        attempts = AttemptRepository(db, time)
        study = StudyRepository(db) { time.wall }
        runBlocking { assertTrue(content.ensureBundled(TestPacks.source) is ImportOutcome.Imported) }
    }

    @After fun tearDown() = db.close()

    private suspend fun exam(ids: List<String>, limitSeconds: Int? = 600): Long =
        attempts.startExam("t", null, content.questions(ids), limitSeconds, shuffleQuestions = false, shuffleOptions = false, seed = 1, packVersion = 1, passMark = 70)

    @Test fun bundledImportIsCompleteAndIdempotent() = runBlocking {
        val m = TestPacks.bundledManifest
        assertEquals(m.questionCount, content.activeQuestions().size)
        val release = content.currentRelease()!!
        assertEquals(m.packVersion, release.packVersion)
        assertEquals("preview", release.channel)
        assertEquals(m.sha256, release.sha256)
        assertTrue(content.ensureBundled(TestPacks.source) is ImportOutcome.AlreadyCurrent)
        assertTrue(content.importPack(TestPacks.bundledBytes, m.sha256, "preview", "test") is ImportOutcome.AlreadyCurrent)
    }

    @Test fun invalidPackChangesNothing() = runBlocking {
        val before = content.activeQuestions().size
        val r = content.importPack("{\"format\":\"nope\"}".toByteArray(), null, null, "test")
        assertTrue(r is ImportOutcome.Rejected)
        val tampered = TestPacks.version2("MP-ARI-0001", "A", "MP-ARI-0002")
        assertTrue(content.importPack(tampered, "f".repeat(64), "preview", "test") is ImportOutcome.Rejected)
        assertEquals(before, content.activeQuestions().size)
        assertEquals(TestPacks.bundledManifest.packVersion, content.currentRelease()!!.packVersion)
    }

    @Test fun releasePackWithUnreviewedQuestionsIsRejected() = runBlocking {
        val release = TestPacks.encode(TestPacks.parse().with("channel", JsonPrimitive("release")).with("pack_version", JsonPrimitive(5)))
        // Release packs may hold only approved questions, so this one is invalid either way.
        assertTrue(content.importPack(release, null, null, "test") is ImportOutcome.Rejected)
        assertEquals("preview", content.currentRelease()!!.channel)
    }

    @Test fun contentUpgradeKeepsHistoryAndFrozenKeys() = runBlocking {
        // Finished exam before the update: ARI-0001 (key C) answered C, ARI-0002 answered wrong.
        val done = exam(listOf("MP-ARI-0001", "MP-ARI-0002"))
        attempts.selectExamAnswer(done, 0, "C")
        attempts.selectExamAnswer(done, 1, "D")
        val first = attempts.finish(done, FinishReason.SUBMITTED) as FinishOutcome.Finished
        assertEquals(1, first.score.correct)
        // Open exam started before the update.
        val open = exam(listOf("MP-ARI-0001"))
        study.setBookmark("MP-ARI-0002", true)

        val v2 = TestPacks.version2(rekeyId = "MP-ARI-0001", newKey = "A", removeId = "MP-ARI-0002")
        val outcome = content.importPack(v2, PackValidator.sha256Hex(v2), "preview", "update")
        assertTrue(outcome is ImportOutcome.Imported)
        assertEquals(TestPacks.nextVersion, content.currentRelease()!!.packVersion)

        // Removed question is retired, not deleted; history and bookmarks survive.
        val retired = content.question("MP-ARI-0002")
        assertNotNull(retired)
        assertFalse(retired!!.active)
        assertEquals(TestPacks.bundledManifest.questionCount - 1, content.activeQuestions().size)
        val finished = attempts.attempt(done)!!
        assertEquals(AttemptStatus.FINISHED, finished.status)
        assertEquals(1, finished.correctCount)
        assertEquals(listOf("C", "A"), attempts.items(done).map { it.correctKey })
        assertTrue("MP-ARI-0002" in db.studyDao().bookmarkIds())

        // The open exam is still scored against the key frozen at its start.
        assertEquals("A", content.question("MP-ARI-0001")!!.correctKey)
        attempts.selectExamAnswer(open, 0, "C")
        val second = attempts.finish(open, FinishReason.SUBMITTED) as FinishOutcome.Finished
        assertEquals(1, second.score.correct)
        assertEquals(1, attempts.items(open).single().contentVersion)

        // And it shows the question exactly as it was asked, not the revised one.
        val asked = attempts.snapshot(attempts.items(open).single())!!
        assertEquals("C", asked.correctKey)
        assertEquals(1, asked.contentVersion)
        assertTrue(asked.distractorNotes.isNotEmpty())
        assertTrue(content.question("MP-ARI-0001")!!.distractorNotes.isEmpty())
    }

    @Test fun switchingChannelsNeverReinstallsAnOlderPack() = runBlocking {
        val v2 = TestPacks.version2(rekeyId = "MP-ARI-0001", newKey = "A", removeId = "MP-ARI-0002")
        assertTrue(content.importPack(v2, null, null, "file", allowChannelSwitch = true) is ImportOutcome.Imported)
        val release = TestPacks.relabel(channel = "release", version = 1, status = "approved")
        assertTrue(content.importPack(release, null, null, "file", allowChannelSwitch = true) is ImportOutcome.Imported)
        assertEquals("release", content.currentRelease()!!.channel)
        // Back to preview with v1, older than the pack this phone already had: refused, nothing changes.
        val old = TestPacks.relabel(channel = "preview", version = 1, status = "ai_checked")
        assertTrue(content.importPack(old, null, null, "file", allowChannelSwitch = true) is ImportOutcome.Rejected)
        assertEquals("release", content.currentRelease()!!.channel)
        // The bundled preview pack is not forced back on at the next start either.
        assertTrue(content.ensureBundled(TestPacks.source) is ImportOutcome.AlreadyCurrent)
    }

    @Test fun finishHappensExactlyOnce() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002"))
        attempts.selectExamAnswer(id, 0, "B")
        val results = (1..8).map { async(Dispatchers.Default) { attempts.finish(id, FinishReason.SUBMITTED) } }.awaitAll()
        assertEquals(1, results.count { it is FinishOutcome.Finished })
        assertEquals(7, results.count { it == FinishOutcome.AlreadyFinished })
        assertEquals(AnswerOutcome.Closed, attempts.selectExamAnswer(id, 1, "A"))
        assertNull(attempts.items(id)[1].selectedKey)
    }

    @Test fun timeoutSubmitsAutomaticallyAndLocksAnswers() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002"), limitSeconds = 60)
        assertEquals(AnswerOutcome.Saved, attempts.selectExamAnswer(id, 0, "B"))
        time.advance(61_000)
        assertEquals(AnswerOutcome.TimeUp, attempts.selectExamAnswer(id, 1, "A"))
        val a = attempts.attempt(id)!!
        assertEquals(AttemptStatus.FINISHED, a.status)
        assertEquals(FinishReason.TIMED_OUT, a.finishReason)
        assertEquals(60, a.elapsedSeconds)
        assertNull(attempts.items(id)[1].selectedKey)
    }

    @Test fun changingThePhoneClockDoesNotEndOrExtendTheExam() = runBlocking {
        val id = exam(listOf("MP-SDI-0001"), limitSeconds = 60)
        time.wall += 86_400_000 // clock moved a day forward, only 10 s really passed
        time.elapsed += 10_000
        assertEquals(AnswerOutcome.Saved, attempts.selectExamAnswer(id, 0, "B"))
        assertEquals(50_000L, attempts.remainingMillis(attempts.attempt(id)!!))
    }

    @Test fun expiredExamIsClosedOnNextStartEvenAfterReboot() = runBlocking {
        val id = exam(listOf("MP-SDI-0001"), limitSeconds = 60)
        attempts.selectExamAnswer(id, 0, "B")
        time.boot += 1
        time.elapsed = 1_000
        time.wall += 120_000
        val restarted = AttemptRepository(db, time)
        assertEquals(listOf(id), restarted.finalizeExpired())
        val a = attempts.attempt(id)!!
        assertEquals(FinishReason.TIMED_OUT, a.finishReason)
        assertEquals(1, a.correctCount)
    }

    @Test fun rebootWithTheClockSetBackDoesNotGiveTimeBack() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002"), limitSeconds = 600)
        time.advance(300_000)
        assertEquals(AnswerOutcome.Saved, attempts.selectExamAnswer(id, 0, "B"))
        time.boot += 1 // reboot, and the wall clock is now an hour behind the exam start
        time.elapsed = 1_000
        time.wall -= 3_600_000
        val restarted = AttemptRepository(db, time)
        assertEquals(300_000L, restarted.remainingMillis(restarted.attempt(id)!!))
        time.advance(60_000)
        restarted.checkpoint(id)
        assertEquals(300_000L, restarted.remainingMillis(restarted.attempt(id)!!)) // a clock set back never adds time
    }

    @Test fun resumeKeepsPositionOrderAndAnswers() = runBlocking {
        val ids = content.activeQuestionsInTopic("practical").map { it.id }
        val id = attempts.startExam("t", null, content.questions(ids), 600, shuffleQuestions = true, shuffleOptions = true, seed = 77, packVersion = 1, passMark = 70)
        val before = attempts.items(id)
        attempts.selectExamAnswer(id, 3, before[3].optionOrder.first().toString())
        attempts.setFlag(id, 4, true)
        attempts.setCurrentIndex(id, 4)
        val reopened = AttemptRepository(db, time)
        val after = reopened.items(id)
        assertEquals(before.map { it.questionId to it.optionOrder }, after.map { it.questionId to it.optionOrder })
        assertEquals(before[3].optionOrder.first().toString(), after[3].selectedKey)
        assertTrue(after[4].flagged)
        assertEquals(4, reopened.attempt(id)!!.currentIndex)
    }

    @Test fun practiceRecordsFirstCheckRetryAndProgress() = runBlocking {
        val q = content.questions(listOf("MP-SDI-0001"))
        val id = attempts.startPractice("p", q, shuffle = false, seed = 1, packVersion = 1, passMark = 70)
        assertEquals(false, attempts.checkPracticeAnswer(id, 0, "A"))
        assertNull("a checked answer cannot be overwritten", attempts.checkPracticeAnswer(id, 0, "B"))
        var p = db.studyDao().progress("MP-SDI-0001")!!
        assertEquals(1, p.attempts)
        assertTrue(p.needsReview)
        attempts.retryPractice(id, 0)
        assertEquals(true, attempts.checkPracticeAnswer(id, 0, "B"))
        p = db.studyDao().progress("MP-SDI-0001")!!
        assertEquals(2, p.attempts)
        assertEquals(1, p.correctCount)
        assertFalse(p.needsReview)
        val pool = content.activeQuestions()
        assertTrue(study.select(pool, PracticeFilter.UNANSWERED, 10, 1).none { it.id == "MP-SDI-0001" })
    }

    @Test fun unansweredExamQuestionsLandInNeedsReview() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002"))
        attempts.selectExamAnswer(id, 0, "B")
        attempts.finish(id, FinishReason.SUBMITTED)
        assertFalse(db.studyDao().progress("MP-SDI-0001")!!.needsReview)
        assertTrue(db.studyDao().progress("MP-SDI-0002")!!.needsReview)
    }

    @Test fun examAnswersAreMarkedAtOnceLockedAndCountedOnce() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002", "MP-SDI-0003"))
        assertEquals("nothing chosen yet", AnswerOutcome.Closed, attempts.checkExamAnswer(id, 0))
        attempts.selectExamAnswer(id, 0, "A")
        assertNull("choosing alone reveals nothing", attempts.items(id)[0].isCorrect)
        attempts.selectExamAnswer(id, 0, "C") // still free to change
        assertEquals(AnswerOutcome.Saved, attempts.checkExamAnswer(id, 0))
        assertEquals(false, attempts.items(id)[0].isCorrect)
        assertEquals(1, db.studyDao().progress("MP-SDI-0001")!!.attempts)

        // Checked means final: no second try, no clearing, no second check.
        assertEquals(AnswerOutcome.Closed, attempts.selectExamAnswer(id, 0, "B"))
        assertEquals(AnswerOutcome.Closed, attempts.selectExamAnswer(id, 0, null))
        assertEquals(AnswerOutcome.Closed, attempts.checkExamAnswer(id, 0))
        assertEquals("C", attempts.items(id)[0].selectedKey)

        // Chosen but never checked still counts, exactly as an exam begun in version 0.1.0 does.
        attempts.selectExamAnswer(id, 1, attempts.items(id)[1].correctKey)
        val done = attempts.finish(id, FinishReason.SUBMITTED) as FinishOutcome.Finished
        assertEquals(1, done.score.correct)
        assertEquals(listOf(false, true, false), attempts.items(id).map { it.isCorrect })
        for (q in listOf("MP-SDI-0001", "MP-SDI-0002", "MP-SDI-0003")) assertEquals(q, 1, db.studyDao().progress(q)!!.attempts)
        assertEquals(AnswerOutcome.Closed, attempts.checkExamAnswer(id, 1))
    }

    @Test fun checkingAfterTimeRunsOutSubmitsTheExamInstead() = runBlocking {
        val id = exam(listOf("MP-SDI-0001", "MP-SDI-0002"), limitSeconds = 60)
        attempts.selectExamAnswer(id, 0, "B")
        time.advance(61_000)
        assertEquals(AnswerOutcome.TimeUp, attempts.checkExamAnswer(id, 0))
        val a = attempts.attempt(id)!!
        assertEquals(FinishReason.TIMED_OUT, a.finishReason)
        assertEquals(1, a.correctCount)
        assertEquals(1, db.studyDao().progress("MP-SDI-0001")!!.attempts)
    }

    @Test fun checkingWhileTheExamIsBeingSubmittedCountsTheAnswerOnce() = runBlocking {
        repeat(5) { round ->
            val id = exam(listOf("MP-SDI-0001"))
            attempts.selectExamAnswer(id, 0, "B")
            val jobs = (1..6).map { n ->
                async(Dispatchers.Default) { if (n % 2 == 0) attempts.checkExamAnswer(id, 0) else attempts.finish(id, FinishReason.SUBMITTED) }
            }
            jobs.awaitAll()
            assertEquals(round + 1, db.studyDao().progress("MP-SDI-0001")!!.attempts)
            assertEquals(true, attempts.items(id).single().isCorrect)
        }
    }

    @Test fun discardOnlyRemovesOpenPractice() = runBlocking {
        val p = attempts.startPractice("p", content.questions(listOf("MP-SDI-0001")), false, 1, 1, 70)
        val e = exam(listOf("MP-SDI-0001"))
        assertTrue(attempts.discardPractice(p))
        assertNull(attempts.attempt(p))
        assertFalse(attempts.discardPractice(e))
        assertNotNull(attempts.attempt(e))
    }

}
