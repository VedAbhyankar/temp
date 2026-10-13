#!/usr/bin/env python3
"""The rigour audit: the findings of docs/plans/rigor_sweep.md, section 2, read from the source.

    python3 tools/rigor_audit.py scan                  writes docs/RIGOR_AUDIT.md from the working tree
    python3 tools/rigor_audit.py scan --ref REF        reads engine/ and simulation/ at a git ref (git show)
    python3 tools/rigor_audit.py scan --out PATH       writes the report to PATH instead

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

ROOT = Path(__file__).resolve().parents[1]
OUT = "docs/RIGOR_AUDIT.md"
SCOPE = ("engine", "simulation")
PRESETS = "simulation/presets/"
DATASETS = "simulation/datasets/"

# R1: the modules that define an enclosure type. A math call inside one of them is that type's own
# implementation. The list starts with the Tier 0 quantity alone; the reviewer judges each addition.
ENCLOSURE_MODULES = ("engine/tier0_kinematics_scalar/quantity.py",)
MATH_FUNCTIONS = frozenset(
    "sin cos tan asin acos atan atan2 sinh cosh tanh asinh acosh atanh exp exp2 expm1 log log1p log2 log10 "
    "sqrt cbrt pow hypot erf erfc gamma lgamma".split()
)
# R1: the attributes that hold a bare float on an enclosure or a quantity.
VALUE_ATTRIBUTES = frozenset({"value", "mid", "midpoint", "center", "centre", "radius", "lower", "upper"})
ARITHMETIC = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
# R2: the operators that make a literal a bound in a comparison, and a comment that names a derivation.
ORDERING = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)
DERIVATION = re.compile(r"\b(bounds?|bounded|deriv\w*|ulps?|estimat\w*)\b", re.IGNORECASE)
ASSUMPTION_ID = re.compile(r"\bA\d+\.\d+\b")
# R3: calls whose integer arguments are counts or indices, which are not figures.
COUNT_CALLS = frozenset({"range", "len", "enumerate", "combinations", "permutations"})
# R4: a call whose name starts with one of these enforces an assumption.
ENFORCING_PREFIXES = ("require", "check", "refuse")
# R5: the names of the operations the theory uses, and the word forms that count as one of them.
DUPLICATE_WORDS = frozenset(
    "dft fft fourier gradient divergence laplacian curl simpson trapezoid quadrature integrate newton bisect "
    "rk4 leapfrog verlet".split()
)
WORD_FORMS = {
    "trapezoidal": "trapezoid",
    "bisection": "bisect",
    "integration": "integrate",
    "integrator": "integrate",
    "integrators": "integrate",
    "gradients": "gradient",
    "quadratures": "quadrature",
}
# R6: the words of a physical quantity's name.
PHYSICAL_WORDS = frozenset(
    "mass masses length lengths time times speed speeds energy energies charge charges temperature temperatures".split()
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
    """The package a file belongs to: its directory, as engine/tier0_kinematics_scalar or simulation/presets."""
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


def enforcing_lines(tree):
    """The lines that a raise, an assert, or a call named require, check or refuse covers, over each node's span."""
    lines = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Raise, ast.Assert)):
            pass
        elif isinstance(node, ast.Call) and call_name(node).startswith(ENFORCING_PREFIXES):
            pass
        else:
            continue
        lines.update(range(node.lineno, node.end_lineno + 1))
    return lines


# ---------------------------------------------------------------------------------------------------------------
# The rules. Each returns the findings of one Source (R5 and R4's registry part take all the Sources).


def r1_bare_floats(src):
    """R1, bare floats.

    Flags, in engine/ and simulation/: each use of the builtin name complex, and each complex literal such as 1j.
    Flags, in engine/ outside the enclosure modules (ENCLOSURE_MODULES): each call to a math function (math.sin,
    math.sqrt and the rest of MATH_FUNCTIONS), and the same functions imported from math under any name.
    Flags, in engine/: each return of a float literal, and each return of an arithmetic expression that holds an
    attribute such as .value, .mid, .lower or .upper.
    Leaves alone: cmath, numpy, the constants of math such as math.pi, a return of a name or of a call, and the
    math calls inside the enclosure modules. The reviewer decides on each flag.
    """
    out = []
    in_engine = src.path.startswith("engine/")
    modules = {"math"}
    names = {}
    for node in ast.walk(src.tree):
        if isinstance(node, ast.Import):
            modules.update(alias.asname or alias.name for alias in node.names if alias.name == "math")
        elif isinstance(node, ast.ImportFrom) and node.module == "math":
            for alias in node.names:
                if alias.name in MATH_FUNCTIONS:
                    names[alias.asname or alias.name] = alias.name
    for node in ast.walk(src.tree):
        if isinstance(node, ast.Name) and node.id == "complex":
            out.append(finding("R1", src, node.lineno, "the builtin complex: a complex number is a named type"))
        elif isinstance(node, ast.Constant) and isinstance(node.value, complex):
            out.append(finding("R1", src, node.lineno, "a complex literal: a complex number is a named type"))
        elif in_engine and src.path not in ENCLOSURE_MODULES and isinstance(node, ast.Call):
            name = math_call(node, modules, names)
            if name:
                out.append(finding("R1", src, node.lineno, f"math.{name} returns a bare float"))
    if in_engine:
        for func in ast.walk(src.tree):
            if isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for node in own_nodes(func):
                    if isinstance(node, ast.Return) and node.value is not None:
                        reason = bare_return(node.value)
                        if reason:
                            out.append(finding("R1", src, node.lineno, reason))
    return out


