"""The small formula language used by library calculators and trackers.

An app that shows the library needs its own implementation; the last one is library/Formulas.kt
at the tag mpr-v0.3.0. Both must give the same answers: the builder stores results from this one
in the pack, and the app recomputes them before it accepts the pack. Formulas are data; nothing here can touch files, the network or the phone.

Numbers, names, + - * / ^ (right-associative, tighter than a leading minus), comparisons
(1 for true, 0 for false), and these functions:
  if(c,a,b) and(..) or(..) not(x) has(x) min max abs sqrt exp ln log10 sin cos tan asin acos
  atan floor ceil round(x,places) next(x,s1,s2,..) solve(name,low,high,formula)
The names pi and none are built in. An unknown or impossible value is "not a number" (none), and any comparison with it is false.
"""
from __future__ import annotations

import math
import re

TOKEN = re.compile(r"\s*(?:(\d+(?:\.\d*)?(?:[eE][+-]?\d+)?|\.\d+)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|==|!=|[-+*/^(),<>]))")
NAN, INF = math.nan, math.inf
CONSTANTS = {"pi": math.pi, "none": math.nan}
MAX_STEPS = 3_000_000
ARITY = {"if": (3, 3), "and": (1, 20), "or": (1, 20), "not": (1, 1), "has": (1, 1), "min": (1, 20), "max": (1, 20),
         "abs": (1, 1), "sqrt": (1, 1), "exp": (1, 1), "ln": (1, 1), "log10": (1, 1), "sin": (1, 1), "cos": (1, 1),
         "tan": (1, 1), "asin": (1, 1), "acos": (1, 1), "atan": (1, 1), "floor": (1, 1), "ceil": (1, 1),
         "round": (2, 2), "next": (2, 60), "solve": (4, 4)}


class ExprError(ValueError):
    pass


def tokenize(text: str) -> list[tuple[str, str]]:
    out, i, text = [], 0, text.rstrip()
    while i < len(text):
        m = TOKEN.match(text, i)
        if not m:
            raise ExprError(f"unexpected {text[i:i + 8]!r} in {text!r}")
        out.append(("num", m[1]) if m[1] else ("name", m[2]) if m[2] else ("op", m[3]))
        i = m.end()
    return out + [("end", "")]


def parse(text: str):
    toks, pos = tokenize(text), 0

    def peek():
        return toks[pos][1] if toks[pos][0] in ("op", "end") else None

    def take(op=None):
        nonlocal pos
        t = toks[pos]
        if op is not None and t != ("op", op):
            raise ExprError(f"expected {op!r} in {text!r}")
        pos += 1
        return t

    def compare():
        left = add()
        if peek() in ("<", "<=", ">", ">=", "==", "!="):
            op = take()[1]
            left = ("bin", op, left, add())
        return left

    def add():
        left = mul()
        while peek() in ("+", "-"):
            op = take()[1]
            left = ("bin", op, left, mul())
        return left

    def mul():
        left = unary()
        while peek() in ("*", "/"):
            op = take()[1]
            left = ("bin", op, left, unary())
        return left

    def unary():
        if peek() == "-":
            take()
            return ("neg", unary())
        base = primary()
        if peek() == "^":
            take()
            return ("bin", "^", base, unary())
        return base

    def primary():
        kind, val = take()
        if kind == "num":
            return ("num", float(val))
        if kind == "name":
            if peek() != "(":
                return ("var", val)
            take("(")
            args = [compare()]
            while peek() == ",":
                take()
                args.append(compare())
            take(")")
            return ("call", val, args)
        if (kind, val) == ("op", "("):
            inner = compare()
            take(")")
            return inner
        raise ExprError(f"unexpected {val or 'end'!r} in {text!r}")

    tree = compare()
    if toks[pos][0] != "end":
        raise ExprError(f"unexpected {toks[pos][1]!r} in {text!r}")
    return tree


def names(tree, functions, bound=frozenset()) -> set[str]:
    """Free variable names. Raises for unknown functions or a wrong number of arguments."""
    kind = tree[0]
    if kind == "num":
        return set()
    if kind == "var":
        return set() if tree[1] in bound or tree[1] in CONSTANTS else {tree[1]}
    if kind == "neg":
        return names(tree[1], functions, bound)
    if kind == "bin":
        return names(tree[2], functions, bound) | names(tree[3], functions, bound)
    _, fn, args = tree
    if fn in ARITY:
        lo, hi = ARITY[fn]
    elif fn in functions:
        lo = hi = len(functions[fn][0])
    else:
        raise ExprError(f"unknown function {fn}")
    if not lo <= len(args) <= hi:
        raise ExprError(f"{fn} takes {lo} to {hi} values, not {len(args)}")
    if fn == "solve":
        if args[0][0] != "var":
            raise ExprError("solve needs a plain name first")
        return names(args[1], functions, bound) | names(args[2], functions, bound) | names(args[3], functions, bound | {args[0][1]})
    return set().union(*(names(a, functions, bound) for a in args))


