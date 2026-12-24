package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import ph.fdg.feis.mpreviewer.live.Dial
import ph.fdg.feis.mpreviewer.live.LiveTopics
import ph.fdg.feis.mpreviewer.live.Water
import ph.fdg.feis.mpreviewer.live.num
import ph.fdg.feis.mpreviewer.live.sig
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tan

/** Every plumbing drawing by name. The names are those of the topics and tasks in the live package. */
val waterDrawings: Map<String, Drawing> = mapOf(
    "slope" to SlopeDrawing, "pressure" to PressureDrawing, "riser" to RiserDrawing, "reducer" to ReducerDrawing, "offset" to OffsetDrawing, "cut" to CutDrawing,
    "tank" to TankDrawing, "pump" to PumpDrawing, "expansion" to ExpansionDrawing, "rain" to RainDrawing, "trap" to TrapDrawing, "house" to HouseDrawing,
)

/** Values: len, and one of slope, fall, or upper with lower. */
object SlopeDrawing : Drawing() {
    private const val FULL = 1000.0 // mm of fall at the bottom of the drawing
    private fun high(s: Size) = Offset(s.width * 0.08f, s.height * 0.36f)
    private fun reach(s: Size) = s.height * 0.5f
    private fun fall(v: Map<String, Double>) = v["fall"] ?: v["lower"]?.let { (v.at("upper") - it) * 1000 } ?: Water.fallMm(v.at("len"), v.at("slope"))

    override fun dragged(v: Map<String, Double>) = if ("fall" in v) "fall" else if ("lower" in v) "lower" else "slope"
    override fun grip(v: Map<String, Double>, size: Size) = Offset(size.width * 0.74f, high(size).y + reach(size) * (fall(v) / FULL).toFloat().coerceIn(0f, 1f))
    override fun read(at: Offset, v: Map<String, Double>, size: Size): Double {
        val fall = ((at.y - high(size).y) / reach(size)).coerceIn(0f, 1f) * FULL
        return when (dragged(v)) { "fall" -> fall; "lower" -> v.at("upper") - fall / 1000; else -> fall / (v.at("len") * 10) }
    }

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val from = high(size)
        val to = grip(v, size)
        val fall = fall(v)
        drawRect(ink.ground, Offset(0f, size.height * 0.2f), Size(size.width, size.height * 0.8f))
        drawLine(ink.pipe, Offset(0f, size.height * 0.2f), Offset(size.width, size.height * 0.2f), 2.dp.toPx())
        dashed(from, Offset(to.x + 14.dp.toPx(), from.y), ink.quiet)
        val steep = (fall / 1000 / v.at("len", 1.0) * 100).coerceIn(0.0, 6.0)
        pipe(listOf(from, to), 16.dp.toPx(), ink, t * (10 + 55 * sqrt(steep)).toFloat().dp.toPx(), ink.waste, flowing = fall > 0)
        val x = to.x + 22.dp.toPx()
        arrow(Offset(x, from.y), Offset(x, to.y), ink.accent, both = true)
        arrow(Offset(from.x, size.height * 0.1f), Offset(to.x, size.height * 0.1f), ink.quiet, both = true)
        label(ink, "${num(v.at("len"))} m", Offset((from.x + to.x) / 2, size.height * 0.1f))
        if ("fall" in v || ink.reveal && "lower" !in v) label(ink, "${num(Math.round(fall).toDouble())} mm", Offset(x + 5.dp.toPx(), (from.y + to.y) / 2), ax = 0f)
        v["slope"]?.let { label(ink, "slope ${num(it)}%", Offset(lerp(from.x, to.x, 0.42f), lerp(from.y, to.y, 0.42f) + 20.dp.toPx())) }
        v["upper"]?.let { label(ink, "${num(it)} m", Offset(from.x, from.y - 18.dp.toPx()), ax = 0f) }
        v["lower"]?.let { label(ink, "${num(it)} m", Offset(to.x, to.y + 24.dp.toPx())) }
    }
}

/** Values: tap, level, and either kpa to set the gauge or want for a fixed reading. */
object PressureDrawing : Drawing() {
    private const val TOP = 44.0 // metres at the top edge
    private fun ground(s: Size) = s.height * 0.9f
    private fun y(m: Double, s: Size) = ground(s) - (m / TOP).toFloat() * s.height * 0.86f
    private fun metre(y: Float, s: Size) = ((ground(s) - y) / (s.height * 0.86f) * TOP).coerceIn(0.0, TOP)
    private fun centre(s: Size) = Offset(s.width * 0.8f, s.height * 0.27f)
    private fun radius(s: Size) = s.height * 0.22f

