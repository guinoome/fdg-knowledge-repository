package ph.fdg.feis.mpreviewer.ui.live

import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Rect
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.unit.dp
import ph.fdg.feis.mpreviewer.library.Formulas
import ph.fdg.feis.mpreviewer.library.LibTool
import ph.fdg.feis.mpreviewer.live.num
import ph.fdg.feis.mpreviewer.live.sig
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.hypot
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/** One piece of a total, shown as a bar. */
class Part(val label: String, val value: Double)

/** What a calculator shows above its fields: a moving [drawing], bars for the [parts] of its answer, or both. */
class ToolPicture(
    val words: String,
    val drawing: Drawing? = null,
    val values: Map<String, Double> = emptyMap(),
    val parts: List<Part> = emptyList(),
    val unit: String = "",
    val places: Int = 0,
)

/** A slider that moves one input of a calculator. */
class Slide(val input: String, val min: Double, val max: Double, val step: Double, val places: Int = 0)

/**
 * The pictures of the library's calculators, by calculator id. They live in the app, not in the
 * downloaded library: a calculator that arrives with an update simply has no picture until the
 * app knows it, and the library file stays the same for older versions of the app.
 */
object ToolPictures {
    val slides: Map<String, List<Slide>> = mapOf(
        "duct-size" to listOf(Slide("q", 50.0, 5000.0, 50.0), Slide("hmax", 150.0, 800.0, 50.0)),
        "duct-straight" to listOf(Slide("q", 50.0, 3000.0, 50.0), Slide("len", 1.0, 100.0, 1.0)),
        "duct-fittings" to listOf(Slide("v", 1.0, 15.0, 0.5, 1), Slide("n1", 0.0, 10.0, 1.0)),
        "fan-pressure" to listOf(Slide("filter", 0.0, 400.0, 10.0), Slide("sup", 0.0, 500.0, 10.0)),
        "pipe-size" to listOf(Slide("q", 0.5, 50.0, 0.5, 1), Slide("vmax", 0.5, 3.0, 0.1, 1)),
        "pipe-friction" to listOf(Slide("q", 0.5, 20.0, 0.5, 1), Slide("d", 25.0, 150.0, 1.0)),
        "head-closed" to listOf(Slide("len", 20.0, 1000.0, 20.0), Slide("chiller", 0.0, 150.0, 5.0)),
        "head-open" to listOf(Slide("lift", 0.0, 60.0, 1.0), Slide("press", 0.0, 300.0, 10.0)),
        "pump-power" to listOf(Slide("q", 1.0, 60.0, 1.0), Slide("head", 1.0, 80.0, 1.0)),
        "affinity" to listOf(Slide("s2", 300.0, 1800.0, 10.0)),
        "npsh" to listOf(Slide("level", -8.0, 10.0, 0.5, 1), Slide("t", 5.0, 95.0, 1.0)),
        "pool-evaporation" to listOf(Slide("tw", 20.0, 40.0, 1.0), Slide("rh", 30.0, 90.0, 1.0)),
        "pool-dehumidifier" to listOf(Slide("oa", 0.0, 1000.0, 10.0), Slide("people", 0.0, 200.0, 5.0)),
        "stair-flow" to listOf(Slide("open", 0.0, 5.0, 1.0), Slide("floors", 2.0, 40.0, 1.0)),
        "door-force" to listOf(Slide("dp", 0.0, 150.0, 5.0), Slide("closer", 0.0, 100.0, 5.0)),
        "stack-effect" to listOf(Slide("h", 0.0, 60.0, 0.5, 1), Slide("th", 0.0, 1000.0, 10.0)),
        "room-load" to listOf(Slide("people", 0.0, 60.0, 1.0), Slide("glass", 0.0, 50.0, 1.0)),
        "supply-air" to listOf(Slide("sens", 1.0, 50.0, 1.0), Slide("ts", 8.0, 22.0, 0.5, 1)),
        "mix-and-coil" to listOf(Slide("qo", 0.0, 2000.0, 50.0), Slide("tl", 8.0, 20.0, 0.5, 1)),
        "air-properties" to listOf(Slide("t", 5.0, 45.0, 0.5, 1), Slide("rh", 5.0, 100.0, 1.0)),
        "refrigerant-charge" to listOf(Slide("l1", 0.0, 200.0, 5.0), Slide("l2", 0.0, 200.0, 5.0)),
        "refrigerant-room" to listOf(Slide("area", 4.0, 100.0, 1.0), Slide("charge", 1.0, 60.0, 0.5, 1)),
        "labor-rate" to listOf(Slide("billed", 20.0, 100.0, 1.0), Slide("margin", 0.0, 50.0, 1.0)),
        "break-even" to listOf(Slide("direct", 10.0, 95.0, 1.0), Slide("fixed", 10000.0, 500000.0, 5000.0)),
    )

