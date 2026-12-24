package ph.fdg.feis.mpreviewer.live

import kotlinx.serialization.Serializable
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.sin
import kotlin.random.Random

/**
 * One exam task answered on a drawing. It carries everything needed to show, mark and explain it,
 * so a finished exam reads the same for ever, even after an update changes how tasks are made.
 *
 * A task with a [knob] asks for a value; one with [points] asks for places on the house, in order
 * when there is more than one.
 */
@Serializable
data class LiveTask(
    val template: String,
    val drawing: String,
    val prompt: String,
    val given: List<String> = emptyList(),
    val values: Map<String, Double> = emptyMap(),
    val knob: Knob? = null,
    val target: Double = 0.0,
    val tolerance: Double = 0.0,
    val points: List<String> = emptyList(),
    val answer: List<String> = emptyList(),
    val fault: String = "",
    /** The right answer in words. */
    val right: String,
    val explanation: String,
    val formula: String = "",
    val steps: List<String> = emptyList(),
    val source: String,
) {
    fun isRight(value: Double): Boolean = abs(value - target) <= tolerance + 1e-9
    fun isRight(taps: List<String>): Boolean = taps == answer
}

@Serializable
data class LiveAnswer(
    val value: Double? = null,
    val taps: List<String> = emptyList(),
    val correct: Boolean,
    val timedOut: Boolean = false,
    val seconds: Int = 0,
    val points: Int = 0,
)

/** Tasks are answered in order, so the number of answers is also the place reached. */
@Serializable
data class LiveRound(val tasks: List<LiveTask>, val answers: List<LiveAnswer> = emptyList(), val secondsEach: Int = 0) {
    val finished get() = answers.size >= tasks.size
    val correct get() = answers.count { it.correct }
    val points get() = answers.sumOf { it.points }

    /** Right answers in a row, up to now. */
    val streak get() = answers.takeLastWhile { it.correct }.size
    val bestStreak: Int get() {
        var best = 0
        var run = 0
        answers.forEach { run = if (it.correct) run + 1 else 0; best = max(best, run) }
        return best
    }
    val missed get() = tasks.zip(answers).filter { !it.second.correct }.map { it.first.template }.distinct()
}

object LiveExam {
    const val RIGHT_POINTS = 100
    const val QUICK_POINTS = 50

    /** 100 for a right answer, and up to 50 more for the time left when there is a clock. */
    fun points(correct: Boolean, secondsEach: Int, secondsUsed: Int): Int =
        if (!correct) 0 else RIGHT_POINTS + if (secondsEach == 0) 0 else QUICK_POINTS * (secondsEach - secondsUsed).coerceIn(0, secondsEach) / secondsEach

    private class Template(val id: String, val topic: String, val make: (Random) -> LiveTask)

    /** The same [seed] always gives the same exam. No kind of task comes twice in a mixed exam. */
    fun mixed(seed: Long, count: Int, secondsEach: Int): LiveRound {
        val random = Random(seed)
        val onHouse = (count * 2 / 5).coerceAtMost(house.size)
        val picked = values.shuffled(random).take(count - onHouse) + house.shuffled(random).take(onHouse)
        return LiveRound(picked.shuffled(random).map { it.make(random) }, secondsEach = secondsEach)
    }

    /** Only some kinds of task, with new numbers each time they come round. */
    fun of(seed: Long, templates: List<String>, count: Int, secondsEach: Int): LiveRound {
        val random = Random(seed)
        val chosen = (values + house).filter { it.id in templates }
        val tasks = LinkedHashMap<String, LiveTask>() // keyed by what the person sees, so no task is repeated
        var tries = 0
        while (chosen.isNotEmpty() && tasks.size < count && tries < count * 20) {
            val task = chosen[tries++ % chosen.size].make(random)
            tasks.putIfAbsent(task.prompt + task.given + task.fault, task)
        }
        return LiveRound(tasks.values.toList(), secondsEach = secondsEach)
    }

    /** The kinds of task that go with a drawing. */
    fun templatesFor(topic: String): List<String> = (values + house).filter { it.topic == topic }.map { it.id }

    val templateIds: List<String> get() = (values + house).map { it.id }

    // ---- Tasks that ask for a value ----

    private fun <T> Random.of(vararg items: T): T = items[nextInt(items.size)]

