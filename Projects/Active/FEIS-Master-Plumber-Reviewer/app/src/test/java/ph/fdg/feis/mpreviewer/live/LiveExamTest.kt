package ph.fdg.feis.mpreviewer.live

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import ph.fdg.feis.mpreviewer.data.TestPacks
import ph.fdg.feis.mpreviewer.data.TestPacks.questions
import kotlinx.serialization.json.contentOrNull
import kotlinx.serialization.json.jsonPrimitive
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.hypot
import kotlin.math.sin

/** Works every generated task out a second way, from what the person is told, with formulas of its own. */
class LiveExamTest {
    private val seeds = 1L..1500L
    private fun first(text: String) = Regex("[0-9][0-9,]*(\\.[0-9]+)?").find(text)!!.value.replace(",", "").toDouble()
    private fun LiveTask.told(name: String) = first(given.first { it.startsWith("$name = ") }.substringAfter("= "))

    /** The right answer worked out from the words of the task alone. */
    private fun again(t: LiveTask): Double {
        val v = t.values
        return when (t.template) {
            "slope-fall" -> t.told("Length") * 1000 * t.told("Slope") / 100
            "slope-invert" -> t.told("Upper invert") - t.told("Length") * t.told("Slope") / 100
            "slope-find" -> t.told("Fall") / (t.told("Length") * 1000) * 100
            "pressure-level" -> t.told("Faucet height") + first(t.prompt) * 1000 / (1000 * 9.81)
            "pressure-gauge" -> 1000 * 9.81 * (t.told("Water level") - t.told("Faucet")) / 1000
            "riser-base" -> first(t.given[1]) + first(t.given[2]) + 9.81 * t.told("Shower")
            "reducer-speed" -> t.told("Speed in the large pipe") * (PI * t.told("Large pipe") * t.told("Large pipe")) / (PI * t.told("Small pipe") * t.told("Small pipe"))
            "pipe-speed" -> (t.told("Flow") / 1000) / (PI * (t.told("Inside diameter") / 2000) * (t.told("Inside diameter") / 2000))
            "offset-cut" -> t.told("Offset") / sin(t.told("Fittings") * PI / 180)
            "tank-depth" -> first(t.prompt) / 1000 / (t.told("Inside length") * t.told("Inside width"))
            "round-depth" -> first(t.prompt) / 1000 / (PI * (t.told("Inside diameter") / 2) * (t.told("Inside diameter") / 2))
            "pump-power" -> 1000 * 9.81 * (t.told("Flow") / 1000) * t.told("Total head") / (t.told("Pump efficiency") / 100) / 1000
            "expansion-gap" -> first(t.given[2]) * 1e-6 * t.told("Length") * (v.getValue("t2") - v.getValue("t1")) * 1000
            "rain-flow" -> t.told("Roof area, measured flat") * (t.told("Rainfall") / 1000) * 1000 / 3600
            else -> error("no second calculation for ${t.template}")
        }
    }

    private fun every(check: (LiveTask) -> Unit) = seeds.forEach { seed ->
        LiveExam.mixed(seed, 15, 0).tasks.forEach { t -> try { check(t) } catch (e: Throwable) { throw AssertionError("seed $seed, ${t.template}: ${t.prompt} ${t.given}: ${e.message}", e) } }
    }

    @Test fun everyValueTaskHasTheRightAnswer() = every { t ->
        if (t.knob != null) {
            assertEquals(again(t), t.target, abs(t.target) * 1e-9 + 1e-9)
            assertEquals("the answer in words", t.target, first(t.right), abs(t.target) * 0.006)
            if (t.steps.isNotEmpty()) assertEquals("the last step", t.target, first(t.steps.last().substringAfterLast("= ")), abs(t.target) * 0.006)
            assertTrue(t.steps.isNotEmpty() && t.formula.isNotBlank())
        }
    }

