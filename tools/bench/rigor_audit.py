#!/usr/bin/env python3
"""The rigour audit: the findings of docs/project/plans/rigor_sweep.md, section 2, read from the source.

    python3 tools/bench/rigor_audit.py scan                  writes docs/notes/RIGOR_AUDIT.md from the working tree
    python3 tools/bench/rigor_audit.py scan --ref REF        reads mathematics/, physics/ and simulation/ at a git ref (git cat-file)
    python3 tools/bench/rigor_audit.py scan --all-refs       reads origin/main and every open branch (OPEN_BRANCHES),
                                                       one count row per ref and each branch's own findings
    python3 tools/bench/rigor_audit.py scan --out PATH       writes the report to PATH instead

Each .py file under engine/ and simulation/ is parsed with ast. The comments come from tokenize, so each comment
is read apart from the code. Each rule is a function r1_... to r6_..., and its docstring says what it
flags and what it leaves alone. The tool flags; the reviewer decides on each flag. Standard library only.
"""

import argparse
import ast
import inspect
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
OUT = "docs/notes/RIGOR_AUDIT.md"
SCOPE = ("mathematics", "physics", "simulation")
PRESETS = "simulation/presets/"
DATASETS = "simulation/datasets/"
# The refs a full scan reads (docs/project/plans/rigor_sweep.md, section 2): main, and every open branch whose name
# starts with one of these.
MAIN_REF = "origin/main"
OPEN_BRANCHES = ("origin/wip/tier", "origin/wip/worlds-pilot-bridge")

# R1: the modules that define an enclosure type. A math call inside one of them is that type's own
# implementation, and is flagged only when no outward rounding (OUTWARD) takes its result. The reviewer judges
# each addition: the Tier 0 quantity, and Tier 11d's complex numbers whose parts are quantities.
ENCLOSURE_MODULES = (
    "mathematics/core/quantity.py",
    "mathematics/geometry/complex_numbers.py",
)
# R1: a call that widens a float outward: math.nextafter, or a helper whose name holds one of these words.
OUTWARD = re.compile(r"(nextafter|down|up|out|widen|enclos)", re.IGNORECASE)
MATH_FUNCTIONS = frozenset(
    "sin cos tan asin acos atan atan2 sinh cosh tanh asinh acosh atanh exp exp2 expm1 log log1p log2 log10 "
    "sqrt cbrt pow hypot erf erfc gamma lgamma".split()
)
# R1: the attributes that hold a bare float on an enclosure or a quantity.
VALUE_ATTRIBUTES = frozenset({"value", "mid", "midpoint", "center", "centre", "radius", "lower", "upper"})
ARITHMETIC = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
# R2: the operators that make a literal a bound in a comparison, and a comment that names a derivation.
ORDERING = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)
# A comment names a derivation when it names its kind and where it is: derived from, a rounding or truncation
# analysis, a remainder or model error, a theorem, an equation or section, a docs/ path, or an assumption id.
# A comment that only says bound or estimate names none.
DERIVATION = re.compile(
    r"(\bderived from\b|\bderivation\b|\bulps?\b|\bunit roundoff\b|\brounding\b|\btruncation\b|\bremainder\b"
    r"|\bmodel error\b|\btheorem\b|\blemma\b|\beq\.|\bequation\b|\bsection\b|§|docs/|\.md\b)",
    re.IGNORECASE,
)
# R2: a name that holds a tolerance, in an assignment, a keyword argument or a parameter's default.
TOLERANCE_NAME = re.compile(
    r"(^|_)(tol|tols|tolerance|tolerances|eps|epsilon|atol|rtol|threshold|margin|cutoff|slack)(_|$)", re.IGNORECASE
)
ASSUMPTION_ID = re.compile(r"\bA\d+[a-z]?\.\d+\b")
# R3: calls whose integer arguments are counts or indices, which are not figures.
COUNT_CALLS = frozenset({"range", "len", "enumerate", "combinations", "permutations"})
# R4: a call whose name starts with one of these enforces an assumption. `enforce` is the one check
# every refusal goes through (mathematics/core/enforcement.py, A0.49).
ENFORCING_PREFIXES = ("require", "check", "refuse", "enforce")  # the whole name, or the word before an underscore
# R5: the names of the operations the theory uses, and the word forms that count as one of them.
DUPLICATE_WORDS = frozenset(
    "dft fft fourier gradient divergence laplacian curl simpson trapezoid quadrature integrate newton bisect "
    "rk4 leapfrog verlet derivative differentiate difference richardson romberg gauss legendre secant brent "
    "matmul determinant eigen eigenvalues cholesky dot cross "
    "exp log sqrt cbrt sin cos tan sinh cosh tanh asin acos atan atan2 asinh acosh atanh erf gamma".split()
)
WORD_FORMS = {
    "trapezoidal": "trapezoid",
    "bisection": "bisect",
    "integration": "integrate",
    "integrator": "integrate",
    "integrators": "integrate",
    "gradients": "gradient",
    "quadratures": "quadrature",
    "differences": "difference",
    "derivatives": "derivative",
    "eigenvalue": "eigenvalues",
    "arctan": "atan",
    "arctan2": "atan2",
}
# R6: the words of a physical quantity's name.
PHYSICAL_WORDS = frozenset(
    "mass masses length lengths time times speed speeds energy energies charge charges temperature temperatures "
    "position positions velocity velocities acceleration accelerations force forces momentum momenta distance "
    "distances radius radii angle angles frequency frequencies pressure pressures density densities power "
    "potential potentials current currents field fields wavelength wavelengths period periods volume volumes "
    "height heights width widths area areas torque torques heat entropy voltage resistance".split()
)
RULE_NAMES = {
    "R1": "bare floats",
    "R2": "tolerances",
    "R3": "data",
    "R4": "assumptions",
    "R5": "duplicates",
    "R6": "units",
}


