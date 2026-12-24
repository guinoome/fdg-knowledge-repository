package ph.fdg.feis.mpreviewer.ui.live

import android.content.Context
import android.provider.Settings
import androidx.compose.animation.core.withInfiniteAnimationFrameNanos
import androidx.compose.material3.MaterialTheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.FloatState
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.Stable
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.remember
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.TextMeasurer
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ph.fdg.feis.mpreviewer.ui.components.pretty
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors
import kotlin.math.PI
import kotlin.math.atan2
import kotlin.math.cos
import kotlin.math.hypot
import kotlin.math.sin

/**
 * The colours and lettering of every drawing, taken from the app's theme, so that the drawings
 * follow light and dark mode.
 *
 * [labels] is off in the small previews. [reveal] is off while an exam task is open: a drawing
 * then shows only what is given, never the values worked out from it.
 */
@Stable
class Ink(
    val water: Color,
    val waterFill: Color,
    val waste: Color,
    val pipe: Color,
    val pipeFill: Color,
    val line: Color,
    val ground: Color,
    val surface: Color,
    val text: Color,
    val quiet: Color,
    val accent: Color,
    val good: Color,
    val bad: Color,
    val lettering: TextStyle,
    val measurer: TextMeasurer?,
    val labels: Boolean = true,
    val reveal: Boolean = true,
)

@Composable
fun rememberInk(labels: Boolean = true, reveal: Boolean = true): Ink {
    val scheme = MaterialTheme.colorScheme
    val status = LocalStatusColors.current
    val measurer = rememberTextMeasurer()
    val scale = LocalDensity.current.fontScale
    // Lettering follows the text size only as far as the drawing has room. Every value is also
    // written below the drawing at the full size.
    val size = 12f * scale.coerceIn(1f, 1.25f) / scale
    return remember(scheme, status, measurer, size, labels, reveal) {
        Ink(
            water = scheme.secondary, waterFill = scheme.secondary.copy(alpha = 0.32f), waste = scheme.tertiary, pipe = scheme.outline, pipeFill = scheme.surfaceContainerHighest,
            line = scheme.outlineVariant, ground = scheme.surfaceVariant, surface = scheme.surface, text = scheme.onSurface, quiet = scheme.onSurfaceVariant,
            accent = scheme.primary, good = status.correct, bad = status.incorrect,
            lettering = TextStyle(fontSize = size.sp, fontWeight = FontWeight.SemiBold), measurer = measurer, labels = labels, reveal = reveal,
        )
    }
}

/** True when the person has turned animations off in the phone's settings. */
fun animationsOff(context: Context): Boolean =
    runCatching { Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f }.getOrDefault(false)

/**
 * Seconds of movement so far. It is read only while drawing, so a moving drawing never rebuilds
 * the screen, and it moves about 30 times a second to spare the battery.
 */
@Composable
fun rememberClock(running: Boolean): FloatState {
    val clock = remember { mutableFloatStateOf(0f) }
    LaunchedEffect(running) {
        if (!running) return@LaunchedEffect
        var last = -1L
        while (true) {
            withInfiniteAnimationFrameNanos { now ->
                if (last < 0) last = now
                val passed = now - last
                if (passed >= 30_000_000L) {
                    clock.floatValue += (passed / 1e9f).coerceAtMost(0.1f)
                    last = now
                }
            }
        }
    }
    return clock
}

/**
 * A drawing on a canvas [aspect] times as wide as it is high. Values come in by name, so the same
 * drawing serves a diagram to play with, an exam task and a calculator.
 */
abstract class Drawing(val aspect: Float = 1.5f) {
    abstract fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink)

    /** Where the part that can be dragged is now, or null when nothing can be dragged. */
    open fun grip(v: Map<String, Double>, size: Size): Offset? = null

    /** The name of the value that dragging changes. */
    open fun dragged(v: Map<String, Double>): String = ""

    /** The value that a finger at [at] stands for. */
    open fun read(at: Offset, v: Map<String, Double>, size: Size): Double = Double.NaN

    /** Whether a finger put down at [at] takes hold of the grip. */
    open fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float): Boolean = grip(v, size)?.let { (it - at).getDistance() <= near } ?: false
}

fun Map<String, Double>.at(id: String, otherwise: Double = 0.0): Double = this[id] ?: otherwise

fun lerp(a: Float, b: Float, f: Float): Float = a + (b - a) * f

fun mix(a: Color, b: Color, f: Float): Color = androidx.compose.ui.graphics.lerp(a, b, f.coerceIn(0f, 1f))

// ---- Lines, pipes and moving water ----

fun pathOf(points: List<Offset>, closed: Boolean = false): Path = Path().apply {
    points.forEachIndexed { i, p -> if (i == 0) moveTo(p.x, p.y) else lineTo(p.x, p.y) }
    if (closed) close()
}

