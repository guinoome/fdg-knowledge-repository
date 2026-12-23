package ph.fdg.feis.mpreviewer.library

import java.util.concurrent.ConcurrentHashMap
import kotlin.math.floor

/**
 * The small formula language used by library calculators and trackers. It mirrors
 * scripts/expr.py in the library project; expr_cases.json holds answers both must give.
 * Formulas are data: they can only do arithmetic, never touch files, the network or the phone.
 *
 * A value that is unknown or impossible is "not a number", and any comparison with it is false.
 */
class FormulaException(message: String) : IllegalArgumentException(message)

internal sealed interface Node {
    class Num(val value: Double) : Node
    class Name(val name: String) : Node
    class Neg(val a: Node) : Node
    class Bin(val op: String, val a: Node, val b: Node) : Node
    class Call(val fn: String, val args: List<Node>) : Node
}

private val TOKEN = Regex("""\s*(?:(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|[-+*/^(),<>]))""")
private val COMPARE = setOf("<", "<=", ">", ">=", "==", "!=")
private val CONSTANTS = mapOf("pi" to Math.PI, "none" to Double.NaN)
private val ARITY: Map<String, IntRange> = mapOf(
    "if" to 3..3, "and" to 1..20, "or" to 1..20, "not" to 1..1, "has" to 1..1, "min" to 1..20, "max" to 1..20,
    "abs" to 1..1, "sqrt" to 1..1, "exp" to 1..1, "ln" to 1..1, "log10" to 1..1, "sin" to 1..1, "cos" to 1..1,
    "tan" to 1..1, "asin" to 1..1, "acos" to 1..1, "atan" to 1..1, "floor" to 1..1, "ceil" to 1..1,
    "round" to 2..2, "next" to 2..60, "solve" to 4..4,
)

private class Parser(private val text: String) {
    private enum class Kind { NUM, NAME, OP, END }
    private class Token(val kind: Kind, val text: String)

    private val tokens = buildList {
        val source = text.trimEnd()
        var i = 0
        while (i < source.length) {
            val m = TOKEN.matchAt(source, i) ?: throw FormulaException("unexpected text in $text")
            val (num, name, op) = m.destructured
            add(if (num.isNotEmpty()) Token(Kind.NUM, num) else if (name.isNotEmpty()) Token(Kind.NAME, name) else Token(Kind.OP, op))
            i = m.range.last + 1
        }
        add(Token(Kind.END, ""))
    }
    private var pos = 0
    private var depth = 0

    private fun peekOp(): String? = tokens[pos].let { if (it.kind == Kind.OP) it.text else null }
    private fun take(): Token = tokens[pos++]
    private fun expect(op: String) { if (peekOp() != op) throw FormulaException("expected $op in $text"); pos++ }

    fun parse(): Node {
        val tree = compare()
        if (tokens[pos].kind != Kind.END) throw FormulaException("unexpected ${tokens[pos].text} in $text")
        return tree
    }

    private fun compare(): Node {
        if (++depth > 100) throw FormulaException("formula is nested too deeply")
        val left = add()
        val op = peekOp()
        depth--
        return if (op != null && op in COMPARE) { pos++; Node.Bin(op, left, add()) } else left
    }

    private fun add(): Node {
        var left = mul()
        while (peekOp() == "+" || peekOp() == "-") { val op = take().text; left = Node.Bin(op, left, mul()) }
        return left
    }

    private fun mul(): Node {
        var left = unary()
        while (peekOp() == "*" || peekOp() == "/") { val op = take().text; left = Node.Bin(op, left, unary()) }
        return left
    }

    private fun unary(): Node {
        if (peekOp() == "-") { pos++; return Node.Neg(unary()) }
        val base = primary()
        return if (peekOp() == "^") { pos++; Node.Bin("^", base, unary()) } else base
    }

    private fun primary(): Node {
        val t = tokens[pos]
        if (t.kind == Kind.END) throw FormulaException("unexpected end of $text")
        pos++
        return when {
            t.kind == Kind.NUM -> Node.Num(t.text.toDouble())
            t.kind == Kind.NAME && peekOp() != "(" -> Node.Name(t.text)
            t.kind == Kind.NAME -> {
                expect("(")
                val args = mutableListOf(compare())
                while (peekOp() == ",") { pos++; args += compare() }
                expect(")")
                Node.Call(t.text, args)
            }
            t.text == "(" -> compare().also { expect(")") }
            else -> throw FormulaException("unexpected ${t.text} in $text")
        }
    }
}

class Formulas(functions: Map<String, PackFunction>) {
    private class Fn(val params: List<String>, val body: Node)

    private val parsed = ConcurrentHashMap<String, Node>()
    private val fns: Map<String, Fn> = functions.mapValues { (_, f) -> Fn(f.params, node(f.expr)) }

    private fun node(text: String): Node = parsed.getOrPut(text) { Parser(text).parse() }

    fun eval(text: String, env: Map<String, Double>): Double = Run().eval(node(text), env, 0)

    /** True when a condition holds. A condition that cannot be worked out does not hold. */
    fun holds(text: String, env: Map<String, Double>): Boolean = eval(text, env).let { !it.isNaN() && it != 0.0 }

    /** Names a formula needs from outside. Throws for unknown functions or a wrong number of values. */
    fun names(text: String): Set<String> = names(node(text), emptySet())

