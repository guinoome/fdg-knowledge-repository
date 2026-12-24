package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import kotlin.math.sin

/**
 * The cut-away house, on the 100 by 100 square of [ph.fdg.feis.mpreviewer.live.House]. A value
 * named after a fault (noTrap, ventInside, well, beamCut, creek) set to 1 draws that fault.
 */
object HouseDrawing : Drawing(1f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val u = size.width / 100f
        fun p(x: Number, y: Number) = Offset(x.toFloat() * u, y.toFloat() * u)
        fun has(fault: String) = v.at(fault) == 1.0
        val wall = 2.2f * u
        val drain = 3.2f * u
        val moved = t * 13f * u

        // Ground, street and house.
        drawRect(ink.ground, p(0, 66), Size(size.width, size.height - 66 * u))
        drawLine(ink.pipe, p(0, 66), p(100, 66), 0.6f * u)
        drawPath(pathOf(listOf(p(12, 21), p(43, 7), p(74, 21))), ink.pipe, style = Stroke(wall, cap = StrokeCap.Round, join = StrokeJoin.Round))
        drawRect(ink.surface.copy(alpha = 0.6f), p(16, 21), Size(54 * u, 45 * u))
        for (x in listOf(16f, 70f)) drawLine(ink.pipe, p(x, 21), p(x, 66), wall)
        drawLine(ink.pipe, p(16, 21), p(70, 21), 0.7f * u)
        drawLine(ink.pipe, p(16, 42.6f), p(70, 42.6f), 1.3f * u)
        drawLine(ink.pipe, p(16, 66), p(70, 66), 1.6f * u)
        drawRect(ink.waste.copy(alpha = 0.35f), p(17, 43.6f), Size(52 * u, 3.4f * u))
        drawRect(ink.waste, p(17, 43.6f), Size(52 * u, 3.4f * u), style = Stroke(0.4f * u))

        // Clean water: from the street main, through the meter, up to the fixtures.
        val clean = 1.7f * u
        drawCircle(ink.pipe, 3.4f * u, p(4, 80))
        drawCircle(ink.surface, 2.6f * u, p(4, 80))
        drawCircle(ink.water.copy(alpha = 0.5f), 2.6f * u, p(4, 80))
        fun supply(at: List<Offset>) {
            val path = pathOf(at)
            drawPath(path, ink.water.copy(alpha = 0.45f), style = Stroke(clean, cap = StrokeCap.Round, join = StrokeJoin.Round))
            dots(path, ink.water, clean * 0.55f, 3.2f * u, moved)
        }
        supply(listOf(p(4, 76.6f), p(4, 72), p(20, 72), p(20, 23.5f), p(66, 23.5f), p(66, 30)))
        supply(listOf(p(20, 52), p(27, 52)))
        supply(listOf(p(47.5f, 23.5f), p(47.5f, 32)))
        drawRoundRect(ink.surface, p(5.5f, 69.9f), Size(5 * u, 4.2f * u), CornerRadius(u))
        drawRoundRect(ink.water, p(5.5f, 69.9f), Size(5 * u, 4.2f * u), CornerRadius(u), style = Stroke(0.6f * u))
        if (has("well")) {
            val path = pathOf(listOf(p(32, 92), p(32, 78), p(15, 78), p(15, 72)))
            drawPath(path, ink.waste.copy(alpha = 0.5f), style = Stroke(clean, cap = StrokeCap.Round))
            dots(path, ink.waste, clean * 0.6f, 3.2f * u, moved)
            drawRect(ink.pipe, p(27.5f, 88), Size(9 * u, 10 * u), style = Stroke(0.8f * u))
            drawRect(ink.waste.copy(alpha = 0.4f), p(27.5f, 92), Size(9 * u, 6 * u))
            label(ink, "well, failed its water test", p(38.5f, 94), ax = 0f)
        }

        // Waste: the stack, the branches, the building drain and the building sewer.
        fun waste(at: List<Offset>, wide: Float = drain, run: Boolean = true) = pipe(at, wide, ink, moved, ink.waste, full = run, flowing = run)
        waste(listOf(p(52, 38), p(52, 72.8f)))
        waste(listOf(p(43, 42), p(43, 49), p(52, 50.5f)), wide = drain * 0.9f)
        waste(listOf(p(34, 60), p(34, 71.6f)), wide = drain * 0.75f)
        waste(listOf(p(33, 71.5f), p(70, 74)))
        waste(listOf(p(66, 73.6f), p(66, 65)), run = false, wide = drain * 0.85f)
        drawLine(ink.pipe, p(63.6f, 64.6f), p(68.4f, 64.6f), 1.5f * u, StrokeCap.Round)
        val creek = has("creek")
        waste(listOf(p(70, 74), p(91.5f, 77.4f)))
        if (creek) {
            drawPath(pathOf(listOf(p(89, 74), p(92, 84), p(100, 84), p(100, 74)), true), ink.surface)
            val water = Path().apply {
                moveTo(90.6f * u, 79 * u)
                for (i in 0..10) lineTo((90.6f + 0.94f * i) * u, (79 + 0.5f * sin(i * 1.3f + t * 3)) * u)
                lineTo(100 * u, 84 * u); lineTo(92 * u, 84 * u); close()
            }
            drawPath(water, ink.water.copy(alpha = 0.5f))
            dots(pathOf(listOf(p(91.5f, 77.6f), p(94, 81), p(99, 82))), ink.waste, 1.3f * u, 3 * u, moved)
            label(ink, "creek", p(95, 89))
        } else {
            drawCircle(ink.pipe, 5 * u, p(94.6f, 79))
            drawCircle(ink.surface, 4 * u, p(94.6f, 79))
            drawArc(ink.waste.copy(alpha = 0.55f), 0f, 180f, true, p(90.6f, 75), Size(8 * u, 8 * u))
        }

        // Vents carry only air, so they are dashed.
        val air = ink.accent
        fun vent(at: List<Offset>) {
            val path = pathOf(at)
            drawPath(path, ink.surface, style = Stroke(1.8f * u, join = StrokeJoin.Round))
            drawPath(path, air, style = Stroke(1.6f * u, join = StrokeJoin.Round, pathEffect = PathEffect.dashPathEffect(floatArrayOf(2.4f * u, 1.3f * u), t * 2.4f * u)))
        }
        val top = if (has("ventInside")) 16.5f else 3f
        vent(listOf(p(52, top), p(52, 38)))
        vent(listOf(p(34, 60), p(34, 27), p(52, 27)))
        if (has("ventInside")) for (i in 0..4) { // foul air gathers under the roof
            val f = (t * 0.35f + i * 0.23f) % 1f
            drawCircle(ink.bad.copy(alpha = 0.55f * (1 - f)), (0.8f + f * 1.2f) * u, p(52 + (i - 2) * 2.6f * f, 15.8f - f * 4))
        }

        // The cut in the beam and the pipe that runs through it.
        if (has("beamCut")) {
            val cut = listOf(p(28.5f, 43.2f), p(29.2f, 46.2f), p(38.8f, 46.2f), p(39.5f, 43.2f))
            drawPath(pathOf(cut, true), ink.surface)
            stroke(cut, ink.bad, 0.7f * u)
            for (x in listOf(29.4f, 38.6f)) stroke(listOf(p(x, 46.2f), p(x + 0.7f, 46.9f), p(x - 0.2f, 47.5f), p(x + 0.6f, 48.4f)), ink.bad, 0.45f * u) // it cracks at the corners
            vent(listOf(p(34, 41), p(34, 50)))
        }

        kitchen(ink, u, moved, has("noTrap"))
        bathroom(ink, u, moved)
        if (ink.labels) {
            label(ink, "street main", p(1, 87), ax = 0f, color = ink.quiet, plate = Color.Transparent)
        }
    }

    private fun DrawScope.trap(ink: Ink, u: Float, x: Float, y: Float, side: Float, moved: Float) {
        // A bend that stays full of water, from the fixture above to the drain at one side.
        val wide = 2.1f * u
        val r = 1.9f
        val path = Path().apply {
            moveTo(x * u, (y - 3) * u)
            lineTo(x * u, y * u)
            val end = x + side * 2 * r
            arcTo(Rect(minOf(x, end) * u, (y - r) * u, maxOf(x, end) * u, (y + r) * u), if (side > 0) 180f else 0f, if (side > 0) -180f else 180f, false)
            lineTo(end * u, (y - 1.4f) * u)
        }
        drawPath(path, ink.pipe, style = Stroke(wide))
        drawPath(path, ink.surface, style = Stroke(wide * 0.66f))
        drawPath(path, ink.water.copy(alpha = 0.75f), style = Stroke(wide * 0.66f))
        dots(path, ink.waste, wide * 0.3f, 2.6f * u, moved)
    }

    private fun DrawScope.kitchen(ink: Ink, u: Float, moved: Float, noTrap: Boolean) {
        val wide = 2.1f * u
        drawRect(ink.pipeFill, Offset(21.6f * u, 54 * u), Size(11 * u, 1.4f * u))
        drawRoundRect(ink.surface, Offset(24.2f * u, 54 * u), Size(7 * u, 3.6f * u), CornerRadius(u))
        drawRoundRect(ink.pipe, Offset(24.2f * u, 54 * u), Size(7 * u, 3.6f * u), CornerRadius(u), style = Stroke(0.7f * u))
        // Faucet and running water.
        stroke(listOf(Offset(27 * u, 52 * u), Offset(27 * u, 51 * u), Offset(28.6f * u, 51 * u), Offset(28.6f * u, 52 * u)), ink.pipe, 0.9f * u)
        dots(pathOf(listOf(Offset(28.6f * u, 52.2f * u), Offset(28.6f * u, 56 * u))), ink.water, 0.7f * u, 1.7f * u, moved)
        if (noTrap) {
            pipe(listOf(Offset(28 * u, 57.4f * u), Offset(28 * u, 60 * u), Offset(34 * u, 63.6f * u)), wide, ink, moved, ink.waste)
        } else {
            trap(ink, u, 28f, 61f, 1f, moved)
            pipe(listOf(Offset(31.4f * u, 59.7f * u), Offset(34.6f * u, 60.2f * u)), wide, ink, moved, ink.waste)
        }
    }

    private fun DrawScope.bathroom(ink: Ink, u: Float, moved: Float) {
        // Toilet: tank, bowl and seat.
        drawRoundRect(ink.surface, Offset(45.4f * u, 31.6f * u), Size(3.6f * u, 6 * u), CornerRadius(0.6f * u))
        drawRoundRect(ink.pipe, Offset(45.4f * u, 31.6f * u), Size(3.6f * u, 6 * u), CornerRadius(0.6f * u), style = Stroke(0.7f * u))
        val bowl = pathOf(listOf(Offset(38.6f * u, 37 * u), Offset(48.6f * u, 37 * u), Offset(46.4f * u, 41.8f * u), Offset(41.6f * u, 41.8f * u)), true)
        drawPath(bowl, ink.surface)
        drawPath(bowl, ink.pipe, style = Stroke(0.8f * u, join = StrokeJoin.Round))
        drawLine(ink.water, Offset(40.2f * u, 38.9f * u), Offset(45.4f * u, 38.9f * u), 0.9f * u, StrokeCap.Round)
        // Basin and its trap, drained to the stack.
        drawArc(ink.surface, 0f, 180f, true, Offset(60.5f * u, 28.6f * u), Size(7 * u, 5 * u))
        drawArc(ink.pipe, 0f, 180f, true, Offset(60.5f * u, 28.6f * u), Size(7 * u, 5 * u), style = Stroke(0.7f * u))
        pipe(listOf(Offset(60.6f * u, 35.6f * u), Offset(52 * u, 37.4f * u)), 2.1f * u, ink, moved, ink.waste)
        trap(ink, u, 64f, 36.4f, -1f, moved)
    }
}
