package ph.fdg.feis.mpreviewer.library

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.double
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test
import java.io.File
import kotlin.math.abs
import kotlin.math.max

/** The formula language, every calculator and tracker in the built-in library, and how values are typed and shown. */
class LibraryCalcTest {
    private val pack = TestLibrary.pack
    private val f = Formulas(pack.functions)
    private fun reg(id: String) = pack.items.flatMap { it.registers }.first { it.id == id }
    private fun tool(id: String) = pack.items.flatMap { it.tools }.first { it.id == id }
    private fun books(id: String, vararg rows: Map<String, Number>) =
        LibraryCalc.register(reg(id), emptyMap(), rows.map { r -> r.mapValues { it.value.toDouble() } }, f, 20000.0)

    @Test fun formulasGiveTheSameAnswersAsTheContentBuilder() {
        val cases = Json.parseToJsonElement(File(System.getProperty("library.project"), "scripts/tests/expr_cases.json").readText()).jsonObject
        val env = mapOf("x" to 3.0, "blank" to Double.NaN)
        val plain = Formulas(emptyMap())
        val values = cases.getValue("values").jsonArray
        assertTrue(values.size > 50)
        values.forEach { c ->
            val text = c.jsonArray[0].jsonPrimitive.content
            val got = plain.eval(text, env)
            if (c.jsonArray[1] is JsonNull) assertTrue("$text gave $got", got.isNaN())
            else c.jsonArray[1].jsonPrimitive.let { w ->
                val want = if (w.isString) w.content.toDouble() else w.double
                assertTrue("$text gave $got, not $want", got == want || abs(got - want) <= 1e-9 * max(1.0, abs(want)))
            }
        }
        cases.getValue("errors").jsonArray.forEach { c ->
            val text = c.jsonPrimitive.content
            try {
                plain.names(text)
                val got = plain.eval(text, env)
                fail("$text should be refused but gave $got")
            } catch (expected: FormulaException) { /* refused, as it should be */ }
        }
    }

    @Test fun everyBuiltInCalculatorReproducesItsSolvedCases() {
        assertEquals(emptyList<String>(), LibraryValidator.pack(pack, TestLibrary.manifest))
        assertTrue(pack.items.flatMap { it.tools }.all { it.cases.size >= 3 })
        assertEquals(22, pack.items.size)
    }

    @Test fun everyCalculatorOpensWithAnAnswerAndNoStopWarning() = pack.items.flatMap { it.tools }.forEach { t ->
        val s = LibraryCalc.evaluate(t, emptyMap(), f)
        assertEquals(t.id, emptyMap<String, String>(), s.problems)
        assertTrue(t.id, s.result!!.values.getValue(t.outputs.first { it.headline }.id).isFinite())
        assertTrue(t.id, s.result!!.alerts.none { it.level == "stop" })
    }

    @Test fun trackersAgreeWithHandCalculatedFigures() {
        val boq = books("boq", mapOf("section" to 1, "qty" to 2, "mat" to 1000, "lab" to 250, "actual" to 2700), mapOf("section" to 2, "qty" to 10, "mat" to 50, "waste" to 0))
        assertEquals(2600.0, boq.rows[0].getValue("amount"), 1e-6)
        assertEquals(100.0, boq.rows[0].getValue("over"), 1e-6)
        assertTrue(boq.rows[1].getValue("over").isNaN())
        assertEquals(3100 * 1.05 * 1.10 * 1.15 * 1.12, boq.totals.getValue("price"), 1e-6)

        val rfi = books("rfi", mapOf("sent" to 19990), mapOf("sent" to 19990, "due" to 20005), mapOf("sent" to 19980, "answered" to 19990), mapOf("sent" to 19980, "answered" to 19984))
        assertEquals(listOf(1.0, 0.0, 1.0, 0.0), rfi.rows.map { it.getValue("late") })
        assertEquals(listOf(2.0, 1.0, 4.0, 7.0, 10.0), listOf("open_t", "late_t", "count_t", "avg_t", "oldest_t").map { rfi.totals.getValue(it) })
        assertTrue(books("rfi").totals.getValue("avg_t").isNaN())

        val jobs = books("jobs", mapOf("status" to 3, "contract" to 100000, "changes" to 5000, "budget" to 60000, "labor" to 30000, "mats" to 35000, "collected" to 50000), mapOf("status" to 1, "contract" to 999999))
        assertEquals(29500.0, jobs.rows[0].getValue("profit"), 1e-6)
        assertEquals(1.0, jobs.rows[0].getValue("overbudget"), 0.0)
        assertEquals(55000.0, jobs.totals.getValue("collect_t"), 1e-6)

        assertEquals(98.0, books("vrf-schedule", mapOf("load" to 5, "cap" to 5.6, "qty" to 2), mapOf("load" to 20, "cap" to 14, "qty" to 2)).totals.getValue("ratio"), 1e-6)
        assertEquals(5940.0, books("price-list", mapOf("hours" to 2, "people" to 2, "mats" to 400)).rows[0].getValue("price"), 1e-6)
    }