class Source(NamedTuple):
    """One parsed file: its path (relative, with slashes), its text, its lines, its tree and its comments."""

    path: str
    text: str
    lines: tuple
    tree: ast.Module
    comments: dict  # line number -> the comment text on that line


class Finding(NamedTuple):
    """One place a rule flags: the rule id, the file, the line, the code on that line and the reason."""

    rule: str
    path: str
    line: int
    code: str
    reason: str


def parse(path, text):
    """The Source of a file. A file that does not parse raises SyntaxError, which analyse counts as skipped."""
    tree = ast.parse(text, filename=path)
    comments = {}
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.COMMENT:
            line = token.start[0]
            comments[line] = (comments.get(line, "") + " " + token.string).strip()
    return Source(path, text, tuple(text.splitlines()), tree, comments)


def package_of(path):
    """The package a file belongs to: its directory, as physics/kinematics or simulation/presets."""
    return path.rsplit("/", 1)[0] if "/" in path else "."


def sort_key(finding):
    """The order of the report: by rule, then package, then file, line and reason."""
    return (finding.rule, package_of(finding.path), finding.path, finding.line, finding.reason)


def finding(rule, src, line, reason):
    """A Finding on one line of a Source, with that line's code cut to 120 characters."""
    code = src.lines[line - 1].strip() if 0 < line <= len(src.lines) else ""
    if len(code) > 120:
        code = code[:117] + "..."
    return Finding(rule, src.path, line, code, reason)


def numeric(node):
    """True for an int or a float literal. A bool is not one, and a complex literal is not one."""
    return isinstance(node, ast.Constant) and type(node.value) in (int, float)


def literal_text(src, node):
    """The literal as the author wrote it. A hexadecimal, octal or binary integer is given as its value."""
    text = ast.get_source_segment(src.text, node)
    if not text or text.lower().startswith(("0x", "0o", "0b")):
        return repr(node.value)
    return text


def call_name(node):
    """The name a call uses: f for f(...) and g for obj.g(...); empty for any other callee."""
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return ""


def own_nodes(node):
    """The nodes under a function, leaving out the bodies of the functions, classes and lambdas it contains."""
    for child in ast.iter_child_nodes(node):
        yield child
        if not isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            yield from own_nodes(child)


def is_enforcing_call(node):
    """True for a call named require, check, refuse or enforce, or starting with one of them and an underscore."""
    name = call_name(node)
    return any(name == prefix or name.startswith(prefix + "_") for prefix in ENFORCING_PREFIXES)


def strings_in(node):
    """The text of every string constant under a node, f-strings' literal parts included."""
    return " ".join(sub.value for sub in ast.walk(node) if isinstance(sub, ast.Constant) and isinstance(sub.value, str))


def raising_helpers(tree):
    """{name: ids} for each function of a module whose own raises name assumption ids in their messages."""
    helpers = {}
    for func in ast.walk(tree):
        if isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            ids = set()
            for node in ast.walk(func):
                if isinstance(node, ast.Raise) and node.exc is not None:
                    ids.update(ASSUMPTION_ID.findall(strings_in(node.exc)))
            if ids:
                helpers[func.name] = helpers.get(func.name, set()) | ids
    return helpers


def enforcing_lines(tree):
    """{line: ids}: for each line that a raise, an assert or an enforcing call covers, the ids its failure names.

    A raise names the ids in its exception's strings; an assert, the ids in its message; an enforcing call, the
    ids in its string arguments, or those that the raises of the module's function of that name carry. A node
    that names no id still covers its lines, with an empty set.
    """
    helpers = raising_helpers(tree)
    lines = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise):
            ids = set(ASSUMPTION_ID.findall(strings_in(node.exc))) if node.exc is not None else set()
        elif isinstance(node, ast.Assert):
            ids = set(ASSUMPTION_ID.findall(strings_in(node.msg))) if node.msg is not None else set()
        elif isinstance(node, ast.Call) and is_enforcing_call(node):
            ids = set(ASSUMPTION_ID.findall(strings_in(node))) | helpers.get(call_name(node), set())
        else:
            continue
        for line in range(node.lineno, node.end_lineno + 1):
            lines.setdefault(line, set()).update(ids)
    return lines


def unenforced(ids, line, covered):
    """The ids of a citation on a line that no raise, assert or enforcing call on that line or the next names."""
    named = covered.get(line, set()) | covered.get(line + 1, set())
    return [ident for ident in ids if ident not in named]


# ---------------------------------------------------------------------------------------------------------------
# The rules. Each returns the findings of one Source (R5 and R4's registry part take all the Sources).