    /** The picture of [tool] for the values [v] (inputs, steps and outputs), or null when it has none. */
    fun of(tool: LibTool, v: Map<String, Double>, f: Formulas): ToolPicture? = runCatching {
        fun label(id: String) = tool.inputs.first { it.id == id }.label
        fun part(id: String, value: Double = v.at(id)) = Part(label(id), value)
        when (tool.id) {
            "duct-size" -> ToolPicture(
                "Air leaving a round and a rectangular duct, both to the same scale", DuctDrawing,
                mapOf("d" to v.at("dround"), "vd" to v.at("vround"), "w" to v.at("wround"), "h" to v.at("hmax"), "vw" to v.at("vrect")),
            )
            "duct-straight" -> ToolPicture(
                "Air leaving the duct", DuctDrawing,
                if (v.at("shape") == 0.0) mapOf("d" to v.at("d"), "vd" to v.at("v")) else mapOf("w" to v.at("w"), "h" to v.at("h"), "vw" to v.at("v")),
            )
            "duct-fittings" -> ToolPicture(
                "Pressure lost in each kind of fitting", unit = "Pa", places = 1,
                parts = listOf(part("n1", v.at("n1") * v.at("c1") * v.at("pv")), part("n2", v.at("n2") * v.at("c2") * v.at("pv")), part("n3", v.at("n3") * v.at("c3") * v.at("pv")), Part("Anything else", v.at("c4") * v.at("pv"))),
            )
            "fan-pressure" -> {
                val sum = listOf("sup", "ret", "filter", "coil", "dev").sumOf { v.at(it) }
                ToolPicture("What the fan has to overcome", unit = "Pa", parts = listOf("sup", "ret", "filter", "coil", "dev").map { part(it) } + part("margin", sum * v.at("margin") / 100))
            }
            "pipe-size" -> ToolPicture("The pipe that keeps the speed down beside the pipe that keeps the friction down; the larger one decides", TwoPipesDrawing, mapOf("a" to v.at("byspeed"), "b" to v.at("byfriction")))
            "pipe-friction" -> ToolPicture("The pressure line falls along the pipe", PressureLineDrawing, mapOf("d" to v.at("d"), "v" to v.at("v"), "per100" to v.at("per100"), "head" to v.at("head"), "len" to v.at("len")))
            "head-closed" -> {
                val m = 1 / 9.80665
                val sum = v.at("pipes") + (v.at("chiller") + v.at("coil") + v.at("valve") + v.at("other")) * m
                ToolPicture(
                    "What the pump has to overcome", unit = "m", places = 2,
                    parts = listOf(Part("Pipe and fittings", v.at("pipes"))) + listOf("chiller", "coil", "valve", "other").map { part(it, v.at(it) * m) } + part("margin", sum * v.at("margin") / 100),
                )
            }
            "head-open" -> {
                val equip = v.at("equip") / 9.80665
                val lift = max(0.0, v.at("lift"))
                ToolPicture(
                    "The pump lifts the water to the upper tank", PumpDrawing, mapOf("head" to lift, "tall" to scaleFor(max(lift, 10.0))), unit = "m", places = 2,
                    parts = listOf(part("lift"), part("press", v.at("press") / 9.80665), part("fric_m"), Part(label("equip"), equip), part("margin", (v.at("fric_m") + equip) * v.at("margin") / 100)),
                )
            }
            "pump-power" -> ToolPicture(
                "The power at the pump shaft", PumpDrawing,
                mapOf("q" to v.at("q"), "head" to v.at("head"), "eff" to v.at("pe"), "kw" to v.at("shaft"), "full" to scaleFor(v.at("shaft") * 1.15), "tall" to scaleFor(max(v.at("head") * 1.1, 10.0))),
            )
            "affinity" -> {
                val r = v.at("s2") / v.at("s1")
                ToolPicture(
                    "The same wheel at the present speed and at the new one", WheelsDrawing, mapOf("s1" to v.at("s1"), "s2" to v.at("s2")), unit = "%", places = 0,
                    parts = listOf(Part("Flow, of the present", r * 100), Part("Head or pressure, of the present", r * r * 100), Part("Power, of the present", r * r * r * 100)),
                )
            }
            "npsh" -> ToolPicture(
                "Water pushed to the pump by the air above it", SuctionDrawing, mapOf("level" to v.at("level"), "bubbles" to if (v.at("spare") < v.at("margin")) 1.0 else 0.0), unit = "m", places = 2,
                parts = listOf(Part("Available at the pump", v.at("avail")), Part("The pump requires", v.at("need")), Part("With the margin you want", v.at("need") + v.at("margin"))),
            )
            "pool-evaporation" -> ToolPicture("Vapour leaving the pool", PoolDrawing, mapOf("evap" to v.at("evap"), "rate" to v.at("evap") / v.at("area", 1.0), "tw" to v.at("tw"), "ta" to v.at("ta"), "rh" to v.at("rh")))
            "pool-dehumidifier" -> {
                val people = v.at("people") * v.at("each")
                ToolPicture(
                    "Where the moisture comes from", unit = "kg/h", places = 1,
                    parts = listOf(part("evap"), part("people", people), part("oa", v.at("air")), part("margin", max(0.0, v.at("evap") + people + v.at("air")) * v.at("margin") / 100)),
                )
            }
            "stair-flow" -> ToolPicture(
                "Where the fan's air goes", unit = "L/s",
                parts = listOf(Part("Leaks at closed doors and walls", v.at("closed")), Part("Out through open doors", v.at("through")), part("margin", (v.at("closed") + v.at("through")) * v.at("margin") / 100)),
            )
            "door-force" -> ToolPicture("The door seen from above: air pushes on one side, a hand on the other", DoorDrawing, mapOf("dp" to v.at("dp"), "force" to v.at("force"), "limit" to v.at("limit")))
            "stack-effect" -> ToolPicture("Air moving in the shaft", ShaftDrawing, mapOf("h" to v.at("h"), "tc" to v.at("tc"), "th" to v.at("th"), "dp" to v.at("dp")))
            "room-load" -> ToolPicture(
                "Where the heat comes from", unit = "kW", places = 2,
                parts = listOf(
                    Part("Walls, roof and window glass", v.at("qenv")), Part("Sun through the window", v.at("qsun")), Part("People, lights and equipment", v.at("qint")),
                    Part("Moisture from people", v.at("people") * v.at("pl") / 1000), Part("Outdoor air, its warmth", v.at("oasens")), Part("Outdoor air, its moisture", v.at("oalat")),
                ),
            )
            "supply-air" -> ToolPicture("Cool air in, warm air out", RoomAirDrawing, mapOf("ls" to v.at("ls"), "tr" to v.at("tr"), "ts" to v.at("ts")))
            "mix-and-coil" -> ToolPicture(
                "Outdoor air and return air mix, then the coil cools and dries the mixture",
                AirChart(
                    curves(f, v.at("p", 101.325)),
                    listOf(
                        ChartPoint("outdoor", v.at("to"), v.at("wo") * 1000), ChartPoint("return", v.at("tr"), v.at("wr") * 1000),
                        ChartPoint("mixed", v.at("tm"), v.at("wmix")), ChartPoint("after the coil", v.at("tl"), v.at("wl") * 1000),
                    ),
                    listOf(0 to 1, 2 to 3),
                ),
            )
            "air-properties" -> ToolPicture(
                "The state of the air on the chart, and the dew point it reaches when it cools",
                AirChart(curves(f, v.at("p", 101.325)), listOf(ChartPoint("${num(v.at("t"))} \u00b0C, ${num(v.at("rh"))}%", v.at("t"), v.at("gkg")), ChartPoint("dew point ${sig(v.at("dew"))} \u00b0C", v.at("dew"), v.at("gkg"))), listOf(0 to 1)),
            )
            "refrigerant-charge" -> ToolPicture(
                "Where the refrigerant goes", unit = "kg", places = 2,
                parts = listOf(part("factory"), part("l1", v.at("l1") * v.at("g1") / 1000), part("l2", v.at("l2") * v.at("g2") / 1000), part("l3", v.at("l3") * v.at("g3") / 1000), part("units")),
            )
            "refrigerant-room" -> ToolPicture(
                "The room if all the refrigerant leaks into it and mixes evenly", LeakDrawing, mapOf("share" to v.at("conc") / v.at("limit", 1.0), "conc" to v.at("conc"), "limit" to v.at("limit"), "area" to v.at("area"), "height" to v.at("height")),
            )
            "labor-rate" -> {
                val hours = v.at("bill_h", 1.0)
                ToolPicture(
                    "What each billed hour pays for", unit = "PHP/h",
                    parts = listOf(Part("Pay and benefits", v.at("techs") * v.at("pay") * (1 + v.at("extra") / 100) / hours), part("fixed", v.at("fixed") / hours), Part("Profit", v.at("rate") - v.at("cost_h"))),
                )
            }
            "break-even" -> ToolPicture("Sales and costs meet at the break-even point", BreakEvenDrawing, mapOf("fixed" to v.at("fixed"), "direct" to v.at("direct"), "even" to v.at("even"), "target" to v.at("target")))
            else -> null
        }
    }.getOrNull()?.takeIf { p -> p.values.values.all { it.isFinite() } && p.parts.all { it.value.isFinite() } && (p.drawing as? AirChart)?.known != false }

