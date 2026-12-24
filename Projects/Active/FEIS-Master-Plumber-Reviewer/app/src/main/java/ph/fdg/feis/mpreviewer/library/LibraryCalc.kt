package ph.fdg.feis.mpreviewer.library

import java.math.BigDecimal
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.time.format.FormatStyle
import java.util.Locale

class ToolResult(
    val values: Map<String, Double>,
    val alerts: List<LibAlert>,
    /** Inputs, steps and outputs together, for the drawing of a calculator. */
    val all: Map<String, Double> = values,
)

/** A calculator as the person sees it: which inputs apply, what needs fixing, and the answer once nothing does. */
class ToolState(val visible: Set<String>, val problems: Map<String, String>, val result: ToolResult?)

/** Values of each entry (its numbers and worked-out columns) and the totals of the book. */
class RegisterResult(val rows: List<Map<String, Double>>, val totals: Map<String, Double>)

object LibraryCalc {
    fun tool(tool: LibTool, inputs: Map<String, Double>, f: Formulas): ToolResult {
        val env = HashMap<String, Double>()
        tool.inputs.forEach { env[it.id] = inputs[it.id] ?: it.default }
        tool.steps.forEach { env[it.id] = f.eval(it.expr, env) }
        tool.outputs.forEach { env[it.id] = f.eval(it.expr, env) }
        return ToolResult(tool.outputs.associate { it.id to env.getValue(it.id) }, tool.alerts.filter { f.holds(it.shownWhen, env) }, env)
    }

    /** [raw] holds only what the person changed; everything else has its starting value. */
    fun evaluate(tool: LibTool, raw: Map<String, String>, f: Formulas): ToolState {
        val env = HashMap<String, Double>()
        val visible = mutableSetOf<String>()
        val problems = mutableMapOf<String, String>()
        tool.inputs.forEach { i ->
            val shown = i.shownWhen?.let { f.holds(it, env) } ?: true
            if (shown) visible += i.id
            val typed = raw[i.id]
            val problem = if (typed == null || i.choices.isNotEmpty()) null else Values.problem(typed, i.min, i.max)
            if (problem != null && shown) problems[i.id] = problem
            env[i.id] = if (problem == null) Values.input(i, typed) else i.default
        }
        val result = if (problems.isNotEmpty()) null else try { tool(tool, env, f) } catch (e: FormulaException) { null }
        return ToolState(visible, problems, result)
    }

    /** [today] is a day number (days since 1970-01-01), like every date in a register. */
    fun register(reg: LibRegister, settings: Map<String, Double>, entries: List<Map<String, Double>>, f: Formulas, today: Double): RegisterResult {
        val base = HashMap<String, Double>()
        reg.settings.forEach { base[it.id] = settings[it.id] ?: it.default }
        base["today"] = today
        // A blank number counts as its default, or as "not filled in" when it has none.
        val blanks = reg.fields.filter { !it.isText }.associate { it.id to (it.default ?: Double.NaN) }
        val rows = entries.map { entry ->
            val env = HashMap(base)
            blanks.forEach { (id, blank) -> env[id] = entry[id] ?: blank }
            reg.columns.forEach { env[it.id] = f.eval(it.expr, env) }
            (blanks.keys + reg.columns.map { it.id }).associateWith { env.getValue(it) }
        }
        val env = HashMap(base)
        env["n"] = rows.size.toDouble()
        (blanks.keys + reg.columns.map { it.id }).forEach { id ->
            val known = rows.map { it.getValue(id) }.filter { !it.isNaN() }
            env["sum_$id"] = known.sum()
            env["max_$id"] = known.maxOrNull() ?: Double.NaN
            env["min_$id"] = known.minOrNull() ?: Double.NaN
        }
        reg.totals.forEach { env[it.id] = f.eval(it.expr, env) }
        return RegisterResult(rows, reg.totals.associate { it.id to env.getValue(it.id) })
    }
}

/** How values are typed, stored and shown. Stored values are plain text: "1234.5", a day number, or words. */
object Values {
    /** Commas are accepted only between groups of three digits, so "1,5" is refused instead of read as 15. */
    private val NUMBER = Regex("-?(((\\d{1,3}(,\\d{3})+|\\d+)\\.?\\d*)|\\.\\d+)")

    fun number(raw: String?): Double? = raw?.trim()?.takeIf { NUMBER.matches(it) }?.replace(",", "")?.toDoubleOrNull()?.takeIf { it.isFinite() }

    /** 5.0 as "5", 0.00001 as "0.00001". */
    fun plain(v: Double): String = if (!v.isFinite()) "" else BigDecimal(v.toString()).stripTrailingZeros().toPlainString()

