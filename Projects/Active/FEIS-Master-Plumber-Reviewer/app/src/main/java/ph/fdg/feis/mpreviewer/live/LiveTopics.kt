package ph.fdg.feis.mpreviewer.live

import kotlinx.serialization.Serializable
import ph.fdg.feis.mpreviewer.domain.Question
import java.math.BigDecimal
import java.math.MathContext
import java.math.RoundingMode
import java.util.Locale
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.floor
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sin
import kotlin.math.tan

/** Pressure of each metre of water at rest: 1,000 kg/m3 x 9.81 m/s2, in kPa. */
const val KPA_PER_METRE = 9.81

/** Full scale of the round meters on the drawings, shared by the drawing and the task that uses it. */
object Dial {
    const val KPA = 400.0
    const val SPEED = 12.0
    const val KW = 10.0
    const val FLOW = 20.0
}

/** One of a few values to choose from, such as a kind of pipe. */
@Serializable data class Choice(val label: String, val value: Double)

/** A value the person changes on a drawing: by dragging it, with its slider, or one step at a time. */
@Serializable
data class Knob(
    val id: String,
    val label: String,
    val unit: String = "",
    val min: Double = 0.0,
    val max: Double = 0.0,
    val step: Double = 1.0,
    val start: Double = 0.0,
    val places: Int = 0,
    val choices: List<Choice> = emptyList(),
) {
    /** The nearest value this knob can take. */
    fun snap(v: Double): Double {
        if (choices.isNotEmpty()) return choices.minBy { abs(it.value - v) }.value
        val steps = Math.round((v.coerceIn(min, max) - min) / step)
        return BigDecimal.valueOf(min).add(BigDecimal.valueOf(step).multiply(BigDecimal.valueOf(steps))).toDouble().coerceIn(min, max)
    }

    fun show(v: Double): String = choices.firstOrNull { it.value == v }?.label ?: withUnit(v, places, unit)
}

/** A worked-out value shown beside a drawing. */
class Reading(val label: String, val text: String, val headline: Boolean = false)

/** One drawing to play with: what can be changed, what follows from it, and why. */
class LiveTopic(
    val id: String,
    val title: String,
    val summary: String,
    val notice: String,
    val formula: String,
    val source: String,
    val knobs: List<Knob> = emptyList(),
    /** Knobs that do not apply to the values chosen now. */
    val hidden: (Map<String, Double>) -> Set<String> = { emptySet() },
    val readings: (Map<String, Double>) -> List<Reading> = { emptyList() },
    val steps: (Map<String, Double>) -> List<String> = { emptyList() },
) {
    val start: Map<String, Double> get() = knobs.associate { it.id to it.start }
}

/** [v] with a fixed number of decimals and its unit: "1,250 mm", "75%". Never "-0". */
fun withUnit(v: Double, places: Int, unit: String): String {
    if (!v.isFinite()) return "\u2013"
    var n = String.format(Locale.US, "%,.${places.coerceIn(0, 6)}f", v)
    if (n.startsWith("-") && n.none { it in '1'..'9' }) n = n.drop(1)
    return when (unit) {
        "" -> n
        "%" -> "$n%"
        else -> "$n $unit"
    }
}

/** [v] with [digits] significant figures: 147.15 as "147", 0.6434 as "0.643", 2.0 as "2.00". */
fun sig(v: Double, digits: Int = 3): String {
    if (v == 0.0 || !v.isFinite()) return withUnit(v, 0, "")
    val r = BigDecimal(v).round(MathContext(digits, RoundingMode.HALF_UP)).toDouble()
    val places = max(0, digits - 1 - floor(log10(abs(r)) + 1e-12).toInt())
    return String.format(Locale.US, "%,.${places}f", r)
}

/** A number written with only the decimals it has. */
fun num(v: Double): String {
    if (!v.isFinite()) return withUnit(v, 0, "")
    val rounded = BigDecimal(v).setScale(6, RoundingMode.HALF_UP).stripTrailingZeros()
    return withUnit(rounded.toDouble(), rounded.scale().coerceAtLeast(0), "")
}