    /** Humidity ratio in g/kg from 0 to 50 degrees, for each relative humidity on the chart. */
    private fun curves(f: Formulas, pressure: Double): Map<Int, List<Double>> = listOf(100, 80, 60, 40, 20).associateWith { rh ->
        (0..25).map { i -> f.eval("humrat(${max(0.01, i * 2.0)},$rh,$pressure)*1000", emptyMap()) }
    }

    /** The first of 1, 2, 4, 10, 20, 40, 100 and so on that is not below [v]. */
    fun scaleFor(v: Double): Double {
        val ten = 10.0.pow(floor(log10(max(v, 1e-6))))
        return listOf(1, 2, 4, 10).map { it * ten }.first { it >= v * 0.999999 }
    }
}

/** Values: d and vd for a round duct; w, h and vw for a rectangular one. Sizes in mm, to one scale. */
object DuctDrawing : Drawing(1.6f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val round = "d" in v
        val square = "w" in v
        val slot = size.width / if (round && square) 2 else 1
        val wide = max(v.at("d"), v.at("w")).toFloat()
        val high = max(v.at("d"), v.at("h")).toFloat()
        val scale = min(slot * 0.42f / wide, size.height * 0.4f / high)
        val away = Offset(slot * 0.24f, -size.height * 0.2f)
        if (round) duct(ink, Offset(slot * 0.42f, size.height * 0.56f), v.at("d").toFloat() * scale, v.at("d").toFloat() * scale, true, away, v.at("vd"), t)
        if (square) duct(ink, Offset(size.width - slot * 0.58f, size.height * 0.56f), v.at("w").toFloat() * scale, v.at("h").toFloat() * scale, false, away, v.at("vw"), t)
        if (round) label(ink, "${num(v.at("d"))} mm, ${sig(v.at("vd"))} m/s", Offset(slot * 0.5f, size.height * 0.95f))
        if (square) label(ink, "${num(v.at("w"))} x ${num(v.at("h"))} mm, ${sig(v.at("vw"))} m/s", Offset(size.width - slot * 0.5f, size.height * 0.95f))
    }

    private fun DrawScope.duct(ink: Ink, c: Offset, w: Float, h: Float, round: Boolean, away: Offset, speed: Double, t: Float) {
        val edge = Stroke(2.dp.toPx())
        val back = c + away
        if (round) {
            val r = w / 2
            val n = Offset(-away.y, away.x) / hypot(away.x, away.y) * r
            drawCircle(ink.pipeFill, r, back)
            drawPath(pathOf(listOf(c + n, back + n, back - n, c - n), true), ink.pipeFill)
            drawLine(ink.pipe, c + n, back + n, 2.dp.toPx())
            drawLine(ink.pipe, c - n, back - n, 2.dp.toPx())
            drawCircle(ink.surface, r, c)
            drawCircle(ink.water.copy(alpha = 0.18f), r, c)
            drawCircle(ink.pipe, r, c, style = edge)
        } else {
            val face = Rect(c.x - w / 2, c.y - h / 2, c.x + w / 2, c.y + h / 2)
            val far = face.translate(away)
            val top = pathOf(listOf(face.topLeft, far.topLeft, far.topRight, face.topRight), true)
            val side = pathOf(listOf(face.topRight, far.topRight, far.bottomRight, face.bottomRight), true)
            for (p in listOf(top, side)) { drawPath(p, ink.pipeFill); drawPath(p, ink.pipe, style = edge) }
            drawRect(ink.surface, face.topLeft, face.size)
            drawRect(ink.water.copy(alpha = 0.18f), face.topLeft, face.size)
            drawRect(ink.pipe, face.topLeft, face.size, style = edge)
        }
        // Air streaming out of the open end.
        val out = Offset(-away.x * 0.85f, -away.y * 0.85f)
        val moved = t * (8 * min(25.0, speed)).toFloat().dp.toPx()
        for (iy in -1..1) for (ix in -1..1) {
            val from = Offset(c.x + ix * w * 0.27f, c.y + iy * h * 0.27f)
            dots(pathOf(listOf(from, from + out)), ink.water, 3.dp.toPx(), 13.dp.toPx(), moved + (ix * 5 + iy * 9 + 20).dp.toPx())
        }
    }
}