    @Test fun aCalculatorPointsOutWrongValuesAndHoldsBackTheAnswer() {
        val t = tool("duct-size")
        val bad = LibraryCalc.evaluate(t, mapOf("q" to "", "rate" to "50", "t" to "-5"), f)
        assertEquals(setOf("q", "rate"), bad.problems.keys)
        assertEquals("Use a value from 0.1 to 10", bad.problems["rate"])
        assertNull(bad.result)
        assertNotNull(LibraryCalc.evaluate(t, mapOf("q" to "1,000"), f).result)

        // The shape decides which size boxes are shown; a wrong value in a hidden box does no harm.
        val straight = tool("duct-straight")
        val hidden = straight.inputs.map { it.id }.toSet() - LibraryCalc.evaluate(straight, emptyMap(), f).visible
        assertTrue(hidden.isNotEmpty())
        assertNotNull(LibraryCalc.evaluate(straight, hidden.associateWith { "x" }, f).result)
    }

    @Test fun numbersAreReadStrictly() {
        assertEquals(1234.5, Values.number(" 1,234.5 ")!!, 0.0)
        assertEquals(-0.5, Values.number("-.5")!!, 0.0)
        listOf("1,5", "12,34", "", ".", "-", "1e5", "NaN", "5 m", "1.2.3").forEach { assertNull(it, Values.number(it)) }
        assertEquals("1,234.50 PHP", Values.show(1234.5, 2, "PHP"))
        assertEquals("0.0", Values.show(-0.01, 1, ""))
        assertEquals("\u2013", Values.show(Double.NaN, 1, "kW"))
        assertEquals("0.00001", Values.plain(0.00001))
        assertEquals("20000000", Values.plain(2e7))
    }

    @Test fun spreadsheetFilesNeverContainLiveFormulas() {
        val r = reg("expenses")
        val raw = listOf(mapOf("what" to "=HYPERLINK(\"http://bad\")", "amount" to "1,200", "supplier" to "Shop, \"A\"", "day" to "20000", "kind" to "3"))
        val lines = Values.csv(r, raw, LibraryCalc.register(r, emptyMap(), raw.map { Values.numbers(r, it) }, f, 20000.0)).split("\r\n")
        assertTrue(lines[0].startsWith("\uFEFF"))
        assertEquals("\"'=HYPERLINK(\"\"http://bad\"\")\",2024-10-04,Fuel and transport,1200,\"Shop, \"\"A\"\"\",,1200.00", lines[1])
        assertTrue(lines.contains("Spent (PHP),1200.00"))
    }

    @Test fun sharedTextLeavesOutBlankLinesAndHiddenColumns() {
        val r = reg("rfi")
        val raw = mapOf("subject" to "Beam clash", "sent" to "20000", "trade" to "1")
        val row = LibraryCalc.register(r, emptyMap(), listOf(Values.numbers(r, raw)), f, 20000.0).rows[0]
        val text = Values.fill(r.share, r, raw, row)
        assertTrue(text, text.contains("Subject: Beam clash") && text.contains("Trade: HVAC") && !text.contains("To:"))
        assertEquals("", Values.subtitle(r, raw, row))
        assertEquals("RFI-7 \u00b7 Architect", Values.subtitle(r, mapOf("ref_no" to "RFI-7", "to" to "Architect"), row))
        assertFalse(r.shown.any { it.label == "-" })
    }

    @Test fun searchFindsTitlesFirstThenTheTextInside() {
        val library = Library(pack, f, downloaded = false)
        assertEquals("ventilation-exhaust", library.search("ventilation").first().first.id)
        assertEquals("pump-head", library.search("npsh").first().first.id)
        assertEquals(22, library.search("  ").size)
        assertTrue(library.search("zzzz").isEmpty())
        assertTrue(library.search("legionella").any { it.first.id == "maintenance-checklists" })
    }
}