    /** Checks the shared functions themselves: each may use only its own parameters. */
    fun checkFunctions() = fns.forEach { (name, f) ->
        val extra = names(f.body, emptySet()) - f.params.toSet()
        if (extra.isNotEmpty() || name in ARITY) throw FormulaException("shared function $name is not valid")
    }

    private fun names(n: Node, bound: Set<String>): Set<String> = when (n) {
        is Node.Num -> emptySet()
        is Node.Name -> if (n.name in bound || n.name in CONSTANTS) emptySet() else setOf(n.name)
        is Node.Neg -> names(n.a, bound)
        is Node.Bin -> names(n.a, bound) + names(n.b, bound)
        is Node.Call -> {
            val sizes = ARITY[n.fn] ?: fns[n.fn]?.let { it.params.size..it.params.size } ?: throw FormulaException("unknown function ${n.fn}")
            if (n.args.size !in sizes) throw FormulaException("wrong number of values for ${n.fn}")
            if (n.fn == "solve") {
                val unknown = (n.args[0] as? Node.Name)?.name ?: throw FormulaException("solve needs a plain name first")
                names(n.args[1], bound) + names(n.args[2], bound) + names(n.args[3], bound + unknown)
            } else {
                n.args.flatMapTo(mutableSetOf()) { names(it, bound) }
            }
        }
    }

    private inner class Run {
        private var steps = 0

        fun eval(n: Node, env: Map<String, Double>, depth: Int): Double {
            if (++steps > MAX_STEPS || depth > 200) throw FormulaException("formula is too long to work out")
            val d = depth + 1
            return when (n) {
                is Node.Num -> n.value
                is Node.Name -> env[n.name] ?: CONSTANTS[n.name] ?: throw FormulaException("unknown name ${n.name}")
                is Node.Neg -> -eval(n.a, env, d)
                is Node.Bin -> binary(n.op, eval(n.a, env, d), eval(n.b, env, d))
                is Node.Call -> call(n, env, d)
            }
        }

        private fun binary(op: String, a: Double, b: Double): Double = when (op) {
            "+" -> a + b
            "-" -> a - b
            "*" -> a * b
            "/" -> a / b
            "^" -> if (a.isNaN() || b.isNaN()) Double.NaN else Math.pow(a, b)
            // Primitive comparisons follow IEEE rules, except that != must also be false for "not a number".
            "<" -> flag(a < b)
            "<=" -> flag(a <= b)
            ">" -> flag(a > b)
            ">=" -> flag(a >= b)
            "==" -> flag(a == b)
            "!=" -> flag(!a.isNaN() && !b.isNaN() && a != b)
            else -> throw FormulaException("unknown operator $op")
        }

        private fun call(n: Node.Call, env: Map<String, Double>, d: Int): Double {
            if (n.fn == "if") return eval(if (truthy(eval(n.args[0], env, d))) n.args[1] else n.args[2], env, d)
            if (n.fn == "solve") return solve(n.args, env, d)
            val v = n.args.map { eval(it, env, d) }
            fns[n.fn]?.let { f -> return eval(f.body, f.params.zip(v).toMap(), d) }
            val x = v[0]
            when (n.fn) {
                "has" -> return flag(!x.isNaN())
                "and" -> return flag(v.all(::truthy))
                "or" -> return flag(v.any(::truthy))
                "not" -> return flag(!truthy(x))
            }
            if (v.any { it.isNaN() }) return Double.NaN
            return when (n.fn) {
                "min" -> v.min()
                "max" -> v.max()
                "abs" -> Math.abs(x)
                "sqrt" -> Math.sqrt(x)
                "exp" -> Math.exp(x)
                "ln" -> Math.log(x)
                "log10" -> Math.log10(x)
                "sin" -> Math.sin(x)
                "cos" -> Math.cos(x)
                "tan" -> Math.tan(x)
                "asin" -> Math.asin(x)
                "acos" -> Math.acos(x)
                "atan" -> Math.atan(x)
                "floor" -> floor(x)
                "ceil" -> Math.ceil(x)
                "round" -> Math.pow(10.0, v[1]).let { p -> if (x.isInfinite()) x else floor(x * p + 0.5) / p }
                "next" -> v.drop(1).firstOrNull { it >= x - 1e-9 } ?: Double.NaN
                else -> throw FormulaException("unknown function ${n.fn}")
            }
        }

        private fun solve(args: List<Node>, env: Map<String, Double>, d: Int): Double {
            val name = (args[0] as Node.Name).name
            val inner = HashMap(env)
            var lo = eval(args[1], env, d)
            var hi = eval(args[2], env, d)
            fun f(x: Double): Double { inner[name] = x; return eval(args[3], inner, d) }
            val atLo = f(lo)
            val atHi = f(hi)
            if (atLo == 0.0) return lo
            if (atHi == 0.0) return hi
            if (!((atLo < 0 && atHi > 0) || (atHi < 0 && atLo > 0))) return Double.NaN
            repeat(60) {
                val mid = (lo + hi) / 2
                val at = f(mid)
                if (at.isNaN()) return Double.NaN
                if ((at < 0) == (atLo < 0)) lo = mid else hi = mid
            }
            return (lo + hi) / 2
        }
    }

    private companion object {
        const val MAX_STEPS = 3_000_000
        fun flag(b: Boolean) = if (b) 1.0 else 0.0
        fun truthy(v: Double) = !v.isNaN() && v != 0.0
    }
}