    override fun dragged(v: Map<String, Double>) = if ("kpa" in v) "kpa" else "level"
    override fun grip(v: Map<String, Double>, size: Size) = v["kpa"]?.let { dialTip(centre(size), radius(size), it, Dial.KPA) } ?: Offset(size.width * 0.28f, y(v.at("level"), size))
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = if ("kpa" in v) dialRead(at, centre(size), Dial.KPA) else metre(at.y, size)
    override fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float) =
        if ("kpa" in v) (at - centre(size)).getDistance() <= radius(size) * 1.15f else super.holds(at, v, size, near)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val w = size.width
        val h = size.height
        val floor = ground(size)
        val level = v.at("level")
        val tap = v.at("tap")
        val head = max(0.0, level - tap)
        val surface = y(level, size)
        val spout = y(tap, size)
        drawRect(ink.ground, Offset(0f, floor), Size(w, h - floor))
        drawLine(ink.pipe, Offset(0f, floor), Offset(w, floor), 2.dp.toPx())
        // The building behind the faucet.
        drawRect(ink.line, Offset(w * 0.56f, h * 0.1f), Size(w * 0.4f, floor - h * 0.1f), style = Stroke(1.5.dp.toPx()))
        // Tank on its stand.
        val (left, right) = w * 0.08f to w * 0.28f
        val bottom = min(floor, surface + h * 0.1f)
        for (x in listOf(left + w * 0.02f, right - w * 0.02f)) drawLine(ink.pipe, Offset(x, bottom), Offset(x, floor), 3.dp.toPx())
        val feed = listOf(Offset(w * 0.18f, bottom), Offset(w * 0.18f, h * 0.95f), Offset(w * 0.48f, h * 0.95f), Offset(w * 0.48f, spout), Offset(w * 0.58f, spout))
        val speed = 14f + 10f * sqrt(head).toFloat()
        pipe(feed, 9.dp.toPx(), ink, t * speed.dp.toPx(), flowing = head > 0)
        drawRect(ink.surface, Offset(left, surface - h * 0.04f), Size(right - left, bottom - surface + h * 0.04f))
        water(left, right, surface, bottom, ink, t)
        drawRect(ink.pipe, Offset(left, surface - h * 0.04f), Size(right - left, bottom - surface + h * 0.04f), style = Stroke(2.5.dp.toPx()))
        // The jet: the faster the water, the farther it lands.
        if (head > 0) {
            val nose = Offset(w * 0.585f, spout)
            val far = min(w * 0.3f, w * 0.05f * sqrt(head).toFloat())
            val jet = Path().apply { moveTo(nose.x, nose.y); quadraticTo(nose.x + far * 0.75f, nose.y, nose.x + far, floor) }
            drawPath(jet, ink.water.copy(alpha = 0.35f), style = Stroke(4.dp.toPx(), cap = StrokeCap.Round))
            dots(jet, ink.water, 3.dp.toPx(), 11.dp.toPx(), t * (speed * 2.2f).dp.toPx())
        }
        val shown = v["kpa"] ?: v["want"] ?: if (ink.reveal) Water.kpa(head) else null
        drawLine(ink.line, Offset(w * 0.58f, spout), Offset(centre(size).x, centre(size).y + radius(size)), 1.5.dp.toPx())
        dial(ink, centre(size), radius(size), shown, Dial.KPA, "kPa")
        val x = w * 0.39f
        dashed(Offset(right, surface), Offset(x + 6.dp.toPx(), surface), ink.quiet)
        dashed(Offset(x - 6.dp.toPx(), spout), Offset(w * 0.48f, spout), ink.quiet)
        if (head > 0) arrow(Offset(x, spout), Offset(x, surface), ink.accent, both = true)
        if (ink.reveal) {
            if (head > 0) label(ink, "${num(head)} m", Offset(x, (spout + surface) / 2))
            else label(ink, "no water reaches the faucet", Offset(w * 0.36f, spout - 14.dp.toPx()))
        }
        label(ink, "level ${num(level)} m", Offset(left, surface - h * 0.05f), ax = 0f, ay = 1f)
        label(ink, "faucet ${num(tap)} m", Offset(w * 0.6f, min(spout + 4.dp.toPx(), floor)), ax = 0f, ay = 0f)
        v["want"]?.let { label(ink, "must read ${num(it)} kPa", Offset(centre(size).x, centre(size).y + radius(size) + 4.dp.toPx()), ay = 0f) }
    }
}

/** Values: h, need, loss and kpa, the reading of the gauge at the foot. */
object RiserDrawing : Drawing() {
    private fun centre(s: Size) = Offset(s.width * 0.74f, s.height * 0.62f)
    private fun radius(s: Size) = s.height * 0.27f
    override fun dragged(v: Map<String, Double>) = "kpa"
    override fun grip(v: Map<String, Double>, size: Size) = dialTip(centre(size), radius(size), v.at("kpa"), Dial.KPA)
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = dialRead(at, centre(size), Dial.KPA)
    override fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float) = (at - centre(size)).getDistance() <= radius(size) * 1.15f

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val floor = h * 0.9f
        val top = floor - (v.at("h") / 24).toFloat() * h * 0.76f
        val foot = h * 0.82f
        drawRect(ink.ground, Offset(0f, floor), Size(w, h - floor))
        drawLine(ink.pipe, Offset(0f, floor), Offset(w, floor), 2.dp.toPx())
        drawRect(ink.line, Offset(w * 0.12f, h * 0.05f), Size(w * 0.3f, floor - h * 0.05f), style = Stroke(1.5.dp.toPx()))
        var storey = floor - h * 0.095f
        while (storey > h * 0.06f) { drawLine(ink.line, Offset(w * 0.12f, storey), Offset(w * 0.42f, storey), 1.dp.toPx()); storey -= h * 0.095f }
        pipe(listOf(Offset(0f, foot), Offset(w * 0.2f, foot), Offset(w * 0.2f, top), Offset(w * 0.32f, top)), 10.dp.toPx(), ink, t * 60.dp.toPx())
        // The shower.
        val head = Offset(w * 0.33f, top)
        drawPath(pathOf(listOf(head, Offset(head.x - 8.dp.toPx(), head.y + 8.dp.toPx()), Offset(head.x + 8.dp.toPx(), head.y + 8.dp.toPx())), true), ink.pipe)
        for (i in -2..2) {
            val spray = pathOf(listOf(Offset(head.x + i * 3.dp.toPx(), head.y + 10.dp.toPx()), Offset(head.x + i * 6.dp.toPx(), head.y + 34.dp.toPx())))
            dots(spray, ink.water, 2.dp.toPx(), 7.dp.toPx(), t * 70.dp.toPx() + i * 5)
        }
        drawLine(ink.pipe, Offset(w * 0.2f, foot), Offset(centre(size).x - radius(size), foot), 3.dp.toPx())
        dial(ink, centre(size), radius(size), v.at("kpa"), Dial.KPA, "kPa")
        val x = w * 0.07f
        arrow(Offset(x, foot), Offset(x, top), ink.accent, both = true)
        label(ink, "${num(v.at("h"))} m", Offset(x, (foot + top) / 2))
        label(ink, "shower needs ${num(v.at("need"))} kPa", Offset(w * 0.44f, min(max(top, h * 0.06f), h * 0.24f)), ax = 0f)
        label(ink, "friction ${num(v.at("loss"))} kPa", Offset(w * 0.24f, foot - h * 0.12f), ax = 0f)
    }
}