def _pow(a, b):
    if a != a or b != b:
        return NAN
    try:
        r = a ** b
        return NAN if isinstance(r, complex) else r
    except OverflowError:
        return INF
    except ZeroDivisionError:
        return INF


def _div(a, b):
    if b == 0:
        return NAN if a == 0 or a != a else math.copysign(INF, a) * math.copysign(1.0, b)
    return a / b


def _safe(fn, x):
    try:
        return fn(x)
    except OverflowError:
        return INF
    except ValueError:
        return NAN


class Evaluator:
    def __init__(self, functions=None):
        """functions: name -> (parameter names, parsed formula)."""
        self.functions = functions or {}
        self.steps = 0

    def run(self, tree, env):
        self.steps = 0
        return self._eval(tree, env, 0)

    def _eval(self, t, env, depth):
        self.steps += 1
        if self.steps > MAX_STEPS or depth > 200:
            raise ExprError("formula is too long to work out")
        kind = t[0]
        if kind == "num":
            return t[1]
        if kind == "var":
            if t[1] in env:
                return env[t[1]]
            if t[1] in CONSTANTS:
                return CONSTANTS[t[1]]
            raise ExprError(f"unknown name {t[1]}")
        d = depth + 1
        if kind == "neg":
            return -self._eval(t[1], env, d)
        if kind == "bin":
            a, b, op = self._eval(t[2], env, d), self._eval(t[3], env, d), t[1]
            if op == "+": return a + b
            if op == "-": return a - b
            if op == "*": return a * b
            if op == "/": return _div(a, b)
            if op == "^": return _pow(a, b)
            if a != a or b != b: return 0.0
            return float({"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "==": a == b, "!=": a != b}[op])
        fn, args = t[1], t[2]
        if fn == "if":
            c = self._eval(args[0], env, d)
            return self._eval(args[1] if c == c and c != 0 else args[2], env, d)
        if fn == "solve":
            return self._solve(args, env, d)
        v = [self._eval(a, env, d) for a in args]
        if fn in self.functions:
            params, body = self.functions[fn]
            return self._eval(body, dict(zip(params, v)), d)
        x = v[0]
        if fn == "has": return float(x == x)
        if fn == "and": return float(all(i == i and i != 0 for i in v))
        if fn == "or": return float(any(i == i and i != 0 for i in v))
        if fn == "not": return float(not (x == x and x != 0))
        if any(i != i for i in v): return NAN
        if fn == "min": return min(v)
        if fn == "max": return max(v)
        if fn == "abs": return abs(x)
        if fn == "ln": return -INF if x == 0 else _safe(math.log, x)
        if fn == "log10": return -INF if x == 0 else _safe(math.log10, x)
        if fn in ("sqrt", "exp", "sin", "cos", "tan", "asin", "acos", "atan"): return _safe(getattr(math, fn), x)
        if fn in ("floor", "ceil"): return x if math.isinf(x) else float(getattr(math, fn)(x))
        if fn == "round":
            p = 10.0 ** v[1]
            return x if math.isinf(x) else math.floor(x * p + 0.5) / p
        if fn == "next": return next((s for s in v[1:] if s >= x - 1e-9), NAN)
        raise ExprError(f"unknown function {fn}")

    def _solve(self, args, env, d):
        name, inner = args[0][1], dict(env)
        lo, hi = self._eval(args[1], env, d), self._eval(args[2], env, d)

        def f(x):
            inner[name] = x
            return self._eval(args[3], inner, d)

        flo, fhi = f(lo), f(hi)
        if flo == 0: return lo
        if fhi == 0: return hi
        if not (flo < 0 < fhi or fhi < 0 < flo):
            return NAN
        for _ in range(60):
            mid = (lo + hi) / 2
            fm = f(mid)
            if fm != fm: return NAN
            if (fm < 0) == (flo < 0): lo = mid
            else: hi = mid
        return (lo + hi) / 2
