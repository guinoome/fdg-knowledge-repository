package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.launch
import ph.fdg.feis.mpreviewer.library.LibTool
import ph.fdg.feis.mpreviewer.library.Values
import ph.fdg.feis.mpreviewer.live.House
import ph.fdg.feis.mpreviewer.live.Knob
import ph.fdg.feis.mpreviewer.live.LiveTopic
import ph.fdg.feis.mpreviewer.ui.components.InfoCard
import ph.fdg.feis.mpreviewer.ui.components.SectionTitle
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors

/** A drawing to play with, its controls, and what the numbers mean. Used on its own screen and inside explanations. */
@Composable
fun TopicPlay(topic: LiveTopic) = Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
    val motion = rememberMotion()
    when (topic.id) {
        "house" -> HouseExplorer(motion)
        "trap" -> TrapPlay(topic, motion)
        else -> KnobPlay(topic, motion)
    }
    InfoCard {
        SectionTitle("What to notice")
        Text(pretty(topic.notice), style = MaterialTheme.typography.bodyLarge)
        Text("Source: ${topic.source}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable
private fun KnobPlay(topic: LiveTopic, motion: Motion) {
    var values by rememberSaveable(topic.id) { mutableStateOf(topic.start) }
    val readings = topic.readings(values)
    val hidden = topic.hidden(values)
    fun set(id: String, v: Double) {
        val knob = topic.knobs.firstOrNull { it.id == id } ?: return
        if (v.isFinite()) values = values + (id to knob.snap(v))
    }
    DrawingCard(motion, note = "Drag the round handle, or use the sliders.") {
        LiveCanvas(
            waterDrawings.getValue(topic.id), values, rememberInk(), motion.clock,
            description = "Drawing. " + readings.joinToString(". ") { "${it.label}: ${it.text}" }, onDrag = ::set,
        )
    }
    InfoCard { ReadingRows(readings) }
    InfoCard { topic.knobs.filter { it.id !in hidden }.forEach { k -> KnobControl(k, values.getValue(k.id)) { set(k.id, it) } } }
    InfoCard {
        SectionTitle("How it is worked out")
        Text(pretty(topic.formula), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.Medium)
        topic.steps(values).forEachIndexed { i, s -> Text("${i + 1}. ${pretty(s)}", style = MaterialTheme.typography.bodyMedium) }
    }
}

@Composable
private fun TrapPlay(topic: LiveTopic, motion: Motion) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val flush = remember { Animatable(0f) }
    var vent by rememberSaveable { mutableStateOf(1.0) }
    var seal by rememberSaveable { mutableStateOf(1.0) }
    val busy = flush.isRunning
    val now = if (busy) minOf(seal, TrapDrawing.seal(vent, flush.value.toDouble())) else seal
    val lost = now < 0.5
    val status = when {
        busy -> "Water is falling down the stack."
        lost -> "The water seal is gone. Sewer air can now enter the room."
        else -> "The water seal is in place. Sewer air stays out."
    }
    DrawingCard(motion) {
        LiveCanvas(TrapDrawing, mapOf("vent" to vent, "p" to if (busy) flush.value.toDouble() else 0.0, "seal" to now), rememberInk(), motion.clock, "Drawing of a basin with its trap, joined to a stack with a vent. $status")
    }
    Text(status, Modifier.semantics { liveRegion = LiveRegionMode.Polite }, style = MaterialTheme.typography.titleMedium, color = if (lost) LocalStatusColors.current.incorrect else MaterialTheme.colorScheme.onSurface)
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Button(
            onClick = {
                scope.launch {
                    flush.snapTo(0f)
                    // With animations off, the result shows at once.
                    if (!animationsOff(context)) flush.animateTo(1f, tween(2600, easing = LinearEasing))
                    if (vent == 0.0) seal = TrapDrawing.seal(0.0, 1.0)
                }
            },
            enabled = !busy && !lost, modifier = Modifier.weight(1f).heightIn(min = 48.dp),
        ) { Text("Flush upstairs") }
        OutlinedButton(onClick = { seal = 1.0 }, enabled = !busy && lost, modifier = Modifier.weight(1f).heightIn(min = 48.dp)) { Text("Refill the trap") }
    }
    InfoCard { topic.knobs.forEach { k -> KnobControl(k, vent, enabled = !busy) { vent = it } } }
}