/** The formulas behind the drawings, in one place, so a drawing and an exam can never disagree. */
object Water {
    fun fallMm(lengthM: Double, slopePercent: Double) = lengthM * slopePercent * 10
    fun kpa(headM: Double) = KPA_PER_METRE * headM
    fun areaM2(diameterMm: Double) = PI * (diameterMm / 1000) * (diameterMm / 1000) / 4
    fun speed(flowLs: Double, diameterMm: Double) = flowLs / 1000 / areaM2(diameterMm)
    fun travel(offsetMm: Double, angle: Double) = offsetMm / sin(Math.toRadians(angle))
    fun run(offsetMm: Double, angle: Double) = offsetMm / tan(Math.toRadians(angle))
    fun waterKw(flowLs: Double, headM: Double) = KPA_PER_METRE * flowLs * headM / 1000
    fun growthMm(perDegree: Double, lengthM: Double, from: Double, to: Double) = perDegree * lengthM * (to - from) * 1000
    fun roofLs(areaM2: Double, rainMmH: Double) = areaM2 * rainMmH / 3600
}

object Sources {
    const val PERCENT = "Prealgebra 2e (OpenStax), Section 6.1: a percent is a ratio with denominator 100"
    const val VOLUME = "Prealgebra 2e (OpenStax), Section 9.6: volume of a rectangular solid and a cylinder"
    const val TRIANGLE = "Algebra and Trigonometry 2e (OpenStax), Section 7.2: sine as opposite over hypotenuse"
    const val PRESSURE = "University Physics Volume 1 (OpenStax), Section 14.1, Eq. 14.4 (pressure at a depth)"
    const val FLOW = "University Physics Volume 1 (OpenStax), Section 14.5, Eq. 14.13 and 14.14 (flow rate, continuity)"
    const val POWER = "College Physics 2e (OpenStax), Section 12.3, Eq. 12.39 and 12.40 (power in fluid flow), and Section 7.6, Eq. 7.68 (efficiency)"
    const val EXPANSION = "College Physics 2e (OpenStax), Section 13.2, Eq. 13.7 and Table 13.2 (thermal expansion)"
    const val IRR = "Rules and Regulations Implementing RA 1378 (PRB for Master Plumbers Resolution No. 03, s. 2024)"
    const val LAW = "Republic Act No. 1378"
    const val TRADE = "Common trade term, not quoted from a law or code"
}

const val COPPER = 17e-6
const val STEEL = 12e-6

object LiveTopics {
    private fun Map<String, Double>.at(id: String) = getValue(id)

    private val slope = LiveTopic(
        id = "slope",
        title = "Drain slope and fall",
        summary = "Drag the low end of a drain and watch the water speed up.",
        notice = "Slope is only fall divided by length. Double the length at the same slope and the fall doubles too. The drop is drawn larger than life so that you can see it.",
        formula = "Fall = length x slope / 100",
        source = Sources.PERCENT,
        knobs = listOf(
            Knob("slope", "Slope", "%", 0.5, 4.0, 0.25, 2.0, 2),
            Knob("len", "Length", "m", 1.0, 25.0, 0.5, 12.0, 1),
        ),
        readings = { v ->
            listOf(
                Reading("Fall from end to end", "${num(Water.fallMm(v.at("len"), v.at("slope")))} mm", true),
                Reading("Fall in each metre", "${num(v.at("slope") * 10)} mm"),
                Reading("The same slope as a ratio", "1 in ${sig(100 / v.at("slope"))}"),
            )
        },
        steps = { v ->
            val m = v.at("len") * v.at("slope") / 100
            listOf("Fall = ${num(v.at("len"))} m x ${num(v.at("slope"))} / 100 = ${num(m)} m", "${num(m)} m x 1,000 = ${num(m * 1000)} mm")
        },
    )

    private val pressure = LiveTopic(
        id = "pressure",
        title = "Height makes pressure",
        summary = "Raise the tank and watch the gauge and the jet at the faucet.",
        notice = "Only the height between the water level and the faucet counts. The width of the tank and the size of the pipe change nothing while the water stands still.",
        formula = "p = density x g x height, or 9.81 kPa for each metre of water",
        source = Sources.PRESSURE,
        knobs = listOf(
            Knob("level", "Water level above ground", "m", 2.0, 40.0, 0.5, 15.0, 1),
            Knob("tap", "Faucet above ground", "m", 0.0, 14.0, 0.5, 1.5, 1),
        ),
        readings = { v ->
            val head = max(0.0, v.at("level") - v.at("tap"))
            listOf(
                Reading("Pressure at the faucet, no water flowing", "${sig(Water.kpa(head))} kPa", true),
                Reading("The same in psi", "${sig(Water.kpa(head) / 6.895)} psi"),
                Reading("Height of water above the faucet", "${num(head)} m"),
            )
        },
        steps = { v ->
            val head = v.at("level") - v.at("tap")
            if (head <= 0) listOf("The faucet is at or above the water level, so no water comes out.")
            else listOf("Height = ${num(v.at("level"))} - ${num(v.at("tap"))} = ${num(head)} m", "p = 1,000 x 9.81 x ${num(head)} = ${num(Water.kpa(head) * 1000)} Pa", "p = ${sig(Water.kpa(head))} kPa")
        },
    )