/** Two pipes to one scale. Values: a, the size set by speed, and b, the size set by friction, in mm. */
object TwoPipesDrawing : Drawing(1.9f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val most = max(v.at("a"), v.at("b"))
        listOf("a" to "for the speed", "b" to "for the friction").forEachIndexed { i, (id, words) ->
            val d = v.at(id)
            val c = Offset(size.width * (0.27f + 0.46f * i), size.height * 0.4f)
            val r = (d / most).toFloat() * size.height * 0.33f
            val decides = d == most
            drawCircle(ink.water.copy(alpha = 0.3f), r, c)
            // Water seen from the end of the pipe, moving slowly round.
            for (k in 0..11) {
                val a = (k * 137.5f + t * 14f) * PI.toFloat() / 180
                val at = r * 0.82f * sqrt((k + 0.5f) / 12)
                drawCircle(ink.water, 2.dp.toPx(), Offset(c.x + at * kotlin.math.cos(a), c.y + at * sin(a)))
            }
            drawCircle(if (decides) ink.accent else ink.pipe, r, c, style = Stroke((if (decides) 5.dp else 3.dp).toPx()))
            label(ink, "${sig(d)} mm $words", Offset(c.x, size.height * 0.83f))
            if (decides) label(ink, "this one decides", Offset(c.x, size.height * 0.94f), color = ink.accent, plate = androidx.compose.ui.graphics.Color.Transparent)
        }
    }
}

/** Values: d mm, v m/s, len m, head m lost, per100 m lost in 100 m. */
object PressureLineDrawing : Drawing(1.6f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val y = h * 0.74f
        val drop = (v.at("per100") / 12).coerceIn(0.03, 1.0).toFloat() * h * 0.46f
        fun top(f: Float) = h * 0.14f + drop * f
        val wide = 14.dp.toPx()
        for (i in 0..4) {
            val f = 0.08f + 0.21f * i
            val x = w * f
            drawRect(ink.surface, Offset(x - 4.dp.toPx(), h * 0.08f), Size(8.dp.toPx(), y - h * 0.08f))
            drawRect(ink.waterFill, Offset(x - 4.dp.toPx(), top(f)), Size(8.dp.toPx(), y - top(f)))
            for (side in listOf(-4, 4)) drawLine(ink.pipe, Offset(x + side.dp.toPx(), h * 0.08f), Offset(x + side.dp.toPx(), y), 1.5.dp.toPx())
        }
        pipe(listOf(Offset(0f, y), Offset(w, y)), wide, ink, t * (26 * min(8.0, v.at("v"))).toFloat().dp.toPx())
        drawLine(ink.accent, Offset(0f, top(0f)), Offset(w, top(1f)), 2.5.dp.toPx())
        dashed(Offset(0f, top(0f)), Offset(w, top(0f)), ink.quiet)
        label(ink, "${sig(v.at("per100"))} m lost in each 100 m", Offset(w * 0.98f, top(1f) + 8.dp.toPx()), ax = 1f, ay = 0f)
        label(ink, "${num(v.at("d"))} mm, ${sig(v.at("v"))} m/s", Offset(w * 0.5f, h * 0.94f))
    }
}