@Composable
private fun HouseExplorer(motion: Motion) {
    val all = House.parts.map { it.id }
    var chosen by rememberSaveable { mutableStateOf("sinkTrap") }
    DrawingCard(motion, note = "Tap a letter.") {
        HouseMap(
            all, "", rememberInk(), motion.clock, "Cut-away drawing of a house with its water, waste and vent pipes",
            mark = { if (it == chosen) PointMark.CHOSEN else PointMark.NONE }, badge = { House.letter(all, it) },
            say = { "${House.letter(all, it)}: ${House.part(it).name}" }, enabled = true, onTap = { chosen = it },
        )
    }
    val part = House.part(chosen)
    InfoCard(Modifier.semantics { liveRegion = LiveRegionMode.Polite }) {
        Text("${House.letter(all, chosen)}. ${part.name}", style = MaterialTheme.typography.titleLarge)
        Text(part.job, style = MaterialTheme.typography.bodyLarge)
        Text("Source: ${part.source}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

/** Inside an explanation: a button that opens the matching drawing in place, so nobody has to leave the exam. */
@Composable
fun SeeItLive(topic: LiveTopic) {
    var open by rememberSaveable(topic.id) { mutableStateOf(false) }
    OutlinedButton(onClick = { open = !open }, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
        Text(if (open) "Close the drawing" else "See it live: ${topic.title}")
    }
    if (open) TopicPlay(topic)
}

/** The parts of a total as bars, all from one zero line. Each bar has its name and number beside it. */
@Composable
fun PartBars(title: String, parts: List<Part>, unit: String, places: Int) = InfoCard {
    SectionTitle(title)
    val most = parts.maxOf { it.value }.coerceAtLeast(1e-9)
    parts.forEach { p ->
        val text = pretty(Values.show(p.value, places, unit))
        Column(Modifier.fillMaxWidth().padding(vertical = 2.dp).semantics(mergeDescendants = true) { contentDescription = "${p.label}: $text" }) {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text(p.label, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
                Text(text, style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
            }
            Box(Modifier.fillMaxWidth().height(10.dp).clip(RoundedCornerShape(4.dp)).background(MaterialTheme.colorScheme.surfaceVariant)) {
                val share = (p.value / most).toFloat().coerceIn(0f, 1f)
                if (share > 0f) Box(Modifier.fillMaxWidth(share).height(10.dp).clip(RoundedCornerShape(4.dp)).background(MaterialTheme.colorScheme.primary))
            }
        }
    }
}

/**
 * The picture of a calculator with its sliders. [set] writes a value the way typing it would.
 * [current] is false while a typed value needs fixing: the last good picture then stays, faded.
 */
@Composable
fun ToolGraphic(tool: LibTool, picture: ToolPicture?, current: Boolean, value: (String) -> Double, visible: Set<String>, set: (String, Double) -> Unit) {
    if (picture != null) Column(Modifier.alpha(if (current) 1f else 0.4f), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        picture.drawing?.let { d ->
            val motion = rememberMotion()
            DrawingCard(motion, note = picture.words) { LiveCanvas(d, picture.values, rememberInk(), motion.clock, picture.words) }
        }
        if (picture.parts.isNotEmpty()) PartBars(if (picture.drawing == null) picture.words else "In numbers", picture.parts, picture.unit, picture.places)
    }
    val slides = ToolPictures.slides[tool.id].orEmpty().mapNotNull { s -> tool.inputs.firstOrNull { it.id == s.input && it.id in visible }?.let { s to it } }
    if (slides.isNotEmpty()) InfoCard {
        slides.forEach { (s, i) ->
            val knob = Knob(i.id, "Slide: ${i.label.replaceFirstChar(Char::lowercase)}", i.unit, s.min, s.max, s.step, places = s.places)
            KnobControl(knob, value(i.id)) { set(i.id, it) }
        }
    }
}