    private val reducer = LiveTopic(
        id = "reducer",
        title = "Flow through a reducer",
        summary = "Squeeze the pipe and see why the water runs faster.",
        notice = "The same litres pass every point each second. Halve the diameter and only a quarter of the area is left, so the water has to move four times as fast.",
        formula = "Q = A x v, with A = pi x d^2 / 4, so v2 = v1 x (d1 / d2)^2",
        source = Sources.FLOW,
        knobs = listOf(
            Knob("d2", "Second pipe, inside", "mm", 25.0, 150.0, 5.0, 50.0),
            Knob("d1", "First pipe, inside", "mm", 25.0, 150.0, 5.0, 100.0),
            Knob("q", "Flow", "L/s", 0.5, 5.0, 0.1, 3.0, 1),
        ),
        readings = { v ->
            val a = Water.speed(v.at("q"), v.at("d1"))
            val b = Water.speed(v.at("q"), v.at("d2"))
            listOf(
                Reading("Speed in the second pipe", "${sig(b)} m/s", true),
                Reading("Speed in the first pipe", "${sig(a)} m/s"),
                Reading("The speed changes by", "${sig(b / a)} times"),
            )
        },
        steps = { v ->
            val (q, d1, d2) = listOf(v.at("q"), v.at("d1"), v.at("d2"))
            listOf(
                "A1 = pi x ${num(d1 / 1000)}^2 / 4 = ${sig(Water.areaM2(d1))} m^2",
                "v1 = ${num(q / 1000)} / ${sig(Water.areaM2(d1))} = ${sig(Water.speed(q, d1))} m/s",
                "v2 = ${sig(Water.speed(q, d1))} x (${num(d1)} / ${num(d2)})^2 = ${sig(Water.speed(q, d2))} m/s",
            )
        },
    )

    private val offset = LiveTopic(
        id = "offset",
        title = "Pipe offset",
        summary = "Shift the pipe and see how long the slanted piece must be.",
        notice = "A steeper fitting makes the slanted piece shorter. With 30-degree fittings it is exactly twice the offset, because the sine of 30 degrees is one half. Lengths are centre to centre: take off the fitting allowance before you cut.",
        formula = "Travel = offset / sin(angle), run = offset / tan(angle)",
        source = Sources.TRIANGLE,
        knobs = listOf(
            Knob("offset", "Offset", "mm", 100.0, 1000.0, 10.0, 450.0),
            Knob("angle", "Fitting", start = 45.0, choices = listOf(Choice("22.5\u00b0", 22.5), Choice("30\u00b0", 30.0), Choice("45\u00b0", 45.0), Choice("60\u00b0", 60.0))),
        ),
        readings = { v ->
            listOf(
                Reading("Travel, the slanted piece", "${sig(Water.travel(v.at("offset"), v.at("angle")), 4)} mm", true),
                Reading("Run, along the wall", "${sig(Water.run(v.at("offset"), v.at("angle")), 4)} mm"),
                Reading("Travel for each 1 mm of offset", sig(Water.travel(1.0, v.at("angle")), 4)),
            )
        },
        steps = { v ->
            val s = sin(Math.toRadians(v.at("angle")))
            listOf("sin(${num(v.at("angle"))} degrees) = ${sig(s, 4)}", "Travel = ${num(v.at("offset"))} / ${sig(s, 4)} = ${sig(v.at("offset") / s, 4)} mm")
        },
    )