/** Values: d1, d2 and either q or v1; speed turns the needle. */
object ReducerDrawing : Drawing() {
    private const val WIDEST = 150.0
    private fun middle(s: Size) = s.height * 0.64f
    private fun half(d: Double, s: Size) = (d / WIDEST).toFloat() * s.height * 0.23f
    private fun centre(s: Size) = Offset(s.width * 0.78f, s.height * 0.2f)
    private fun radius(s: Size) = s.height * 0.185f

    override fun dragged(v: Map<String, Double>) = if ("speed" in v) "speed" else "d2"
    override fun grip(v: Map<String, Double>, size: Size) = v["speed"]?.let { dialTip(centre(size), radius(size), it, Dial.SPEED) } ?: Offset(size.width * 0.86f, middle(size) - half(v.at("d2"), size))
    override fun read(at: Offset, v: Map<String, Double>, size: Size) =
        if ("speed" in v) dialRead(at, centre(size), Dial.SPEED) else ((middle(size) - at.y) / (size.height * 0.23f)).coerceIn(0f, 1f) * WIDEST
    override fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float) =
        if ("speed" in v) (at - centre(size)).getDistance() <= radius(size) * 1.15f else super.holds(at, v, size, near)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val (d1, d2) = v.at("d1") to v.at("d2")
        val v1 = v["v1"] ?: Water.speed(v.at("q"), d1)
        val v2 = v1 * (d1 / d2) * (d1 / d2)
        val y = middle(size)
        val (a, b) = half(d1, size) to half(d2, size)
        val (x1, x2) = w * 0.44f to w * 0.54f
        val shape = pathOf(listOf(Offset(0f, y - a), Offset(x1, y - a), Offset(x2, y - b), Offset(w, y - b), Offset(w, y + b), Offset(x2, y + b), Offset(x1, y + a), Offset(0f, y + a)), true)
        drawPath(shape, ink.surface)
        drawPath(shape, ink.water.copy(alpha = 0.26f))
        // Lines of dots. Where the water runs faster the dots are farther apart, as in the pipe.
        val lines = 5
        val gap = 13.dp.toPx()
        val go = 26.dp.toPx()
        val faster = (v2 / v1).toFloat()
        for (i in 0 until lines) {
            val f = (i - (lines - 1) / 2f) / (lines / 2f) * 0.8f
            val lag = (i * 0.37f % 1f) * gap
            dots(pathOf(listOf(Offset(0f, y + a * f), Offset(x1, y + a * f))), ink.water, 3.5.dp.toPx(), gap, t * go * v1.toFloat() + lag)
            dots(pathOf(listOf(Offset(x1, y + a * f), Offset(x2, y + b * f), Offset(w, y + b * f))), ink.water, 3.5.dp.toPx(), (gap * faster).coerceIn(8.dp.toPx(), w), t * go * v2.toFloat() + lag * faster)
        }
        stroke(listOf(Offset(0f, y - a), Offset(x1, y - a), Offset(x2, y - b), Offset(w, y - b)), ink.pipe, 3.dp.toPx())
        stroke(listOf(Offset(0f, y + a), Offset(x1, y + a), Offset(x2, y + b), Offset(w, y + b)), ink.pipe, 3.dp.toPx())
        dial(ink, centre(size), radius(size), v["speed"] ?: if (ink.reveal) v2 else null, Dial.SPEED, "m/s")
        val same = d1 == d2 && "speed" in v
        val left = if ("v1" in v || ink.reveal) "${sig(v1)} m/s" else "${num(v.at("q"))} L/s"
        label(ink, "${num(d1)} mm, $left", Offset(w * 0.02f, h * 0.95f), ax = 0f)
        if (!same) label(ink, "${num(d2)} mm" + if (ink.reveal) ", ${sig(v2)} m/s" else "", Offset(w * 0.98f, h * 0.95f), ax = 1f)
    }
}

/** Values: offset and angle. */
object OffsetDrawing : Drawing() {
    private const val FULL = 1000.0
    private fun scale(s: Size) = s.height * 0.46f / FULL.toFloat()
    private fun low(s: Size) = s.height * 0.78f
    private fun bend(v: Map<String, Double>, s: Size): Pair<Offset, Offset> {
        val up = v.at("offset").toFloat() * scale(s)
        val along = Water.run(v.at("offset"), v.at("angle", 45.0)).toFloat() * scale(s)
        val x = (s.width - along) / 2
        return Offset(x, low(s)) to Offset(x + along, low(s) - up)
    }

