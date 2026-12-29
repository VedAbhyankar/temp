"""Expressions as trees of exact numbers, variables and elementary functions, and their derivatives by rule.

An expression is a sum of monomials. A monomial is an exact rational coefficient times a product of bases, each
raised to a rational exponent. A base is a variable, an elementary function (sin, cos, exp, log) of an expression, or a sum
that does not open (a sum under a square root or a reciprocal). Every binary64 float is a rational p / 2^k, so a
world's constants enter exactly (`number`), and every fold of constants here is exact: no rounding happens in this
module. The emit stage (simulation/language/codegen/emit.py) encloses each folded number with outward rounding.

The tuples are canonical in this sense: equal monomials in a sum merge, equal bases in a monomial merge, and the
order of terms and factors is fixed by their text. Two expressions equal as functions can still have two forms; the
rules below are identities of real functions on the domain where both sides are defined.

Proofs (each rule an identity on the open set where every base is defined: a base with a non-integer exponent
positive, a base with a negative exponent nonzero):

1. Sum rule. d(f + g) = df + dg: the difference quotient of a sum is the sum of the quotients, and the limit of a sum
   is the sum of the limits.
2. Product rule (Leibniz). d(f g) = f dg + g df: (f(x+h) g(x+h) - f g)/h = f(x+h) (g(x+h) - g)/h + g (f(x+h) - f)/h,
   and f is continuous where it is differentiable. For a monomial c b_1^e_1 ... b_n^e_n the rule applied n - 1 times
   gives the sum over i of c e_i b_i^(e_i - 1) db_i times the other factors.
3. Power rule. d(b^r) = r b^(r-1) db. For an integer r >= 1 by induction with rule 2; for r = -n, from b^n b^-n = 1
   and rule 2, d(b^-n) = -b^-n d(b^n) / b^n = -n b^(-n-1) db; for a rational r and b > 0, b^r = exp(r log b) and the
   chain rule give r b^r db / b.
4. sin and cos. d sin u = cos u du and d cos u = -sin u du: from sin(u + h) = sin u cos h + cos u sin h, with
   (cos h - 1)/h -> 0 and (sin h)/h -> 1, and the chain rule.
5. Exponents of one base add: b^r b^s = b^(r+s) for b > 0, and for integer r, s at any b != 0. (b^e)^r = b^(e r) for
   an integer r; for a non-integer r only where b^e >= 0 follows from b's own domain (e odd or e not an integer), so
   (b^2)^(1/2) = |b| is kept as a base of its own; it does not fold to b.
7. exp and log. d exp u = exp u du, from exp(u + h) = exp u exp h and (exp h - 1)/h -> 1; d log u = du / u for
   u > 0, the inverse function's derivative 1 / exp(log u).
6. Pythagoras. c m sin(u)^2 + c m cos(u)^2 = c m, since sin^2 + cos^2 = 1 (from cos(u - u) = cos^2 u + sin^2 u).

8. Leibniz's rule for an integral. d/dy of the integral of f(x, y) from a(y) to b(y) over x is the integral of df/dy
   plus f(b, y) db/dy - f(a, y) da/dy, where f and df/dy are continuous on the region (the difference quotient of the
   integral is the integral of the difference quotient, which converges uniformly, plus the strips at the two ends).
   The bound variable x is not a variable of the integral: it is never y.
9. A sum over a whole-number index n is differentiated term by term: d/dy of the sum of f(n, y) is the sum of df/dy.
   For a finite sum this is rule 1. For a sum to infinity it holds where the sum of df/dy converges uniformly near y
   (assumed, as the sum's convergence is, A10.46). The limits of a sum do not depend on y (a whole number has no
   derivative); n is not a variable of the sum.

Rules 1 to 4 make `derivative` correct by structural induction on the tree: each case reduces to its parts.

Derivation: docs/project/plans/action_language.md, section 9 (the emit stage).
"""

TIER = (10, "")  # the tier that introduced this module: Euler-Lagrange equations derived from L

import math

from mathematics.analysis import kronrod
from mathematics.analysis import series as _series

# ---- exact rationals: (p, q), q > 0, gcd(p, q) = 1 -------------------------------------------------------------------


