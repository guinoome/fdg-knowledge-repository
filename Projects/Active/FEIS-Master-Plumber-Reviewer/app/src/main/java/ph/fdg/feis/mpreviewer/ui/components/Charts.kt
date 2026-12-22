package ph.fdg.feis.mpreviewer.ui.components

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import ph.fdg.feis.mpreviewer.ui.theme.LocalStatusColors

/*
 * Charts follow the dataviz method: one accent hue on a lighter track of the same hue,
 * recessive hairline grids, a dashed reference line in the secondary text color that
 * carries its own name and number, and every value also written as text (the rows are
 * the table view; nothing is readable only by color or only on touch).
 */

private val BarThickness = 12.dp
private val BarRadius = 4.dp

/**
 * One row of a meter list: name, figure, then the bar below it (the narrow-screen layout).
 * [passMark] draws a dashed tick; rows under it also say so in words, with an icon.
 */
@Composable
fun MeterRow(name: String, correct: Int, total: Int, passMark: Int?, modifier: Modifier = Modifier) {
    val fraction = if (total == 0) 0f else correct.toFloat() / total
    val percent = fraction * 100
    val below = passMark != null && total > 0 && percent < passMark
    val scheme = MaterialTheme.colorScheme
    val summary = "$name: $correct of $total correct, ${formatPercent(percent.toDouble())}" + if (below) ", below the practice pass mark" else ""
    Column(modifier.fillMaxWidth().clearAndSetSemantics { contentDescription = summary }, verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(verticalAlignment = Alignment.Bottom) {
            Text(name, style = MaterialTheme.typography.bodyLarge, modifier = Modifier.weight(1f))
            Text("$correct/$total \u00b7 ${formatPercent(percent.toDouble())}", style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
        }
        val fill = scheme.primary
        val track = scheme.primaryContainer
        val ref = scheme.onSurfaceVariant
        val surface = scheme.surface
        Canvas(Modifier.fillMaxWidth().height(20.dp)) {
            val barTop = (size.height - BarThickness.toPx()) / 2
            val barSize = Size(size.width, BarThickness.toPx())
            drawRoundedEndBar(track, Offset(0f, barTop), barSize, BarRadius.toPx(), roundStart = true)
            if (fraction > 0f) {
                drawRoundedEndBar(fill, Offset(0f, barTop), Size(size.width * fraction, BarThickness.toPx()), BarRadius.toPx(), roundStart = false)
            }
            if (passMark != null) {
                val x = size.width * passMark / 100f
                // Surface halo first, so the dashed tick stays legible where it crosses the fill.
                drawLine(surface, Offset(x, 0f), Offset(x, size.height), strokeWidth = 4.5.dp.toPx())
                drawLine(ref, Offset(x, 0f), Offset(x, size.height), strokeWidth = 1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(6f, 4f)))
            }
        }
        if (below) {
            val status = LocalStatusColors.current
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(Icons.Filled.Warning, contentDescription = null, tint = status.caution, modifier = Modifier.padding(end = 4.dp).size(16.dp))
                Text("Below the practice pass mark", style = MaterialTheme.typography.bodySmall, color = scheme.onSurfaceVariant)
            }
        }
    }
}

/** Legend line for the reference tick, so its name and number are always written out. */
@Composable
fun PassMarkKey(passMark: Int, modifier: Modifier = Modifier) {
    val ref = MaterialTheme.colorScheme.onSurfaceVariant
    Row(modifier, verticalAlignment = Alignment.CenterVertically) {
        Canvas(Modifier.padding(end = 8.dp).size(width = 24.dp, height = 12.dp)) {
            drawLine(ref, Offset(0f, size.height / 2), Offset(size.width, size.height / 2), strokeWidth = 1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(6f, 4f)))
        }
        Text("Practice pass mark $passMark% (a practice setting, not the official rule)", style = MaterialTheme.typography.bodySmall, color = ref)
    }
}