    override fun dragged(v: Map<String, Double>) = "offset"
    override fun grip(v: Map<String, Double>, size: Size) = Offset(size.width * 0.93f, low(size) - v.at("offset").toFloat() * scale(size))
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = ((low(size) - at.y) / scale(size)).toDouble().coerceIn(0.0, FULL)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val (a, b) = bend(v, size)
        dashed(a, Offset(w * 0.99f, a.y), ink.quiet)
        val wide = 14.dp.toPx()
        pipe(listOf(Offset(0f, a.y), a, b, Offset(w, b.y)), wide, ink, t * 42.dp.toPx())
        drawLine(ink.accent, a, b, 3.dp.toPx())
        for (p in listOf(a, b)) { drawCircle(ink.surface, wide * 0.42f, p); drawCircle(ink.accent, wide * 0.42f, p, style = Stroke(2.dp.toPx())) }
        // The angle, measured from the straight run.
        val r = 34.dp.toPx()
        drawArc(ink.accent, 0f, -v.at("angle", 45.0).toFloat(), false, Offset(a.x - r, a.y - r), Size(r * 2, r * 2), style = Stroke(1.5.dp.toPx()))
        label(ink, "${num(v.at("angle", 45.0))}\u00b0", Offset(a.x + r - 6.dp.toPx(), a.y + 3.dp.toPx()), ax = 0f, ay = 0f)
        val x = w * 0.86f
        arrow(Offset(x, a.y), Offset(x, b.y), ink.accent, both = true)
        label(ink, "${num(v.at("offset"))} mm", Offset(x, if (a.y - b.y > 60.dp.toPx()) (a.y + b.y) / 2 else a.y + 14.dp.toPx()))
        val travel = Water.travel(v.at("offset"), v.at("angle", 45.0))
        label(ink, "travel ${sig(travel, 4)} mm", Offset((a.x + b.x) / 2 - 10.dp.toPx(), (a.y + b.y) / 2 - 10.dp.toPx()), ax = 1f, ay = 1f)
        arrow(Offset(a.x, h * 0.92f), Offset(b.x, h * 0.92f), ink.quiet, both = true)
        label(ink, "run ${sig(Water.run(v.at("offset"), v.at("angle", 45.0)), 4)} mm", Offset((a.x + b.x) / 2, h * 0.92f))
    }
}

/** A pipe on a measuring tape. Values: offset, angle and travel, where the mark is. */
object CutDrawing : Drawing() {
    private const val FULL = 1800.0
    private fun x(mm: Double, s: Size) = s.width * (0.06f + 0.88f * (mm / FULL).toFloat())
    override fun dragged(v: Map<String, Double>) = "travel"
    override fun grip(v: Map<String, Double>, size: Size) = Offset(x(v.at("travel"), size), size.height * 0.62f)
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = ((at.x / size.width - 0.06f) / 0.88f).coerceIn(0f, 1f) * FULL

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        // The sketch on the wall always has the same shape, so it gives nothing away.
        val (a, b) = Offset(w * 0.4f, h * 0.36f) to Offset(w * 0.6f, h * 0.1f)
        pipe(listOf(Offset(w * 0.12f, a.y), a, b, Offset(w * 0.88f, b.y)), 9.dp.toPx(), ink, 0f, flowing = false, full = false)
        dashed(a, Offset(w * 0.86f, a.y), ink.quiet)
        arrow(Offset(w * 0.8f, a.y), Offset(w * 0.8f, b.y), ink.accent, both = true)
        label(ink, "${num(v.at("offset"))} mm", Offset(w * 0.8f, (a.y + b.y) / 2))
        label(ink, "${num(v.at("angle"))}\u00b0", Offset(a.x + 20.dp.toPx(), a.y - 3.dp.toPx()), ax = 0f, ay = 1f)
        label(ink, "travel ?", Offset((a.x + b.x) / 2 - 8.dp.toPx(), (a.y + b.y) / 2 - 4.dp.toPx()), ax = 1f)
        // The pipe, its marked part, and the tape.
        val (top, tall) = h * 0.55f to h * 0.14f
        val mark = x(v.at("travel"), size)
        val from = x(0.0, size)
        drawRect(ink.pipeFill, Offset(from, top), Size(x(FULL, size) - from, tall))
        drawRect(ink.accent.copy(alpha = 0.3f), Offset(from, top), Size(mark - from, tall))
        drawRect(ink.pipe, Offset(from, top), Size(x(FULL, size) - from, tall), style = Stroke(2.dp.toPx()))
        val tape = h * 0.75f
        drawRect(ink.waste.copy(alpha = 0.22f), Offset(from, tape), Size(x(FULL, size) - from, h * 0.16f))
        for (mm in 0..FULL.toInt() step 50) {
            val big = mm % 500 == 0
            val at = x(mm.toDouble(), size)
            drawLine(ink.text, Offset(at, tape), Offset(at, tape + h * if (big) 0.075f else if (mm % 100 == 0) 0.05f else 0.03f), (if (big) 1.5.dp else 1.dp).toPx())
            if (big) label(ink, num(mm.toDouble()), Offset(at, tape + h * 0.12f), plate = androidx.compose.ui.graphics.Color.Transparent)
        }
        drawLine(ink.accent, Offset(mark, top - 6.dp.toPx()), Offset(mark, tape + h * 0.05f), 2.5.dp.toPx())
        label(ink, "${num(v.at("travel"))} mm", Offset(mark, top - 8.dp.toPx()), ay = 1f)
    }
}

/** Values: l, w, round, depth, and q for the water coming in. */
object TankDrawing : Drawing() {
    private const val DEEP = 3.0
    private fun floor(s: Size) = s.height * 0.88f
    private fun tall(s: Size) = s.height * 0.66f
    private fun sides(v: Map<String, Double>, s: Size): Pair<Float, Float> {
        val wide = s.width * (0.14f + 0.1f * v.at("l").toFloat())
        val middle = s.width * 0.42f
        return middle - wide / 2 to middle + wide / 2
    }