def rational(p, q=1):
    """p / q in lowest terms, q > 0."""
    if q == 0:
        raise ZeroDivisionError("a rational with denominator 0")
    if q < 0:
        p, q = -p, -q
    g = math.gcd(p, q)
    return (p // g, q // g)


ZERO_R, ONE_R = (0, 1), (1, 1)


def r_add(a, b):
    """Exact sum a + b of two reduced rational pairs (p, q)."""
    return rational(a[0] * b[1] + b[0] * a[1], a[1] * b[1])


def r_mul(a, b):
    """Exact product a * b of two reduced rational pairs (p, q)."""
    return rational(a[0] * b[0], a[1] * b[1])


def r_neg(a):
    """Exact additive inverse -a of a reduced rational pair (p, q)."""
    return (-a[0], a[1])


def r_inv(a):
    """Exact multiplicative inverse 1 / a of a nonzero rational pair (p, q)."""
    return rational(a[1], a[0])


def r_pow(a, n):
    """a^n for an integer n."""
    if n >= 0:
        return (a[0] ** n, a[1] ** n)
    return r_inv((a[0] ** -n, a[1] ** -n))


def r_is_integer(a):
    """Whether the reduced rational pair (p, q) represents an exact integer (q == 1)."""
    return a[1] == 1


def from_float(x):
    """A binary64 float as the exact rational it is."""
    if not math.isfinite(x):
        raise ValueError(f"{x!r} is not a finite number")
    return rational(*float(x).as_integer_ratio())


def r_sqrt(a):
    """The rational square root of a, or None where it is not rational."""
    if a[0] < 0:
        return None
    p, q = math.isqrt(a[0]), math.isqrt(a[1])
    return (p, q) if p * p == a[0] and q * q == a[1] else None


# ---- expressions -----------------------------------------------------------------------------------------------------
# expr  = ("sum", ((coef, mono), ...))     coef a rational, mono a tuple of (base, exponent), exponent a rational != 0
# base  = ("var", name) | ("fn", name, expr) | ("sum", terms)   (a sum base has two terms or more, or is not 1 * base)

ZERO = ("sum", ())
_KEYS = {}


def _key(x):
    found = _KEYS.get(x)
    if found is None:
        found = _KEYS[x] = repr(x)
    return found


def number(value):
    """An exact number: a float, an int or a rational pair."""
    r = value if isinstance(value, tuple) else from_float(value) if isinstance(value, float) else rational(value)
    return ZERO if r[0] == 0 else ("sum", ((r, ()),))


ONE = number(1)


def variable(name):
    """Symbolic expression representing a single named variable with coefficient 1."""
    return ("sum", ((ONE_R, ((("var", name), ONE_R),)),))


def is_number(e):
    """Whether e is a number (a sum of one term with no factor, or zero)."""
    return e == ZERO or (len(e[1]) == 1 and e[1][0][1] == ())


def value_of(e):
    """The rational of a number expression."""
    return ZERO_R if e == ZERO else e[1][0][0]


def _single_base(e):
    """The base b where e is 1 * b^1, else None."""
    if len(e[1]) == 1:
        coef, mono = e[1][0]
        if coef == ONE_R and len(mono) == 1 and mono[0][1] == ONE_R:
            return mono[0][0]
    return None


def _as_base(e):
    """e as a base: its own base where e = b, else the sum itself."""
    found = _single_base(e)
    return found if found is not None else e


def _from_terms(table):
    """A sum from {mono: coef}, zero coefficients dropped, Pythagoras applied (rule 6), the terms in fixed order."""
    table = {m: c for m, c in table.items() if c[0] != 0}
    _pythagoras(table)
    return ("sum", tuple(sorted(((c, m) for m, c in table.items()), key=lambda t: _key(t[1]))))


def _pythagoras(table):
    """Rule 6: c m sin(u)^2 + c m cos(u)^2 -> c m, repeated until no pair is left."""
    changed = True
    while changed:
        changed = False
        for mono, coef in list(table.items()):
            for i, (base, exponent) in enumerate(mono):
                if base[0] != "fn" or base[1] != "sin" or exponent != (2, 1):
                    continue
                rest = mono[:i] + mono[i + 1:]
                partner = _mono_merge(rest, ((("fn", "cos", base[2]), (2, 1)),))
                if partner is None or table.get(partner) != coef:
                    continue
                del table[mono], table[partner]
                table[rest] = r_add(table.get(rest, ZERO_R), coef)
                if table[rest][0] == 0:
                    del table[rest]
                changed = True
                break
            if changed:
                break


def _mono_merge(a, b):
    """The product of two monomials' factors, exponents of one base added (rule 5); None where a compound base comes
    out with a positive integer exponent (the caller opens it)."""
    table = dict(a)
    for base, exponent in b:
        table[base] = r_add(table.get(base, ZERO_R), exponent)
    out = []
    for base, exponent in table.items():
        if exponent[0] == 0:
            continue
        if base[0] == "sum" and r_is_integer(exponent) and exponent[0] > 0:
            return None
        out.append((base, exponent))
    return tuple(sorted(out, key=lambda f: _key(f[0])))


def _open(a, b):
    """The product of two monomials as an expression: a compound base whose exponent comes out a positive integer is
    multiplied out."""
    table = dict(a)
    for base, exponent in b:
        table[base] = r_add(table.get(base, ZERO_R), exponent)
    kept, opened = [], ONE
    for base, exponent in table.items():
        if exponent[0] == 0:
            continue
        if base[0] == "sum" and r_is_integer(exponent) and exponent[0] > 0:
            for _ in range(exponent[0]):
                opened = multiply(opened, base)
        else:
            kept.append((base, exponent))
    mono = tuple(sorted(kept, key=lambda f: _key(f[0])))
    return multiply(("sum", ((ONE_R, mono),)), opened) if opened != ONE else ("sum", ((ONE_R, mono),))


def add(*parts):
    """The sum of expressions (rule 1's object), like monomials merged."""
    table = {}
    for e in parts:
        for coef, mono in e[1]:
            table[mono] = r_add(table.get(mono, ZERO_R), coef)
    return _from_terms(table)


def negate(e):
    """Additive inverse -e of a symbolic expression, negating each monomial coefficient."""
    return ("sum", tuple((r_neg(c), m) for c, m in e[1]))


def subtract(a, b):
    """Difference a - b of two symbolic expressions."""
    return add(a, negate(b))


def multiply(*parts):
    """The product of expressions, sums multiplied out term by term (the distributive law)."""
    out = ONE
    for e in parts:
        out = _times(out, e)
    return out


def _times(a, b):
    if a == ZERO or b == ZERO:
        return ZERO
    if a == ONE:
        return b
    if b == ONE:
        return a
    table, extra = {}, []
    for ca, ma in a[1]:
        for cb, mb in b[1]:
            c = r_mul(ca, cb)
            mono = _mono_merge(ma, mb)
            if mono is None:
                opened = _open(ma, mb)
                extra.append(("sum", tuple((r_mul(c, k), m) for k, m in opened[1])))
            else:
                table[mono] = r_add(table.get(mono, ZERO_R), c)
    made = _from_terms(table)
    return add(made, *extra) if extra else made


def power(e, r):
    """e^r for a rational r (an int, or a pair): rules 3 and 5."""
    r = r if isinstance(r, tuple) else rational(r)
    if r == ZERO_R:
        return ONE
    if r == ONE_R:
        return e
    if e == ZERO:
        if r[0] < 0:
            raise ZeroDivisionError("0 to a negative power")
        return ZERO
    if len(e[1]) == 1:
        coef, mono = e[1][0]
        if r_is_integer(r):
            factors = tuple((b, r_mul(x, r)) for b, x in mono)
            return ("sum", ((r_pow(coef, r[0]), factors),))
        root = r_sqrt(coef) if r[1] == 2 else None
        foldable = all(not r_is_integer(x) or x[0] % 2 for _, x in mono)  # rule 5: b^e >= 0 from b's domain
        if coef == ONE_R and foldable:
            return ("sum", ((ONE_R, tuple((b, r_mul(x, r)) for b, x in mono)),))
        if root is not None and foldable and mono:
            scale = r_pow(root, r[0]) if r[0] >= 0 else r_inv(r_pow(root, -r[0]))
            return ("sum", ((scale, tuple((b, r_mul(x, r)) for b, x in mono)),))
    if r_is_integer(r) and 0 < r[0] <= 3 and len(e[1]) ** r[0] <= 64:
        out = ONE
        for _ in range(r[0]):
            out = multiply(out, e)
        return out
    return ("sum", ((ONE_R, ((_as_base(e), r),)),))


def divide(a, b):
    """Quotient a / b of two symbolic expressions, formed as a * b^(-1)."""
    return multiply(a, power(b, -1))


def sqrt(e):
    """Principal square root e^(1/2) of a symbolic expression."""
    return power(e, (1, 2))


def sin(e):
    """Symbolic sine sin(e), folding sin(0) to ZERO (rule 4)."""
    if e == ZERO:
        return ZERO
    return ("sum", ((ONE_R, ((("fn", "sin", e), ONE_R),)),))


def cos(e):
    """Symbolic cosine cos(e), folding cos(0) to ONE (rule 4)."""
    if e == ZERO:
        return ONE
    return ("sum", ((ONE_R, ((("fn", "cos", e), ONE_R),)),))


def exp(e):
    """Symbolic exponential exp(e), folding exp(0) to ONE (rule 7)."""
    if e == ZERO:
        return ONE
    return ("sum", ((ONE_R, ((("fn", "exp", e), ONE_R),)),))


def log(e):
    """Symbolic natural logarithm log(e), folding log(1) to ZERO (rule 7)."""
    if e == ONE:
        return ZERO
    return ("sum", ((ONE_R, ((("fn", "log", e), ONE_R),)),))


FUNCTIONS = {"sin": sin, "cos": cos, "sqrt": sqrt, "exp": exp, "log": log}


def integral(body, name, low, high):
    """The integral of body over the variable `name` from low to high: a base ("int", body, name, low, high)."""
    if low == high:
        return ZERO
    return ("sum", ((ONE_R, ((("int", body, name, low, high), ONE_R),)),))


def series(body, name, low, high=None):
    """The sum of body over the whole numbers `name` from low to high, or from low on where high is None: a base
    ("series", body, name, low, high). The limits hold no variable of the expression around them (rule 9)."""
    if high is not None and low == high:
        return substitute(body, {name: low})
    return ("sum", ((ONE_R, ((("series", body, name, low, high), ONE_R),)),))


# ---- the derivative --------------------------------------------------------------------------------------------------

_DERIVED = {}


def derivative(e, name):
    """de/dx for the variable named `name`, by rules 1 to 4 (exact: no number is rounded)."""
    key = (e, name)
    found = _DERIVED.get(key)
    if found is None:
        found = _DERIVED[key] = _derive(e, name)
    return found


def _derive(e, name):
    parts = []
    for coef, mono in e[1]:
        for i, (base, exponent) in enumerate(mono):
            inner = _derive_base(base, name)
            if inner == ZERO:
                continue
            rest = mono[:i] + mono[i + 1:]
            lowered = r_add(exponent, r_neg(ONE_R))
            factor = ("sum", ((r_mul(coef, exponent), rest),))
            if lowered != ZERO_R:
                factor = multiply(factor, ("sum", ((ONE_R, ((base, lowered),)),)))
            parts.append(multiply(factor, inner))
    return add(*parts)


def _derive_base(base, name):
    kind = base[0]
    if kind == "var":
        return ONE if base[1] == name else ZERO
    if kind == "sum":
        return derivative(base, name)
    if kind == "int":  # A10.45, rule 8 (Leibniz): the bound variable is never the one derived by
        _, body, bound, low, high = base
        if bound == name:
            raise ValueError(f"{name} is the bound variable of an integral and a variable outside it")
        inner = derivative(body, name)
        parts = [integral(inner, bound, low, high)] if inner != ZERO else []
        dh, dl = derivative(high, name), derivative(low, name)
        if dh != ZERO:
            parts.append(multiply(substitute(body, {bound: high}), dh))
        if dl != ZERO:
            parts.append(negate(multiply(substitute(body, {bound: low}), dl)))
        return add(*parts)
    if kind == "series":  # A10.46, rule 9: term by term
        _, body, bound, low, high = base
        if bound == name:
            raise ValueError(f"{name} is the index of a sum and a variable outside it")
        if name in variables(low) or (high is not None and name in variables(high)):
            raise ValueError(f"the limits of a sum do not depend on {name}: a whole number has no derivative")
        inner = derivative(body, name)
        return series(inner, bound, low, high) if inner != ZERO else ZERO
    inner = derivative(base[2], name)
    if inner == ZERO:
        return ZERO
    if base[1] == "sin":
        return multiply(cos(base[2]), inner)
    if base[1] == "cos":
        return negate(multiply(sin(base[2]), inner))
    if base[1] == "exp":  # rule 7: d exp u = exp u du
        return multiply(exp(base[2]), inner)
    if base[1] == "log":  # rule 7: d log u = du / u, u > 0
        return multiply(power(base[2], (-1, 1)), inner)
    raise ValueError(f"no rule for the derivative of {base[1]}")


def variables(e):
    """The names of the variables e holds."""
    found = set()
    for _, mono in e[1]:
        for base, _ in mono:
            if base[0] == "var":
                found.add(base[1])
            elif base[0] == "sum":
                found |= variables(base)
            elif base[0] == "int":
                found |= (variables(base[1]) - {base[2]}) | variables(base[3]) | variables(base[4])
            elif base[0] == "series":
                found |= (variables(base[1]) - {base[2]}) | variables(base[3])
                found |= set() if base[4] is None else variables(base[4])
            else:
                found |= variables(base[2])
    return found


def substitute(e, table):
    """e with each variable named in `table` replaced by the expression there."""
    if not any(n in table for n in variables(e)):
        return e
    parts = []
    for coef, mono in e[1]:
        term = number(coef)
        for base, exponent in mono:
            term = multiply(term, power(_substitute_base(base, table), exponent))
        parts.append(term)
    return add(*parts)


def _substitute_base(base, table):
    if base[0] == "var":
        return table.get(base[1], ("sum", ((ONE_R, ((base, ONE_R),)),)))
    if base[0] == "sum":
        return substitute(base, table)
    if base[0] == "int":
        inner = {k: v for k, v in table.items() if k != base[2]}
        return integral(substitute(base[1], inner), base[2], substitute(base[3], table), substitute(base[4], table))
    if base[0] == "series":
        inner = {k: v for k, v in table.items() if k != base[2]}
        high = None if base[4] is None else substitute(base[4], table)
        return series(substitute(base[1], inner), base[2], substitute(base[3], table), high)
    return FUNCTIONS[base[1]](substitute(base[2], table))


def evaluate(e, env):
    """e in floats, each variable from env (for checks; the run's arithmetic is the emit stage's)."""
    total = 0.0
    for coef, mono in e[1]:
        term = coef[0] / coef[1]
        for base, exponent in mono:
            term *= _base_value(base, env) ** (exponent[0] / exponent[1])
        total += term
    return total


def _base_value(base, env):
    if base[0] == "var":
        return env[base[1]]
    if base[0] == "sum":
        return evaluate(base, env)
    if base[0] == "int":
        _, body, bound, low, high = base
        return kronrod.value(lambda x: evaluate(body, {**env, bound: x}), evaluate(low, env), evaluate(high, env))
    if base[0] == "series":
        _, body, bound, low, high = base
        return _series.value(lambda n: evaluate(body, {**env, bound: n}), evaluate(low, env),
                             None if high is None else evaluate(high, env))
    return getattr(math, base[1])(evaluate(base[2], env))


def abbreviations(exprs, prefix="s"):
    """Names for the sums that stand as bases (under a root, a reciprocal), inner ones first: {base: name}, for a
    listing that writes each once."""
    found = []

    def walk(e):
        for _, mono in e[1]:
            for base, _ in mono:
                if base[0] == "sum":
                    walk(base)
                    if base not in found:
                        found.append(base)
                elif base[0] == "fn":
                    walk(base[2])
                elif base[0] == "int":
                    walk(base[1])
                    walk(base[3])
                    walk(base[4])
                elif base[0] == "series":
                    walk(base[1])
                    walk(base[3])
                    if base[4] is not None:
                        walk(base[4])

    for e in exprs:
        walk(e)
    return {base: f"{prefix}{k + 1}" for k, base in enumerate(found)}


def text(e, names=None):
    """e written out, for the emit stage's listing; a base named in `names` is written by its name."""
    if names:
        global _NAMES
        saved, _NAMES = _NAMES, names
        try:
            return text(e)
        finally:
            _NAMES = saved
    if e == ZERO:
        return "0"
    out = []
    for coef, mono in e[1]:
        factors = [_factor_text(b, x) for b, x in mono]
        c = f"{coef[0]}" if coef[1] == 1 else f"{coef[0]}/{coef[1]}"
        if factors and coef == ONE_R:
            item = " * ".join(factors)
        elif factors and coef == r_neg(ONE_R):
            item = "-" + " * ".join(factors)
        else:
            item = " * ".join([c] + factors)
        out.append(item)
    return " + ".join(out).replace("+ -", "- ")


_NAMES = {}


def _factor_text(base, exponent):
    if base in _NAMES:
        inner = _NAMES[base]
        e = f"{exponent[0]}" if exponent[1] == 1 else f"({exponent[0]}/{exponent[1]})"
        return inner if exponent == ONE_R else f"sqrt({inner})" if exponent == (1, 2) else f"{inner}^{e}"
    if base[0] == "var":
        inner = base[1]
    elif base[0] == "sum":
        inner = f"({text(base)})"
    elif base[0] == "int":
        inner = f"integral({text(base[1])}, {base[2]}, {text(base[3])}, {text(base[4])})"
    elif base[0] == "series":
        high = "" if base[4] is None else f", {text(base[4])}"
        inner = f"sum({text(base[1])}, {base[2]}, {text(base[3])}{high})"
    else:
        inner = f"{base[1]}({text(base[2])})"
    if exponent == ONE_R:
        return inner
    if exponent == (1, 2):
        return f"sqrt({inner.strip('()') if base[0] == 'sum' else inner})"
    e = f"{exponent[0]}" if exponent[1] == 1 else f"({exponent[0]}/{exponent[1]})"
    return f"{inner}^{e}"