    @Test fun everyValueTaskCanBeAnsweredAndNeverStartsAnswered() = every { t ->
        val k = t.knob ?: return@every
        assertTrue("target in range", t.target > k.min && t.target < k.max)
        assertTrue("the nearest step counts as right", t.isRight(k.snap(t.target)))
        assertFalse("starts wrong", t.isRight(k.start))
        assertEquals("starts on a step", k.snap(k.start), k.start, 1e-9)
        assertFalse(t.isRight(t.target + t.tolerance * 1.05))
        assertFalse(t.isRight(t.target - t.tolerance * 1.05))
        assertTrue("a wrong answer 6% away never counts", !t.isRight(t.target * 1.06) || t.target * 0.06 <= k.step * 1.01)
    }

    /** The answer a person gets by the usual slip in each kind of task must lie outside the accepted margin. */
    @Test fun aCommonMistakeNeverCounts() {
        val tried = mutableSetOf<String>()
        every { t ->
            fun v(id: String) = t.values.getValue(id)
            val slips = when (t.template) {
                "slope-fall" -> listOf(t.target / 10)
                "slope-invert" -> listOf(v("upper") + v("len") * v("slope") / 100)
                "slope-find" -> listOf(t.target / 10)
                "pressure-level" -> listOf(t.target - v("tap")) // forgot where the level is measured from
                "pressure-gauge" -> listOf(Water.kpa(v("level"))) // forgot the height of the faucet
                "riser-base" -> listOf(t.target - v("need"), t.target - v("loss"), t.target - Water.kpa(v("h")))
                "reducer-speed" -> listOf(v("v1") * v("d1") / v("d2"), v("v1") * v("d2") / v("d1")) // the ratio without its square
                "pipe-speed" -> listOf(t.target / 4) // diameter used as the radius
                "offset-cut" -> if (v("angle") == 45.0) listOf(v("offset")) else listOf(v("offset") / kotlin.math.cos(Math.toRadians(v("angle"))), v("offset") / kotlin.math.tan(Math.toRadians(v("angle"))))
                "round-depth" -> listOf(t.target / 4, t.target * PI / 4)
                "pump-power" -> listOf(Water.waterKw(v("q"), v("head")), Water.waterKw(v("q"), v("head")) * v("eff") / 100)
                "expansion-gap" -> listOf(Water.growthMm(v("a"), v("len"), 0.0, v("t2")))
                "rain-flow" -> listOf(t.target * 3.6)
                else -> emptyList()
            }
            if (slips.isNotEmpty()) tried += t.template
            slips.forEach { assertFalse("$it was accepted for ${t.target}", t.isRight(it)) }
        }
        assertEquals(13, tried.size)
    }

    @Test fun wordsAreCleanAndDoNotGiveTheAnswerAway() = every { t ->
        val shown = t.given + t.prompt
        (shown + t.right + t.explanation + t.steps + listOf(t.formula).filter { t.knob != null }).forEach { line ->
            assertTrue("clean: $line", line.isNotBlank() && !Regex("NaN|Infinity|null|[0-9]E-?[0-9]|\\.[0-9]{6,}").containsMatchIn(line))
        }
        assertTrue(t.source.isNotBlank())
        // A given size may happen to equal the answer (a tank 1.5 m wide, filled to 1.5 m), but the question itself never says it.
        if (t.knob != null) assertFalse("the answer is in the question", Regex("(^|[^0-9.,])" + Regex.escape(t.right)).containsMatchIn(t.prompt))
    }

    @Test fun tasksOnTheHouseAskForPlacesThatHaveALetter() {
        val kinds = LiveExam.of(1, LiveExam.templateIds.filter { it.substringBefore('-') in setOf("name", "fault", "path") }, 99, 0).tasks
        assertEquals(13, kinds.size)
        kinds.forEach { t ->
            assertTrue(t.template, t.answer.isNotEmpty() && t.points.containsAll(t.answer) && t.answer.distinct() == t.answer)
            assertTrue(t.isRight(t.answer))
            assertFalse(t.isRight(emptyList<String>()))
            assertFalse(t.isRight(listOf(t.points.first { it !in t.answer })))
            if (t.answer.size > 1) assertFalse("the order counts", t.isRight(t.answer.reversed()))
            assertEquals(t.template.startsWith("fault-"), t.fault.isNotBlank())
        }
        assertEquals("every fault has its own place", 5, kinds.filter { it.fault.isNotBlank() }.map { it.answer }.distinct().size)
    }