    /** A starting position that is plainly wrong, so doing nothing is never the right answer. */
    private fun Random.away(knob: Knob, target: Double, tolerance: Double): Knob {
        val clear = max(tolerance * 3, (knob.max - knob.min) / 12)
        val spots = (1..9).map { knob.snap(knob.min + (knob.max - knob.min) * it / 10) }.filter { abs(it - target) > clear }
        return knob.copy(start = spots[nextInt(spots.size)])
    }

    private fun Random.value(
        template: String, drawing: String, prompt: String, given: List<String>, values: Map<String, Double>, knob: Knob, target: Double,
        tolerance: Double, right: String, explanation: String, formula: String, steps: List<String>, source: String,
    ) = LiveTask(
        template, drawing, prompt, given, values, away(knob, target, tolerance), target, tolerance,
        right = right, explanation = explanation, formula = formula, steps = steps, source = source,
    )

    private const val WATER = "Water = 1,000 kg/m^3, g = 9.81 m/s^2"

    private val values: List<Template> = listOf(
        Template("slope-fall", "slope") { r ->
            val (len, slope) = r.of(6.0, 8.0, 10.0, 12.0, 15.0, 18.0, 20.0, 24.0) to r.of(1.0, 1.5, 2.0, 2.5, 3.0, 4.0)
            val fall = Water.fallMm(len, slope)
            r.value(
                "slope-fall", "slope", "Lay this drain at a ${num(slope)}% slope. Drag its low end to the right fall.",
                listOf("Length = ${num(len)} m", "Slope = ${num(slope)}%"), mapOf("len" to len, "slope" to slope),
                Knob("fall", "Fall", "mm", 0.0, 1000.0, 5.0), fall, max(5.0, fall * 0.02), "${num(fall)} mm",
                "Slope is the fall divided by the length. Two percent means 2 cm down for every metre along.",
                "Fall = length x slope / 100", listOf("Fall = ${num(len)} x ${num(slope)} / 100 = ${num(fall / 1000)} m", "Fall = ${num(fall)} mm"), Sources.PERCENT,
            )
        },
        Template("slope-invert", "slope") { r ->
            val (len, slope) = r.of(8.0, 10.0, 12.0, 15.0, 18.0, 20.0) to r.of(1.0, 1.5, 2.0, 2.5, 3.0)
            val upper = r.of(2.4, 2.8, 3.2, 3.6, 4.0)
            val lower = upper - len * slope / 100
            r.value(
                "slope-invert", "slope", "The upper end of this sewer has its invert at ${num(upper)} m. Set the invert elevation of the lower end.",
                listOf("Length = ${num(len)} m", "Slope = ${num(slope)}%", "Upper invert = ${num(upper)} m"),
                mapOf("len" to len, "slope" to slope, "upper" to upper),
                Knob("lower", "Lower invert", "m", num(upper - 1).toDouble(), upper, 0.005, places = 3), lower, 0.01, "${num(lower)} m",
                "The invert is the inside bottom of the pipe. Going downstream it drops by slope times length.",
                "Lower invert = upper invert - (slope x length)",
                listOf("Drop = ${num(slope / 100)} x ${num(len)} = ${num(len * slope / 100)} m", "Lower invert = ${num(upper)} - ${num(len * slope / 100)} = ${num(lower)} m"), Sources.PERCENT,
            )
        },
        Template("slope-find", "slope") { r ->
            val (len, slope) = r.of(5.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0) to r.of(1.0, 1.25, 1.5, 2.0, 2.25, 2.5, 3.0)
            val fall = Water.fallMm(len, slope)
            r.value(
                "slope-find", "slope", "A level shows that this drain falls ${num(fall)} mm over ${num(len)} m. Set its slope.",
                listOf("Fall = ${num(fall)} mm", "Length = ${num(len)} m"), mapOf("len" to len),
                Knob("slope", "Slope", "%", 0.0, 4.0, 0.05, places = 2), slope, 0.05, "${num(slope)}%",
                "Put both in the same unit before you divide: millimetres over millimetres.",
                "Slope (%) = fall / length x 100", listOf("${num(len)} m = ${num(len * 1000)} mm", "Slope = ${num(fall)} / ${num(len * 1000)} x 100 = ${num(slope)}%"), Sources.PERCENT,
            )
        },
        Template("pressure-level", "pressure") { r ->
            val tap = r.of(1.0, 1.5, 3.0, 4.5, 6.0, 7.5)
            val want = Math.round(Water.kpa(r.nextInt(8, 29).toDouble())).toDouble()
            val head = want / KPA_PER_METRE
            r.value(
                "pressure-level", "pressure", "The faucet must read ${num(want)} kPa with no water flowing. Drag the tank until its water level is high enough.",
                listOf("Faucet height = ${num(tap)} m above ground", WATER), mapOf("tap" to tap, "want" to want),
                Knob("level", "Water level above ground", "m", 2.0, 40.0, 0.1, places = 1), tap + head, 0.3, "${sig(tap + head)} m above ground",
                "Work out the height of water that gives the pressure, then add the height of the faucet, because the level is measured from the ground.",
                "h = p / (density x g)",
                listOf("h = ${num(want * 1000)} / (1,000 x 9.81) = ${sig(head)} m above the faucet", "Water level = ${sig(head)} + ${num(tap)} = ${sig(tap + head)} m"), Sources.PRESSURE,
            )
        },
        Template("pressure-gauge", "pressure") { r ->
            val (level, tap) = r.nextInt(12, 39).toDouble() to r.of(1.0, 1.5, 3.0, 4.5, 6.0, 9.0)
            val head = level - tap
            val p = Water.kpa(head)
            r.value(
                "pressure-gauge", "pressure", "No water is flowing. Turn the needle to what the gauge at the faucet reads.",
                listOf("Water level = ${num(level)} m above ground", "Faucet = ${num(tap)} m above ground", WATER), mapOf("level" to level, "tap" to tap),
                Knob("kpa", "Gauge", "kPa", 0.0, Dial.KPA, 1.0), p, max(1.0, p * 0.02), "${sig(p)} kPa",
                "Only the height of water above the faucet makes pressure there, so take the faucet's height off first.",
                "p = density x g x (water level - faucet height)",
                listOf("Height = ${num(level)} - ${num(tap)} = ${num(head)} m", "p = 1,000 x 9.81 x ${num(head)} = ${num(p * 1000)} Pa", "p = ${sig(p)} kPa"), Sources.PRESSURE,
            )
        },
        Template("riser-base", "pressure") { r ->
            val h = r.nextInt(6, 22).toDouble()
            val (need, loss) = r.of(55.0, 70.0, 80.0, 100.0) to r.of(20.0, 30.0, 40.0, 45.0, 60.0)
            val p = need + Water.kpa(h) + loss
            r.value(
                "riser-base", "riser", "Turn the needle to the pressure needed at the foot of this riser while the top shower is running.",
                listOf("Shower = ${num(h)} m above the gauge", "Shower needs ${num(need)} kPa", "Friction takes ${num(loss)} kPa", WATER), mapOf("h" to h, "need" to need, "loss" to loss),
                Knob("kpa", "Gauge", "kPa", 0.0, Dial.KPA, 1.0), p, max(1.0, p * 0.02), "${sig(p)} kPa",
                "The pressure at the foot must lift the water, overcome friction and still leave what the shower needs.",
                "p(base) = p(fixture) + density x g x h + friction loss",
                listOf("Lift = 9.81 x ${num(h)} = ${num(Water.kpa(h))} kPa", "p = ${num(need)} + ${num(Water.kpa(h))} + ${num(loss)} = ${sig(p)} kPa"), Sources.PRESSURE,
            )
        },
        Template("reducer-speed", "reducer") { r ->
            val (d1, d2) = r.of(50.0 to 25.0, 75.0 to 50.0, 100.0 to 50.0, 100.0 to 75.0, 150.0 to 100.0, 65.0 to 40.0, 80.0 to 50.0, 80.0 to 40.0)
            val v1 = r.of(0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 1.8)
            val v2 = v1 * (d1 / d2) * (d1 / d2)
            r.value(
                "reducer-speed", "reducer", "Turn the needle to the speed of the water in the smaller pipe.",
                listOf("Large pipe = ${num(d1)} mm inside", "Small pipe = ${num(d2)} mm inside", "Speed in the large pipe = ${num(v1)} m/s"), mapOf("d1" to d1, "d2" to d2, "v1" to v1),
                Knob("speed", "Speed in the small pipe", "m/s", 0.0, Dial.SPEED, 0.05, places = 2), v2, max(0.05, v2 * 0.03), "${sig(v2)} m/s",
                "The same litres pass both pipes each second. The speed goes up by the square of the ratio of the diameters, not by the ratio itself.",
                "v2 = v1 x (d1 / d2)^2", listOf("d1 / d2 = ${num(d1)} / ${num(d2)} = ${sig(d1 / d2, 4)}", "v2 = ${num(v1)} x ${sig(d1 / d2, 4)}^2 = ${sig(v2)} m/s"), Sources.FLOW,
            )
        },
        Template("pipe-speed", "reducer") { r ->
            val d = r.of(40.0, 50.0, 65.0, 75.0, 80.0, 100.0)
            val q = r.of(2.0, 2.5, 3.0, 4.0, 5.0, 6.0)
            val v = Water.speed(q, d)
            r.value(
                "pipe-speed", "reducer", "This pipe runs full at ${num(q)} L/s. Turn the needle to the average speed of the water.",
                listOf("Inside diameter = ${num(d)} mm", "Flow = ${num(q)} L/s"), mapOf("d1" to d, "d2" to d, "q" to q),
                Knob("speed", "Speed", "m/s", 0.0, Dial.SPEED, 0.05, places = 2), v, max(0.05, v * 0.03), "${sig(v)} m/s",
                "Change the flow to cubic metres each second and the diameter to metres before you divide.",
                "v = Q / A, with A = pi x d^2 / 4",
                listOf("A = pi x ${num(d / 1000)}^2 / 4 = ${sig(Water.areaM2(d))} m^2", "v = ${num(q / 1000)} / ${sig(Water.areaM2(d))} = ${sig(v)} m/s"), Sources.FLOW,
            )
        },
        Template("offset-cut", "offset") { r ->
            val (offset, angle) = r.of(200.0, 250.0, 300.0, 350.0, 400.0, 450.0, 500.0, 600.0) to r.of(22.5, 30.0, 45.0, 60.0)
            val travel = Water.travel(offset, angle)
            val s = sin(Math.toRadians(angle))
            r.value(
                "offset-cut", "cut", "Mark this pipe at the travel, the centre-to-centre length of the slanted piece.",
                listOf("Offset = ${num(offset)} mm", "Fittings = ${num(angle)} degrees"), mapOf("offset" to offset, "angle" to angle),
                Knob("travel", "Cut mark", "mm", 0.0, 1800.0, 5.0), travel, max(10.0, travel * 0.015), "${sig(travel, 4)} mm",
                "The slanted piece is the long side of a right triangle and the offset is the side opposite the angle. On site, take off the fitting allowance before you cut.",
                "Travel = offset / sin(angle)", listOf("sin(${num(angle)} degrees) = ${sig(s, 4)}", "Travel = ${num(offset)} / ${sig(s, 4)} = ${sig(travel, 4)} mm"), Sources.TRIANGLE,
            )
        },
        Template("tank-depth", "tank") { r ->
            val (l, w) = r.of(1.5, 1.6, 1.8, 2.0, 2.4, 2.5, 3.0) to r.of(1.0, 1.2, 1.5)
            val depth = r.nextInt(6, 19) / 10.0
            val litres = Math.round(l * w * depth * 1000).toDouble()
            r.value(
                "tank-depth", "tank", "Fill this tank until it holds ${num(litres)} L. Drag the water to the right depth.",
                listOf("Inside length = ${num(l)} m", "Inside width = ${num(w)} m"), mapOf("l" to l, "w" to w, "round" to 0.0),
                Knob("depth", "Water depth", "m", 0.0, 3.0, 0.05, places = 2), depth, 0.05, "${num(depth)} m",
                "Change litres to cubic metres first, then divide by the floor area of the tank.",
                "V = L x W x h, so h = V / (L x W)", listOf("V = ${num(litres)} / 1,000 = ${num(litres / 1000)} m^3", "h = ${num(litres / 1000)} / (${num(l)} x ${num(w)}) = ${num(depth)} m"), Sources.VOLUME,
            )
        },
        Template("round-depth", "tank") { r ->
            val d = r.of(1.2, 1.5, 1.6, 1.8, 2.0)
            val litres = Math.round(PI * d * d / 4 * (r.nextInt(7, 24) / 10.0) * 100) * 10.0
            val area = PI * d * d / 4
            val depth = litres / 1000 / area
            r.value(
                "round-depth", "tank", "Fill this round tank until it holds ${num(litres)} L. Drag the water to the right depth.",
                listOf("Inside diameter = ${num(d)} m"), mapOf("l" to d, "w" to d, "round" to 1.0),
                Knob("depth", "Water depth", "m", 0.0, 3.0, 0.05, places = 2), depth, 0.05, "${sig(depth)} m",
                "Use the radius, half of the diameter, for the area of the circle.",
                "V = pi x r^2 x h, so h = V / (pi x r^2)", listOf("Area = pi x ${num(d / 2)}^2 = ${sig(area, 4)} m^2", "h = ${num(litres / 1000)} / ${sig(area, 4)} = ${sig(depth)} m"), Sources.VOLUME,
            )
        },
        Template("pump-power", "pump") { r ->
            val (q, head) = r.of(2.0, 3.0, 4.0, 5.0, 6.0, 8.0) to r.nextInt(12, 37).toDouble()
            val eff = r.of(60.0, 65.0, 70.0, 75.0)
            val water = Water.waterKw(q, head)
            val p = water / (eff / 100)
            r.value(
                "pump-power", "pump", "Turn the needle to the power the motor must give this pump.",
                listOf("Flow = ${num(q)} L/s", "Total head = ${num(head)} m", "Pump efficiency = ${num(eff)}%", WATER), mapOf("q" to q, "head" to head, "eff" to eff),
                Knob("kw", "Power to the pump", "kW", 0.0, Dial.KW, 0.05, places = 2), p, max(0.05, p * 0.03), "${sig(p)} kW",
                "The motor must give more than the water receives, so divide by the efficiency. Multiplying would give less, which cannot be right.",
                "P = density x g x Q x H / efficiency",
                listOf("Water power = 1,000 x 9.81 x ${num(q / 1000)} x ${num(head)} = ${num(Math.round(water * 1000).toDouble())} W", "P = ${sig(water, 4)} / ${num(eff / 100)} = ${sig(p)} kW"), Sources.POWER,
            )
        },
        Template("expansion-gap", "expansion") { r ->
            val (name, a) = r.of("copper" to COPPER, "steel" to STEEL)
            val len = r.of(12.0, 15.0, 18.0, 20.0, 24.0, 30.0, 36.0)
            val (t1, t2) = r.nextInt(24, 32).toDouble() to r.of(55.0, 60.0, 65.0, 70.0)
            val mm = Water.growthMm(a, len, t1, t2)
            r.value(
                "expansion-gap", "expansion", "Hot water now runs in this $name line. Drag its free end to show how much longer it becomes.",
                listOf("Length = ${num(len)} m", "Installed at ${num(t1)} \u00b0C, now ${num(t2)} \u00b0C", "Coefficient = ${num(a * 1e6)} x 10^-6 for each \u00b0C"), mapOf("len" to len, "t1" to t1, "t2" to t2, "a" to a),
                Knob("grow", "Growth", "mm", 0.0, 45.0, 0.5, places = 1), mm, max(0.5, mm * 0.03), "${sig(mm)} mm",
                "Use the change in temperature, not the final temperature. Then change metres to millimetres.",
                "Growth = coefficient x length x change in temperature",
                listOf("Change in temperature = ${num(t2)} - ${num(t1)} = ${num(t2 - t1)} \u00b0C", "Growth = ${num(a * 1e6)} x 10^-6 x ${num(len)} x ${num(t2 - t1)} = ${sig(mm / 1000)} m", "Growth = ${sig(mm)} mm"), Sources.EXPANSION,
            )
        },
        Template("rain-flow", "rain") { r ->
            val (area, rain) = r.of(80.0, 120.0, 150.0, 200.0, 240.0, 300.0, 360.0, 400.0) to r.of(30.0, 45.0, 60.0, 90.0, 120.0)
            val q = Water.roofLs(area, rain)
            r.value(
                "rain-flow", "rain", "All the rain on this roof runs off. Turn the needle to the flow in the downspout.",
                listOf("Roof area, measured flat = ${num(area)} m^2", "Rainfall = ${num(rain)} mm in an hour"), mapOf("area" to area, "rain" to rain),
                Knob("flow", "Flow", "L/s", 0.0, Dial.FLOW, 0.1, places = 1), q, max(0.1, q * 0.03), "${sig(q)} L/s",
                "One millimetre of rain on one square metre is one litre, so the litres in an hour are area times rainfall.",
                "Q = area x rainfall depth / time", listOf("In an hour: ${num(area)} x ${num(rain)} = ${num(area * rain)} L", "Q = ${num(area * rain)} / 3,600 = ${sig(q)} L/s"), Sources.FLOW,
            )
        },
    )