/** Bar with a 4dp rounded data end, square at the baseline (left). */
private fun DrawScope.drawRoundedEndBar(color: androidx.compose.ui.graphics.Color, topLeft: Offset, size: Size, radius: Float, roundStart: Boolean) {
    if (size.width <= 0f) return
    val r = minOf(radius, size.width / 2, size.height / 2)
    val path = Path().apply {
        addRoundRect(
            androidx.compose.ui.geometry.RoundRect(
                left = topLeft.x, top = topLeft.y, right = topLeft.x + size.width, bottom = topLeft.y + size.height,
                topLeftCornerRadius = if (roundStart) CornerRadius(r) else CornerRadius.Zero,
                bottomLeftCornerRadius = if (roundStart) CornerRadius(r) else CornerRadius.Zero,
                topRightCornerRadius = CornerRadius(r),
                bottomRightCornerRadius = CornerRadius(r),
            ),
        )
    }
    drawPath(path, color)
}

/**
 * Score over time, one series, 0-100%. A 2dp line with 8dp end dots, hairline gridlines at
 * 0/50/100, and the pass mark as a dashed reference line named at its end. Only the latest
 * point is labeled; the list below the chart carries every value.
 */
@Composable
fun ScoreTrend(scores: List<Double>, passMark: Int, modifier: Modifier = Modifier, height: Dp = 160.dp) {
    if (scores.size < 2) return
    val scheme = MaterialTheme.colorScheme
    val line = scheme.primary
    val grid = scheme.outlineVariant
    val ref = scheme.onSurfaceVariant
    val surface = scheme.surface
    val first = scores.first()
    val last = scores.last()
    val description = "Score trend over your last ${scores.size} exams, from ${formatPercent(first)} to ${formatPercent(last)}. " +
        "Practice pass mark $passMark%. ${scores.count { it >= passMark }} of ${scores.size} at or above it."
    Column(modifier.semantics { contentDescription = description }) {
        Row(Modifier.fillMaxWidth()) {
            Column(Modifier.height(height).padding(end = 6.dp), verticalArrangement = Arrangement.SpaceBetween) {
                listOf("100%", "50%", "0%").forEach { Text(it, style = MaterialTheme.typography.labelSmall.copy(fontSize = 11.sp), color = ref) }
            }
            Canvas(Modifier.weight(1f).height(height)) {
                val pad = 6.dp.toPx()
                val h = size.height - 2 * pad
                val w = size.width - 2 * pad
                fun y(v: Double) = pad + h * (1f - (v / 100.0).toFloat().coerceIn(0f, 1f))
                fun x(i: Int) = pad + w * i / (scores.size - 1).toFloat()
                listOf(0.0, 50.0, 100.0).forEach { g -> drawLine(grid, Offset(0f, y(g)), Offset(size.width, y(g)), strokeWidth = 1.dp.toPx()) }
                drawLine(ref, Offset(0f, y(passMark.toDouble())), Offset(size.width, y(passMark.toDouble())), strokeWidth = 1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(6.dp.toPx(), 4.dp.toPx())))
                val path = Path().apply {
                    scores.forEachIndexed { i, v -> if (i == 0) moveTo(x(i), y(v)) else lineTo(x(i), y(v)) }
                }
                drawPath(path, line, style = Stroke(width = 2.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
                scores.forEachIndexed { i, v ->
                    drawCircle(surface, radius = 6.dp.toPx(), center = Offset(x(i), y(v)))
                    drawCircle(line, radius = 4.dp.toPx(), center = Offset(x(i), y(v)))
                }
            }
        }
        Row(Modifier.fillMaxWidth().padding(top = 4.dp)) {
            Text("Oldest", style = MaterialTheme.typography.labelSmall, color = ref, modifier = Modifier.weight(1f))
            Text("Latest: ${formatPercent(last)}", style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.SemiBold)
        }
        PassMarkKey(passMark, Modifier.padding(top = 4.dp))
    }
}