    override fun dragged(v: Map<String, Double>) = "depth"
    override fun grip(v: Map<String, Double>, size: Size) = Offset(sides(v, size).second, floor(size) - (v.at("depth") / DEEP).toFloat() * tall(size))
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = ((floor(size) - at.y) / tall(size)).coerceIn(0f, 1f) * DEEP

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val round = v.at("round") == 1.0
        val (left, right) = sides(v, size)
        val floor = floor(size)
        val rim = floor - tall(size)
        val surface = floor - (v.at("depth") / DEEP).toFloat() * tall(size)
        drawRect(ink.ground, Offset(0f, floor), Size(w, h - floor))
        val back = if (round) 0f else v.at("w").toFloat() / 3 * w * 0.12f
        val rise = back * 0.55f
        val bulge = if (round) (right - left) * 0.09f else 0f
        // Water first, then the glass around it.
        if (surface < floor) {
            if (round) {
                val body = Path().apply {
                    moveTo(left, surface)
                    lineTo(left, floor)
                    arcTo(Rect(left, floor - bulge, right, floor + bulge), 180f, -180f, false)
                    lineTo(right, surface)
                    close()
                }
                drawPath(body, ink.waterFill)
                drawOval(ink.water.copy(alpha = 0.45f), Offset(left, surface - bulge), Size(right - left, bulge * 2))
                drawOval(ink.water, Offset(left, surface - bulge), Size(right - left, bulge * 2), style = Stroke(1.5.dp.toPx()))
            } else {
                water(left, right, surface, floor, ink, t)
                drawPath(pathOf(listOf(Offset(left, surface), Offset(left + back, surface - rise), Offset(right + back, surface - rise), Offset(right, surface)), true), ink.water.copy(alpha = 0.45f))
                drawPath(pathOf(listOf(Offset(right, surface), Offset(right + back, surface - rise), Offset(right + back, floor - rise), Offset(right, floor)), true), ink.water.copy(alpha = 0.22f))
            }
        }
        val glass = 2.5.dp.toPx()
        if (round) {
            drawOval(ink.pipe, Offset(left, rim - bulge), Size(right - left, bulge * 2), style = Stroke(glass))
            drawLine(ink.pipe, Offset(left, rim), Offset(left, floor), glass)
            drawLine(ink.pipe, Offset(right, rim), Offset(right, floor), glass)
            drawArc(ink.pipe, 0f, 180f, false, Offset(left, floor - bulge), Size(right - left, bulge * 2), style = Stroke(glass))
        } else {
            stroke(listOf(Offset(left, rim), Offset(left, floor), Offset(right, floor), Offset(right, rim), Offset(left, rim), Offset(left + back, rim - rise), Offset(right + back, rim - rise), Offset(right, rim)), ink.pipe, glass)
            stroke(listOf(Offset(right + back, rim - rise), Offset(right + back, floor - rise), Offset(right, floor)), ink.pipe, glass)
        }
        // Water coming in.
        val x = lerp(left, right, 0.3f)
        pipe(listOf(Offset(0f, h * 0.08f), Offset(x, h * 0.08f), Offset(x, h * 0.15f)), 9.dp.toPx(), ink, t * 45.dp.toPx())
        dots(pathOf(listOf(Offset(x, h * 0.16f), Offset(x, surface - bulge / 2))), ink.water, 4.dp.toPx(), 9.dp.toPx(), t * 130.dp.toPx())
        val side = left - 12.dp.toPx()
        arrow(Offset(side, floor), Offset(side, surface), ink.accent, both = true)
        label(ink, "${num(v.at("depth"))} m", Offset(side - 3.dp.toPx(), (floor + surface) / 2), ax = 1f)
        label(ink, if (round) "${num(v.at("l"))} m across" else "${num(v.at("l"))} m x ${num(v.at("w"))} m", Offset((left + right) / 2, h * 0.95f))
        if (ink.reveal) label(ink, "${sig(LiveTopics.tankM3(v) * 1000)} L", Offset(max(right + back, w * 0.66f) + 14.dp.toPx(), h * 0.5f), ax = 0f)
    }
}

/** Values: q, head, eff; kw turns the needle or replaces the worked-out power; full and tall set the scales. */
object PumpDrawing : Drawing() {
    private fun centre(s: Size) = Offset(s.width * 0.82f, s.height * 0.34f)
    private fun radius(s: Size) = s.height * 0.24f
    private fun foot(s: Size) = s.height * 0.8f
    private fun reach(s: Size) = s.height * 0.62f
    private fun tall(v: Map<String, Double>) = v.at("tall", 42.0)
    private fun full(v: Map<String, Double>) = v.at("full", Dial.KW)