/** Values: s1 and s2, the present and the new speed in rpm. */
object WheelsDrawing : Drawing(2f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val ratio = (v.at("s2") / v.at("s1")).coerceIn(0.02, 4.0).toFloat()
        val r = size.height * 0.32f
        val (a, b) = Offset(size.width * 0.27f, size.height * 0.4f) to Offset(size.width * 0.73f, size.height * 0.4f)
        wheel(ink, a, r, t * 0.45f, color = ink.quiet)
        wheel(ink, b, r, t * 0.45f * ratio)
        arrow(Offset(a.x + r + 8.dp.toPx(), a.y), Offset(b.x - r - 8.dp.toPx(), a.y), ink.quiet)
        label(ink, "now ${num(v.at("s1"))} rpm", Offset(a.x, size.height * 0.9f))
        label(ink, "new ${num(v.at("s2"))} rpm", Offset(b.x, size.height * 0.9f))
    }
}

/** Values: level of the water above the pump in m, and bubbles, 1 when the pressure at the pump is too low. */
object SuctionDrawing : Drawing(1.6f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val pump = Offset(w * 0.7f, h * 0.54f)
        val level = v.at("level")
        val surface = pump.y - (level.coerceIn(-9.0, 10.0) / 10).toFloat() * h * 0.3f
        val (left, right) = w * 0.08f to w * 0.4f
        val floor = min(h * 0.96f, surface + h * 0.24f)
        water(left, right, surface, floor, ink, t)
        stroke(listOf(Offset(left, surface - h * 0.06f), Offset(left, floor), Offset(right, floor), Offset(right, surface - h * 0.06f)), ink.pipe, 2.5.dp.toPx())
        val x = w * 0.27f
        pipe(listOf(Offset(x, surface + h * 0.13f), Offset(x, pump.y), pump), 11.dp.toPx(), ink, t * 45.dp.toPx())
        pipe(listOf(pump, Offset(pump.x, h * 0.05f)), 11.dp.toPx(), ink, t * 45.dp.toPx())
        wheel(ink, pump, h * 0.13f, t * 1.2f)
        for (i in 0..2) { // the air pushes on the water
            val ax = lerp(left, x, 0.2f + 0.3f * i)
            arrow(Offset(ax, surface - h * 0.13f), Offset(ax, surface - h * 0.02f), ink.accent)
        }
        dashed(Offset(right, pump.y), Offset(pump.x - h * 0.14f, pump.y), ink.quiet)
        val bad = v.at("bubbles") == 1.0
        if (bad) for (i in 0..7) {
            val f = (t * 0.7f + i * 0.37f) % 1f
            drawCircle(ink.bad, (2 + 3 * f).dp.toPx(), Offset(pump.x + sin(i * 2.1f) * h * 0.08f, pump.y + h * 0.08f - f * h * 0.26f), style = Stroke(1.5.dp.toPx()))
        }
        label(ink, if (bad) "too little: bubbles can form" else "enough: no bubbles", Offset(pump.x, h * 0.8f), color = if (bad) ink.bad else ink.text)
        label(ink, if (level >= 0) "${num(level)} m above the pump" else "${num(-level)} m below the pump", Offset(w * 0.02f, if (level >= 0) max(h * 0.06f, surface - h * 0.18f) else pump.y - h * 0.1f), ax = 0f)
    }
}

/** Values: evap kg/h, rate kg/h for each square metre, tw, ta, rh. */
object PoolDrawing : Drawing(1.7f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val top = h * 0.62f
        drawRect(ink.ground, Offset(0f, top - h * 0.04f), Size(w, h))
        val basin = pathOf(listOf(Offset(w * 0.1f, top - h * 0.04f), Offset(w * 0.1f, h * 0.8f), Offset(w * 0.45f, h * 0.88f), Offset(w * 0.9f, h * 0.88f), Offset(w * 0.9f, top - h * 0.04f)), true)
        drawPath(basin, ink.surface)
        drawPath(basin, ink.waterFill)
        water(w * 0.1f, w * 0.9f, top, top + h * 0.1f, ink, t)
        drawPath(basin, ink.pipe, style = Stroke(2.5.dp.toPx()))
        val count = (v.at("rate") / 0.5 * 44).toInt().coerceIn(if (v.at("evap") > 0) 3 else 0, 70)
        for (i in 0 until count) {
            val f = (t * (0.16f + 0.05f * (i % 3)) + i * 0.6180339f) % 1f
            val x = w * (0.13f + 0.74f * ((i * 0.7548777f) % 1f)) + sin(t * 1.4f + i) * 6.dp.toPx()
            drawCircle(ink.water.copy(alpha = 0.6f * (1 - f)), (2 + 5 * f).dp.toPx(), Offset(x, top - f * h * 0.5f))
        }
        label(ink, "room ${num(v.at("ta"))} \u00b0C, ${num(v.at("rh"))}%", Offset(w * 0.02f, h * 0.08f), ax = 0f)
        label(ink, "${sig(v.at("evap"))} kg/h", Offset(w * 0.98f, h * 0.08f), ax = 1f)
        label(ink, "water ${num(v.at("tw"))} \u00b0C", Offset(w * 0.5f, h * 0.78f))
    }
}