    @Test fun lettersOnTheHouseAreFarEnoughApartToTap() {
        // The narrowest phones give the drawing about 326 dp; a finger needs 48 dp.
        val least = 48 / 3.26
        listOf(House.parts.map { it.id }, House.namePoints, House.faultPoints, House.pathPoints).forEach { ids ->
            val parts = ids.map(House::part)
            assertEquals(ids.size, ids.distinct().size)
            parts.forEach { p -> assertTrue("${p.id} lies inside the drawing", listOf(p.mx, p.my).all { it >= least / 2 && it <= 100 - least / 2 }) }
            for (i in parts.indices) for (j in i + 1 until parts.size) {
                assertTrue("${parts[i].id} and ${parts[j].id}", hypot((parts[i].mx - parts[j].mx).toDouble(), (parts[i].my - parts[j].my).toDouble()) >= least)
            }
        }
    }

    @Test fun anExamMixesDifferentKindsAndIsNewEveryTime() {
        for (count in listOf(5, 10, 15)) seeds.take(200).forEach { seed ->
            val tasks = LiveExam.mixed(seed, count, 60).tasks
            assertEquals(count, tasks.size)
            assertEquals("no kind twice", count, tasks.map { it.template }.distinct().size)
            assertEquals(count * 2 / 5, tasks.count { it.points.isNotEmpty() })
        }
        assertEquals(LiveExam.mixed(7, 10, 0), LiveExam.mixed(7, 10, 0))
        assertTrue(seeds.take(100).map { LiveExam.mixed(it, 5, 0) }.distinct().size == 100)
        val seen = seeds.take(200).flatMap { s -> LiveExam.mixed(s, 15, 0).tasks.map { it.template } }.toSet()
        assertEquals("every kind comes up", LiveExam.templateIds.toSet(), seen)
    }

    @Test fun aShortExamOnOneDrawingNeverRepeatsATask() = LiveTopics.all.forEach { topic ->
        val kinds = LiveExam.templatesFor(topic.id)
        seeds.take(50).forEach { seed ->
            val tasks = LiveExam.of(seed, kinds, 5, 0).tasks
            if (kinds.isEmpty()) assertTrue(topic.id == "trap" && tasks.isEmpty())
            else {
                assertEquals(topic.id, 5, tasks.size)
                assertEquals(5, tasks.map { it.prompt + it.given }.distinct().size)
            }
        }
    }

    @Test fun pointsRewardRightAnswersAndSpareTime() {
        assertEquals(100, LiveExam.points(true, 0, 500))
        assertEquals(150, LiveExam.points(true, 60, 0))
        assertEquals(137, LiveExam.points(true, 60, 15))
        assertEquals(100, LiveExam.points(true, 60, 60))
        assertEquals(100, LiveExam.points(true, 60, 75))
        assertEquals(0, LiveExam.points(false, 60, 0))
        val right = LiveAnswer(correct = true, points = 100)
        val wrong = LiveAnswer(correct = false)
        val r = LiveExam.mixed(3, 5, 0).copy(answers = listOf(right, right, wrong, right))
        assertEquals(listOf(3, 300, 1, 2), listOf(r.correct, r.points, r.streak, r.bestStreak))
        assertEquals(listOf(r.tasks[2].template), r.missed)
        assertFalse(r.finished)
    }

    /** The same answers as the reviewed worked questions in the question bank. */
    @Test fun theDrawingsAgreeWithTheQuestionBank() {
        assertEquals(240.0, Water.fallMm(12.0, 2.0), 1e-9)
        assertEquals(147.0, Water.kpa(15.0), 0.5)
        assertEquals(231.0, Water.kpa(28 - 4.5), 0.5)
        assertEquals(1.51, Water.speed(5.0, 65.0), 0.005)
        assertEquals(1176.0, Water.travel(450.0, 22.5), 0.5)
        assertEquals(600.0, Water.travel(300.0, 30.0), 1e-6)
        assertEquals(3.36, Water.waterKw(8.0, 30.0) / 0.70, 0.005)
        assertEquals(1.01, Water.waterKw(3.0, 24.0) / 0.70, 0.005)
        assertEquals(11.0, Water.growthMm(COPPER, 24.0, 28.0, 55.0), 0.05)
        assertEquals(9.07, Water.growthMm(STEEL, 18.0, 28.0, 70.0), 0.005)
        assertEquals(2.5, Water.roofLs(150.0, 60.0), 1e-9)
        assertEquals(10.0, Water.roofLs(400.0, 90.0), 1e-9)
    }

