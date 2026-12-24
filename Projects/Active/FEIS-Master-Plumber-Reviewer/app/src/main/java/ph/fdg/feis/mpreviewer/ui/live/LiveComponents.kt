package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.drag
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.FilledTonalIconButton
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.FloatState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clipToBounds
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.toSize
import ph.fdg.feis.mpreviewer.live.House
import ph.fdg.feis.mpreviewer.live.Knob
import ph.fdg.feis.mpreviewer.live.Reading
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors

/** Holds whether the drawings of a screen are moving. They start still when the phone has animations off. */
class Motion(val clock: FloatState, val running: Boolean, val toggle: () -> Unit)

@Composable
fun rememberMotion(): Motion {
    val context = LocalContext.current
    var running by rememberSaveable { mutableStateOf(!animationsOff(context)) }
    return Motion(rememberClock(running), running) { running = !running }
}

/** Stands still: for drawings that show one moment. */
val Still: FloatState = mutableFloatStateOf(0f)

/**
 * One drawing. A person can take hold of its grip and drag it; a finger put down anywhere else
 * scrolls the page as usual. [target] marks the right answer once a task has been checked.
 * The sliders below a drawing do everything that dragging does, for those who cannot drag.
 */
@Composable
fun LiveCanvas(
    drawing: Drawing,
    values: Map<String, Double>,
    ink: Ink,
    clock: FloatState,
    description: String,
    modifier: Modifier = Modifier,
    target: Map<String, Double>? = null,
    onDrag: ((String, Double) -> Unit)? = null,
) {
    val now by rememberUpdatedState(values)
    val dragTo by rememberUpdatedState(onDrag)
    val touch = if (onDrag == null) Modifier else Modifier.pointerInput(drawing) {
        awaitEachGesture {
            val down = awaitFirstDown(requireUnconsumed = false)
            val area = size.toSize()
            if (dragTo == null || !drawing.holds(down.position, now, area, 44.dp.toPx())) return@awaitEachGesture
            down.consume()
            drag(down.id) { change ->
                change.consume()
                dragTo?.invoke(drawing.dragged(now), drawing.read(change.position, now, area))
            }
        }
    }
    Canvas(
        modifier.fillMaxWidth().aspectRatio(drawing.aspect).clipToBounds().then(touch).semantics { contentDescription = description },
    ) {
        val t = clock.floatValue
        with(drawing) { paint(values, t, ink) }
        if (target != null) drawing.grip(target, size)?.let { rightPlace(ink, it) }
        if (onDrag != null) drawing.grip(values, size)?.let { handle(ink, it, t) }
    }
}