/** A door from above. Values: dp Pa, force N at the knob, limit N. */
object DoorDrawing : Drawing(1.7f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val y = h * 0.5f
        val (hinge, end) = w * 0.18f to w * 0.78f
        val thick = h * 0.07f
        for ((a, b) in listOf(0f to hinge, end to w)) {
            drawRect(ink.ground, Offset(a, y - thick), Size(b - a, thick * 2))
            drawRect(ink.pipe, Offset(a, y - thick), Size(b - a, thick * 2), style = Stroke(1.5.dp.toPx()))
        }
        drawRect(ink.pipeFill, Offset(hinge, y - thick / 2), Size(end - hinge, thick))
        drawRect(ink.pipe, Offset(hinge, y - thick / 2), Size(end - hinge, thick), style = Stroke(2.dp.toPx()))
        drawCircle(ink.pipe, thick * 0.4f, Offset(hinge, y))
        val push = (v.at("dp") / 150).coerceIn(0.0, 1.0).toFloat()
        if (push > 0) for (i in 0..6) {
            val x = lerp(hinge, end, 0.08f + 0.14f * i)
            val beat = 0.06f * sin(t * 3 + i * 0.5f)
            arrow(Offset(x, y - thick - h * (0.08f + 0.2f * push + beat * push * 0.6f)), Offset(x, y - thick * 0.7f), ink.water)
        }
        val over = v.at("force") > v.at("limit")
        val knob = lerp(hinge, end, 0.91f)
        arrow(Offset(knob, y + thick + h * (0.08f + 0.22f * (v.at("force") / 200).coerceIn(0.0, 1.0).toFloat())), Offset(knob, y + thick * 0.7f), if (over) ink.bad else ink.accent, width = 4.dp.toPx())
        label(ink, "air pushes with ${num(v.at("dp"))} Pa", Offset(w * 0.48f, h * 0.06f))
        label(ink, "${sig(v.at("force"))} N at the knob", Offset(w * 0.98f, h * 0.94f), ax = 1f)
        label(ink, if (over) "more than the ${num(v.at("limit"))} N allowed" else "within the ${num(v.at("limit"))} N allowed", Offset(w * 0.02f, h * 0.94f), ax = 0f, color = if (over) ink.bad else ink.text)
        label(ink, "hinge", Offset(hinge, y + thick * 1.2f), ay = 0f)
    }
}

/** Values: h m, tc and th in degrees, dp Pa. */
object ShaftDrawing : Drawing(1.4f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val (left, right) = w * 0.38f to w * 0.62f
        val (top, floor) = h * 0.1f to h * 0.9f
        val warm = mix(ink.water, ink.bad, ((v.at("th") - 20) / 100).toFloat())
        drawRect(ink.ground, Offset(0f, floor), Size(w, h - floor))
        drawRect(warm.copy(alpha = 0.18f), Offset(left, top), Size(right - left, floor - top))
        val gap = h * 0.13f
        for (x in listOf(left, right)) drawLine(ink.pipe, Offset(x, if (x == right) top + gap else top), Offset(x, if (x == left) floor - gap else floor), 4.dp.toPx())
        drawLine(ink.pipe, Offset(left, top), Offset(right, top), 4.dp.toPx())
        val dp = v.at("dp")
        if (abs(dp) > 0.01) {
            val path = listOf(Offset(w * 0.1f, floor - gap / 2), Offset(lerp(left, right, 0.4f), floor - gap / 2), Offset(lerp(left, right, 0.6f), top + gap / 2), Offset(w * 0.92f, top + gap / 2)).let { if (dp < 0) it.reversed() else it }
            val go = t * (18 + 14 * sqrt(min(120.0, abs(dp)))).toFloat().dp.toPx()
            for (k in -1..1) dots(pathOf(path.map { it + Offset(k * 7.dp.toPx(), k * 6.dp.toPx()) }), warm, 4.dp.toPx(), 16.dp.toPx(), go + k * 17)
        }
        arrow(Offset(w * 0.3f, floor - gap), Offset(w * 0.3f, top), ink.accent, both = true)
        label(ink, "${num(v.at("h"))} m", Offset(w * 0.29f, h * 0.42f), ax = 1f)
        label(ink, "${num(v.at("th"))} \u00b0C", Offset(w * 0.5f, h * 0.5f))
        label(ink, "${num(v.at("tc"))} \u00b0C", Offset(w * 0.02f, h * 0.66f), ax = 0f)
        label(ink, "${sig(dp)} Pa", Offset(w * 0.98f, h * 0.42f), ax = 1f)
    }
}

