package ph.fdg.feis.mpreviewer.ui.live

import android.graphics.Bitmap
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Canvas
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.graphics.drawscope.CanvasDrawScope
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.LayoutDirection
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import ph.fdg.feis.mpreviewer.data.ThemeMode
import ph.fdg.feis.mpreviewer.library.Formulas
import ph.fdg.feis.mpreviewer.library.LibTool
import ph.fdg.feis.mpreviewer.library.LibraryCalc
import ph.fdg.feis.mpreviewer.library.TestLibrary
import ph.fdg.feis.mpreviewer.live.House
import ph.fdg.feis.mpreviewer.live.LiveExam
import ph.fdg.feis.mpreviewer.live.LiveTopics
import ph.fdg.feis.mpreviewer.ui.theme.MprTheme
import java.io.File
import kotlin.math.abs

/**
 * Every drawing painted for real, in light and dark, at the ends of its range, and every handle
 * read back. Set LIVE_SHOTS to a folder to keep the pictures.
 */
@RunWith(AndroidJUnit4::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(application = android.app.Application::class, qualifiers = "w360dp-h740dp-xhdpi")
class DrawingsTest {
    @get:Rule val rule = createComposeRule()
    private val formulas = Formulas(TestLibrary.pack.functions)
    private val tools = TestLibrary.pack.items.flatMap { it.tools }
    private fun result(t: LibTool, change: Map<String, Double> = emptyMap()) = LibraryCalc.tool(t, t.inputs.associate { it.id to it.default } + change, formulas)

    private fun inks(use: (Map<String, Ink>) -> Unit) {
        val inks = mutableMapOf<String, Ink>()
        rule.setContent {
            MprTheme(ThemeMode.LIGHT) { inks["light"] = rememberInk(); inks["light-exam"] = rememberInk(reveal = false); inks["light-small"] = rememberInk(labels = false) }
            MprTheme(ThemeMode.DARK) { inks["dark"] = rememberInk(); inks["dark-exam"] = rememberInk(reveal = false) }
        }
        rule.waitForIdle()
        use(inks)
    }

    private fun paint(name: String, d: Drawing, v: Map<String, Double>, ink: Ink, t: Float = 1.7f, keep: Boolean = true, wide: Int = 656): Int {
        val size = Size(wide.toFloat(), wide / d.aspect)
        val image = ImageBitmap(size.width.toInt(), size.height.toInt())
        CanvasDrawScope().draw(Density(2f), LayoutDirection.Ltr, Canvas(image), size) {
            drawRect(ink.surface)
            with(d) { paint(v, t, ink) }
            if (ink.labels) d.grip(v, size)?.let { handle(ink, it, t) }
        }
        val dir = System.getenv("LIVE_SHOTS")
        if (keep && dir != null) File(dir).apply { mkdirs() }.resolve("$name.png").outputStream().use { image.asAndroidBitmap().compress(Bitmap.CompressFormat.PNG, 100, it) }
        val pixels = IntArray(image.width * image.height)
        image.readPixels(pixels)
        return pixels.toSet().size
    }

    @Test fun everyPlumbingDrawingPaintsInLightAndDark() = inks { inks ->
        LiveTopics.all.forEach { topic ->
            for (ink in listOf("light", "dark", "light-small")) assertTrue(topic.id, paint("${topic.id}-$ink", waterDrawings.getValue(topic.id), topic.start, inks.getValue(ink)) > 20)
            topic.knobs.forEach { k -> for (end in listOf(k.min, k.max)) if (k.choices.isEmpty()) paint("${topic.id}-${k.id}-$end", waterDrawings.getValue(topic.id), topic.start + (k.id to end), inks.getValue("light")) }
        }
        val trap = waterDrawings.getValue("trap")
        for (vent in listOf(0.0, 1.0)) for (p in listOf(0.15, 0.5, 0.9)) paint("trap-$vent-$p", trap, mapOf("vent" to vent, "p" to p, "seal" to TrapDrawing.seal(vent, p)), inks.getValue("light"))
        paint("trap-lost", trap, mapOf("vent" to 0.0, "seal" to TrapDrawing.seal(0.0, 1.0)), inks.getValue("dark"))
        // Each fault changes the house where the task says it is.
        val sound = paint("house-check", HouseDrawing, emptyMap(), inks.getValue("light"), keep = false)
        assertTrue(sound > 20)
        listOf("noTrap", "ventInside", "well", "beamCut", "creek").forEach { paint("house-$it", HouseDrawing, mapOf(it to 1.0), inks.getValue("light")) }
    }

    @Test fun everyExamDrawingPaintsAndItsHandleGivesBackTheValue() = inks { inks ->
        val done = mutableSetOf<String>()
        (1L..60L).flatMap { LiveExam.mixed(it, 15, 0).tasks }.forEach { t ->
            val k = t.knob ?: return@forEach
            val d = waterDrawings.getValue(t.drawing)
            val size = Size(656f, 656f / d.aspect)
            for (i in 0..20) {
                val value = k.snap(k.min + (k.max - k.min) * i / 20)
                val v = t.values + (k.id to value)
                assertEquals("${t.template} drags its own value", k.id, d.dragged(v))
                val at = d.grip(v, size)!!
                assertTrue("${t.template} at $value: $at is on the drawing", at.x in 0f..size.width && at.y in 0f..size.height)
                assertTrue(d.holds(at, v, size, 88f))
                assertEquals("${t.template} at $value", value, d.read(at, v, size), (k.max - k.min) * 0.002 + 1e-6)
            }
            if (done.add(t.template)) {
                paint("exam-${t.template}", d, t.values + (k.id to k.start), inks.getValue("light-exam"))
                paint("exam-${t.template}-dark", d, t.values + (k.id to k.start), inks.getValue("dark-exam"))
                paint("exam-${t.template}-done", d, t.values + (k.id to t.target), inks.getValue("light"))
            }
        }
        assertEquals(14, done.size)
    }

    @Test fun draggingADiagramGivesBackItsValue() = LiveTopics.all.filter { it.knobs.size > 1 }.forEach { topic ->
        val d = waterDrawings.getValue(topic.id)
        val size = Size(656f, 656f / d.aspect)
        val knob = topic.knobs.single { it.id == d.dragged(topic.start) }
        assertEquals("the dragged value is the first slider", topic.knobs.first(), knob)
        for (i in 0..12) {
            val value = knob.snap(knob.min + (knob.max - knob.min) * i / 12)
            val v = topic.start + (knob.id to value)
            assertEquals("${topic.id} at $value", value, knob.snap(d.read(d.grip(v, size)!!, v, size)), knob.step * 1.001)
        }
    }

    @Test fun everyCalculatorHasAPictureOverTheWholeRangeOfItsSliders() = inks { inks ->
        assertEquals(tools.map { it.id }.toSet(), ToolPictures.slides.keys)
        tools.forEach { t ->
            val p = ToolPictures.of(t, result(t).all, formulas)
            assertNotNull(t.id, p)
            assertTrue(t.id, p!!.drawing != null || p.parts.isNotEmpty())
            p.drawing?.let { d -> for (ink in listOf("light", "dark")) assertTrue(t.id, paint("tool-${t.id}-$ink", d, p.values, inks.getValue(ink)) > 20) }
            ToolPictures.slides.getValue(t.id).forEach { s ->
                val input = t.inputs.single { it.id == s.input }
                assertTrue("${t.id} ${s.input}", input.choices.isEmpty() && s.min >= (input.min ?: s.min) && s.max <= (input.max ?: s.max) && s.min < s.max)
                assertTrue("${t.id} ${s.input} starts inside", input.default in s.min..s.max)
                for (end in listOf(s.min, s.max)) ToolPictures.of(t, result(t, mapOf(s.input to end)).all, formulas)?.let { at ->
                    at.drawing?.let { d -> paint("tool-${t.id}-${s.input}-$end", d, at.values, inks.getValue("light")) }
                }
            }
        }
    }

    /** Bars that claim to be the parts of an answer must add up to it. */
    @Test fun partsAddUpToTheAnswer() {
        val totals = mapOf(
            "duct-fittings" to "dp", "fan-pressure" to "total", "head-closed" to "head", "head-open" to "head", "pool-dehumidifier" to "load", "stair-flow" to "total",
            "room-load" to "total", "refrigerant-charge" to "total", "labor-rate" to "rate",
        )
        totals.forEach { (id, total) ->
            val t = tools.single { it.id == id }
            for (change in listOf(emptyMap(), ToolPictures.slides.getValue(id).associate { it.input to it.max })) {
                val r = result(t, change)
                val p = ToolPictures.of(t, r.all, formulas)!!
                val expected = r.values.getValue(total)
                assertEquals(id, expected, p.parts.sumOf { it.value }, abs(expected) * 1e-6)
            }
        }
        assertEquals(listOf(1.0, 2.0, 4.0, 10.0, 40.0, 0.4), listOf(0.9, 1.2, 4.0, 4.1, 28.0, 0.21).map(ToolPictures::scaleFor))
    }

    @Test fun anExplanationOpensItsDrawingInPlace() {
        rule.setContent { MprTheme { Column(Modifier.verticalScroll(rememberScrollState())) { SeeItLive(LiveTopics.find("tank")!!) } } }
        rule.onNodeWithText("What to notice").assertDoesNotExist()
        rule.onNodeWithText("See it live", substring = true).performClick()
        rule.onNodeWithText("What to notice").performScrollTo().assertExists()
        rule.onNodeWithText("Close the drawing").performScrollTo().performClick()
        rule.onNodeWithText("What to notice").assertDoesNotExist()
    }

    @Test fun everyDiagramCanBePlayedWith() {
        var topic by mutableStateOf(LiveTopics.all.first())
        rule.setContent { MprTheme { Column(Modifier.verticalScroll(rememberScrollState())) { key(topic.id) { TopicPlay(topic) } } } }
        LiveTopics.all.forEach { t ->
            topic = t
            rule.waitForIdle()
            rule.onNodeWithText("What to notice").performScrollTo().assertExists()
            t.knobs.firstOrNull { it.choices.isEmpty() }?.let { k ->
                rule.onNodeWithContentDescription("More: ${k.label}").performScrollTo().performClick()
                rule.onNodeWithText(k.show(k.start + k.step)).assertExists()
            }
        }
        topic = LiveTopics.find("house")!!
        House.parts.forEachIndexed { i, p ->
            rule.onNodeWithContentDescription("${'A' + i}: ${p.name}").performScrollTo().performClick()
            rule.onNodeWithText(p.job).assertExists()
        }
        // Flushing with an open vent keeps the seal; with a blocked one it is gone until it is refilled.
        topic = LiveTopics.find("trap")!!
        rule.onNodeWithText("Flush upstairs").performScrollTo().performClick()
        rule.waitUntil(20_000) { runCatching { rule.onNodeWithText("Flush upstairs").assertIsEnabled() }.isSuccess }
        rule.onNodeWithText("The water seal is in place. Sewer air stays out.").assertExists()
        rule.onNodeWithText("Blocked").performScrollTo().performClick()
        rule.onNodeWithText("Flush upstairs").performScrollTo().performClick()
        rule.waitUntil(20_000) { runCatching { rule.onNodeWithText("The water seal is gone. Sewer air can now enter the room.").assertExists() }.isSuccess }
        rule.onNodeWithText("Flush upstairs").assertIsNotEnabled()
        rule.onNodeWithText("Refill the trap").performScrollTo().performClick()
        rule.onNodeWithText("The water seal is in place. Sewer air stays out.").assertExists()
    }
}