    // ---- Tasks answered on the house ----

    private fun name(id: String, prompt: String, why: String) = Template("name-$id", "house") {
        val part = House.part(id)
        LiveTask("name-$id", "house", prompt, points = House.namePoints, answer = listOf(id), right = "${House.letter(House.namePoints, id)}, the ${part.name.lowercase()}", explanation = why, source = part.source)
    }

    private fun fault(id: String, at: String, what: String, why: String, source: String) = Template("fault-$id", "house") {
        LiveTask(
            "fault-$id", "house", "An inspector finds one fault in this house. Tap it.", points = House.faultPoints, answer = listOf(at), fault = id,
            right = "${House.letter(House.faultPoints, at)}: $what", explanation = why, source = source,
        )
    }

    private fun path(id: String, prompt: String, why: String, vararg order: String) = Template("path-$id", "house") {
        LiveTask(
            "path-$id", "house", prompt, points = House.pathPoints, answer = order.toList(),
            right = order.joinToString(", then ") { "${House.letter(House.pathPoints, it)} (${House.part(it).name.lowercase()})" }, explanation = why,
            source = "${Sources.IRR}, Rule I, Section 3(c)",
        )
    }

    private val house: List<Template> = listOf(
        name("sinkTrap", "Tap the part that stays full of water to keep sewer air out of the kitchen.", "It is the trap. Section 5(j) of RA 1378 asks for a water-seal trap at each fixture that is directly connected to the drainage system."),
        name("ventTop", "Tap the open end that must reach the outer air.", "It is the vent terminal. Section 5(l) of RA 1378 asks each terminal to extend to the outer air, placed so that it does not clog or return foul air to the building."),
        name("ventPipe", "Tap the pipe that brings air to the drain of the kitchen sink, so that its trap is not sucked dry.", "It is the vent pipe of the sink. The IRR describes the vent system as pipes that give a flow of air to protect trap seals from siphonage and back pressure."),
        name("cleanout", "Tap the place where the drain can be opened for cleaning.", "It is the cleanout. Section 5(h) of RA 1378 asks for adequate cleanouts, arranged so that the pipes may be readily cleaned."),
        name("sewer", "Tap the part that starts at the end of the building drain and carries its discharge away.", "It is the building sewer. By the IRR it starts from the end of the building drain and takes what the drain discharges."),
        name("drain", "Tap the horizontal pipe inside the building that gathers the waste and passes it to the building sewer.", "It is the building drain. The building sewer begins where this pipe ends."),
        fault("noTrap", "sinkTrap", "the kitchen sink has no trap", "The sink drains straight into the pipe, so nothing keeps sewer air out of the kitchen. Each fixture directly connected to the drainage system needs a water-seal trap.", "${Sources.LAW}, Section 5(j)"),
        fault("ventInside", "ventTop", "the vent ends under the roof", "The vent stops in the space under the roof and lets foul air into the building. Its terminal has to extend to the outer air.", "${Sources.LAW}, Section 5(l)"),
        fault("well", "entry", "an unsafe well is joined to the water pipe", "The clean water pipe is connected to a well that failed its water test. The water supply may not be connected with an unsafe supply.", "${Sources.LAW}, Section 5(a)"),
        fault("beamCut", "beam", "the beam is cut through for a pipe", "The pipe was run through a deep cut in the beam that carries the upper floor. Plumbing must be installed with regard to the strength of structural members.", "${Sources.LAW}, Section 5(u)"),
        fault("creek", "outlet", "untreated sewage runs into a creek", "The sewer ends in a creek. Harmful waste must first be made harmless by an accepted form of treatment, and where there is a public sewer the building connects to it.", "${Sources.LAW}, Section 5(v) and 5(e)"),
        path("sink", "Follow the waste water of the kitchen sink. Tap four letters in the order the water passes them.", "The waste leaves through the trap, falls to the building drain, goes on into the building sewer and ends in the public sewer. The vent carries only air and the cleanout stays closed.", "sinkTrap", "drain", "sewer", "outlet"),
        path("wc", "Follow the waste of the toilet upstairs. Tap five letters in the order it passes them.", "From the toilet it falls down the stack to the building drain, goes on into the building sewer and ends in the public sewer.", "wc", "stack", "drain", "sewer", "outlet"),
    )
}