/** Values: ls L/s, tr and ts in degrees. */
object RoomAirDrawing : Drawing(1.7f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val room = Rect(w * 0.06f, h * 0.24f, w * 0.94f, h * 0.88f)
        drawRect(mix(ink.water, ink.bad, 0.75f).copy(alpha = 0.10f), room.topLeft, room.size)
        drawRect(ink.pipe, room.topLeft, room.size, style = Stroke(2.5.dp.toPx()))
        pipe(listOf(Offset(0f, h * 0.12f), Offset(w * 0.32f, h * 0.12f), Offset(w * 0.32f, h * 0.24f)), 18.dp.toPx(), ink, t * 60.dp.toPx())
        pipe(listOf(Offset(w * 0.76f, h * 0.24f), Offset(w * 0.76f, h * 0.12f), Offset(w, h * 0.12f)), 18.dp.toPx(), ink, t * 60.dp.toPx(), mix(ink.water, ink.bad, 0.8f))
        val lines = (3 + v.at("ls") / 250).toInt().coerceIn(3, 9)
        for (i in 0 until lines) {
            val f = i / (lines - 1f) - 0.5f
            dots(pathOf(listOf(Offset(w * (0.32f + 0.03f * f), h * 0.27f), Offset(w * (0.32f + 0.42f * f), h * 0.8f))), ink.water, 4.dp.toPx(), 15.dp.toPx(), t * 55.dp.toPx() + i * 19)
            dots(pathOf(listOf(Offset(w * (0.76f + 0.3f * f), h * 0.8f), Offset(w * (0.76f + 0.03f * f), h * 0.27f))), mix(ink.water, ink.bad, 0.8f), 4.dp.toPx(), 15.dp.toPx(), t * 40.dp.toPx() + i * 23)
        }
        label(ink, "${num(v.at("ts"))} \u00b0C in", Offset(w * 0.02f, h * 0.12f), ax = 0f)
        label(ink, "${num(v.at("tr"))} \u00b0C out", Offset(w * 0.98f, h * 0.12f), ax = 1f)
        label(ink, "${sig(v.at("ls"))} L/s", Offset(w * 0.5f, h * 0.95f))
    }
}

class ChartPoint(val name: String, val degrees: Double, val gramsPerKg: Double)

/** The air chart: temperature across, moisture upwards, and one curve for each relative humidity. */
class AirChart(private val curves: Map<Int, List<Double>>, private val points: List<ChartPoint>, private val links: List<Pair<Int, Int>>) : Drawing(1.25f) {
    val known: Boolean get() = curves.values.all { c -> c.all { it.isFinite() } } && points.all { it.degrees.isFinite() && it.gramsPerKg.isFinite() }

    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val area = Rect(size.width * 0.05f, size.height * 0.05f, size.width * 0.88f, size.height * 0.86f)
        val most = max(30.0, ceil(points.maxOf { it.gramsPerKg } / 10) * 10)
        fun at(deg: Double, g: Double) = Offset(area.left + area.width * (deg / 50).toFloat(), area.bottom - area.height * (g / most).toFloat())
        val plain = androidx.compose.ui.graphics.Color.Transparent
        for (deg in 0..50 step 10) {
            drawLine(ink.line, at(deg.toDouble(), 0.0), at(deg.toDouble(), most), 1.dp.toPx())
            label(ink, if (deg == 50) "50 \u00b0C" else "$deg", Offset(at(deg.toDouble(), 0.0).x, area.bottom + 3.dp.toPx()), ay = 0f, color = ink.quiet, plate = plain)
        }
        for (g in 0..most.toInt() step 10) {
            drawLine(ink.line, at(0.0, g.toDouble()), at(50.0, g.toDouble()), 1.dp.toPx())
            label(ink, if (g == 0) "g/kg" else "$g", Offset(area.right + 3.dp.toPx(), at(0.0, g.toDouble()).y), ax = 0f, ay = if (g == 0) 1f else 0.5f, color = ink.quiet, plate = plain)
        }
        curves.forEach { (rh, grams) ->
            // Each curve ends where it meets the top or the right side of the chart.
            val ends = grams.indexOfFirst { it > most }
            val kept = grams.mapIndexed { i, g -> i * 2.0 to g }.take(if (ends < 0) grams.size else ends)
            val cut = if (ends < 1) null else (ends - 1 + (most - grams[ends - 1]) / (grams[ends] - grams[ends - 1])) * 2.0 to most
            val line = (kept + listOfNotNull(cut)).map { at(it.first, it.second) }
            if (line.size < 2) return@forEach
            stroke(line, if (rh == 100) ink.water else ink.water.copy(alpha = 0.45f), (if (rh == 100) 2.5.dp else 1.2.dp).toPx())
            if (rh != 80) label(ink, "$rh%", Offset(line.last().x - (if (cut == null) 0.dp else 13.dp).toPx(), line.last().y - (if (cut == null) 3.dp else 0.dp).toPx()), ax = 1f, ay = if (cut == null) 1f else 0f, color = ink.quiet)
        }
        links.forEach { (a, b) ->
            val (from, to) = at(points[a].degrees.coerceAtLeast(0.0), points[a].gramsPerKg) to at(points[b].degrees.coerceAtLeast(0.0), points[b].gramsPerKg)
            drawLine(ink.accent, from, to, 2.5.dp.toPx())
            if ((to - from).getDistance() > 20.dp.toPx()) dots(pathOf(listOf(from, to)), ink.accent, 6.dp.toPx(), 26.dp.toPx(), t * 26.dp.toPx())
        }
        points.forEachIndexed { i, p ->
            val c = at(p.degrees.coerceAtLeast(0.0), p.gramsPerKg)
            if (p.degrees >= 0) { // colder than the chart shows: the line runs to its edge
                drawCircle(ink.surface, 7.dp.toPx(), c)
                drawCircle(ink.accent, 5.dp.toPx(), c)
            }
            label(ink, p.name, Offset(c.x, c.y + (if (i % 2 == 0) -10 else 10).dp.toPx()), ay = if (i % 2 == 0) 1f else 0f)
        }
    }
}