def r1_bare_floats(src):
    """R1, bare floats.

    Flags, in engine/ and simulation/: each use of the builtin name complex, and each complex literal such as 1j;
    each call to a math function (math.sin, math.sqrt and the rest of MATH_FUNCTIONS, also when imported from
    math under any name) outside the enclosure modules (ENCLOSURE_MODULES); inside an enclosure module, each such
    call whose result no outward rounding takes (math.nextafter, or a call whose name holds down, up, out, widen
    or enclos, around the math call).
    Flags, in engine/ and simulation/, in each function: a return of a float literal; of a call to float(...);
    of an arithmetic expression that holds an attribute such as .value, .mid, .lower or .upper; of a name the
    function bound to one of these or to a math call; and the same expressions as members of a returned tuple.
    Leaves alone: cmath, numpy, the constants of math such as math.pi, a return of any other name or call. The
    reviewer decides on each flag.
    """
    out = []
    in_scope = src.path.startswith(SCOPE)
    if not in_scope:
        return out
    modules = {"math"}
    names = {}
    for node in ast.walk(src.tree):
        if isinstance(node, ast.Import):
            modules.update(alias.asname or alias.name for alias in node.names if alias.name == "math")
        elif isinstance(node, ast.ImportFrom) and node.module == "math":
            for alias in node.names:
                if alias.name in MATH_FUNCTIONS:
                    names[alias.asname or alias.name] = alias.name
    widened = set()
    if src.path in ENCLOSURE_MODULES:
        for node in ast.walk(src.tree):
            if isinstance(node, ast.Call) and OUTWARD.search(call_name(node)):
                widened.update(id(sub) for sub in ast.walk(node) if sub is not node)
    for node in ast.walk(src.tree):
        if isinstance(node, ast.Name) and node.id == "complex":
            out.append(finding("R1", src, node.lineno, "the builtin complex: a complex number is a named type"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, complex):
            out.append(finding("R1", src, node.lineno, "a complex literal: a complex number is a named type"))
        elif isinstance(node, ast.Call):
            name = math_call(node, modules, names)
            if not name:
                continue
            if src.path not in ENCLOSURE_MODULES:
                out.append(finding("R1", src, node.lineno, f"math.{name} returns a bare float"))
            elif id(node) not in widened:
                out.append(
                    finding("R1", src, node.lineno, f"math.{name} in an enclosure module, its result not rounded outward")
                )
    for func in ast.walk(src.tree):
        if isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            bound = bare_names(func, modules, names)
            for node in own_nodes(func):
                if isinstance(node, ast.Return) and node.value is not None:
                    values = node.value.elts if isinstance(node.value, ast.Tuple) else [node.value]
                    for value in values:
                        reason = bare_return(value, bound, modules, names)
                        if reason:
                            out.append(finding("R1", src, node.lineno, reason))
                            break
    return out


def bare_names(func, modules, names):
    """The names a function binds (by =, an annotated = or an augmented =) to a bare-float expression."""
    bound = set()
    for node in own_nodes(func):
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and node.value is not None:
            targets, value = [node.target], node.value
        else:
            continue
        if bare_return(value, bound, modules, names) or (isinstance(value, ast.Call) and math_call(value, modules, names)):
            bound.update(t.id for t in targets if isinstance(t, ast.Name))
    return bound


def math_call(node, modules, names):
    """The math function a call uses (sin for math.sin(x) or for sin(x) after from math import sin), or None."""
    func = node.func
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        if func.value.id in modules and func.attr in MATH_FUNCTIONS:
            return func.attr
    if isinstance(func, ast.Name) and func.id in names:
        return names[func.id]
    return None


def bare_return(value, bound=frozenset(), modules=frozenset({"math"}), names=None):
    """The reason an expression is a bare float, or None: a float literal, float(...), a math call, a name bound
    to a bare float, or arithmetic on a value attribute or on one of these."""
    names = names or {}
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, (ast.USub, ast.UAdd)):
        value = value.operand
    if isinstance(value, ast.Constant) and type(value.value) is float:
        return "returns a float literal, a number with no enclosure"
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "float":
        return "returns float(...), a number with no enclosure"
    if isinstance(value, ast.Name) and value.id in bound:
        return f"returns {value.id}, a name bound to a bare float"
    if isinstance(value, ast.BinOp) and isinstance(value.op, ARITHMETIC):
        for node in ast.walk(value):
            if isinstance(node, ast.Attribute) and node.attr in VALUE_ATTRIBUTES:
                return f"returns arithmetic on .{node.attr}, a float with no enclosure of its own"
        for side in (value.left, value.right):
            if bare_return(side, bound, modules, names):
                return "returns arithmetic on a bare float"
    return None


def r2_tolerances(src):
    """R2, tolerances.

    A literal tolerance is a nonzero float or int literal smaller than 1 in size, a literal written as 1 times a
    power of ten (1e-9, 1.0e-12, 1e6), or a power such as 2.0**-40 or 10**-12 with a negative exponent.
    Flags each literal tolerance that is: an operand of an ordering comparison (<, <=, >, >=, so also inside
    abs(...) < 0.01); part of the value assigned to a name such as tol, TOL, eps, rtol, threshold, margin or
    cutoff (TOLERANCE_NAME); part of a keyword argument or a parameter's default of such a name; or an argument
    of math.isclose; when the literal's line carries no comment that names a derivation: derived from,
    derivation, ulp, unit roundoff, rounding, truncation, remainder, model error, theorem, lemma, eq., equation,
    section, a docs/ or .md path, or an assumption id such as A4.13. A comment that says only bound or estimate
    names no derivation (docs/project/plans/rigor_sweep.md, section 1, rule 8).
    Leaves alone: equality tests (==, !=, is); literals of size 1 or more not written as a power of ten; literals
    elsewhere; any literal whose line names a derivation. The reviewer decides on each flag.
    """
    places = []
    for node in ast.walk(src.tree):
        if isinstance(node, ast.Compare) and any(isinstance(op, ORDERING) for op in node.ops):
            places.append(node)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(TOLERANCE_NAME.search(target_name(t)) for t in targets):
                places.append(node.value)
        elif isinstance(node, ast.keyword) and node.arg and TOLERANCE_NAME.search(node.arg):
            places.append(node.value)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            args = node.args
            positional = args.posonlyargs + args.args
            pairs = list(zip(positional[len(positional) - len(args.defaults):], args.defaults))
            pairs += [(a, d) for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None]
            places += [default for arg, default in pairs if TOLERANCE_NAME.search(arg.arg)]
        elif isinstance(node, ast.Call) and call_name(node) == "isclose":
            places += node.args
    out = []
    seen = set()
    for place in places:
        for node in ast.walk(place):
            if id(node) in seen or not is_tolerance(src, node):
                continue
            seen.update(id(sub) for sub in ast.walk(node))
            comment = src.comments.get(node.lineno, "")
            if DERIVATION.search(comment) or ASSUMPTION_ID.search(comment):
                continue
            text = ast.get_source_segment(src.text, node) or repr(getattr(node, "value", ""))
            out.append(finding("R2", src, node.lineno, f"the tolerance {text} names no derivation on its line"))
    return out


def target_name(target):
    """The name an assignment binds: x for x = ..., attr for obj.attr = ..., empty otherwise."""
    if isinstance(target, ast.Name):
        return target.id
    if isinstance(target, ast.Attribute):
        return target.attr
    return ""