fun DrawScope.stroke(points: List<Offset>, color: Color, width: Float, effect: PathEffect? = null, cap: StrokeCap = StrokeCap.Round) =
    drawPath(pathOf(points), color, style = Stroke(width, cap = cap, join = StrokeJoin.Round, pathEffect = effect))

/** Dots that travel along a line; [moved] is how far they have come, in pixels. */
fun DrawScope.dots(path: Path, color: Color, width: Float, gap: Float, moved: Float) {
    val every = gap.coerceAtLeast(width * 2)
    drawPath(path, color, style = Stroke(width, cap = StrokeCap.Round, join = StrokeJoin.Round, pathEffect = PathEffect.dashPathEffect(floatArrayOf(0.1f, every), -(moved % (every + 0.1f)))))
}

/** A pipe with something moving in it. */
fun DrawScope.pipe(points: List<Offset>, width: Float, ink: Ink, moved: Float, flow: Color = ink.water, full: Boolean = true, flowing: Boolean = true) {
    val path = pathOf(points)
    drawPath(path, ink.pipe, style = Stroke(width, cap = StrokeCap.Butt, join = StrokeJoin.Round))
    drawPath(path, ink.surface, style = Stroke(width * 0.72f, cap = StrokeCap.Butt, join = StrokeJoin.Round))
    if (full) drawPath(path, flow.copy(alpha = 0.32f), style = Stroke(width * 0.72f, cap = StrokeCap.Butt, join = StrokeJoin.Round))
    if (flowing) dots(path, flow, width * 0.26f, width * 1.5f, moved)
}

/** Water with a gently moving surface at [top]. */
fun DrawScope.water(left: Float, right: Float, top: Float, bottom: Float, ink: Ink, t: Float, color: Color = ink.water) {
    if (bottom <= top) return
    val swell = 1.5.dp.toPx().coerceAtMost((bottom - top) / 3)
    val path = Path().apply {
        moveTo(left, bottom)
        lineTo(left, top)
        val steps = 24
        for (i in 0..steps) {
            val f = i / steps.toFloat()
            lineTo(left + (right - left) * f, top + swell * sin(f * 4 * PI.toFloat() + t * 3f))
        }
        lineTo(right, bottom)
        close()
    }
    drawPath(path, color.copy(alpha = 0.32f))
    drawLine(color, Offset(left, top), Offset(right, top), 1.5.dp.toPx())
}

/** A thin line with a head at the far end, and at both ends when it shows a size. */
fun DrawScope.arrow(from: Offset, to: Offset, color: Color, both: Boolean = false, width: Float = 1.5.dp.toPx()) {
    val length = hypot(to.x - from.x, to.y - from.y)
    drawLine(color, from, to, width)
    if (length < 6.dp.toPx()) return
    val head = 6.dp.toPx().coerceAtMost(length / 2.5f)
    fun tip(at: Offset, angle: Float) {
        for (side in listOf(-0.45f, 0.45f)) drawLine(color, at, Offset(at.x - head * cos(angle + side), at.y - head * sin(angle + side)), width, StrokeCap.Round)
    }
    val angle = atan2(to.y - from.y, to.x - from.x)
    tip(to, angle)
    if (both) tip(from, angle + PI.toFloat())
}

fun DrawScope.dashed(from: Offset, to: Offset, color: Color, width: Float = 1.dp.toPx()) =
    drawLine(color, from, to, width, pathEffect = PathEffect.dashPathEffect(floatArrayOf(5.dp.toPx(), 4.dp.toPx())))

// ---- Lettering ----

/**
 * Words on a plate of the background colour, so they stay readable on top of anything. [ax] and
 * [ay] say which point of the plate sits at [at]: 0 left or top, 0.5 middle, 1 right or bottom.
 * The plate is kept inside the drawing.
 */
fun DrawScope.label(ink: Ink, text: String, at: Offset, ax: Float = 0.5f, ay: Float = 0.5f, color: Color = ink.text, plate: Color = ink.surface.copy(alpha = 0.86f)) {
    val measurer = ink.measurer
    if (!ink.labels || measurer == null || text.isBlank()) return
    val words = measurer.measure(AnnotatedString(pretty(text)), ink.lettering)
    val (padX, padY) = 4.dp.toPx() to 1.dp.toPx()
    val (w, h) = words.size.width + padX * 2 to words.size.height + padY * 2
    val x = (at.x - w * ax).coerceIn(0f, (size.width - w).coerceAtLeast(0f))
    val y = (at.y - h * ay).coerceIn(0f, (size.height - h).coerceAtLeast(0f))
    drawRoundRect(plate, Offset(x, y), Size(w, h), CornerRadius(4.dp.toPx()))
    drawText(words, color, Offset(x + padX, y + padY))
}

// ---- Round meters ----

private const val DIAL_FROM = 150f
private const val DIAL_SWEEP = 240f