/** The frame round a drawing, with its pause button. */
@Composable
fun DrawingCard(motion: Motion?, modifier: Modifier = Modifier, note: String? = null, content: @Composable () -> Unit) = Surface(
    color = MaterialTheme.colorScheme.surface,
    border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant),
    shape = RoundedCornerShape(16.dp),
    modifier = modifier.fillMaxWidth(),
) {
    Column {
        content()
        if (motion != null) Row(Modifier.fillMaxWidth().padding(start = 16.dp, end = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            Text(note.orEmpty(), Modifier.weight(1f), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            TextButton(onClick = motion.toggle, modifier = Modifier.heightIn(min = 48.dp)) { Text(if (motion.running) "Pause" else "Play") }
        }
    }
}

/** One value to change: its name and number, a slider, and a button for one step either way. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun KnobControl(knob: Knob, value: Double, enabled: Boolean = true, onChange: (Double) -> Unit) {
    if (knob.choices.isNotEmpty()) {
        Column(Modifier.fillMaxWidth()) {
            Text(knob.label, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                knob.choices.forEach { c -> FilterChip(selected = c.value == value, onClick = { onChange(c.value) }, label = { Text(c.label) }, enabled = enabled, modifier = Modifier.heightIn(min = 48.dp)) }
            }
        }
        return
    }
    val shown = pretty(knob.show(value))
    Column(Modifier.fillMaxWidth()) {
        Row(verticalAlignment = Alignment.Bottom) {
            Text(knob.label, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(shown, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
        }
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Nudge("\u2212", "Less: ${knob.label}", enabled && value > knob.min) { onChange(knob.snap(value - knob.step)) }
            Slider(
                value = value.toFloat().coerceIn(knob.min.toFloat(), knob.max.toFloat()),
                onValueChange = { onChange(knob.snap(it.toDouble())) },
                valueRange = knob.min.toFloat()..knob.max.toFloat(),
                enabled = enabled,
                modifier = Modifier.weight(1f).semantics { contentDescription = knob.label; stateDescription = shown },
            )
            Nudge("+", "More: ${knob.label}", enabled && value < knob.max) { onChange(knob.snap(value + knob.step)) }
        }
    }
}

@Composable
private fun Nudge(sign: String, name: String, enabled: Boolean, onClick: () -> Unit) =
    FilledTonalIconButton(onClick = onClick, enabled = enabled, modifier = Modifier.size(48.dp).semantics { contentDescription = name }) {
        Text(sign, style = MaterialTheme.typography.titleLarge)
    }

@Composable
fun ReadingRows(readings: List<Reading>) {
    readings.filter { it.headline }.forEach { r ->
        Column(Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}) {
            Text(r.label, style = MaterialTheme.typography.bodyMedium)
            Text(pretty(r.text), style = MaterialTheme.typography.headlineSmall, color = MaterialTheme.colorScheme.primary)
        }
    }
    readings.filter { !it.headline }.forEach { r ->
        Row(Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Text(pretty(r.label), Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(pretty(r.text), style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold, textAlign = TextAlign.End)
        }
    }
}

enum class PointMark { NONE, CHOSEN, RIGHT, WRONG }

/**
 * The house with a lettered button beside each of its [points]. The buttons are real buttons on
 * top of the drawing, so they also work with a screen reader. [badge] is what a button shows.
 */
@Composable
fun HouseMap(
    points: List<String>,
    fault: String,
    ink: Ink,
    clock: FloatState,
    description: String,
    mark: (String) -> PointMark,
    badge: (String) -> String,
    say: (String) -> String,
    enabled: Boolean,
    onTap: (String) -> Unit,
) = BoxWithConstraints(Modifier.fillMaxWidth().aspectRatio(1f)) {
    val unit = maxWidth / 100
    LiveCanvas(HouseDrawing, if (fault.isBlank()) emptyMap() else mapOf(fault to 1.0), ink, clock, description)
    val lead = ink.quiet
    Canvas(Modifier.fillMaxSize()) {
        points.map(House::part).forEach { p ->
            val u = size.width / 100
            drawLine(lead, Offset(p.mx * u, p.my * u), Offset(p.ax * u, p.ay * u), 1.dp.toPx())
            drawCircle(lead, 2.dp.toPx(), Offset(p.ax * u, p.ay * u))
        }
    }
    val scheme = MaterialTheme.colorScheme
    val status = LocalStatusColors.current
    points.map(House::part).forEach { p ->
        val state = mark(p.id)
        val (back, front, edge) = when (state) {
            PointMark.NONE -> Triple(scheme.surface, scheme.onSurface, scheme.outline)
            PointMark.CHOSEN -> Triple(scheme.primary, scheme.onPrimary, scheme.primary)
            PointMark.RIGHT -> Triple(status.correctContainer, status.onCorrectContainer, status.correct)
            PointMark.WRONG -> Triple(status.incorrectContainer, status.onIncorrectContainer, status.incorrect)
        }
        Box(
            Modifier.offset(unit * p.mx - 24.dp, unit * p.my - 24.dp).size(48.dp)
                .selectable(selected = state == PointMark.CHOSEN, enabled = enabled, role = Role.Button) { onTap(p.id) }
                .semantics { contentDescription = say(p.id) },
            contentAlignment = Alignment.Center,
        ) {
            Surface(shape = CircleShape, color = back, contentColor = front, border = BorderStroke(2.dp, edge), modifier = Modifier.size(26.dp)) {
                Box(contentAlignment = Alignment.Center) { Text(badge(p.id), style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.Bold) }
            }
        }
    }
}

/** A small number with its name, for the score line of a live exam. */
@Composable
fun Tally(name: String, value: String, modifier: Modifier = Modifier, back: Color = MaterialTheme.colorScheme.surfaceVariant, front: Color = MaterialTheme.colorScheme.onSurfaceVariant) =
    Surface(color = back, contentColor = front, shape = RoundedCornerShape(12.dp), modifier = modifier) {
        Column(Modifier.padding(horizontal = 12.dp, vertical = 6.dp).semantics(mergeDescendants = true) {}, horizontalAlignment = Alignment.CenterHorizontally) {
            Text(value, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            Text(name, style = MaterialTheme.typography.labelMedium)
        }
    }