def math_call(node, modules, names):
    """The math function a call uses (sin for math.sin(x) or for sin(x) after from math import sin), or None."""
    func = node.func
    if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name):
        if func.value.id in modules and func.attr in MATH_FUNCTIONS:
            return func.attr
    if isinstance(func, ast.Name) and func.id in names:
        return names[func.id]
    return None


def bare_return(value):
    """The reason a returned expression is a bare float, or None: a float literal, or arithmetic on a value attribute."""
    if isinstance(value, ast.UnaryOp) and isinstance(value.op, (ast.USub, ast.UAdd)):
        value = value.operand
    if isinstance(value, ast.Constant) and type(value.value) is float:
        return "returns a float literal, a number with no enclosure"
    if isinstance(value, ast.BinOp) and isinstance(value.op, ARITHMETIC):
        for node in ast.walk(value):
            if isinstance(node, ast.Attribute) and node.attr in VALUE_ATTRIBUTES:
                return f"returns arithmetic on .{node.attr}, a float with no enclosure of its own"
    return None


def r2_tolerances(src):
    """R2, tolerances.

    Flags each numeric literal that is an operand of an ordering comparison (<, <=, >, >=, so also inside
    abs(...) < tol) when the literal is smaller than 1e-6 in absolute value (and not 0), or is written with an
    exponent over a mantissa of 1 (1e-9, 1.0e-12, 1e6), and the line of the literal carries no comment that
    names a derivation: the words bound, bounds, bounded, derived, derivation, ulp, ulps, estimate or
    estimated, or an assumption id such as A4.13.
    Leaves alone: equality tests (==, !=, is), literals of other sizes, literals outside a comparison (an
    assignment such as TOL = 1e-9 is not read), and any literal whose line names a derivation. The reviewer
    decides on each flag.
    """
    out = []
    seen = set()
    for cmp_node in ast.walk(src.tree):
        if not (isinstance(cmp_node, ast.Compare) and any(isinstance(op, ORDERING) for op in cmp_node.ops)):
            continue
        for node in ast.walk(cmp_node):
            if not numeric(node) or id(node) in seen or not is_tolerance(src, node):
                continue
            seen.add(id(node))
            comment = src.comments.get(node.lineno, "")
            if DERIVATION.search(comment) or ASSUMPTION_ID.search(comment):
                continue
            text = literal_text(src, node)
            out.append(
                finding(
                    "R2",
                    src,
                    node.lineno,
                    f"the tolerance {text} is in a comparison, and its line names no derivation",
                )
            )
    return out


def is_tolerance(src, node):
    """True for a numeric literal smaller than 1e-6 in size (not 0), or written as 1 times a power of ten."""
    if 0 < abs(node.value) < 1e-6:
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

    Flags, in engine/ and in simulation/presets/ (not simulation/datasets/): each int or float literal with 3 or
    more significant digits. The digits are counted in the literal as written: the digits of its mantissa, from
    the first non-zero digit, with trailing zeros counted only after a decimal point (100 has 1, 9.81 has 3,
    100.0 has 4, 1.602e-19 has 4).
    Leaves alone: the values 0, 1 and 2 (as ints or floats); an int that is the exponent of **, a subscript index,
    or an argument of range, len, enumerate, combinations or permutations, since these are counts and indices;
    any literal with 2 or fewer significant digits; the files of simulation/datasets/, where figures belong.
    The reviewer decides on each flag.
    """
    if not (src.path.startswith("engine/") or src.path.startswith(PRESETS)):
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
        if digits >= 3:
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

    Flags each comment that cites an assumption id (A<tier>.<n>, such as A3.12) when neither its own line nor the
    next line holds a raise, an assert, or a call whose name starts with require, check or refuse.
    Leaves alone: a citation whose line or next line does hold one of these; a citation in a docstring or a string
    (only comments are read). The reviewer decides on each flag.
    """
    covered = enforcing_lines(src.tree)
    out = []
    for line in sorted(src.comments):
        ids = ASSUMPTION_ID.findall(src.comments[line])
        if ids and line not in covered and line + 1 not in covered:
            out.append(
                finding(
                    "R4",
                    src,
                    line,
                    f"cites {', '.join(ids)}, but neither this line nor the next raises, asserts or calls "
                    "require, check or refuse",
                )
            )
    return out