    override fun dragged(v: Map<String, Double>) = if ("kw" in v) "kw" else "head"
    override fun grip(v: Map<String, Double>, size: Size) = v["kw"]?.let { dialTip(centre(size), radius(size), it, full(v)) } ?: Offset(size.width * 0.58f, foot(size) - (v.at("head") / tall(v)).toFloat().coerceIn(0f, 1f) * reach(size))
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = if ("kw" in v) dialRead(at, centre(size), full(v)) else ((foot(size) - at.y) / reach(size)).coerceIn(0f, 1f) * tall(v)
    override fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float) =
        if ("kw" in v) (at - centre(size)).getDistance() <= radius(size) * 1.15f else super.holds(at, v, size, near)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val foot = foot(size)
        val up = foot - (v.at("head") / tall(v)).toFloat().coerceIn(0f, 1f) * reach(size)
        val moved = t * (28 + 6 * min(12.0, v.at("q", 4.0))).toFloat().dp.toPx()
        drawRect(ink.ground, Offset(0f, h * 0.9f), Size(w, h * 0.1f))
        // The lower tank, the pump and the pipe up.
        val low = Rect(w * 0.02f, h * 0.7f, w * 0.17f, h * 0.9f)
        water(low.left, low.right, h * 0.74f, low.bottom, ink, t)
        stroke(listOf(low.topLeft, low.bottomLeft, low.bottomRight, low.topRight), ink.pipe, 2.5.dp.toPx())
        val pump = Offset(w * 0.27f, foot)
        val riser = w * 0.37f
        pipe(listOf(Offset(low.right - 2, foot), pump), 10.dp.toPx(), ink, moved)
        pipe(listOf(pump, Offset(riser, foot), Offset(riser, up - h * 0.07f), Offset(w * 0.45f, up - h * 0.07f)), 10.dp.toPx(), ink, moved)
        wheel(ink, pump, h * 0.075f, t * 1.1f)
        // The upper tank.
        val (left, right) = w * 0.42f to w * 0.58f
        val bottom = min(up + h * 0.1f, h * 0.9f)
        for (x in listOf(left + 5.dp.toPx(), right - 5.dp.toPx())) drawLine(ink.pipe, Offset(x, bottom), Offset(x, h * 0.9f), 3.dp.toPx())
        drawRect(ink.surface, Offset(left, up - h * 0.03f), Size(right - left, bottom - up + h * 0.03f))
        water(left, right, up, bottom, ink, t)
        stroke(listOf(Offset(left, up - h * 0.03f), Offset(left, bottom), Offset(right, bottom), Offset(right, up - h * 0.03f)), ink.pipe, 2.5.dp.toPx())
        val kw = v["kw"] ?: if (ink.reveal) Water.waterKw(v.at("q"), v.at("head")) / (v.at("eff", 100.0) / 100) else null
        if ("kw" in v || "eff" in v) dial(ink, centre(size), radius(size), kw, full(v), "kW")
        val x = w * 0.32f
        dashed(Offset(x - 5.dp.toPx(), up), Offset(left, up), ink.quiet)
        val above = foot - h * 0.09f
        if (above - up > 10.dp.toPx()) arrow(Offset(x, above), Offset(x, up), ink.accent, both = true)
        label(ink, "${num(v.at("head"))} m", Offset(x, min((foot + up) / 2, above - 12.dp.toPx())), ax = 1f)
        v["q"]?.let { label(ink, "${num(it)} L/s", Offset(pump.x, h * 0.95f)) }
        v["eff"]?.let { label(ink, "pump ${num(it)}%", Offset(w * 0.98f, h * 0.95f), ax = 1f) }
    }
}

/** Values: len, t1, t2, a; grow replaces the worked-out growth. */
object ExpansionDrawing : Drawing() {
    private const val FULL = 46.0
    private fun cold(s: Size) = s.width * 0.6f
    private fun reach(s: Size) = s.width * 0.3f
    private fun grown(v: Map<String, Double>) = v["grow"] ?: Water.growthMm(v.at("a"), v.at("len"), v.at("t1"), v.at("t2"))

    override fun dragged(v: Map<String, Double>) = if ("grow" in v) "grow" else "t2"
    override fun grip(v: Map<String, Double>, size: Size) = Offset(cold(size) + (grown(v) / FULL).toFloat().coerceIn(-0.1f, 1f) * reach(size), size.height * 0.5f)
    override fun read(at: Offset, v: Map<String, Double>, size: Size): Double {
        val mm = ((at.x - cold(size)) / reach(size)).coerceIn(0f, 1f) * FULL
        return if ("grow" in v) mm else v.at("t1") + mm / (v.at("a") * v.at("len") * 1000)
    }

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val (y, thick) = h * 0.5f to h * 0.15f
        val end = grip(v, size).x
        val heat = mix(ink.water, ink.bad, ((v.at("t2") - 25) / 50).toFloat())
        // The wall that holds one end, and the guides the pipe slides in.
        drawRect(ink.ground, Offset(0f, h * 0.2f), Size(w * 0.06f, h * 0.6f))
        for (i in 0..7) drawLine(ink.pipe, Offset(0f, h * (0.24f + 0.075f * i)), Offset(w * 0.06f, h * (0.2f + 0.075f * i)), 1.dp.toPx())
        for (x in listOf(0.24f, 0.44f)) drawRect(ink.ground, Offset(w * x, y - thick * 0.9f), Size(w * 0.03f, thick * 1.8f))
        drawRect(ink.surface, Offset(w * 0.06f, y - thick / 2), Size(end - w * 0.06f, thick))
        drawRect(heat.copy(alpha = 0.4f), Offset(w * 0.06f, y - thick / 2), Size(end - w * 0.06f, thick))
        for (i in -1..1) dots(pathOf(listOf(Offset(w * 0.06f, y + i * thick * 0.27f), Offset(end, y + i * thick * 0.27f))), heat, 3.dp.toPx(), 16.dp.toPx(), t * 40.dp.toPx() + i * 13)
        drawRect(ink.pipe, Offset(w * 0.06f, y - thick / 2), Size(end - w * 0.06f, thick), style = Stroke(2.5.dp.toPx()))
        // Warm air above a hot pipe.
        if (v.at("t2") > 40) for (i in 0..5) {
            val x = w * (0.12f + 0.08f * i)
            val f = (t * 0.5f + i * 0.31f) % 1f
            drawCircle(heat.copy(alpha = 0.35f * (1 - f)), (2 + 3 * f).dp.toPx(), Offset(x + sin(t * 2 + i) * 3.dp.toPx(), y - thick * 0.6f - f * h * 0.16f))
        }
        dashed(Offset(cold(size), h * 0.24f), Offset(cold(size), h * 0.8f), ink.quiet)
        val top = h * 0.27f
        if (abs(end - cold(size)) > 2) arrow(Offset(cold(size), top), Offset(end, top), ink.accent)
        if ("grow" in v || ink.reveal) label(ink, "${sig(grown(v))} mm", Offset(max(end, cold(size)) + 5.dp.toPx(), top), ax = 0f)
        arrow(Offset(w * 0.06f, h * 0.87f), Offset(cold(size), h * 0.87f), ink.quiet, both = true)
        label(ink, "${num(v.at("len"))} m when installed", Offset(w * 0.33f, h * 0.87f))
        label(ink, "${num(v.at("t1"))} \u00b0C to ${num(v.at("t2"))} \u00b0C", Offset(w * 0.02f, h * 0.08f), ax = 0f)
    }
}