    private val tank = LiveTopic(
        id = "tank",
        title = "Filling a tank",
        summary = "Pull the water up and read the litres and the filling time.",
        notice = "One cubic metre is 1,000 litres. In a round tank the diameter counts twice: a tank twice as wide holds four times as much at the same depth.",
        formula = "Rectangular: V = L x W x depth. Round: V = pi x r^2 x depth. Time = V / flow",
        source = Sources.VOLUME,
        knobs = listOf(
            Knob("depth", "Water depth", "m", 0.0, 3.0, 0.05, 1.2, 2),
            Knob("round", "Tank shape", start = 0.0, choices = listOf(Choice("Rectangular", 0.0), Choice("Round", 1.0))),
            Knob("l", "Length, or diameter if round", "m", 0.5, 4.0, 0.1, 2.0, 1),
            Knob("w", "Width", "m", 0.5, 3.0, 0.1, 1.5, 1),
            Knob("q", "Water coming in", "L/s", 0.1, 5.0, 0.1, 0.5, 1),
        ),
        hidden = { v -> if (v.at("round") == 1.0) setOf("w") else emptySet() },
        readings = { v ->
            val m3 = tankM3(v)
            val s = m3 * 1000 / v.at("q")
            listOf(
                Reading("Water in the tank", "${sig(m3 * 1000)} L", true),
                Reading("In cubic metres", "${sig(m3)} m^3"),
                Reading("Time to fill to this depth", if (s < 3600) "${sig(s / 60)} minutes" else "${sig(s / 3600)} hours"),
            )
        },
        steps = { v ->
            val m3 = tankM3(v)
            listOf(
                if (v.at("round") == 1.0) "V = pi x ${num(v.at("l") / 2)}^2 x ${num(v.at("depth"))} = ${sig(m3)} m^3"
                else "V = ${num(v.at("l"))} x ${num(v.at("w"))} x ${num(v.at("depth"))} = ${sig(m3)} m^3",
                "${sig(m3)} m^3 x 1,000 = ${sig(m3 * 1000)} L",
                "Time = ${sig(m3 * 1000)} L / ${num(v.at("q"))} L/s = ${sig(m3 * 1000 / v.at("q"))} s",
            )
        },
    )

    fun tankM3(v: Map<String, Double>): Double =
        if ((v["round"] ?: 0.0) == 1.0) PI * v.at("l") * v.at("l") / 4 * v.at("depth") else v.at("l") * v.at("w") * v.at("depth")

    private val pump = LiveTopic(
        id = "pump",
        title = "Pump power",
        summary = "Lift the tank higher and watch the power the pump needs.",
        notice = "Power grows with the flow and with the height. An old pump at 40% efficiency needs nearly twice the power of a good one at 75% for the same work.",
        formula = "P = density x g x Q x H / efficiency",
        source = Sources.POWER,
        knobs = listOf(
            Knob("head", "Total head", "m", 2.0, 40.0, 1.0, 25.0),
            Knob("q", "Flow", "L/s", 0.5, 10.0, 0.5, 5.0, 1),
            Knob("eff", "Pump efficiency", "%", 40.0, 90.0, 5.0, 70.0),
        ),
        readings = { v ->
            val water = Water.waterKw(v.at("q"), v.at("head"))
            listOf(
                Reading("Power the motor must give the pump", "${sig(water / (v.at("eff") / 100))} kW", true),
                Reading("Power that reaches the water", "${sig(water)} kW"),
                Reading("Lost in the pump", "${sig(water / (v.at("eff") / 100) - water)} kW"),
            )
        },
        steps = { v ->
            val water = Water.waterKw(v.at("q"), v.at("head"))
            listOf("Water power = 1,000 x 9.81 x ${num(v.at("q") / 1000)} x ${num(v.at("head"))} = ${num(Math.round(water * 1000).toDouble())} W", "P = ${sig(water)} kW / ${num(v.at("eff") / 100)} = ${sig(water / (v.at("eff") / 100))} kW")
        },
    )

    private val expansion = LiveTopic(
        id = "expansion",
        title = "A hot pipe grows",
        summary = "Heat the line and see how far its end moves.",
        notice = "The growth looks small, but a pipe held tight at both ends pushes hard on its supports and joints. That is why long hot lines have loops, offsets or expansion joints. The movement is drawn many times larger than life.",
        formula = "Growth = coefficient x length x change in temperature",
        source = Sources.EXPANSION,
        knobs = listOf(
            Knob("t2", "Hot", "\u00b0C", 30.0, 80.0, 1.0, 55.0),
            Knob("t1", "When installed", "\u00b0C", 15.0, 35.0, 1.0, 28.0),
            Knob("len", "Length", "m", 5.0, 40.0, 1.0, 24.0),
            Knob("a", "Pipe", start = COPPER, choices = listOf(Choice("Copper", COPPER), Choice("Steel", STEEL))),
        ),
        readings = { v ->
            val mm = Water.growthMm(v.at("a"), v.at("len"), v.at("t1"), v.at("t2"))
            listOf(
                Reading(if (mm < 0) "The pipe gets shorter by" else "The pipe gets longer by", "${sig(abs(mm))} mm", true),
                Reading("Change in temperature", "${num(v.at("t2") - v.at("t1"))} \u00b0C"),
                Reading("Coefficient", "${num(v.at("a") * 1e6)} millionths for each \u00b0C"),
            )
        },
        steps = { v ->
            val dt = v.at("t2") - v.at("t1")
            val mm = Water.growthMm(v.at("a"), v.at("len"), v.at("t1"), v.at("t2"))
            listOf("Change in temperature = ${num(v.at("t2"))} - ${num(v.at("t1"))} = ${num(dt)} \u00b0C", "Growth = ${num(v.at("a") * 1e6)} x 10^-6 x ${num(v.at("len"))} x ${num(dt)} = ${sig(mm / 1000)} m", "Growth = ${sig(mm)} mm")
        },
    )