def is_tolerance(src, node):
    """True for a literal tolerance (see r2_tolerances): below 1 in size and not 0, a power of ten written with an
    exponent, or a power with a negative exponent."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and numeric(node.left):
        exponent = node.right
        if isinstance(exponent, ast.UnaryOp) and isinstance(exponent.op, ast.USub) and numeric(exponent.operand):
            return True
        return numeric(exponent) and exponent.value < 0
    if not numeric(node):
        return False
    if 0 < abs(node.value) < 1:
        return True
    text = literal_text(src, node).lower()
    if "e" in text and not text.startswith("0x"):
        try:
            return float(text.split("e")[0]) == 1.0
        except ValueError:
            return False
    return False


def r3_data(src):
    """R3, data.

    Flags, in engine/ and in simulation/presets/ (not simulation/datasets/): each int literal with 3 or more
    significant digits; each float literal with 2 or more (9.8, 6.7e-11), except an exact multiple of 1/8 with 2
    digits (1.5, 0.25, 0.75), which is a coefficient; each literal written with an exponent over a mantissa other
    than 1 (3e8, 2e30). The digits are counted in the literal as written: the digits of its mantissa, from
    the first non-zero digit, with trailing zeros counted only after a decimal point (100 has 1, 9.81 has 3,
    100.0 has 4, 1.602e-19 has 4).
    Leaves alone: the values 0, 1 and 2 (as ints or floats); an int that is the exponent of **, a subscript index,
    or an argument of range, len, enumerate, combinations or permutations, since these are counts and indices;
    any literal with 2 or fewer significant digits; the files of simulation/datasets/, where figures belong.
    The reviewer decides on each flag.
    """
    if not (src.path.startswith(("engine/", "mathematics/", "physics/")) or src.path.startswith(PRESETS)):
        return []
    if src.path.startswith(DATASETS):
        return []
    excluded = count_context(src.tree)
    out = []
    for node in ast.walk(src.tree):
        if not numeric(node) or id(node) in excluded or abs(node.value) in (0, 1, 2):
            continue
        text = literal_text(src, node)
        digits = significant_digits(text)
        plain = text.lower().replace("_", "")
        exponent_form = "e" in plain and not plain.startswith(("0x", "0o", "0b"))
        if type(node.value) is float:
            figure = digits >= 3 or (digits == 2 and (node.value * 8) % 1 != 0)
        else:
            figure = digits >= 3
        if figure or (exponent_form and float(plain.split("e")[0]) != 1.0):
            out.append(
                finding(
                    "R3",
                    src,
                    node.lineno,
                    f"{text} has {digits} significant digits: a figure, to be a dataset record with its source",
                )
            )
    return out


def count_context(tree):
    """The ids of the int literals that are counts, exponents or indices (the R3 exclusions)."""
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and is_int(node.right):
            ids.add(id(node.right))
        elif isinstance(node, ast.Subscript) and is_int(node.slice):
            ids.add(id(node.slice))
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in COUNT_CALLS:
            ids.update(id(arg) for arg in node.args if is_int(arg))
    return ids


def is_int(node):
    """True for an int literal; a bool and a float are other types."""
    return isinstance(node, ast.Constant) and type(node.value) is int


def significant_digits(text):
    """The significant digits of a literal as written (see r3_data for the counting rule)."""
    text = text.replace("_", "").lower()
    mantissa = text.split("e")[0]
    if "." in mantissa:
        digits = mantissa.replace(".", "").lstrip("0")
    else:
        digits = mantissa.rstrip("0").lstrip("0")
    return len(digits)


def r4_citations(src):
    """R4, assumptions, per file.

    Flags each comment that cites an assumption id (A<tier>.<n>, such as A3.12) when no raise, assert, or call
    named require, check, refuse or enforce (or starting with one of them and an underscore) on its own line or the next
    line names that id in the message of its failure: in the raised exception's strings, the assert's message,
    the call's string arguments, or the raises of the module's function of that name. An exception that does not
    name the assumption it enforces does not count (docs/project/plans/rigor_sweep.md, section 1, rule 6).
    Leaves alone: a citation whose line or next line holds such a node naming the id; a citation in a docstring
    or a string (only comments are read). The reviewer decides on each flag.
    """
    covered = enforcing_lines(src.tree)
    out = []
    for line in sorted(src.comments):
        missing = unenforced(ASSUMPTION_ID.findall(src.comments[line]), line, covered)
        if missing:
            out.append(
                finding(
                    "R4",
                    src,
                    line,
                    f"cites {', '.join(missing)}, but no raise, assert or require, check, refuse or enforce call on this "
                    "line or the next names it in its failure",
                )
            )
    return out


def is_registry(path):
    """True for an assumption registry: engine/<package>/assumptions.py, or simulation/*assumptions.py."""
    parts = path.split("/")
    if len(parts) == 3 and parts[0] == "physics" and parts[1] == "assumptions" and parts[2].endswith(".py") and parts[2] != "__init__.py":
        return True
    if len(parts) == 3 and parts[0] == "engine" and parts[2] == "assumptions.py":
        return True
    return len(parts) == 2 and parts[0] == "simulation" and parts[1].endswith("assumptions.py")


def r4_registry(sources):
    """R4, assumptions, across the files.

    Reads each registry (is_registry: engine/<package>/assumptions.py and simulation/*assumptions.py) for its
    Assumption("A<tier>.<n>", ...) calls whose first argument is a string. Flags, at the call, each id that no
    comment in the other scanned files cites on an enforcing line whose failure names it (see r4_citations).
    Leaves alone: an id that is cited on such a line; a call whose first argument is not a string.
    The reviewer decides on each flag.
    """
    registered = []
    enforced = set()
    for src in sources:
        if is_registry(src.path):
            for node in ast.walk(src.tree):
                if not (isinstance(node, ast.Call) and node.args):
                    continue
                first = node.args[0]
                if call_name(node) == "Assumption" and isinstance(first, ast.Constant) and isinstance(first.value, str):
                    registered.append((first.value, src, node.lineno))
        else:
            covered = enforcing_lines(src.tree)
            for line, comment in src.comments.items():
                ids = ASSUMPTION_ID.findall(comment)
                enforced.update(set(ids) - set(unenforced(ids, line, covered)))
    return [
        finding(
            "R4",
            src,
            line,
            f"id {ident} has no enforcing citation: no other file in engine/ or simulation/ cites it on a line "
            "whose raise, assert or require, check, refuse or enforce call names it in its failure",
        )
        for ident, src, line in registered
        if ident not in enforced
    ]


def duplicate_word(name):
    """The word of DUPLICATE_WORDS that a function name holds, after its word forms, or None."""
    for word in name.lower().strip("_").split("_"):
        word = WORD_FORMS.get(word, word)
        if word in DUPLICATE_WORDS:
            return word
    return None


def has_4_times_pattern(node):
    """True if the node contains a 4 * <something> multiplication."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        # Check for 4 * something or something * 4
        if isinstance(node.left, ast.Constant) and node.left.value == 4:
            return True
        if isinstance(node.right, ast.Constant) and node.right.value == 4:
            return True
    # Recursively check children
    for child in ast.walk(node):
        if isinstance(child, ast.BinOp) and isinstance(child.op, ast.Mult):
            if isinstance(child.left, ast.Constant) and child.left.value == 4:
                return True
            if isinstance(child.right, ast.Constant) and child.right.value == 4:
                return True
    return False


def operation_shapes(func):
    """The canonical shapes of duplicate operations in a function body.

    Returns a frozenset of shape identifiers found in the function, or None if none detected.
    Shapes include: central_difference, simpson_weights, newton_update, richardson_extrap,
    complex_multiply, matrix_product.
    """
    shapes = set()

    # Check for central difference: (f(x + h) - f(x - h)) / (2 * h) or (f(x + h) - f(x - h)) / (h * 2)
    for node in ast.walk(func):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            # Check if numerator is (f(x+h) - f(x-h))
            if isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Sub):
                sub = node.left
                if isinstance(sub.left, ast.Call) and isinstance(sub.right, ast.Call):
                    # Both must be calls to same function
                    if call_name(sub.left) == call_name(sub.right):
                        # Check if arguments are x+h and x-h pattern
                        left_arg = sub.left.args[0] if sub.left.args else None
                        right_arg = sub.right.args[0] if sub.right.args else None
                        if (left_arg and right_arg and
                            isinstance(left_arg, ast.BinOp) and isinstance(left_arg.op, ast.Add) and
                            isinstance(right_arg, ast.BinOp) and isinstance(right_arg.op, ast.Sub)):
                            # Check denominator is 2*h or h*2
                            if isinstance(node.right, ast.BinOp) and isinstance(node.right.op, ast.Mult):
                                if ((isinstance(node.right.left, ast.Constant) and node.right.left.value == 2) or
                                    (isinstance(node.right.right, ast.Constant) and node.right.right.value == 2)):
                                    shapes.add("central_difference")

    # Check for Simpson's 1-4-1 weights: (a + 4*b + c) / 3 or s = a + 4*b + c; ... s / 3
    # First collect assignments of 4-times patterns to variables
    four_sum_vars = set()
    for node in ast.walk(func):
        if isinstance(node, ast.Assign):
            if has_4_times_pattern(node.value):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        four_sum_vars.add(target.id)
    # Now check for divisions by 3
    for node in ast.walk(func):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            # Check for division by 3 with a sum containing 1, 4, 1 coefficients
            if isinstance(node.right, ast.Constant) and node.right.value == 3:
                if has_4_times_pattern(node.left):
                    shapes.add("simpson_weights")
                elif isinstance(node.left, ast.Name) and node.left.id in four_sum_vars:
                    shapes.add("simpson_weights")

    # Check for Newton update: x = x - f / df in a loop
    for node in ast.walk(func):
        if isinstance(node, (ast.For, ast.While)):
            for stmt in own_nodes(node):
                if isinstance(stmt, ast.Assign):
                    for target in stmt.targets:
                        if isinstance(target, ast.Name):
                            if isinstance(stmt.value, ast.BinOp) and isinstance(stmt.value.op, ast.Sub):
                                if isinstance(stmt.value.left, ast.Name) and stmt.value.left.id == target.id:
                                    if isinstance(stmt.value.right, ast.BinOp) and isinstance(stmt.value.right.op, ast.Div):
                                        shapes.add("newton_update")

    # Check for Richardson extrapolation: (4*a - b) / 3 or (2**p * a - b) / (2**p - 1)
    for node in ast.walk(func):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            if isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Sub):
                # Pattern: (something * a - b) / denominator
                left = node.left
                if isinstance(left.left, ast.BinOp) and isinstance(left.left.op, ast.Mult):
                    # Check for 4 * a pattern
                    mult = left.left
                    if isinstance(mult.left, ast.Constant) and mult.left.value == 4:
                        if isinstance(node.right, ast.Constant) and node.right.value == 3:
                            shapes.add("richardson_extrap")
                    # Check for 2**p * a pattern
                    elif isinstance(mult.left, ast.BinOp) and isinstance(mult.left.op, ast.Pow):
                        if isinstance(mult.left.left, ast.Constant) and mult.left.left.value == 2:
                            shapes.add("richardson_extrap")

    # Check for complex multiplication: a*c - b*d and a*d + b*c
    mult_sub_count = 0
    mult_add_count = 0
    for node in ast.walk(func):
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Sub) and isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Mult):
                if isinstance(node.right, ast.BinOp) and isinstance(node.right.op, ast.Mult):
                    mult_sub_count += 1
            elif isinstance(node.op, ast.Add) and isinstance(node.left, ast.BinOp) and isinstance(node.left.op, ast.Mult):
                if isinstance(node.right, ast.BinOp) and isinstance(node.right.op, ast.Mult):
                    mult_add_count += 1
    if mult_sub_count > 0 and mult_add_count > 0:
        shapes.add("complex_multiply")

    # Check for matrix product: triple nested loop with accumulating sum
    for node in ast.walk(func):
        if isinstance(node, ast.For):
            # Check if this is a nested loop structure
            for inner1 in node.body:
                if isinstance(inner1, ast.For):
                    for inner2 in inner1.body:
                        if isinstance(inner2, ast.For):
                            # Found triple nested loop, check for multiply-accumulate
                            for stmt in ast.walk(inner2):
                                if isinstance(stmt, ast.AugAssign) and isinstance(stmt.op, ast.Add):
                                    if isinstance(stmt.value, ast.BinOp) and isinstance(stmt.value.op, ast.Mult):
                                        shapes.add("matrix_product")

    return frozenset(shapes) if shapes else None


def r5_duplicates(sources):
    """R5, duplicates, across the files.

    Flags each top-level function of engine/ or simulation/ whose name holds one of DUPLICATE_WORDS (the
    operations the theory uses: dft, fft, fourier, gradient, divergence, laplacian, curl, simpson, trapezoid,
    quadrature, integrate, newton, bisect, rk4, leapfrog, verlet, derivative, differentiate, difference,
    richardson, romberg, gauss, legendre, secant, brent, matmul, determinant, eigen, eigenvalues, cholesky, dot,
    cross, and the elementary functions exp, log, sqrt, cbrt, sin, cos, tan, sinh, cosh, tanh, asin, acos,
    atan, atan2, asinh, acosh, atanh, erf, gamma), as a whole word of its underscore-separated name, when
    functions holding the same word are defined in more than one module, under the same name or not
    (exp and exp_upper, central_difference and difference_quotient). Each definition is one row; its reason
    names the word and every module that defines a function holding it.
    Also flags functions whose body implements one of the operation_shapes (central_difference, simpson_weights,
    newton_update, richardson_extrap, complex_multiply, matrix_product) when the same shape is found in multiple
    modules, independent of the function name.
    Leaves alone: a word in one module only; a word that contains one of the words (newtonian, dfts); methods
    and functions nested in others. The word forms in WORD_FORMS count as their stems. The same operation
    under a name with none of the words is not seen. The reviewer decides on each flag.
    """
    where = {}
    shapes = {}
    for src in sources:
        for node in src.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                word = duplicate_word(node.name)
                if word:
                    where.setdefault(word, []).append((src, node.lineno, node.name))
                # Check for operation shapes
                shape = operation_shapes(node)
                if shape:
                    for s in shape:
                        shapes.setdefault(s, []).append((src, node.lineno, node.name))
    out = []
    for word in sorted(where):
        modules = sorted({src.path for src, _, _ in where[word]})
        if len(modules) > 1:
            for src, line, name in where[word]:
                out.append(
                    finding(
                        "R5",
                        src,
                        line,
                        f"{name} ({word}): the operation is defined in {len(modules)} modules: " + ", ".join(modules),
                    )
                )
    for shape in sorted(shapes):
        modules = sorted({src.path for src, _, _ in shapes[shape]})
        if len(modules) > 1:
            for src, line, name in shapes[shape]:
                out.append(
                    finding(
                        "R5",
                        src,
                        line,
                        f"{name} ({shape}): the operation is defined in {len(modules)} modules: " + ", ".join(modules),
                    )
                )
    return out


def public_functions(tree):
    """The public functions of a module: its top-level functions, and the methods of its top-level classes."""
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith("_"):
            yield node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and not item.name.startswith("_"):
                    yield item


def is_plain(annotation):
    """True for the annotation float or int, the plain numbers."""
    return isinstance(annotation, ast.Name) and annotation.id in ("float", "int")


def names_quantity(func):
    """True when the body of a function names Quantity, as a name or as an attribute."""
    for node in ast.walk(func):
        if isinstance(node, ast.Name) and node.id == "Quantity":
            return True
        if isinstance(node, ast.Attribute) and node.attr == "Quantity":
            return True
    return False


def documented_plain(doc, name):
    """True when a docstring line gives the parameter `name` the type float or int."""
    for line in doc.splitlines():
        if re.search(rf"\b{re.escape(name)}\b", line) and re.search(r"\b(float|int)\b", line):
            return True
    return False


def returns_plain(doc):
    """True when a docstring line about the return names float or int."""
    return any(
        re.search(r"\breturns?\b", line, re.IGNORECASE) and re.search(r"\b(float|int)\b", line)
        for line in doc.splitlines()
    )


def r6_units(src):
    """R6, units.

    For each public function of engine/ and simulation/ (a top-level function, or a method of a top-level class,
    whose name does not start with an underscore):
    flags each parameter whose name holds a physical word (PHYSICAL_WORDS: mass, length, time, speed, energy,
    charge, temperature, position, velocity, force, distance, radius, angle, frequency, pressure, density,
    field, potential, wavelength, period and others, or a plural) and that is annotated float or int, or has a
    numeric default, or, when the body never names Quantity, that the docstring gives as float or int;
    flags each parameter whose name holds a physical word when the body passes it as an argument to a math.
    call or accesses its .value attribute;
    flags the function when its name holds a physical word and its return is annotated float or int, or, when
    the body never names Quantity, its docstring says in a line about the return that it is a float or an int.
    Leaves alone: a parameter without a physical word; a private function; an unannotated parameter with no
    numeric default whose docstring gives no plain type. The body's use of a parameter is not read.
    The reviewer decides on each flag.
    """
    if not src.path.startswith(SCOPE):
        return []
    out = []
    for func in public_functions(src.tree):
        quantity = names_quantity(func)
        doc = ast.get_docstring(func) or ""
        args = func.args
        params = args.posonlyargs + args.args + args.kwonlyargs
        positional = args.posonlyargs + args.args
        defaults = dict(zip((a.arg for a in positional[len(positional) - len(args.defaults):]), args.defaults))
        defaults.update((a.arg, d) for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None)

        # Collect physical parameters
        physical_params = set()
        for arg in params:
            if set(arg.arg.lower().split("_")) & PHYSICAL_WORDS:
                physical_params.add(arg.arg)

        # Check for math calls and .value access on physical parameters
        param_issues = set()
        for node in own_nodes(func):
            # Check for math function calls with physical parameter
            if isinstance(node, ast.Call):
                name = call_name(node)
                if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                    if node.func.value.id == "math" and node.func.attr in MATH_FUNCTIONS:
                        for arg in node.args:
                            if isinstance(arg, ast.Name) and arg.id in physical_params:
                                param_issues.add(arg.id)
            # Check for .value access on physical parameter
            elif isinstance(node, ast.Attribute) and node.attr == "value":
                if isinstance(node.value, ast.Name) and node.value.id in physical_params:
                    param_issues.add(node.value.id)

        for arg in params:
            if not (set(arg.arg.lower().split("_")) & PHYSICAL_WORDS):
                continue
            default = defaults.get(arg.arg)
            if isinstance(default, ast.UnaryOp):
                default = default.operand
            plain_default = default is not None and numeric(default)
            if is_plain(arg.annotation) or plain_default or (not quantity and documented_plain(doc, arg.arg)):
                out.append(
                    finding(
                        "R6",
                        src,
                        func.lineno,
                        f"parameter {arg.arg} is a plain float or int for a physical quantity",
                    )
                )
            elif arg.arg in param_issues:
                out.append(
                    finding(
                        "R6",
                        src,
                        func.lineno,
                        f"parameter {arg.arg} (a physical quantity) is passed to math or has .value accessed",
                    )
                )
        if set(func.name.lower().split("_")) & PHYSICAL_WORDS and (
            is_plain(func.returns) or (not quantity and returns_plain(doc))
        ):
            out.append(
                finding(
                    "R6",
                    src,
                    func.lineno,
                    f"{func.name} returns a plain float or int for a physical quantity",
                )
            )
    return out


RULE_FUNCTIONS = {
    "R1": r1_bare_floats,
    "R2": r2_tolerances,
    "R3": r3_data,
    "R4": r4_citations,
    "R5": r5_duplicates,
    "R6": r6_units,
}


# ---------------------------------------------------------------------------------------------------------------
# The scan: the files, the rules, the report.


def analyse(texts):
    """The sorted findings of a set of files, given as {path: text}, and the paths that did not parse.

    Each per-file rule (R1, R2, R3, R4 citations, R6) reads one file; R4's registry part and R5 read them all.
    """
    sources, skipped = [], []
    for path in sorted(texts):
        try:
            sources.append(parse(path, texts[path]))
        except SyntaxError as error:
            skipped.append((path, error.lineno or 0))
    findings = []
    for src in sources:
        for rule in ("R1", "R2", "R3", "R4", "R6"):
            if rule == "R4":
                findings += r4_citations(src)
            else:
                findings += RULE_FUNCTIONS[rule](src)
    findings += r4_registry(sources)
    findings += r5_duplicates(sources)
    return sorted(findings, key=sort_key), skipped


def git(*args):
    """The output of a git command in the repository, read as UTF-8."""
    result = subprocess.run(
        ["git", "-C", str(ROOT), *args], capture_output=True, encoding="utf-8", check=True
    )
    return result.stdout


def collect(ref=None):
    """The .py files under SCOPE, as {path: text}: from the working tree, or from git at ref (git show)."""
    texts = {}
    if ref is None:
        for scope in SCOPE:
            for path in sorted((ROOT / scope).rglob("*.py")):
                if "__pycache__" not in path.parts:
                    texts[path.relative_to(ROOT).as_posix()] = path.read_text(encoding="utf-8")
    else:
        paths = [path for path in git("ls-tree", "-r", "--name-only", ref, "--", *SCOPE).splitlines()]
        paths = sorted(path for path in paths if path.endswith(".py"))
        texts = dict(zip(paths, show_many(ref, paths)))
    return texts


def show_many(ref, paths):
    """The texts of files at a ref, read in one git cat-file --batch, in the order of paths."""
    request = "".join(f"{ref}:{path}\n" for path in paths).encode("utf-8")
    result = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "--batch"], input=request, capture_output=True, check=True
    )
    out, position, texts = result.stdout, 0, []
    for _ in paths:
        header_end = out.index(b"\n", position)
        size = int(out[position:header_end].split()[2])
        start = header_end + 1
        texts.append(out[start : start + size].decode("utf-8"))
        position = start + size + 1
    return texts


def open_refs():
    """MAIN_REF, then every remote branch whose name starts with one of OPEN_BRANCHES, sorted."""
    branches = git("branch", "-r", "--format=%(refname:short)").split()
    return [MAIN_REF] + sorted(b for b in branches if b.startswith(OPEN_BRANCHES))


def identity(item):
    """A finding without its line, so that one finding on main and on a branch is matched after lines move."""
    return (item.rule, item.path, item.code, item.reason)


def render_refs(results):
    """The report of a full scan: a count row per ref, each branch's findings that main lacks, then main in full.

    results is a list of (ref, findings, texts, skipped), main first.
    """
    main_ref, main_findings, main_texts, main_skipped = results[0]
    on_main = {identity(item) for item in main_findings}
    lines = [
        "# The rigour audit",
        "",
        "<!-- Written by tools/bench/rigor_audit.py scan --all-refs. Do not edit by hand; run the script again. -->",
        "",
        f"Refs scanned: {len(results)}: {main_ref}, and every open branch whose name starts with "
        + " or ".join(OPEN_BRANCHES)
        + ". A branch's own findings are those main lacks, matched by rule, file, code and reason.",
        "",
        "## Counts by ref",
        "",
        "| Ref | Files | " + " | ".join(RULE_NAMES) + " | Total | Not on main |",
        "| --- | ---: |" + " ---: |" * (len(RULE_NAMES) + 2),
    ]
    own = {}
    for ref, findings, texts, skipped in results:
        counts = dict.fromkeys(RULE_NAMES, 0)
        for item in findings:
            counts[item.rule] += 1
        own[ref] = [item for item in findings if identity(item) not in on_main]
        row = " | ".join(str(counts[rule]) for rule in RULE_NAMES)
        lines.append(f"| `{ref}` | {len(texts)} | {row} | {len(findings)} | {len(own[ref])} |")
    lines += ["", "## The branches' own findings", ""]
    for ref, _, _, skipped in results[1:]:
        if skipped:
            lines += [f"`{ref}` not parsed: " + ", ".join(f"{path} (line {line})" for path, line in skipped) + ".", ""]
        if not own[ref]:
            continue
        lines += [
            f"### `{ref}` ({len(own[ref])})",
            "",
            "| Rule | File | Line | Code | Reason |",
            "| --- | --- | ---: | --- | --- |",
        ]
        for item in own[ref]:
            code = cell(item.code.replace("`", "'"))
            lines.append(f"| {item.rule} | `{item.path}` | {item.line} | `{code}` | {cell(item.reason)} |")
        lines.append("")
    body = render(main_findings, main_texts, main_skipped, main_ref).splitlines()
    body[0] = f"## `{main_ref}` in full"
    lines += [("#" + line if line.startswith("#") and index else line) for index, line in enumerate(body)]
    return "\n".join(lines) + "\n"


def cell(text):
    """A table cell's text, with its pipes escaped."""
    return text.replace("|", "\\|")


def render(findings, texts, skipped, ref=None):
    """The report: the counts by rule and by package, the rules' own text, then every finding by rule and package."""
    packages = sorted({package_of(path) for path in texts})
    by_rule = dict.fromkeys(RULE_NAMES, 0)
    by_package = {package: dict.fromkeys(RULE_NAMES, 0) for package in packages}
    for item in findings:
        by_rule[item.rule] += 1
        by_package.setdefault(package_of(item.path), dict.fromkeys(RULE_NAMES, 0))[item.rule] += 1
    totals = {package: sum(counts.values()) for package, counts in by_package.items()}
    worst = [p for p in sorted(totals, key=lambda p: (-totals[p], p)) if totals[p]][:3]
    source = "the working tree" if ref is None else f"git ref {ref}"
    lines = [
        "# The rigour audit",
        "",
        "<!-- Written by tools/bench/rigor_audit.py scan. Do not edit by hand; run the script again. -->",
        "",
        f"Source: {source}. Files scanned: {len(texts)}. Findings: {len(findings)}.",
    ]
    if skipped:
        lines.append("Not parsed: " + ", ".join(f"{path} (line {line})" for path, line in skipped) + ".")
    lines += [
        "",
        "The rules are those of docs/project/plans/rigor_sweep.md, section 2. Each rule's text is under The rules. A finding "
        "is a place for the reviewer to decide on; it is not a defect by itself.",
        "",
        "## Counts",
        "",
        "### By rule",
        "",
        "| Rule | Name | Findings |",
        "| --- | --- | ---: |",
    ]
    lines += [f"| {rule} | {name} | {by_rule[rule]} |" for rule, name in RULE_NAMES.items()]
    lines += [
        "",
        "### By package",
        "",
        "| Package | " + " | ".join(RULE_NAMES) + " | Total |",
        "| --- |" + " ---: |" * (len(RULE_NAMES) + 1),
    ]
    for package in packages:
        counts = " | ".join(str(by_package[package][rule]) for rule in RULE_NAMES)
        lines.append(f"| `{package}` | {counts} | {totals[package]} |")
    names = "; ".join(f"`{p}` ({totals[p]})" for p in worst) or "none"
    lines += ["", f"The three packages with most findings: {names}.", "", "## The rules", ""]
    for rule, func in RULE_FUNCTIONS.items():
        lines += [f"### {rule}, {RULE_NAMES[rule]}", "", "```text", inspect.cleandoc(func.__doc__), "```", ""]
    lines += ["## Findings", ""]
    for rule in RULE_NAMES:
        lines += [f"### {rule}, {RULE_NAMES[rule]}", ""]
        mine = [item for item in findings if item.rule == rule]
        if not mine:
            lines += ["No findings.", ""]
            continue
        for package in sorted({package_of(item.path) for item in mine}):
            rows = [item for item in mine if package_of(item.path) == package]
            lines += [
                f"#### `{package}` ({len(rows)})",
                "",
                "| Rule | File | Line | Code | Reason |",
                "| --- | --- | ---: | --- | --- |",
            ]
            for item in rows:
                code = cell(item.code.replace("`", "'"))
                lines.append(f"| {item.rule} | `{item.path}` | {item.line} | `{code}` | {cell(item.reason)} |")
            lines.append("")
    return "\n".join(lines) + "\n"


def main(argv=None):
    """The command line: `scan`, with --ref to read a git ref and --out to choose the report's path."""
    parser = argparse.ArgumentParser(description="The rigour audit of engine/ and simulation/.")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="scan the source and write the report")
    scan.add_argument("--ref", help="read the files through git show at this ref, in place of the working tree")
    scan.add_argument("--all-refs", action="store_true", help="read origin/main and every open branch")
    scan.add_argument("--out", default=OUT, help=f"where to write the report (default {OUT})")
    args = parser.parse_args(argv)
    if args.all_refs:
        results = []
        for ref in open_refs():
            texts = collect(ref)
            findings, skipped = analyse(texts)
            results.append((ref, findings, texts, skipped))
            print(f"{ref}: {len(findings)} findings in {len(texts)} files")
        out = ROOT / args.out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_refs(results), encoding="utf-8")
        print(f"{len(results)} refs; wrote {args.out}")
        return 0
    texts = collect(args.ref)
    findings, skipped = analyse(texts)
    for path, line in skipped:
        print(f"not parsed: {path} (line {line})", file=sys.stderr)
    out = ROOT / args.out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(findings, texts, skipped, args.ref), encoding="utf-8")
    print(f"{len(findings)} findings in {len(texts)} files; wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