/** Values: area, rain; flow turns the needle. */
object RainDrawing : Drawing() {
    private const val WIDE = 500.0
    private fun left(s: Size) = s.width * 0.07f
    private fun edge(area: Double, s: Size) = s.width * (0.24f + 0.32f * (area / WIDE).toFloat())
    private fun centre(s: Size) = Offset(s.width * 0.82f, s.height * 0.3f)
    private fun radius(s: Size) = s.height * 0.23f

    override fun dragged(v: Map<String, Double>) = if ("flow" in v) "flow" else "area"
    override fun grip(v: Map<String, Double>, size: Size) = v["flow"]?.let { dialTip(centre(size), radius(size), it, Dial.FLOW) } ?: Offset(edge(v.at("area"), size), size.height * 0.46f)
    override fun read(at: Offset, v: Map<String, Double>, size: Size) = if ("flow" in v) dialRead(at, centre(size), Dial.FLOW) else ((at.x / size.width - 0.24f) / 0.32f).coerceIn(0f, 1f) * WIDE
    override fun holds(at: Offset, v: Map<String, Double>, size: Size, near: Float) =
        if ("flow" in v) (at - centre(size)).getDistance() <= radius(size) * 1.15f else super.holds(at, v, size, near)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val floor = h * 0.86f
        val (from, to) = Offset(left(size), h * 0.3f) to Offset(edge(v.at("area"), size), h * 0.46f)
        drawRect(ink.ground, Offset(0f, floor), Size(w, h - floor))
        drawRect(ink.surface, Offset(from.x + 8.dp.toPx(), from.y + 6.dp.toPx()), Size(to.x - from.x - 16.dp.toPx(), floor - from.y - 6.dp.toPx()))
        stroke(listOf(Offset(from.x + 8.dp.toPx(), from.y + 6.dp.toPx()), Offset(from.x + 8.dp.toPx(), floor), Offset(to.x - 8.dp.toPx(), floor), Offset(to.x - 8.dp.toPx(), to.y)), ink.line, 2.dp.toPx())
        // More rain, more drops.
        val drops = (8 + v.at("rain") / 140 * 46).toInt()
        for (i in 0 until drops) {
            val f = ((i * 0.6180339f) % 1f)
            val x = lerp(from.x, to.x, f)
            val lands = lerp(from.y, to.y, f)
            val y = ((t * 0.9f + (i * 0.7548777f) % 1f) % 1f) * lands
            drawLine(ink.water, Offset(x, y), Offset(x, min(lands, y + 8.dp.toPx())), 1.5.dp.toPx(), StrokeCap.Round)
        }
        stroke(listOf(from, to), ink.pipe, 7.dp.toPx())
        val q = Water.roofLs(v.at("area"), v.at("rain"))
        dots(pathOf(listOf(Offset(from.x, from.y - 5.dp.toPx()), Offset(to.x, to.y - 5.dp.toPx()))), ink.water, 3.dp.toPx(), 12.dp.toPx(), t * 45.dp.toPx())
        val thick = (7 + min(9.0, q * 0.6)).toFloat().dp.toPx()
        pipe(listOf(Offset(to.x + 7.dp.toPx(), to.y), Offset(to.x + 7.dp.toPx(), h * 0.93f), Offset(w, h * 0.93f)), thick, ink, t * 80.dp.toPx())
        dial(ink, centre(size), radius(size), v["flow"] ?: if (ink.reveal) q else null, Dial.FLOW, "L/s")
        arrow(Offset(from.x, h * 0.64f), Offset(to.x, h * 0.64f), ink.quiet, both = true)
        label(ink, "${num(v.at("area"))} m^2", Offset((from.x + to.x) / 2, h * 0.64f))
        label(ink, "${num(v.at("rain"))} mm/h", Offset(w * 0.02f, h * 0.07f), ax = 0f)
    }
}

