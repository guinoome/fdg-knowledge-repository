package ph.fdg.feis.mpreviewer.live

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import ph.fdg.feis.mpreviewer.ui.live.LiveExamViewModel

/** Keeping live exams, and the clock and marking of the one on screen. */
@OptIn(ExperimentalCoroutinesApi::class)
@RunWith(AndroidJUnit4::class)
@Config(application = android.app.Application::class)
class LiveRoundsTest {
    private var time = 1_000L
    private val db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), LiveDatabase::class.java)
        .allowMainThreadQueries().setQueryExecutor(Runnable::run).setTransactionExecutor(Runnable::run).build()
    private val rounds = LiveRounds(db.dao()) { time }

    @Before fun start() = Dispatchers.setMain(UnconfinedTestDispatcher())
    @After fun close() { Dispatchers.resetMain(); db.close() }

    private val right = LiveAnswer(value = 1.0, correct = true, points = 100)

    @Test fun anExamIsKeptTaskByTaskAndFinishedOnce() = runBlocking {
        val exam = LiveExam.mixed(5, 5, 60)
        val id = rounds.start("Live exam", exam)
        assertEquals("kept word for word", exam, rounds.round(id))
        time = 2_000
        repeat(4) { rounds.answer(id, it, right) }
        assertEquals("a second answer to the same task is left out", 4, rounds.answer(id, 3, LiveAnswer(correct = false))!!.answers.size)
        assertEquals("a task cannot be skipped", 4, rounds.answer(id, 5, right)!!.answers.size)
        assertEquals(4, rounds.open.first().single().answered)
        assertTrue(rounds.finished.first().isEmpty())
        rounds.answer(id, 4, LiveAnswer(correct = false))
        rounds.answer(id, 4, right)
        val row = rounds.finished.first().single()
        assertEquals(listOf(4, 5, 400, 4), listOf(row.correct, row.total, row.points, row.bestStreak))
        assertEquals(80.0, row.percent, 1e-9)
        assertEquals(2_000L, row.finishedAt)
        assertTrue(rounds.open.first().isEmpty())
        rounds.discard(id)
        assertNotNull("a finished exam stays", rounds.row(id))
    }

    @Test fun anUnfinishedExamCanBeThrownAway() = runBlocking {
        val id = rounds.start("Live exam", LiveExam.mixed(5, 5, 0))
        rounds.discard(id)
        assertNull(rounds.row(id))
        assertNull(rounds.answer(id, 0, right))
    }

    @Test fun theClockMarksWhatIsSetWhenItRunsOut() = runBlocking {
        val exam = LiveExam.of(4, listOf("slope-fall", "pump-power"), 4, 60)
        val vm = LiveExamViewModel(rounds, rounds.start("Live exam", exam))
        assertFalse("nothing set yet", vm.ready)
        vm.set(exam.tasks[0].target)
        assertTrue(vm.ready)
        vm.spend(59_000)
        assertNull(vm.answer)
        assertEquals(1, vm.secondsLeft)
        vm.spend(1_000)
        assertTrue("what is set counts", vm.answer!!.correct && vm.answer!!.timedOut)
        assertEquals(100, vm.answer!!.points)
        vm.set(0.0)
        assertEquals("closed once marked", exam.tasks[0].target, vm.value, vm.task!!.tolerance)
        assertTrue(vm.next())

        // Nothing touched: the starting value is not an answer.
        vm.spend(60_000)
        assertFalse(vm.answer!!.correct)
        assertNull(vm.answer!!.value)
        assertTrue(vm.next())

        // Quick and right.
        assertEquals("each task has its own time", 60, vm.secondsLeft)
        vm.spend(15_000)
        vm.set(exam.tasks[2].target)
        vm.check()
        assertEquals(137, vm.answer!!.points)
        assertTrue(vm.next())
        vm.giveUp()
        assertFalse(vm.answer!!.correct)
        assertFalse("that was the last one", vm.next())
        assertEquals(listOf(2, 237), rounds.finished.first().single().let { listOf(it.correct, it.points) })
    }

    @Test fun lettersAreTakenInOrderAndCanBeTakenBack() = runBlocking {
        val exam = LiveExam.of(1, listOf("path-sink", "name-drain"), 2, 0)
        val vm = LiveExamViewModel(rounds, rounds.start("Live exam", exam))
        exam.tasks.forEach { t ->
            if (t.answer.size == 1) {
                vm.tap("stack"); vm.tap("drain")
                assertEquals("one letter only: the last one", listOf("drain"), vm.taps)
            } else {
                vm.tap("stack"); vm.tap("sinkTrap"); vm.tap("stack")
                assertEquals(listOf("sinkTrap"), vm.taps)
                assertFalse(vm.ready)
                listOf("drain", "sewer", "outlet", "cleanout").forEach(vm::tap)
                assertEquals("a fifth letter is left out", listOf("sinkTrap", "drain", "sewer", "outlet"), vm.taps)
            }
            assertTrue(vm.ready)
            vm.check()
            assertTrue(vm.answer!!.correct)
            vm.next()
        }
        // Opened again later: the exam is finished and shows its last task.
        val again = LiveExamViewModel(rounds, 1)
        assertNotNull(again.answer)
        assertTrue(LiveExamViewModel(rounds, 99).missing)
    }
}