    @Test fun everyTopicReadsWellOverItsWholeRange() = LiveTopics.all.forEach { topic ->
        val ends = topic.knobs.map { k -> if (k.choices.isNotEmpty()) k.choices.map { it.value } else listOf(k.min, k.start, k.max) }
        var sets = listOf(emptyMap<String, Double>())
        topic.knobs.zip(ends).forEach { (k, values) -> sets = sets.flatMap { s -> values.map { s + (k.id to it) } } }
        sets.forEach { v ->
            (topic.readings(v).map { it.text } + topic.steps(v)).forEach { assertTrue("${topic.id} $v: $it", !Regex("NaN|Infinity|[0-9]E-?[0-9]|\u2013").containsMatchIn(it)) }
        }
        topic.knobs.forEach { assertEquals("${topic.id} ${it.id} starts on a step", it.snap(it.start), it.start, 1e-12) }
        if (topic.knobs.size > 1) assertEquals(topic.id, 1, topic.readings(topic.start).count { it.headline })
    }

    @Test fun aQuestionOpensADrawingAboutTheSameThing() {
        val expected = mapOf(
            "How deep" to "tank", "inside diameter of 1.2 m" to "tank", "offset by 450 mm" to "offset", "copper hot water line" to "expansion",
            "pump lifts 8 L/s" to "pump", "roof with a horizontal area" to "rain", "house sewer starts at an invert" to "slope", "vent system consists of" to "trap",
            "building sewer is the part" to "house",
        )
        val all = TestPacks.parse().questions()
        val seen = mutableSetOf<String>()
        all.forEach { json ->
            fun text(key: String) = json[key]?.jsonPrimitive?.contentOrNull
            val topic = LiveTopics.forText(text("subtopic").orEmpty(), text("formula"))
            topic?.let { seen += it.id }
            expected.filterKeys { it in text("question_text")!! }.values.forEach { assertEquals(text("question_text"), it, topic?.id) }
            if (text("subtopic") in setOf("board_and_registration", "examination_rules", "engineering_economy", "unit_conversion")) assertNull(topic)
        }
        assertEquals(LiveTopics.all.map { it.id }.toSet(), seen)
        assertNotNull(LiveTopics.find("slope"))
        assertNull(LiveTopics.find("nothing"))
    }

    @Test fun numbersAreWrittenTheWayPeopleWriteThem() {
        assertEquals(listOf("147", "0.643", "2.00", "10.0", "1,176", "0"), listOf(sig(147.15), sig(0.6434), sig(2.0), sig(9.9999), sig(1175.9, 4), sig(0.0)))
        assertEquals(listOf("2.5", "240", "147,150", "0.036"), listOf(num(2.5), num(240.0), num(147150.0), num(0.036)))
        val knob = Knob("a", "A", "m", 1.4, 2.4, 0.005, places = 3)
        assertEquals(2.04, knob.snap(2.0412), 1e-12)
        assertEquals(1.4, knob.snap(-3.0), 0.0)
        assertEquals("2.040 m", knob.show(2.04))
    }

    @Test fun numbersAreShownPlainlyWithTheirUnits() {
        assertEquals(listOf("2.5", "1,250", "0", "0.333333", "\u2013"), listOf(2.50, 1250.0, 0.0, 1.0 / 3, Double.NaN).map(::num))
        assertEquals(listOf("1,250 mm", "75%", "0.0 m", "2.40"), listOf(withUnit(1250.0, 0, "mm"), withUnit(75.0, 0, "%"), withUnit(-0.001, 1, "m"), withUnit(2.4, 2, "")))
    }
}