/** Values: vent (1 open, 0 blocked), p (how far the flush has come, 0 to 1) and seal (water left in the trap, 0 to 1). */
object TrapDrawing : Drawing(1.25f) {
    /** The seal while the water rushes past: it trembles with an open vent and is pulled out without one. */
    fun seal(vent: Double, p: Double): Double =
        if (vent == 1.0) 1 - 0.07 * sin(PI * p) * abs(sin(p * 22)) else 1 - 0.85 * ((p - 0.2) / 0.5).coerceIn(0.0, 1.0)

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val open = v.at("vent", 1.0) == 1.0
        val p = v.at("p").toFloat()
        val seal = v.at("seal", 1.0).toFloat()
        val rushing = p > 0f && p < 1f
        val stack = w * 0.66f
        // Two rooms, one above the other.
        drawRect(ink.ground, Offset(0f, h * 0.42f), Size(w, h * 0.025f))
        drawRect(ink.ground, Offset(0f, h * 0.9f), Size(w, h * 0.1f))
        val wide = 17.dp.toPx()
        pipe(listOf(Offset(stack, h * 0.05f), Offset(stack, h)), wide, ink, 0f, full = false, flowing = false)
        pipe(listOf(Offset(w * 0.84f, h * 0.36f), Offset(stack, h * 0.4f)), wide * 0.9f, ink, 0f, full = false, flowing = false)
        // The toilet upstairs.
        val seat = Offset(w * 0.86f, h * 0.3f)
        val (cistern, big) = Offset(seat.x + w * 0.03f, seat.y - h * 0.13f) to Size(w * 0.055f, h * 0.14f)
        drawRoundRect(ink.pipeFill, cistern, big, androidx.compose.ui.geometry.CornerRadius(4.dp.toPx()))
        drawRoundRect(ink.pipe, cistern, big, androidx.compose.ui.geometry.CornerRadius(4.dp.toPx()), style = Stroke(2.dp.toPx()))
        drawArc(ink.pipeFill, 0f, 180f, true, Offset(seat.x - w * 0.075f, seat.y - h * 0.065f), Size(w * 0.16f, h * 0.15f))
        drawArc(ink.pipe, 0f, 180f, true, Offset(seat.x - w * 0.075f, seat.y - h * 0.065f), Size(w * 0.16f, h * 0.15f), style = Stroke(2.dp.toPx()))
        // The basin and its trap.
        val (inX, outX) = w * 0.2f to w * 0.33f
        val (weir, low) = h * 0.62f to h * 0.77f
        val trapWide = 15.dp.toPx()
        drawArc(ink.pipeFill, 0f, 180f, true, Offset(w * 0.08f, h * 0.44f), Size(w * 0.24f, h * 0.14f))
        drawArc(ink.pipe, 0f, 180f, true, Offset(w * 0.08f, h * 0.44f), Size(w * 0.24f, h * 0.14f), style = Stroke(2.dp.toPx()))
        val r = (outX - inX) / 2
        fun bend(top: Float) = Path().apply {
            moveTo(inX, top)
            lineTo(inX, low - r)
            arcTo(Rect(inX, low - 2 * r, outX, low), 180f, -180f, false)
            lineTo(outX, max(top, weir))
        }
        val whole = Path().apply {
            addPath(bend(h * 0.57f))
            lineTo(outX, weir)
            lineTo(stack - wide / 2, weir + h * 0.02f)
        }
        drawPath(whole, ink.pipe, style = Stroke(trapWide))
        drawPath(whole, ink.surface, style = Stroke(trapWide * 0.72f))
        // The water seal stands equally high on both sides.
        val level = weir + (1 - seal) * (low - weir) * 0.8f
        val water = Path().apply {
            val from = min(level, low - r)
            moveTo(inX, from); lineTo(inX, low - r)
            arcTo(Rect(inX, low - 2 * r, outX, low), 180f, -180f, false)
            lineTo(outX, from)
        }
        if (level < low - r) drawPath(water, ink.water.copy(alpha = 0.6f), style = Stroke(trapWide * 0.72f))
        else drawArc(ink.water.copy(alpha = 0.6f), 40f, 100f, false, Offset(inX, low - 2 * r), Size(2 * r, 2 * r), style = Stroke(trapWide * 0.72f))
        val lost = seal < 0.5f
        if (lost) { // sewer air finds the way open
            val back = Path().apply { moveTo(stack, weir + h * 0.02f); lineTo(outX, weir); lineTo(outX, low - r); arcTo(Rect(inX, low - 2 * r, outX, low), 0f, 180f, false); lineTo(inX, h * 0.5f); lineTo(w * 0.1f, h * 0.44f) }
            dots(back, ink.bad, 4.dp.toPx(), 13.dp.toPx(), t * 34.dp.toPx())
        }
        // The slug of water falling in the stack.
        if (rushing) {
            val fall = lerp(h * 0.38f, h * 1.05f, ((p - 0.12f) / 0.7f).coerceIn(0f, 1f))
            if (p < 0.2f) dots(pathOf(listOf(Offset(w * 0.84f, h * 0.36f), Offset(stack, h * 0.4f))), ink.waste, 6.dp.toPx(), 12.dp.toPx(), t * 160.dp.toPx())
            drawRoundRect(ink.waste.copy(alpha = 0.85f), Offset(stack - wide * 0.34f, fall - h * 0.12f), Size(wide * 0.68f, h * 0.13f), androidx.compose.ui.geometry.CornerRadius(wide * 0.3f))
            if (open) dots(pathOf(listOf(Offset(stack, 0f), Offset(stack, max(1f, fall - h * 0.14f)))), ink.accent, 4.dp.toPx(), 12.dp.toPx(), t * 130.dp.toPx())
            else dots(Path().apply { moveTo(inX, h * 0.5f); lineTo(inX, low - r); arcTo(Rect(inX, low - 2 * r, outX, low), 180f, -180f, false); lineTo(outX, weir); lineTo(stack, weir + h * 0.02f) }, ink.accent, 4.dp.toPx(), 12.dp.toPx(), t * 110.dp.toPx())
        }
        if (!open) {
            drawRect(ink.bad, Offset(stack - wide * 0.75f, h * 0.025f), Size(wide * 1.5f, h * 0.035f))
            label(ink, "vent blocked", Offset(stack - wide, h * 0.07f), ax = 1f, color = ink.bad)
        } else {
            label(ink, if (rushing) "air comes in here" else "open to the outer air", Offset(stack - wide, h * 0.07f), ax = 1f)
        }
        label(ink, if (lost) "water seal lost" else "water seal", Offset((inX + outX) / 2, low + 12.dp.toPx()), ay = 0f, color = if (lost) ink.bad else ink.text)
        if (lost) label(ink, "sewer air", Offset(w * 0.02f, h * 0.48f), ax = 0f, color = ink.bad)
        label(ink, "stack", Offset(stack + wide, h * 0.7f), ax = 0f)
        // Which way things move, in words, for anyone who cannot tell the colours apart.
        if (rushing && !open) label(ink, "air is pulled through the trap", Offset(w * 0.02f, h * 0.95f), ax = 0f)
    }
}
