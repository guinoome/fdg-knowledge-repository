package ph.fdg.feis.mpreviewer.domain

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ExamEngineTest {

    private fun q(id: String, topic: String, correct: String = "B") = Question(
        id = id, topicId = topic, subtopic = "s", tags = emptyList(), difficulty = "basic", classification = "concept",
        text = "Question $id", options = listOf("A", "B", "C", "D").map { AnswerOption(it, "$id option $it") },
        correctKey = correct, explanation = "e", distractorNotes = emptyMap(), givenData = emptyList(), assumptions = emptyList(),
        formula = null, solutionSteps = emptyList(), sourceId = "SRC", sourceLocator = "loc", sourceQuote = null,
        secondaryRefs = emptyList(), provenanceNote = "p", provenanceLabel = "Original", reviewStatus = "ai_checked",
        reviewerName = null, reviewerRole = null, lastVerifiedAt = null, contentVersion = 1, sourceType = "textbook",
        sourceTitle = "t", sourceEdition = "ed", sourceUrl = null, sourceAccessedAt = "2026-12-22", sourceVerification = "v", active = true,
    )

    private val bank = (1..10).map { q("MP-ARI-%04d".format(it), "arithmetic") } +
        (1..10).map { q("MP-CODE-%04d".format(it), "code") } +
        (1..40).map { q("MP-SDI-%04d".format(it), "design_installation") } +
        (1..40).map { q("MP-PRP-%04d".format(it), "practical") }

    private val weights = mapOf("arithmetic" to 10.0, "code" to 10.0, "design_installation" to 40.0, "practical" to 40.0)

    @Test fun sameSeedGivesSameFrozenOrder() {
        val a = ExamEngine.plan(bank, shuffleQuestions = true, shuffleOptions = true, seed = 42)
        val b = ExamEngine.plan(bank, shuffleQuestions = true, shuffleOptions = true, seed = 42)
        assertEquals(a, b)
        val c = ExamEngine.plan(bank, shuffleQuestions = true, shuffleOptions = true, seed = 43)
        assertNotEquals(a.map { it.questionId }, c.map { it.questionId })
    }

    @Test fun noShuffleKeepsAuthoredOrder() {
        val plan = ExamEngine.plan(bank.take(5), shuffleQuestions = false, shuffleOptions = false, seed = 1)
        assertEquals(bank.take(5).map { it.id }, plan.map { it.questionId })
        assertTrue(plan.all { it.optionOrder == "ABCD" })
        assertEquals((0 until 5).toList(), plan.map { it.position })
    }

    @Test fun shuffledOptionsArePermutationsAndKeepTheKey() {
        val plan = ExamEngine.plan(bank, shuffleQuestions = false, shuffleOptions = true, seed = 7)
        plan.forEach { item ->
            assertEquals("ABCD", item.optionOrder.toList().sorted().joinToString(""))
            assertEquals("B", item.correctKey)
        }
        assertTrue("some option orders should change", plan.any { it.optionOrder != "ABCD" })
    }

    @Test fun allocationFollowsOfficialWeights() {
        val counts = ExamEngine.allocate(mapOf("arithmetic" to 10, "code" to 10, "design_installation" to 40, "practical" to 40), weights, 20)
        assertEquals(mapOf("arithmetic" to 2, "code" to 2, "design_installation" to 8, "practical" to 8), counts)
    }

    @Test fun allocationRedistributesShortfallAndNeverExceedsAvailable() {
        val available = mapOf("arithmetic" to 1, "code" to 0, "design_installation" to 3, "practical" to 50)
        val counts = ExamEngine.allocate(available, weights, 20)
        assertEquals(20, counts.values.sum())
        counts.forEach { (k, v) -> assertTrue("$k over-allocated", v <= available.getValue(k)) }
        assertFalse(counts.containsKey("code"))
    }

    @Test fun allocationCapsAtWhatExists() {
        val counts = ExamEngine.allocate(mapOf("arithmetic" to 2, "code" to 3), weights, 100)
        assertEquals(mapOf("arithmetic" to 2, "code" to 3), counts)
        assertTrue(ExamEngine.allocate(emptyMap(), weights, 10).isEmpty())
    }

    @Test fun randomPickIsDeterministicDistinctAndWeighted() {
        val a = ExamEngine.pickRandom(bank, weights, 20, seed = 99)
        val b = ExamEngine.pickRandom(bank, weights, 20, seed = 99)
        assertEquals(a.map { it.id }, b.map { it.id })
        assertEquals(20, a.map { it.id }.toSet().size)
        assertEquals(8, a.count { it.topicId == "practical" })
    }

    @Test fun scoringCountsUnansweredAsWrongAndSplitsByTopic() {
        val s = ExamEngine.score(
            listOf(
                ItemOutcome("code", "A", "A"),
                ItemOutcome("code", "B", "A"),
                ItemOutcome("practical", null, "C"),
                ItemOutcome("practical", "C", "C"),
            ),
        )
        assertEquals(2, s.correct)
        assertEquals(4, s.total)
        assertEquals(50.0, s.percent, 0.0001)
        assertEquals(listOf(TopicScore("code", 1, 2), TopicScore("practical", 1, 2)), s.byTopic)
        assertTrue(s.passed(50))
        assertFalse(s.passed(70))
    }

    @Test fun emptyScoreIsZeroNotNaN() {
        assertEquals(0.0, ExamEngine.score(emptyList()).percent, 0.0)
    }

    @Test fun timerIgnoresWallClockChangesWithinTheSameBoot() {
        val start = ClockReading(wallMillis = 1_000_000, elapsedRealtimeMillis = 50_000, bootCount = 3)
        // The learner moves the phone's clock back a whole day after 10 minutes.
        val now = ClockReading(wallMillis = 1_000_000 - 86_400_000, elapsedRealtimeMillis = 50_000 + 600_000, bootCount = 3)
        assertEquals(600_000, ExamEngine.elapsedMillis(start.wallMillis, start.elapsedRealtimeMillis, start.bootCount, now))
        assertEquals(1_200_000L, ExamEngine.remainingMillis(1800, start.wallMillis, start.elapsedRealtimeMillis, start.bootCount, now))
    }

    @Test fun timerFallsBackToWallClockAfterReboot() {
        val now = ClockReading(wallMillis = 1_000_000 + 900_000, elapsedRealtimeMillis = 5_000, bootCount = 4)
        assertEquals(900_000, ExamEngine.elapsedMillis(1_000_000, 50_000, 3, now))
    }

    @Test fun timerNeverGoesNegativeOrBelowZeroRemaining() {
        val backwards = ClockReading(wallMillis = 0, elapsedRealtimeMillis = 1, bootCount = 9)
        assertEquals(0, ExamEngine.elapsedMillis(1_000_000, 50_000, 3, backwards))
        val late = ClockReading(wallMillis = 0, elapsedRealtimeMillis = 50_000 + 5_000_000, bootCount = 3)
        assertEquals(0L, ExamEngine.remainingMillis(60, 0, 50_000, 3, late))
        assertNull(ExamEngine.remainingMillis(null, 0, 0, 3, late))
    }

    @Test fun recordedTimeUsedSurvivesARebootWithTheClockSetBack() {
        val backwards = ClockReading(500_000, 1_000, 4)
        assertEquals(300_000, ExamEngine.elapsedMillis(1_000_000, 50_000, 3, backwards, floorMillis = 300_000))
        val sameBoot = ClockReading(0, 450_000, 3)
        assertEquals(400_000, ExamEngine.elapsedMillis(1_000_000, 50_000, 3, sameBoot, floorMillis = 300_000))
        assertEquals(300_000L, ExamEngine.remainingMillis(600, 1_000_000, 50_000, 3, backwards, floorMillis = 300_000))
    }

    @Test fun displayLabelsFollowPosition() {
        assertEquals(listOf("A", "B", "C", "D"), (0..3).map { ExamEngine.displayLabel(it) })
    }

    @Test fun boardSubjectsUseTheHoursOfTheProgrammeOrTwoMinutesEach() {
        assertEquals(7_200, BoardExam.seconds(120, 42, boardHours = true))
        assertEquals(42 * 120, BoardExam.seconds(120, 42, boardHours = false))
        assertEquals("a pack without hours still gets a clock", 17 * 120, BoardExam.seconds(null, 17, boardHours = true))
    }

    @Test fun boardAverageUsesTheOfficialWeightsAndWaitsForEverySubject() {
        val scores = listOf(10.0 to 100.0, 40.0 to 50.0, 10.0 to 0.0, 40.0 to 75.0)
        assertEquals(60.0, BoardExam.average(scores)!!, 1e-9)
        assertNull(BoardExam.average(scores.dropLast(1) + (40.0 to null)))
        assertNull(BoardExam.average(emptyList()))
    }
}