private fun dialPoint(centre: Offset, radius: Float, share: Float): Offset {
    val angle = Math.toRadians((DIAL_FROM + DIAL_SWEEP * share).toDouble())
    return Offset(centre.x + radius * cos(angle).toFloat(), centre.y + radius * sin(angle).toFloat())
}

fun dialTip(centre: Offset, radius: Float, value: Double, full: Double): Offset = dialPoint(centre, radius * 0.72f, (value / full).toFloat().coerceIn(0f, 1f))

/** The value a finger at [at] points the needle to. */
fun dialRead(at: Offset, centre: Offset, full: Double): Double {
    val angle = Math.toDegrees(atan2((at.y - centre.y).toDouble(), (at.x - centre.x).toDouble()))
    val turned = (angle - DIAL_FROM + 720) % 360
    return when {
        turned <= DIAL_SWEEP -> turned / DIAL_SWEEP * full
        turned < (DIAL_SWEEP + 360) / 2 -> full // the gap at the bottom goes to the nearer end
        else -> 0.0
    }
}

/** A round meter with its needle, unit and five numbers. The needle is left out when [value] is null. */
fun DrawScope.dial(ink: Ink, centre: Offset, radius: Float, value: Double?, full: Double, unit: String) {
    drawCircle(ink.surface, radius, centre)
    drawCircle(ink.pipe, radius, centre, style = Stroke(2.dp.toPx()))
    for (i in 0..20) {
        val big = i % 5 == 0
        drawLine(if (big) ink.text else ink.quiet, dialPoint(centre, radius * 0.93f, i / 20f), dialPoint(centre, radius * if (big) 0.8f else 0.86f, i / 20f), (if (big) 2.dp else 1.dp).toPx())
    }
    if (ink.labels) {
        val plain = Color.Transparent
        for (i in 0..4) label(ink, ph.fdg.feis.mpreviewer.live.num(full * i / 4), dialPoint(centre, radius * 0.58f, i / 4f), color = ink.quiet, plate = plain)
        label(ink, unit, Offset(centre.x, centre.y + radius * 0.68f), color = ink.quiet, plate = plain)
    }
    if (value != null) drawLine(ink.accent, centre, dialTip(centre, radius, value, full), 3.dp.toPx(), StrokeCap.Round)
    drawCircle(ink.accent, 4.dp.toPx(), centre)
}

// ---- The part to drag ----

/** A handle with a slow pulse, so it is plain that it can be moved. */
fun DrawScope.handle(ink: Ink, at: Offset, t: Float) {
    val pulse = (sin(t * 3f) + 1) / 2
    drawCircle(ink.accent.copy(alpha = 0.22f), (15 + 5 * pulse).dp.toPx(), at)
    drawCircle(ink.surface, 12.dp.toPx(), at)
    drawCircle(ink.accent, 12.dp.toPx(), at, style = Stroke(2.5.dp.toPx()))
    val (a, b) = 5.dp.toPx() to 3.dp.toPx()
    drawPath(pathOf(listOf(Offset(at.x, at.y - a - 1), Offset(at.x - b, at.y - 2), Offset(at.x + b, at.y - 2)), true), ink.accent)
    drawPath(pathOf(listOf(Offset(at.x, at.y + a + 1), Offset(at.x - b, at.y + 2), Offset(at.x + b, at.y + 2)), true), ink.accent)
}

/** Marks where the right answer is: a ring with a check mark. */
fun DrawScope.rightPlace(ink: Ink, at: Offset) {
    drawCircle(ink.surface, 12.dp.toPx(), at)
    drawCircle(ink.good, 12.dp.toPx(), at, style = Stroke(3.dp.toPx()))
    val s = 5.dp.toPx()
    stroke(listOf(Offset(at.x - s, at.y), Offset(at.x - s * 0.25f, at.y + s * 0.75f), Offset(at.x + s, at.y - s * 0.75f)), ink.good, 2.5.dp.toPx())
}

/** An impeller or fan wheel turned by [turn] turns. */
fun DrawScope.wheel(ink: Ink, centre: Offset, radius: Float, turn: Float, blades: Int = 6, color: Color = ink.accent) {
    drawCircle(ink.pipeFill, radius, centre)
    drawCircle(ink.pipe, radius, centre, style = Stroke(2.dp.toPx()))
    for (i in 0 until blades) {
        val a = (turn + i / blades.toFloat()) * 2 * PI.toFloat()
        val path = Path().apply {
            moveTo(centre.x + radius * 0.2f * cos(a), centre.y + radius * 0.2f * sin(a))
            quadraticTo(centre.x + radius * 0.6f * cos(a + 0.1f), centre.y + radius * 0.6f * sin(a + 0.1f), centre.x + radius * 0.86f * cos(a + 0.55f), centre.y + radius * 0.86f * sin(a + 0.55f))
        }
        drawPath(path, color, style = Stroke(radius * 0.16f, cap = StrokeCap.Round))
    }
    drawCircle(color, radius * 0.2f, centre)
}