def is_registry(path):
    """True for an assumption registry: engine/<package>/assumptions.py, or simulation/*assumptions.py."""
    parts = path.split("/")
    if len(parts) == 3 and parts[0] == "engine" and parts[2] == "assumptions.py":
        return True
    return len(parts) == 2 and parts[0] == "simulation" and parts[1].endswith("assumptions.py")


def r4_registry(sources):
    """R4, assumptions, across the files.

    Reads each registry (is_registry: engine/<package>/assumptions.py and simulation/*assumptions.py) for its
    Assumption("A<tier>.<n>", ...) calls whose first argument is a string. Flags, at the call, each id that no
    comment in the other scanned files cites on an enforcing line (a line that raises, asserts or calls require,
    check or refuse, or the line before one; see r4_citations).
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
                if line in covered or line + 1 in covered:
                    enforced.update(ASSUMPTION_ID.findall(comment))
    return [
        finding(
            "R4",
            src,
            line,
            f"id {ident} has no enforcing citation: no other file in engine/ or simulation/ cites it on a line "
            "that raises, asserts or calls require, check or refuse",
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


def r5_duplicates(sources):
    """R5, duplicates, across the files.

    Flags each top-level function of engine/ or simulation/ whose name holds one of DUPLICATE_WORDS (dft, fft,
    fourier, gradient, divergence, laplacian, curl, simpson, trapezoid, quadrature, integrate, newton, bisect, rk4,
    leapfrog, verlet), as a whole word of its underscore-separated name, when the same name is defined in more than
    one module. Each definition is one row; its reason names every module that defines the name.
    Leaves alone: a name in one module only; a word that contains one of the words (newtonian, dfts);
    methods and functions nested in others. The word forms in WORD_FORMS count as their stems. The reviewer
    decides on each flag.
    """
    where = {}
    for src in sources:
        for node in src.tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and duplicate_word(node.name):
                where.setdefault(node.name, []).append((src, node.lineno))
    out = []
    for name in sorted(where):
        modules = sorted({src.path for src, _ in where[name]})
        if len(modules) > 1:
            for src, line in where[name]:
                out.append(finding("R5", src, line, f"{name} is defined in {len(modules)} modules: " + ", ".join(modules)))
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

    For each public function of engine/ (a top-level function, or a method of a top-level class, whose name does
    not start with an underscore) whose body never names Quantity:
    flags each parameter whose name holds a physical word (mass, length, time, speed, energy, charge, temperature,
    or a plural) and that is annotated float or int, or that the docstring gives as float or int;
    flags the function when its name holds a physical word and its return is annotated float or int, or its
    docstring says in a line about the return that it is a float or an int.
    Leaves alone: a function whose body names Quantity; a parameter without a physical word; a private function.
    The reviewer decides on each flag.
    """
    if not src.path.startswith("engine/"):
        return []
    out = []
    for func in public_functions(src.tree):
        if names_quantity(func):
            continue
        doc = ast.get_docstring(func) or ""
        params = func.args.posonlyargs + func.args.args + func.args.kwonlyargs
        for arg in params:
            if not (set(arg.arg.lower().split("_")) & PHYSICAL_WORDS):
                continue
            if is_plain(arg.annotation) or documented_plain(doc, arg.arg):
                out.append(
                    finding(
                        "R6",
                        src,
                        func.lineno,
                        f"parameter {arg.arg} is a plain float or int for a physical quantity, and the body names no Quantity",
                    )
                )
        if set(func.name.lower().split("_")) & PHYSICAL_WORDS and (is_plain(func.returns) or returns_plain(doc)):
            out.append(
                finding(
                    "R6",
                    src,
                    func.lineno,
                    f"{func.name} returns a plain float or int for a physical quantity, and the body names no Quantity",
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
        for path in sorted(git("ls-tree", "-r", "--name-only", ref, "--", *SCOPE).splitlines()):
            if path.endswith(".py"):
                texts[path] = git("show", f"{ref}:{path}")
    return texts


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
        "<!-- Written by tools/rigor_audit.py scan. Do not edit by hand; run the script again. -->",
        "",
        f"Source: {source}. Files scanned: {len(texts)}. Findings: {len(findings)}.",
    ]
    if skipped:
        lines.append("Not parsed: " + ", ".join(f"{path} (line {line})" for path, line in skipped) + ".")
    lines += [
        "",
        "The rules are those of docs/plans/rigor_sweep.md, section 2. Each rule's text is under The rules. A finding "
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
    scan.add_argument("--out", default=OUT, help=f"where to write the report (default {OUT})")
    args = parser.parse_args(argv)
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