    private val rain = LiveTopic(
        id = "rain",
        title = "Rain on a roof",
        summary = "Widen the roof or let it pour, and see what the downspout carries.",
        notice = "One millimetre of rain on one square metre is one litre. The flat, horizontal area counts, not the slope of the roof. The rain rate for a real design comes from the code and local records.",
        formula = "Q = horizontal area x rainfall / time",
        source = Sources.FLOW,
        knobs = listOf(
            Knob("area", "Roof area, measured flat", "m\u00b2", 20.0, 500.0, 10.0, 150.0),
            Knob("rain", "Rainfall", "mm/h", 10.0, 140.0, 5.0, 60.0),
        ),
        readings = { v ->
            val q = Water.roofLs(v.at("area"), v.at("rain"))
            listOf(
                Reading("Flow to the downspouts", "${sig(q)} L/s", true),
                Reading("In an hour", "${num(v.at("area") * v.at("rain"))} L"),
                Reading("In a minute", "${sig(q * 60)} L"),
            )
        },
        steps = { v ->
            val litres = v.at("area") * v.at("rain")
            listOf("${num(v.at("rain"))} mm of rain on ${num(v.at("area"))} m^2 = ${num(litres)} L in an hour", "Q = ${num(litres)} / 3,600 = ${sig(litres / 3600)} L/s")
        },
    )

    private val trap = LiveTopic(
        id = "trap",
        title = "Why a trap needs a vent",
        summary = "Block the vent, flush upstairs and watch the water seal.",
        notice = "Water falling in the stack pulls air along behind it. With an open vent, that air comes from the roof. With the vent blocked, it is pulled through the trap, the water seal goes with it, and sewer air can enter the room.",
        formula = "",
        source = "${Sources.LAW}, Section 5(j) and 5(k); ${Sources.IRR}, Rule I, Section 3(s)",
        knobs = listOf(Knob("vent", "Vent through the roof", start = 1.0, choices = listOf(Choice("Open", 1.0), Choice("Blocked", 0.0)))),
    )

    private val house = LiveTopic(
        id = "house",
        title = "Plumbing of a house",
        summary = "Tap any part to learn its name and its job.",
        notice = "Water comes in on the left. Waste leaves on the right, downhill all the way. The dashed pipes carry only air.",
        formula = "",
        source = "${Sources.LAW}, Section 5; ${Sources.IRR}, Rule I, Section 3",
    )

    val all: List<LiveTopic> = listOf(house, trap, slope, pressure, reducer, tank, pump, offset, expansion, rain)

    fun find(id: String): LiveTopic? = all.firstOrNull { it.id == id }

    /** The drawing that shows what a question is about, or null when none fits. */
    fun forQuestion(q: Question): LiveTopic? = forText(q.subtopic, q.formula)

    fun forText(subtopic: String, formula: String?): LiveTopic? {
        val f = formula.orEmpty()
        val id = when (subtopic) {
            "pressure", "pressure_and_head", "water_distribution" -> if ("x g" in f) "pressure" else null
            "flow" -> "reducer"
            "drainage_layout" -> "slope"
            "drainage_and_sewers" -> if (f.isBlank()) "house" else "slope"
            "trigonometry" -> if ("offset" in f) "offset" else null
            "volume_and_capacity", "storage_and_supply" -> "tank"
            "sewage_disposal" -> if ("L x W" in f) "tank" else null
            "pumps" -> "pump"
            "physics" -> if ("coefficient" in f) "expansion" else null
            "storm_drainage" -> "rain"
            "traps_and_vents" -> "trap"
            else -> null
        }
        return id?.let(::find)
    }
}