    fun date(day: Double): String =
        if (!day.isFinite()) "\u2013" else LocalDate.ofEpochDay(day.toLong()).format(DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM))

    fun show(v: Double, places: Int, unit: String): String {
        if (!v.isFinite()) return "\u2013"
        if (unit == "date") return date(v)
        if (unit == "flag") return if (v != 0.0) "Yes" else "No"
        var n = String.format(Locale.US, "%,.${places.coerceIn(0, 6)}f", v)
        if (n.startsWith("-") && n.none { it in '1'..'9' }) n = n.drop(1)
        return when (unit) {
            "" -> n
            "%" -> "$n%"
            else -> "$n $unit"
        }
    }

    /** What is wrong with a typed number, in words for the person typing; null when it is fine. */
    fun problem(raw: String, min: Double?, max: Double?): String? {
        val v = number(raw) ?: return "Enter a number, such as 12.5"
        return when {
            (min == null || v >= min) && (max == null || v <= max) -> null
            min != null && max != null -> "Use a value from ${tidy(min)} to ${tidy(max)}"
            min != null -> "Use ${tidy(min)} or more"
            else -> "Use ${tidy(max!!)} or less"
        }
    }

    /** A number as typed, with commas and only the decimals it has. */
    fun tidy(v: Double): String = show(v, decimals(v), "")

    private fun decimals(v: Double) = plain(v).substringAfter('.', "").length

    /** The text a person sees for a stored field value. */
    fun field(f: LibField, raw: String?): String = when {
        raw.isNullOrBlank() -> ""
        f.type == "choice" -> number(raw)?.let { v -> f.choices.firstOrNull { it.value == v }?.label } ?: ""
        f.type == "date" -> number(raw)?.let(::date) ?: ""
        f.type == "number" -> number(raw)?.let(::tidy) ?: raw
        else -> raw
    }

    /** The value of a calculator input or tracker setting; a missing or outdated one has its starting value. */
    fun input(i: LibInput, raw: String?): Double {
        val v = number(raw) ?: return i.default
        return if (i.choices.isNotEmpty() && i.choices.none { it.value == v }) i.default else v
    }

    /** What the formulas see: every numeric field that has been filled in. */
    fun numbers(reg: LibRegister, raw: Map<String, String>): Map<String, Double> =
        reg.fields.filter { !it.isText }.mapNotNull { f -> number(raw[f.id])?.let { f.id to it } }.toMap()

    /** Fills {id} in a template. A line whose values are all blank is left out. */
    fun fill(template: String, reg: LibRegister, raw: Map<String, String>, row: Map<String, Double>): String {
        val slot = Regex("\\{(\\w+)\\}")
        fun value(id: String): String = reg.fields.firstOrNull { it.id == id }?.let { field(it, raw[id]) }
            ?: reg.columns.firstOrNull { it.id == id }?.let { c -> row[id]?.takeIf { it.isFinite() }?.let { show(it, c.places, if (c.unit == "date" || c.unit == "flag") c.unit else "") } }
            ?: ""
        return template.lines().mapNotNull { line ->
            val ids = slot.findAll(line).map { it.groupValues[1] }.toList()
            if (ids.isNotEmpty() && ids.all { value(it).isBlank() }) null else slot.replace(line) { value(it.groupValues[1]) }
        }.joinToString("\n")
    }

    /** The one-line description under an entry's name, without separators left behind by blank values. */
    fun subtitle(reg: LibRegister, raw: Map<String, String>, row: Map<String, Double>): String =
        reg.line.split(" \u00b7 ").map { fill(it, reg, raw, row).trim() }.filter { it.isNotEmpty() }.joinToString(" \u00b7 ")

    /** A spreadsheet file of the whole book: the lines, then the totals. */
    fun csv(reg: LibRegister, entries: List<Map<String, String>>, result: RegisterResult): String {
        // A cell that starts like a formula is quoted so that a spreadsheet shows it and never runs it.
        fun text(s: String): String {
            val safe = if (s.isNotEmpty() && s[0] in "=+-@\t\r") "'$s" else s
            return if (safe.any { it in "\",\n\r" }) "\"" + safe.replace("\"", "\"\"") + "\"" else safe
        }
        fun value(o: LibOutput, v: Double): String = when {
            !v.isFinite() -> ""
            o.unit == "date" -> LocalDate.ofEpochDay(v.toLong()).toString()
            o.unit == "flag" -> if (v != 0.0) "Yes" else "No"
            else -> String.format(Locale.US, "%.${o.places.coerceIn(0, 6)}f", v)
        }
        fun title(o: LibOutput) = text(if (o.unit.isBlank() || o.unit == "date" || o.unit == "flag") o.label else "${o.label} (${o.unit})")
        return buildString {
            append('\uFEFF')
            append((reg.fields.map { text(it.label) } + reg.shown.map(::title)).joinToString(",")).append("\r\n")
            entries.forEachIndexed { i, raw ->
                val row = result.rows[i]
                val cells = reg.fields.map { f ->
                    val v = raw[f.id]
                    when (f.type) {
                        "number" -> number(v)?.let(::plain) ?: ""
                        "date" -> number(v)?.let { LocalDate.ofEpochDay(it.toLong()).toString() } ?: ""
                        else -> text(field(f, v))
                    }
                } + reg.shown.map { value(it, row.getValue(it.id)) }
                append(cells.joinToString(",")).append("\r\n")
            }
            append("\r\n")
            reg.totals.forEach { append(title(it)).append(',').append(value(it, result.totals.getValue(it.id))).append("\r\n") }
        }
    }
}