/** Values: share of the limit reached, conc and limit in g/m3, area, height. */
object LeakDrawing : Drawing(1.6f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val (w, h) = size.width to size.height
        val wide = w * (0.3f + 0.6f * sqrt(v.at("area") / 100).coerceIn(0.0, 1.0).toFloat())
        val tall = h * (0.3f + 0.4f * (v.at("height") / 5).coerceIn(0.0, 1.0).toFloat())
        val room = Rect((w - wide) / 2, h * 0.84f - tall, (w + wide) / 2, h * 0.84f)
        val over = v.at("share") > 1
        val color = if (over) ink.bad else ink.accent
        drawRect(ink.surface, room.topLeft, room.size)
        drawRect(color.copy(alpha = (0.1 * v.at("share")).coerceIn(0.02, 0.3).toFloat()), room.topLeft, room.size)
        val count = (28 * v.at("share")).toInt().coerceIn(2, 110)
        for (i in 0 until count) {
            val x = ((i * 0.7548777f) + 0.02f * sin(t * 0.8f + i)).mod(1f)
            val y = ((i * 0.5698403f) + 0.03f * sin(t * 0.6f + i * 1.7f)).mod(1f)
            drawCircle(color, 2.5.dp.toPx(), Offset(lerp(room.left + 5, room.right - 5, x), lerp(room.top + 5, room.bottom - 5, y)))
        }
        drawRect(ink.pipe, room.topLeft, room.size, style = Stroke(2.5.dp.toPx()))
        label(ink, "${sig(v.at("conc"))} g/m^3" + if (over) ", over the limit" else ", within the limit", Offset(w * 0.5f, h * 0.06f), color = if (over) ink.bad else ink.text)
        label(ink, "limit ${num(v.at("limit"))} g/m^3", Offset(w * 0.98f, h * 0.94f), ax = 1f)
        label(ink, "${num(v.at("area"))} m^2, ${num(v.at("height"))} m high", Offset(w * 0.02f, h * 0.94f), ax = 0f)
    }
}

/** Values: fixed PHP, direct %, even and target PHP. Both axes are pesos a month. */
object BreakEvenDrawing : Drawing(1.4f) {
    override fun DrawScope.paint(v: Map<String, Double>, t: Float, ink: Ink) {
        val area = Rect(size.width * 0.04f, size.height * 0.08f, size.width * 0.96f, size.height * 0.84f)
        val most = max(max(v.at("even"), v.at("target")) * 1.25, 1.0)
        fun at(sales: Double, money: Double) = Offset(area.left + area.width * (sales / most).toFloat(), area.bottom - area.height * (money / most).toFloat())
        fun cost(sales: Double) = v.at("fixed") + sales * v.at("direct") / 100
        val meet = at(v.at("even"), v.at("even"))
        drawPath(pathOf(listOf(at(0.0, 0.0), at(0.0, v.at("fixed")), meet), true), ink.bad.copy(alpha = 0.12f))
        drawPath(pathOf(listOf(meet, at(most, most), at(most, cost(most))), true), ink.good.copy(alpha = 0.14f))
        drawLine(ink.quiet, area.bottomLeft, area.bottomRight, 1.5.dp.toPx())
        drawLine(ink.quiet, area.bottomLeft, area.topLeft, 1.5.dp.toPx())
        drawLine(ink.waste, at(0.0, cost(0.0)), at(most, cost(most)), 2.5.dp.toPx())
        drawLine(ink.accent, at(0.0, 0.0), at(most, most), 2.5.dp.toPx())
        dashed(meet, Offset(meet.x, area.bottom), ink.quiet)
        drawCircle(ink.surface, 7.dp.toPx(), meet)
        drawCircle(ink.accent, 5.dp.toPx(), meet)
        val sale = (t * 0.12f % 1f) * most
        drawCircle(if (sale < v.at("even")) ink.bad else ink.good, 5.dp.toPx(), at(sale, sale))
        label(ink, "sales", at(most * 0.93, most * 0.93), ax = 1f, ay = 1f)
        label(ink, "costs", at(most * 0.97, cost(most * 0.97)), ax = 1f, ay = 0f)
        if (area.height * v.at("fixed") / most > 40.dp.toPx()) label(ink, "loss", at(most * 0.05, v.at("fixed") * 0.55), ax = 0f, color = ink.quiet)
        label(ink, "break even at PHP ${num(Math.round(v.at("even")).toDouble())}", Offset(meet.x, size.height * 0.93f))
    }
}
